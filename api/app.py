from fastapi import FastAPI
from pydantic import BaseModel
import datetime

from features.engine import FeatureEngine
from models.feature_vector import feature_to_vector
from models.isolation_forest import IsolationForestModel
from models.autoencoder import AutoencoderModel
from config import AE_THRESHOLD


app = FastAPI(title="Anomaly API")

feature_engine = FeatureEngine()
if_model = IsolationForestModel()
ae_model = AutoencoderModel(input_dim=19)


class Event(BaseModel):
    user_id: str
    event_type: str
    timestamp: str
    metadata: dict


def get_top_features(features):
    sorted_feats = sorted(
        features.items(),
        key=lambda x: abs(x[1]) if isinstance(x[1], (int, float)) else 0,
        reverse=True
    )
    return sorted_feats[:5]


@app.post("/score")
def score_event(event: Event):
    timestamp = datetime.datetime.fromisoformat(event.timestamp)

    feature_engine.update_state(event.dict())
    features = feature_engine.compute_features(event.user_id, timestamp)

    vector = feature_to_vector(features)

    if_model.add_sample(vector)
    if_model.train()
    score, anomaly = if_model.predict(vector)

    ae_model.add_sample(vector)
    ae_model.train()
    ae_score = ae_model.predict(vector)

    alert = anomaly == -1 and ae_score > AE_THRESHOLD

    return {
        "user_id": str(event.user_id),
        "anomaly": int(anomaly),
        "isolation_forest_score": float(score),
        "autoencoder_score": float(ae_score),
        "alert": bool(alert),
        "top_contributing_features": [
            (str(k), float(v) if isinstance(v, (int, float)) else str(v))
            for k, v in list(features.items())[:5]
        ]
    }
