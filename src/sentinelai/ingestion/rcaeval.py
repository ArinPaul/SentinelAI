"""RCAEval dataset ingestion for SentinelAI."""

from pathlib import Path

import pandas as pd
import yaml
from huggingface_hub import hf_hub_download, snapshot_download

PROJECT_ROOT = Path(__file__).resolve().parents[3]

DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "datasets.yaml"


class RCAEvalIngestion:
    """Manage RCAEval dataset acquisition."""

    def __init__(self, config_path: Path = DEFAULT_CONFIG):
        self.config = self._load_config(config_path)

        self.raw_dir = PROJECT_ROOT / self.config["raw_dir"]

        self.raw_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    @staticmethod
    def _load_config(config_path: Path) -> dict:
        """Load RCAEval dataset configuration."""

        if not config_path.is_file():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")

        with config_path.open("r", encoding="utf-8") as file:
            config = yaml.safe_load(file)

        return config["datasets"]["rcaeval"]

    def download_file(self, filename: str) -> Path:
        """Download a file from Hugging Face."""

        path = hf_hub_download(
            repo_id=self.config["repo_id"],
            repo_type=self.config["repo_type"],
            revision=self.config["revision"],
            filename=filename,
            local_dir=self.raw_dir,
        )

        return Path(path)

    def download_metadata(self) -> pd.DataFrame:
        """Download and load incident metadata."""

        metadata_path = self.download_file(self.config["metadata_file"])

        return pd.read_parquet(metadata_path)

    def get_benchmark_cases(self) -> pd.DataFrame:
        """Return incidents belonging to the selected benchmark."""

        metadata = self.download_metadata()

        benchmark = self.config["benchmark"]

        return metadata.loc[metadata["dataset"] == benchmark].copy()

    def download_case(self, case_id: str) -> Path:
        """Download telemetry for one incident."""

        for filename in self.config["telemetry_files"]:
            self.download_file(f"{case_id}/{filename}")

        return self.raw_dir / case_id

    def download_sample(self) -> Path:
        """Download the configured sample incident."""

        return self.download_case(self.config["sample_case"])

    def download_benchmark(self) -> Path:
        """Download telemetry for all selected benchmark cases."""

        cases = self.get_benchmark_cases()

        case_ids = cases["case"].tolist()

        if not case_ids:
            raise ValueError("No benchmark cases found")

        patterns = [
            f"{case_id}/{filename}"
            for case_id in case_ids
            for filename in self.config["telemetry_files"]
        ]

        print(f"Downloading {len(case_ids)} incidents")
        print(f"Expected telemetry files: {len(patterns)}")

        snapshot_download(
            repo_id=self.config["repo_id"],
            repo_type=self.config["repo_type"],
            revision=self.config["revision"],
            local_dir=self.raw_dir,
            allow_patterns=patterns,
            max_workers=4,
        )

        return self.raw_dir
