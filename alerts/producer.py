from kafka import KafkaProducer
import json

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

ALERT_TOPIC = "alerts"

def send_alert(alert):
    producer.send(ALERT_TOPIC, alert)
    print("🚨 Alert sent to Kafka")