from sklearn.ensemble import IsolationForest
from collections import deque
import joblib
import os


MODEL_PATH = "models/isolation_forest.pkl"


class IsolationForestModel:
    def __init__(self, window_size=500, retrain_interval=100):
        self.model = IsolationForest(
            n_estimators=100,
            contamination=0.05,
            random_state=42
        )

        self.window_size = window_size
        self.retrain_interval = retrain_interval

        self.buffer = deque(maxlen=window_size)
        self.is_trained = False
        self.counter = 0

        # Load existing model if present
        self.load_model()

    # -----------------------------
    # Add new sample
    # -----------------------------
    def add_sample(self, vector):
        self.buffer.append(vector)
        self.counter += 1

    # -----------------------------
    # Training (Sliding Window)
    # -----------------------------
    def train(self):
        # Need minimum data
        if len(self.buffer) < 50:
            return

        # Retrain periodically
        if self.counter % self.retrain_interval == 0:
            self.model.fit(list(self.buffer))
            self.is_trained = True
            print(f"🔁 Model retrained on last {len(self.buffer)} samples")

            # Save model after training
            self.save_model()

    # -----------------------------
    # Prediction
    # -----------------------------
    def predict(self, vector):
        if not self.is_trained:
            return 0.0, 1  # neutral (no anomaly)

        score = self.model.decision_function([vector])[0]
        anomaly = self.model.predict([vector])[0]  # -1 = anomaly

        return score, anomaly

    # -----------------------------
    # Save Model
    # -----------------------------
    def save_model(self):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump(self.model, MODEL_PATH)
        print("💾 Model saved")

    # -----------------------------
    # Load Model
    # -----------------------------
    def load_model(self):
        if os.path.exists(MODEL_PATH):
            self.model = joblib.load(MODEL_PATH)
            self.is_trained = True
            print("📂 Loaded existing model")