"""Data quality validation for RCAEval telemetry."""

from pathlib import Path

import pandas as pd


def validate_case(
    case_dir: Path,
    metadata: pd.Series,
) -> dict:
    """Validate one RCAEval incident against its metadata."""

    metrics_path = case_dir / "metrics.parquet"
    inject_path = case_dir / "inject_time.txt"

    if not metrics_path.is_file():
        raise FileNotFoundError(metrics_path)

    if not inject_path.is_file():
        raise FileNotFoundError(inject_path)

    df = pd.read_parquet(metrics_path)

    inject_time = int(inject_path.read_text().strip())

    if "time" not in df.columns:
        raise ValueError(f"Missing time column in {case_dir.name}")

    if df.empty:
        raise ValueError(f"Empty telemetry in {case_dir.name}")

    metrics = df.drop(columns=["time"])

    timestamps = df["time"]

    normal_count = (timestamps < inject_time).sum()
    faulty_count = (timestamps >= inject_time).sum()

    checks = {
        "valid_row_count": (len(df) == metadata["n_timesteps"]),
        "valid_metric_count": (len(metrics.columns) == metadata["n_metrics"]),
        "valid_injection_time": (inject_time == metadata["inject_time"]),
        "valid_time_range": (
            timestamps.min() == metadata["time_start"] and timestamps.max() == metadata["time_end"]
        ),
        "valid_timestamp_order": (timestamps.is_monotonic_increasing),
        "unique_timestamps": (timestamps.is_unique),
        "valid_timestamps": (timestamps.notna().all()),
        "valid_normal_count": (normal_count == metadata["normal_timesteps"]),
        "valid_faulty_count": (faulty_count == metadata["faulty_timesteps"]),
    }

    return {
        "case_id": case_dir.name,
        "fault_type": metadata["fault"],
        "root_cause_service": metadata["root_cause_service"],
        "rows": len(df),
        "metrics": len(metrics.columns),
        "missing_values": int(metrics.isna().sum().sum()),
        "missing_percentage": round(
            metrics.isna().mean().mean() * 100,
            4,
        ),
        "duplicate_timestamps": int(timestamps.duplicated().sum()),
        "median_interval_seconds": (timestamps.diff().median()),
        "normal_observations": int(normal_count),
        "faulty_observations": int(faulty_count),
        **checks,
        "validation_passed": all(checks.values()),
    }
