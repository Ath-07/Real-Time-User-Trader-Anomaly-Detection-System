from kafka import KafkaConsumer
import json
import datetime

from features.engine import FeatureEngine
from models.feature_vector import feature_to_vector
from models.isolation_forest import IsolationForestModel
from models.autoencoder import AutoencoderModel
from alerts.producer import send_alert
from config import AE_THRESHOLD


consumer = KafkaConsumer(
    'user-events',
    bootstrap_servers='localhost:9092',
    auto_offset_reset='latest',
    group_id="forexguard-group",
    value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

feature_engine = FeatureEngine()
if_model = IsolationForestModel()
ae_model = AutoencoderModel(input_dim=19)

print("🚀 Streaming with ML models...\n")


for message in consumer:
    event = message.value
    user_id = event["user_id"]
    timestamp = datetime.datetime.fromisoformat(event["timestamp"])

    # -----------------------------
    # Feature Engineering
    # -----------------------------
    feature_engine.update_state(event)
    features = feature_engine.compute_features(user_id, timestamp)

    vector = feature_to_vector(features)

    # -----------------------------
    # Isolation Forest
    # -----------------------------
    if_model.add_sample(vector)
    if_model.train()
    score, anomaly = if_model.predict(vector)

    # -----------------------------
    # Autoencoder
    # -----------------------------
    ae_model.add_sample(vector)
    ae_model.train()
    ae_score = ae_model.predict(vector)

    # -----------------------------
    # Explanation Logic
    # -----------------------------
    explanation = []

    if features.get("ip_change_rate", 0) > 0.5:
        explanation.append("High IP switching")

    if features.get("trades_per_min", 0) > 1:
        explanation.append("High trading frequency")

    if features.get("withdrawal_ratio", 0) > 0.8:
        explanation.append("High withdrawal vs deposit")

    if features.get("z_score_trade_size", 0) > 2:
        explanation.append("Unusual trade size spike")

    if features.get("shared_ip_users", 0) > 3:
        explanation.append("Multiple users sharing same IP")

    if ae_score > 2:
        explanation.append("Behavior deviates from normal pattern")

    # -----------------------------
    # Alert Decision
    # -----------------------------
    alert_flag = False

    if anomaly == -1 and ae_score > AE_THRESHOLD:
        alert_flag = True

    # -----------------------------
    # Output
    # -----------------------------
    print("\n----------------------------")
    print(f"User: {user_id}")
    print(f"Event: {event['event_type']}")
    print("Features:", features)
    print(f"IsolationForest → Score: {score:.4f} | Anomaly: {anomaly}")
    print(f"Autoencoder → Error: {ae_score:.4f}")

    # -----------------------------
    # Send Alert
    # -----------------------------
    if alert_flag:
        alert = {
            "user_id": str(user_id),
            "event_type": str(event["event_type"]),
            "timestamp": str(event["timestamp"]),
            "risk_score": float(ae_score),
            "model_signals": {
                "isolation_forest": int(anomaly),
                "autoencoder_score": float(ae_score)
            },
            "explanation": [str(x) for x in explanation]
        }
        print("🚨 ALERT:", alert)
        send_alert(alert)
