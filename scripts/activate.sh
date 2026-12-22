#!/bin/bash

# Activate Python virtual environment
source .venv/bin/activate

# Java configuration
export JAVA_HOME="$(brew --prefix openjdk@21)/libexec/openjdk.jdk/Contents/Home"
export PATH="$JAVA_HOME/bin:$PATH"

# Spark configuration
export SPARK_LOCAL_IP=127.0.0.1
export PYSPARK_PYTHON="$VIRTUAL_ENV/bin/python"
export PYSPARK_DRIVER_PYTHON="$VIRTUAL_ENV/bin/python"
export PYSPARK_SUBMIT_ARGS="--driver-memory 4g pyspark-shell"

echo "===== SentinelAI Environment ====="
echo "Python: $PYSPARK_PYTHON"
echo "Java: $JAVA_HOME"
echo "Spark IP: $SPARK_LOCAL_IP"
echo "Spark Arguments: $PYSPARK_SUBMIT_ARGS"