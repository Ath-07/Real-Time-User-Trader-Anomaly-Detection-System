import torch
import torch.nn as nn
import torch.optim as optim
import numpy as np
import os
from sklearn.preprocessing import StandardScaler


MODEL_PATH = "models/autoencoder.pth"


class Autoencoder(nn.Module):
    def __init__(self, input_dim):
        super(Autoencoder, self).__init__()

        self.encoder = nn.Sequential(
            nn.Linear(input_dim, 16),
            nn.ReLU(),
            nn.Linear(16, 8)
        )

        self.decoder = nn.Sequential(
            nn.Linear(8, 16),
            nn.ReLU(),
            nn.Linear(16, input_dim)
        )

    def forward(self, x):
        return self.decoder(self.encoder(x))


class AutoencoderModel:
    def __init__(self, input_dim):
        self.model = Autoencoder(input_dim)
        self.criterion = nn.MSELoss()
        self.optimizer = optim.Adam(self.model.parameters(), lr=0.001)

        self.scaler = StandardScaler()
        self.scaler_fitted = False

        self.buffer = []
        self.is_trained = False
        self.counter = 0

        self.error_mean = 0
        self.error_std = 1

        self.load_model()

    def add_sample(self, vector):
        self.buffer.append(vector)
        self.counter += 1

    def train(self, epochs=5):
        if len(self.buffer) < 100:
            return

        if self.counter % 200 != 0:
            return

        data = np.array(self.buffer)

        if not self.scaler_fitted:
            self.scaler.fit(data)
            self.scaler_fitted = True

        data_scaled = self.scaler.transform(data)
        data_tensor = torch.tensor(data_scaled, dtype=torch.float32)

        for _ in range(epochs):
            self.optimizer.zero_grad()
            output = self.model(data_tensor)
            loss = self.criterion(output, data_tensor)
            loss.backward()
            self.optimizer.step()

        # Compute error stats
        with torch.no_grad():
            reconstructed = self.model(data_tensor)
            errors = torch.mean((data_tensor - reconstructed) ** 2, dim=1).numpy()

        self.error_mean = errors.mean()
        self.error_std = errors.std() + 1e-8

        self.is_trained = True
        print(f"🔥 Autoencoder retrained | Loss: {loss.item():.4f}")

        self.save_model()

    def predict(self, vector):
        if not self.is_trained or not self.scaler_fitted:
            return 0.0

        vector_scaled = self.scaler.transform([vector])
        x = torch.tensor(vector_scaled, dtype=torch.float32)

        with torch.no_grad():
            reconstructed = self.model(x)
            raw_error = torch.mean((x - reconstructed) ** 2).item()

        normalized_error = (raw_error - self.error_mean) / self.error_std
        return float(np.clip(normalized_error, 0, 5))

    def save_model(self):
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)

        torch.save({
            'model_state_dict': self.model.state_dict(),
            'optimizer_state_dict': self.optimizer.state_dict(),
            'error_mean': self.error_mean,
            'error_std': self.error_std,
            'scaler': self.scaler
        }, MODEL_PATH)

        print("💾 Autoencoder saved")

    def load_model(self):
        if os.path.exists(MODEL_PATH):
            checkpoint = torch.load(MODEL_PATH)

            self.model.load_state_dict(checkpoint['model_state_dict'])
            self.optimizer.load_state_dict(checkpoint['optimizer_state_dict'])

            self.error_mean = checkpoint.get('error_mean', 0)
            self.error_std = checkpoint.get('error_std', 1)
            self.scaler = checkpoint.get('scaler', StandardScaler())
            self.scaler_fitted = True

            self.is_trained = True
            print("📂 Loaded Autoencoder model")
