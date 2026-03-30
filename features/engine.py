import datetime
from collections import defaultdict
import numpy as np
import random

import features


class FeatureEngine:
    def __init__(self):
        self.user_state = defaultdict(lambda: {
            "events": [],
            "trades": [],
            "logins": [],
            "transactions": []
        })
        self.ip_user_map = defaultdict(set)

    # -----------------------------
    # Update State
    # -----------------------------
    def update_state(self, event):
        user_id = event["user_id"]
        timestamp = datetime.datetime.fromisoformat(event["timestamp"])

        state = self.user_state[user_id]

        state["events"].append((timestamp, event))

        if event["event_type"] == "trade":
            state["trades"].append((timestamp, event))

        elif event["event_type"] == "login":
            state["logins"].append((timestamp, event))
            ip = event["metadata"]["ip"]
            self.ip_user_map[ip].add(user_id)

        elif event["event_type"] == "transaction":
            state["transactions"].append((timestamp, event))



    # -----------------------------
    # Compute Features
    # -----------------------------
    def compute_features(self, user_id, current_time):
        state = self.user_state[user_id]
        features = {}

        # Time windows
        last_5min = current_time - datetime.timedelta(minutes=5)
        last_1hr = current_time - datetime.timedelta(hours=1)
        last_30min = current_time - datetime.timedelta(minutes=30)

        # -----------------------------
        # Trading Features
        # -----------------------------
        trades = [e for t, e in state["trades"] if t >= last_5min]

        features["trades_last_5min"] = len(trades)

        lot_sizes = [e["metadata"]["lot_size"] for e in trades] if trades else []

        features["avg_trade_size"] = np.mean(lot_sizes) if lot_sizes else 0
        features["trade_std_dev"] = np.std(lot_sizes) if lot_sizes else 0

        # Z-score
        all_trades = [e["metadata"]["lot_size"] for _, e in state["trades"]]

        if len(all_trades) > 1:
            mean = np.mean(all_trades)
            std = np.std(all_trades)
            latest = all_trades[-1]

            features["z_score_trade_size"] = (latest - mean) / std if std > 0 else 0
        else:
            features["z_score_trade_size"] = 0

        # Trade clustering
        features["trades_per_min"] = features["trades_last_5min"] / 5

        # -----------------------------
        # Login Features
        # -----------------------------
        logins = [e for t, e in state["logins"] if t >= last_1hr]

        features["login_count_1hr"] = len(logins)

        ips = [e["metadata"]["ip"] for e in logins] if logins else []
        countries = [e["metadata"]["country"] for e in logins] if logins else []

        features["unique_ip_count"] = len(set(ips))
        features["country_changes"] = len(set(countries))

        # IP deviation
        all_ips = [e["metadata"]["ip"] for _, e in state["logins"]]

        features["ip_change_rate"] = len(set(all_ips)) / len(all_ips) if all_ips else 0

        if len(all_ips) > 1 and all_ips[-1] not in all_ips[:-1]:
            features["new_ip_flag"] = 1
        else:
            features["new_ip_flag"] = 0

            # Graph/IP anomaly feature
        if state["logins"]:
            latest_login = state["logins"][-1][1]
            ip = latest_login["metadata"]["ip"]
            features["shared_ip_users"] = len(self.ip_user_map[ip])
        else:
            features["shared_ip_users"] = 0

        # -----------------------------
        # Transaction Features
        # -----------------------------
        txns = [e for t, e in state["transactions"] if t >= last_1hr]

        deposits = [e["metadata"]["amount"] for e in txns if e["metadata"]["type"] == "deposit"]
        withdrawals = [e["metadata"]["amount"] for e in txns if e["metadata"]["type"] == "withdrawal"]

        features["total_deposit"] = sum(deposits)
        features["total_withdrawal"] = sum(withdrawals)

        features["withdrawal_ratio"] = (
            sum(withdrawals) / sum(deposits)
            if sum(deposits) > 0 else 0
        )

        # -----------------------------
        # Inter-event Time
        # -----------------------------
        events = state["events"]

        if len(events) > 1:
            times = [t for t, _ in events[-10:]]
            deltas = [(times[i] - times[i - 1]).total_seconds() for i in range(1, len(times))]

            features["avg_inter_event_time"] = np.mean(deltas)
            features["min_inter_event_time"] = np.min(deltas)
        else:
            features["avg_inter_event_time"] = 0
            features["min_inter_event_time"] = 0

        # -----------------------------
        # Session Features
        # -----------------------------
        session_events = [e for t, e in state["events"] if t >= last_30min]

        features["session_event_count"] = len(session_events)

        duration = (current_time - last_30min).total_seconds()
        features["events_per_sec"] = (
            len(session_events) / duration if duration > 0 else 0
        )

        # -----------------------------
        # Simulated PnL
        # -----------------------------
        pnls = [random.uniform(-50, 50) for _ in state["trades"]]

        if pnls:
            features["pnl_mean"] = np.mean(pnls)
            features["pnl_std"] = np.std(pnls)
        else:
            features["pnl_mean"] = 0
            features["pnl_std"] = 0

        return features
