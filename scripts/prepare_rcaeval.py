"""Download and validate the RCAEval benchmark."""

import pandas as pd
from tqdm import tqdm

from sentinelai.ingestion.rcaeval import (
    PROJECT_ROOT,
    RCAEvalIngestion,
)
from sentinelai.ingestion.validation import validate_case


def main():
    ingestion = RCAEvalIngestion()

    print("\n===== DOWNLOADING BENCHMARK =====")

    ingestion.download_benchmark()

    cases = ingestion.get_benchmark_cases()

    print("\n===== VALIDATING INCIDENTS =====")

    results = []

    for _, metadata in tqdm(
        cases.iterrows(),
        total=len(cases),
        desc="Validating cases",
    ):
        case_dir = ingestion.raw_dir / metadata["case"]

        result = validate_case(
            case_dir=case_dir,
            metadata=metadata,
        )

        results.append(result)

    report = pd.DataFrame(results)

    report_dir = PROJECT_ROOT / "reports" / "metrics"

    report_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    output_path = report_dir / "rcaeval_validation_report.csv"

    report.to_csv(output_path, index=False)

    print("\n===== DATA QUALITY SUMMARY =====")

    print("Total incidents:", len(report))

    print(
        "Successful validations:",
        report["validation_passed"].sum(),
    )

    print(
        "Failed validations:",
        (~report["validation_passed"]).sum(),
    )

    print(
        "Total observations:",
        report["rows"].sum(),
    )

    print(
        "Total missing values:",
        report["missing_values"].sum(),
    )

    print(
        "Duplicate timestamps:",
        report["duplicate_timestamps"].sum(),
    )

    print(
        "Minimum metrics:",
        report["metrics"].min(),
    )

    print(
        "Maximum metrics:",
        report["metrics"].max(),
    )

    print("\n===== FAULT SUMMARY =====")

    summary = report.groupby("fault_type").agg(
        incidents=("case_id", "count"),
        observations=("rows", "sum"),
        min_metrics=("metrics", "min"),
        max_metrics=("metrics", "max"),
        missing_values=("missing_values", "sum"),
    )

    print(summary.to_string())

    print("\nValidation report:", output_path)

    failed = report.loc[~report["validation_passed"]]

    if not failed.empty:
        print("\n===== FAILED INCIDENTS =====")
        print(failed["case_id"].to_string(index=False))

        raise ValueError("One or more incidents failed validation")

    print("\nAll incidents passed validation.")


if __name__ == "__main__":
    main()
