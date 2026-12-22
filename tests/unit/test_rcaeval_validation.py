"""Unit tests for RCAEval data validation."""

import pandas as pd
import pytest

from sentinelai.ingestion.validation import validate_case


@pytest.fixture
def sample_case(tmp_path):
    """Create synthetic telemetry for validation tests."""

    case_dir = tmp_path / "sample_cpu_case"
    case_dir.mkdir()

    df = pd.DataFrame(
        {
            "time": [1000, 1001, 1002, 1003, 1004],
            "adservice_cpu": [2.1, 2.3, 2.5, 95.1, 98.2],
            "adservice_mem": [100, 102, 103, 110, 115],
        }
    )

    df.to_parquet(
        case_dir / "metrics.parquet",
        index=False,
    )

    (case_dir / "inject_time.txt").write_text("1003")

    metadata = pd.Series(
        {
            "fault": "cpu",
            "root_cause_service": "adservice",
            "n_timesteps": 5,
            "n_metrics": 2,
            "inject_time": 1003,
            "time_start": 1000,
            "time_end": 1004,
            "normal_timesteps": 3,
            "faulty_timesteps": 2,
        }
    )

    return case_dir, metadata


def test_valid_case(sample_case):
    case_dir, metadata = sample_case

    result = validate_case(case_dir, metadata)

    assert result["validation_passed"]
    assert result["rows"] == 5
    assert result["metrics"] == 2
    assert result["missing_values"] == 0


def test_missing_metrics_file(sample_case):
    case_dir, metadata = sample_case

    (case_dir / "metrics.parquet").unlink()

    with pytest.raises(FileNotFoundError):
        validate_case(case_dir, metadata)


def test_missing_injection_file(sample_case):
    case_dir, metadata = sample_case

    (case_dir / "inject_time.txt").unlink()

    with pytest.raises(FileNotFoundError):
        validate_case(case_dir, metadata)


def test_duplicate_timestamps(sample_case):
    case_dir, metadata = sample_case

    path = case_dir / "metrics.parquet"

    df = pd.read_parquet(path)

    df.loc[1, "time"] = 1000

    df.to_parquet(path, index=False)

    result = validate_case(case_dir, metadata)

    assert not result["validation_passed"]
    assert result["duplicate_timestamps"] == 1


def test_invalid_row_count(sample_case):
    case_dir, metadata = sample_case

    metadata["n_timesteps"] = 10

    result = validate_case(case_dir, metadata)

    assert not result["valid_row_count"]
    assert not result["validation_passed"]


def test_invalid_injection_time(sample_case):
    case_dir, metadata = sample_case

    metadata["inject_time"] = 2000

    result = validate_case(case_dir, metadata)

    assert not result["valid_injection_time"]
    assert not result["validation_passed"]


def test_missing_values(sample_case):
    case_dir, metadata = sample_case

    path = case_dir / "metrics.parquet"

    df = pd.read_parquet(path)

    df.loc[1, "adservice_cpu"] = float("nan")

    df.to_parquet(path, index=False)

    result = validate_case(case_dir, metadata)

    assert result["missing_values"] == 1
    assert result["missing_percentage"] == 10.0
    assert result["validation_passed"]


def test_unordered_timestamps(sample_case):
    case_dir, metadata = sample_case

    path = case_dir / "metrics.parquet"

    df = pd.read_parquet(path)

    df = df.iloc[[0, 2, 1, 3, 4]]

    df.to_parquet(path, index=False)

    result = validate_case(case_dir, metadata)

    assert not result["valid_timestamp_order"]
    assert not result["validation_passed"]


def test_missing_time_column(sample_case):
    case_dir, metadata = sample_case

    path = case_dir / "metrics.parquet"

    df = pd.read_parquet(path)

    df = df.drop(columns=["time"])

    df.to_parquet(path, index=False)

    with pytest.raises(
        ValueError,
        match="Missing time column",
    ):
        validate_case(case_dir, metadata)


def test_empty_telemetry(sample_case):
    case_dir, metadata = sample_case

    path = case_dir / "metrics.parquet"

    df = pd.read_parquet(path)

    df = df.iloc[:0]

    df.to_parquet(path, index=False)

    with pytest.raises(
        ValueError,
        match="Empty telemetry",
    ):
        validate_case(case_dir, metadata)
