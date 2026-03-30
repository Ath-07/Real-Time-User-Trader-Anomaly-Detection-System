# Real-Time User/Trader Anomaly Detection System

## Overview

This project implements a real-time anomaly detection system for a forex brokerage-like environment. It monitors user and trading behavior to identify suspicious activities such as fraud, abuse, or abnormal trading patterns.

The system processes streaming events, extracts behavioral features, applies machine learning models, and generates actionable alerts for compliance teams.

---

## Architecture Overview

Event Generator → Kafka (Redpanda) → Consumer  
                                      ↓  
                        Feature Engineering  
                                      ↓  
                       ML Models (Isolation Forest + Autoencoder)  
                                      ↓  
                         Alert Generator  
                                      ↓  
                         Kafka (alerts)  
                                      ↓  
                             FastAPI  

---

## Tech Stack

- **ML**: PyTorch, scikit-learn  
- **Data Processing**: Pandas / Polars  
- **Streaming**: Kafka / Redpanda  
- **API**: FastAPI  
- **Infra**: Docker  

---

## Dataset

Synthetic dataset (~50,000 events) simulating:

### Client Portal Events
- Login activity  
- KYC updates  
- Deposits/withdrawals  
- Session behavior  

### Trading Events
- Trade volume  
- Lot sizes  
- Instrument usage  
- Profit & loss (PnL) patterns  

---

## Feature Engineering

Key features include:

- Rolling statistics (mean, std, z-score)  
- Session-based behavioral metrics  
- Inter-event time deltas  
- Trade frequency and clustering  
- IP/device deviation scoring  
- PnL volatility  
- Shared IP detection (basic graph anomaly signal)  

---

## Models

### 1. Isolation Forest (Baseline)

- Unsupervised anomaly detection model  
- Identifies outliers in feature space  
- Uses sliding window retraining  

---

### 2. Autoencoder (Advanced)

- Neural network implemented in PyTorch  
- Learns compressed representation of normal behavior  
- Uses reconstruction error to detect anomalies  
- Input features are normalized using StandardScaler  

---

## Training Strategy

- Sliding window approach  
- Periodic retraining  
- Model persistence (saved and loaded from disk)  
- Handles concept drift  

---

## Alert Logic

Multi-stage detection:

1. Isolation Forest detects anomaly  
2. Autoencoder validates behavioral deviation  
3. Alert triggered if both conditions are satisfied  

Alerts include:

- Risk score  
- Model signals  
- Human-readable explanations  

---

##  API Layer

### Endpoint: `/score`

- Accepts event input  
- Returns:
  - Anomaly prediction  
  - Model scores  
  - Top contributing features  

---

## How to Run

### 1. Start Kafka (Redpanda)

```bash
docker run -d --name redpanda -p 9092:9092 -p 9644:9644 docker.redpanda.com/redpandadata/redpanda:latest redpanda start --overprovisioned --smp 1 --memory 1G --reserve-memory 0M --node-id 0 --check=false

```

### 2. Create Kafka Topics

```bash
docker exec -it redpanda rpk topic create user-events
docker exec -it redpanda rpk topic create alerts
```


### 3. Start Consumer

```bash
python -m streaming.consumer
```

### 4. Start Producer

```bash
python -m streaming.producer
```

### 5.View Alerts
```bash
docker exec -it redpanda rpk topic consume alerts
```

### 6. Start API

```bash
uvicorn api.main:app --host 0.0.0.0 --port 8000
```