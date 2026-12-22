"""Unit tests for RCAEval dataset ingestion."""

from unittest.mock import Mock

import pandas as pd
import pytest
import yaml

from sentinelai.ingestion import rcaeval
from sentinelai.ingestion.rcaeval import RCAEvalIngestion


@pytest.fixture
def ingestion(tmp_path):
    """Create an isolated ingestion configuration."""

    config = {
        "datasets": {
            "rcaeval": {
                "repo_id": "phamquiluan/RCAEval",
                "repo_type": "dataset",
                "revision": "test-revision",
                "raw_dir": str(tmp_path / "raw"),
                "metadata_file": "cases.parquet",
                "benchmark": "RE1-OB",
                "sample_case": "sample_cpu_1",
                "telemetry_files": [
                    "metrics.parquet",
                    "inject_time.txt",
                ],
            }
        }
    }

    config_path = tmp_path / "datasets.yaml"

    config_path.write_text(
        yaml.safe_dump(config),
        encoding="utf-8",
    )

    return RCAEvalIngestion(config_path)


@pytest.fixture
def sample_metadata():
    """Create synthetic incident metadata."""

    return pd.DataFrame(
        {
            "case": [
                "sample_cpu_1",
                "sample_mem_1",
                "sample_disk_1",
            ],
            "dataset": [
                "RE1-OB",
                "RE1-OB",
                "RE1-SS",
            ],
            "fault": [
                "cpu",
                "mem",
                "disk",
            ],
        }
    )


def test_initialization(ingestion):
    assert ingestion.raw_dir.exists()
    assert ingestion.raw_dir.is_dir()

    assert ingestion.config["benchmark"] == "RE1-OB"
    assert ingestion.config["revision"] == "test-revision"


def test_missing_config(tmp_path):
    missing_path = tmp_path / "missing.yaml"

    with pytest.raises(FileNotFoundError):
        RCAEvalIngestion(missing_path)


def test_download_file(ingestion, monkeypatch):
    expected_path = ingestion.raw_dir / "cases.parquet"

    mock_download = Mock(return_value=str(expected_path))

    monkeypatch.setattr(
        rcaeval,
        "hf_hub_download",
        mock_download,
    )

    result = ingestion.download_file("cases.parquet")

    assert result == expected_path

    mock_download.assert_called_once_with(
        repo_id="phamquiluan/RCAEval",
        repo_type="dataset",
        revision="test-revision",
        filename="cases.parquet",
        local_dir=ingestion.raw_dir,
    )


def test_download_metadata(
    ingestion,
    sample_metadata,
    monkeypatch,
):
    metadata_path = ingestion.raw_dir / "cases.parquet"

    sample_metadata.to_parquet(
        metadata_path,
        index=False,
    )

    mock_download = Mock(return_value=metadata_path)

    monkeypatch.setattr(
        ingestion,
        "download_file",
        mock_download,
    )

    result = ingestion.download_metadata()

    pd.testing.assert_frame_equal(
        result,
        sample_metadata,
    )

    mock_download.assert_called_once_with("cases.parquet")


def test_benchmark_filtering(
    ingestion,
    sample_metadata,
    monkeypatch,
):
    monkeypatch.setattr(
        ingestion,
        "download_metadata",
        Mock(return_value=sample_metadata),
    )

    result = ingestion.get_benchmark_cases()

    assert len(result) == 2
    assert (result["dataset"] == "RE1-OB").all()


def test_download_case(ingestion, monkeypatch):
    mock_download = Mock()

    monkeypatch.setattr(
        ingestion,
        "download_file",
        mock_download,
    )

    result = ingestion.download_case("sample_cpu_1")

    assert result == ingestion.raw_dir / "sample_cpu_1"
    assert mock_download.call_count == 2

    mock_download.assert_any_call("sample_cpu_1/metrics.parquet")

    mock_download.assert_any_call("sample_cpu_1/inject_time.txt")


def test_download_sample(ingestion, monkeypatch):
    expected_path = ingestion.raw_dir / "sample_cpu_1"

    mock_case = Mock(return_value=expected_path)

    monkeypatch.setattr(
        ingestion,
        "download_case",
        mock_case,
    )

    result = ingestion.download_sample()

    assert result == expected_path

    mock_case.assert_called_once_with("sample_cpu_1")


def test_download_benchmark(
    ingestion,
    sample_metadata,
    monkeypatch,
):
    monkeypatch.setattr(
        ingestion,
        "download_metadata",
        Mock(return_value=sample_metadata),
    )

    mock_snapshot = Mock()

    monkeypatch.setattr(
        rcaeval,
        "snapshot_download",
        mock_snapshot,
    )

    result = ingestion.download_benchmark()

    assert result == ingestion.raw_dir

    mock_snapshot.assert_called_once()

    kwargs = mock_snapshot.call_args.kwargs

    assert kwargs["max_workers"] == 4
    assert kwargs["revision"] == "test-revision"

    assert set(kwargs["allow_patterns"]) == {
        "sample_cpu_1/metrics.parquet",
        "sample_cpu_1/inject_time.txt",
        "sample_mem_1/metrics.parquet",
        "sample_mem_1/inject_time.txt",
    }


def test_empty_benchmark(ingestion, monkeypatch):
    empty_metadata = pd.DataFrame(columns=["case", "dataset"])

    monkeypatch.setattr(
        ingestion,
        "download_metadata",
        Mock(return_value=empty_metadata),
    )

    mock_snapshot = Mock()

    monkeypatch.setattr(
        rcaeval,
        "snapshot_download",
        mock_snapshot,
    )

    with pytest.raises(
        ValueError,
        match="No benchmark cases found",
    ):
        ingestion.download_benchmark()

    mock_snapshot.assert_not_called()
