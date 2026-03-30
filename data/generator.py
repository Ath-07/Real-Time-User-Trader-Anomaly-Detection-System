import random
import json
from datetime import datetime, timedelta
import uuid

from profiles import generate_user_profile, initialize_user_state

# -----------------------------
# Constants
# -----------------------------
EVENT_TYPES = ["login", "account", "transaction", "trade"]
SYMBOLS = ["EURUSD", "GBPUSD", "USDJPY", "XAUUSD"]

# Shared IP pool for cross-user anomaly
SHARED_IP_POOL = [f"10.0.0.{i}" for i in range(1, 10)]


# -----------------------------
# Utility Functions
# -----------------------------
def generate_event_id():
    return str(uuid.uuid4())


def generate_session_id():
    return str(uuid.uuid4())


def random_time_increment(current_time):
    return current_time + timedelta(seconds=random.randint(1, 300))


# -----------------------------
# Event Generators
# -----------------------------
def generate_login_event(profile, timestamp):
    state = profile["state"]

    country = profile["country"]
    ip = f"192.168.{random.randint(1,255)}.{random.randint(1,255)}"

    # Geo anomaly
    if profile["type"] == "malicious" and random.random() < 0.2:
        country = random.choice(["US", "UK", "SG"])

    # Shared IP anomaly
    if random.random() < 0.1:
        ip = random.choice(SHARED_IP_POOL)

    event = {
        "event_id": generate_event_id(),
        "user_id": profile["user_id"],
        "session_id": generate_session_id(),
        "event_type": "login",
        "platform": random.choice(["web", "mobile"]),
        "timestamp": str(timestamp),
        "metadata": {
            "ip": ip,
            "country": country,
            "device": profile["device"],
            "success": True
        },
        "user_segment": "retail"
    }

    # Update state
    state["last_login_time"] = timestamp
    state["last_country"] = country
    state["last_ip"] = ip

    return event


def generate_transaction_event(profile, timestamp):
    state = profile["state"]

    txn_type = random.choice(["deposit", "withdrawal"])
    amount = random.uniform(100, 5000)

    # Deposit → withdrawal anomaly
    if profile["type"] == "malicious":
        if state["last_deposit_time"] and random.random() < 0.3:
            txn_type = "withdrawal"
            amount *= 3

    if txn_type == "deposit":
        state["balance"] += amount
        state["last_deposit_time"] = timestamp
    else:
        state["balance"] -= amount

    return {
        "event_id": generate_event_id(),
        "user_id": profile["user_id"],
        "session_id": generate_session_id(),
        "event_type": "transaction",
        "platform": "web",
        "timestamp": str(timestamp),
        "metadata": {
            "type": txn_type,
            "amount": amount,
            "currency": "USD",
            "balance_after": state["balance"]
        },
        "user_segment": "retail"
    }


def generate_trade_event(profile, timestamp):
    state = profile["state"]

    lot_size = random.uniform(0.1, profile["avg_trade_size"])

    # Trade spike anomaly
    if profile["type"] == "malicious" and random.random() < 0.2:
        lot_size *= 10

    state["last_trade_time"] = timestamp

    return {
        "event_id": generate_event_id(),
        "user_id": profile["user_id"],
        "session_id": generate_session_id(),
        "event_type": "trade",
        "platform": "terminal",
        "timestamp": str(timestamp),
        "metadata": {
            "symbol": random.choice(SYMBOLS),
            "lot_size": lot_size,
            "leverage": random.choice([50, 100, 200]),
            "margin_used": random.uniform(100, 1000)
        },
        "user_segment": "retail"
    }


def generate_account_event(profile, timestamp):
    return {
        "event_id": generate_event_id(),
        "user_id": profile["user_id"],
        "session_id": generate_session_id(),
        "event_type": "account",
        "platform": "web",
        "timestamp": str(timestamp),
        "metadata": {
            "event_subtype": random.choice([
                "kyc_update", "document_upload", "support_ticket"
            ]),
            "status": random.choice(["pending", "approved", "rejected"])
        },
        "user_segment": "retail"
    }


def generate_event(profile, timestamp):
    event_type = random.choice(EVENT_TYPES)

    if event_type == "login":
        return generate_login_event(profile, timestamp)
    elif event_type == "trade":
        return generate_trade_event(profile, timestamp)
    elif event_type == "transaction":
        return generate_transaction_event(profile, timestamp)
    else:
        return generate_account_event(profile, timestamp)


# -----------------------------
# Dataset Generator
# -----------------------------
def generate_dataset(num_users=100, num_events=50000):
    users = []

    for i in range(num_users):
        profile = generate_user_profile(f"user_{i}")
        profile["state"] = initialize_user_state()
        users.append(profile)

    data = []
    current_time = datetime.now()

    for _ in range(num_events):
        user = random.choice(users)
        event = generate_event(user, current_time)
        data.append(event)

        current_time = random_time_increment(current_time)

    return data


# -----------------------------
# Main Execution
# -----------------------------
if __name__ == "__main__":
    dataset = generate_dataset()

    with open("events.json", "w") as f:
        json.dump(dataset, f, indent=2)

    print("Dataset generated: events.json")
