import random

USER_TYPES = ["normal", "active", "risky", "malicious"]

def generate_user_profile(user_id):
    user_type = random.choices(
        USER_TYPES,
        weights=[0.5, 0.25, 0.15, 0.10]
    )[0]

    base_profile = {
        "user_id": user_id,
        "type": user_type,
        "country": random.choice(["IN", "UK", "US", "AE"]),
        "device": random.choice(["mobile", "web", "desktop"]),
        "avg_trade_size": random.uniform(0.5, 5.0),
        "trade_freq": random.randint(1, 10),
    }

    if user_type == "active":
        base_profile["trade_freq"] *= 2

    if user_type == "risky":
        base_profile["avg_trade_size"] *= 3

    if user_type == "malicious":
        base_profile["trade_freq"] *= 3

    return base_profile


def initialize_user_state():
    return {
        "last_login_time": None,
        "last_country": None,
        "last_ip": None,
        "balance": random.uniform(1000, 10000),
        "last_deposit_time": None,
        "last_trade_time": None,
    }