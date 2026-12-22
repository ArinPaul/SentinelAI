"""Download and inspect RCAEval sample telemetry."""

import pandas as pd

from sentinelai.ingestion.rcaeval import RCAEvalIngestion


def main():
    ingestion = RCAEvalIngestion()

    print("\n===== DOWNLOADING METADATA =====")

    metadata = ingestion.download_metadata()

    print("Metadata shape:", metadata.shape)

    print("\n===== AVAILABLE DATASETS =====")

    print(metadata["dataset"].value_counts())

    cases = ingestion.get_benchmark_cases()

    print("\n===== SELECTED BENCHMARK =====")

    print("Benchmark:", ingestion.config["benchmark"])
    print("Total cases:", len(cases))

    print("\n===== FAULT DISTRIBUTION =====")

    print(cases["fault"].value_counts())

    print("\n===== ROOT CAUSE SERVICES =====")

    print(cases["root_cause_service"].value_counts())

    print("\n===== DOWNLOADING SAMPLE CASE =====")

    case_dir = ingestion.download_sample()

    print("Case directory:", case_dir)

    metrics = pd.read_parquet(case_dir / "metrics.parquet")

    inject_time = int((case_dir / "inject_time.txt").read_text().strip())

    print("\n===== TELEMETRY SUMMARY =====")

    print("Shape:", metrics.shape)
    print("Number of metrics:", len(metrics.columns) - 1)

    print("Start timestamp:", metrics["time"].min())
    print("End timestamp:", metrics["time"].max())

    print("Fault injection time:", inject_time)

    print(
        "Missing values:",
        metrics.isna().sum().sum(),
    )

    print(
        "Duplicate timestamps:",
        metrics["time"].duplicated().sum(),
    )

    print("\n===== SAMPLE TELEMETRY =====")

    print(metrics.iloc[:5, :8].to_string(index=False))

    print("\n===== DOWNLOAD COMPLETED =====")


if __name__ == "__main__":
    main()
