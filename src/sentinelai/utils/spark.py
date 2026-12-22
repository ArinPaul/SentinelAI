"""Spark session management for SentinelAI."""

from pathlib import Path

import yaml
from pyspark.sql import SparkSession

PROJECT_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_CONFIG = PROJECT_ROOT / "configs" / "spark.yaml"


def load_spark_config(
    config_path: Path = DEFAULT_CONFIG,
) -> dict:
    """Load Spark configuration from a YAML file."""

    if not config_path.is_file():
        raise FileNotFoundError(f"Spark configuration not found: {config_path}")

    with config_path.open("r", encoding="utf-8") as file:
        config = yaml.safe_load(file)

    if not isinstance(config, dict) or "spark" not in config:
        raise ValueError("Invalid Spark configuration")

    return config["spark"]


def create_spark_session(
    config_path: Path = DEFAULT_CONFIG,
) -> SparkSession:
    """Create or retrieve a configured Spark session."""

    config = load_spark_config(config_path)

    builder = SparkSession.builder.appName(config["app_name"]).master(config["master"])

    for key, value in config["settings"].items():
        if isinstance(value, bool):
            value = str(value).lower()

        builder = builder.config(key, str(value))

    spark = builder.getOrCreate()

    spark.sparkContext.setLogLevel(config["log_level"])

    return spark


def stop_spark_session(spark: SparkSession) -> None:
    """Stop the active Spark session."""

    spark.stop()
