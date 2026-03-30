from kafka import KafkaProducer
import json
import time

producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

TOPIC = "user-events"


def stream_events(file_path=r"C:\Users\athar\coding\Intern\Inivtion\events.json", delay=0.5):
    with open(file_path, "r") as f:
        data = json.load(f)

    for event in data:
        producer.send(TOPIC, event)
        print(f"Sent: {event['event_type']} | {event['user_id']}")
        time.sleep(delay)


if __name__ == "__main__":
    stream_events()