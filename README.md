# SentinelAI

### Predictive AIOps for Distributed Microservices

SentinelAI is an end-to-end machine learning platform
designed to forecast infrastructure utilization, detect
multivariate anomalies, and identify probable root causes
of failures in distributed microservice architectures.

## Problem Statement

Traditional infrastructure monitoring frequently relies
on predefined thresholds and reactive alerting.

SentinelAI investigates how time series forecasting,
anomaly detection, and service dependency analysis can
support proactive infrastructure monitoring and incident
diagnosis.

## Planned Capabilities

- Multivariate time series forecasting
- Infrastructure anomaly detection
- Graph-based root cause analysis
- Distributed data processing
- Real-time telemetry replay
- Interactive monitoring dashboard
- Model performance monitoring

## Architecture

```mermaid
flowchart TD
    A[Alibaba Microservices] --> B[PySpark Processing]
    C[RCAEval] --> D[Incident Processing]
    B --> E[Feature Engineering]
    E --> F[Time Series Forecasting]
    D --> G[Anomaly Detection]
    G --> H[Root Cause Analysis]
    F --> I[FastAPI]
    H --> I
    I --> J[React Dashboard]
```

## Technology Stack

| Component | Technologies |
|-----------|--------------|
| Programming | Python, SQL, TypeScript |
| Data Engineering | Apache Spark, Pandas, PyArrow |
| Machine Learning | PyTorch, XGBoost, Scikit-learn |
| Streaming | Apache Kafka, Spark Structured Streaming |
| Backend | FastAPI |
| Database | PostgreSQL, TimescaleDB |
| Frontend | React, TypeScript |
| MLOps | MLflow, Docker, GitHub Actions |

## Datasets

- [Alibaba Microservices Trace 2022](https://github.com/alibaba/clusterdata/tree/master/cluster-trace-microservices-v2022)
- [RCAEval](https://huggingface.co/datasets/phamquiluan/RCAEval)

Raw datasets are excluded from version control.

## Local Development

### Prerequisites

- Python 3.12
- Java 21
- Git

### Installation

```bash
python3.12 -m venv .venv

source .venv/bin/activate

make install
```

### Run Spark validation on macOS with Homebrew

```bash
source scripts/activate.sh

make test-spark
```

## Development Roadmap

- [x] Development environment
- [x] Modular project structure
- [x] Apache Spark configuration
- [ ] Dataset ingestion
- [ ] Exploratory data analysis
- [ ] Feature engineering
- [ ] Forecasting models
- [ ] Anomaly detection
- [ ] Root cause analysis
- [ ] Real-time streaming
- [ ] REST APIs
- [ ] Monitoring dashboard
- [ ] Deployment and benchmarking

## Author

Arin Paul

MS Applied Data Science
University of Southern California