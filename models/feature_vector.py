def feature_to_vector(features):
    return [
        features.get("trades_last_5min", 0),
        features.get("avg_trade_size", 0),
        features.get("trade_std_dev", 0),
        features.get("z_score_trade_size", 0),
        features.get("trades_per_min", 0),

        features.get("login_count_1hr", 0),
        features.get("unique_ip_count", 0),
        features.get("country_changes", 0),
        features.get("ip_change_rate", 0),
        features.get("new_ip_flag", 0),

        features.get("total_deposit", 0),
        features.get("total_withdrawal", 0),
        features.get("withdrawal_ratio", 0),

        features.get("avg_inter_event_time", 0),
        features.get("min_inter_event_time", 0),

        features.get("session_event_count", 0),
        features.get("events_per_sec", 0),

        features.get("pnl_mean", 0),
        features.get("pnl_std", 0),
    ]