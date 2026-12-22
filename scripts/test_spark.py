"""Validate the local Spark environment for SentinelAI."""

import sys
from tempfile import TemporaryDirectory

from pyspark.sql import functions as F

from sentinelai.utils.spark import (
    create_spark_session,
    stop_spark_session,
)


def main():
    spark = create_spark_session()

    try:
        sc = spark.sparkContext

        print("\n===== SPARK ENVIRONMENT =====")

        print("Spark Version:", spark.version)
        print("Application Name:", sc.appName)
        print("Master:", sc.master)
        print("Default Parallelism:", sc.defaultParallelism)
        print("Python Executable:", sys.executable)
        print("Spark UI:", sc.uiWebUrl)

        print("\n===== SPARK CONFIGURATION =====")

        driver_memory = sc.getConf().get("spark.driver.memory", "Not explicitly configured")

        max_heap_bytes = sc._jvm.java.lang.Runtime.getRuntime().maxMemory()

        max_heap_gb = max_heap_bytes / (1024**3)

        print("Configured Driver Memory:", driver_memory)
        print(f"Maximum JVM Heap: {max_heap_gb:.2f} GiB")

        print(
            "Shuffle Partitions:",
            spark.conf.get("spark.sql.shuffle.partitions"),
        )

        print(
            "Adaptive Execution:",
            spark.conf.get("spark.sql.adaptive.enabled"),
        )

        print("\n===== PYTHON WORKER TEST =====")

        result = sc.parallelize(range(1, 101), 8).map(lambda x: x * 2).sum()

        print("Worker computation:", result)

        assert result == 10100

        print("\n===== TELEMETRY DATAFRAME =====")

        data = [
            (60000, "MS_101", "POD_1", 0.25, 0.45),
            (60000, "MS_101", "POD_2", 0.35, 0.55),
            (60000, "MS_102", "POD_1", 0.60, 0.70),
            (120000, "MS_101", "POD_1", 0.40, 0.50),
            (120000, "MS_101", "POD_2", 0.50, 0.60),
            (120000, "MS_102", "POD_1", 0.75, 0.85),
        ]

        columns = [
            "timestamp",
            "msname",
            "msinstanceid",
            "cpu_utilization",
            "memory_utilization",
        ]

        df = spark.createDataFrame(data, columns)

        df.show()
        df.printSchema()

        print("\n===== SERVICE AGGREGATION =====")

        aggregated_df = (
            df.groupBy("timestamp", "msname")
            .agg(
                F.round(F.avg("cpu_utilization"), 3).alias("avg_cpu"),
                F.round(F.avg("memory_utilization"), 3).alias("avg_memory"),
                F.countDistinct("msinstanceid").alias("replica_count"),
            )
            .orderBy("timestamp", "msname")
        )

        aggregated_df.show()

        assert aggregated_df.count() == 4

        print("\n===== PARQUET TEST =====")

        with TemporaryDirectory() as temp_dir:
            output_path = f"{temp_dir}/telemetry"

            aggregated_df.write.parquet(output_path)

            loaded_df = spark.read.parquet(output_path)

            assert loaded_df.count() == 4

            print("Parquet write and read successful.")

        print("\n===== ALL SPARK TESTS PASSED =====")

    finally:
        stop_spark_session(spark)


if __name__ == "__main__":
    main()
