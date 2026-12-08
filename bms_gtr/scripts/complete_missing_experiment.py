"""
Complete the single missing experiment: Seed 123, B0018, CNN-LSTM
Task 1 finalization - targeted execution
"""

from pathlib import Path
import sys
import json
from datetime import datetime
import gc

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

sys.path.append(str(Path(__file__).resolve().parents[1]))

# Configuration
SEED = 123
TEST_BATTERY = "B0018"
TRAIN_BATTERIES = ["B0005", "B0006", "B0007"]
BATCH_SIZE = 64
LEARNING_RATE = 0.001
EPOCHS = 200
PATIENCE = 20

# Output
RAW_RESULT_DIR = Path("results/task1_bms_validation/raw_results")
RAW_RESULT_DIR.mkdir(parents=True, exist_ok=True)

print("=" * 80)
print(f"COMPLETING MISSING EXPERIMENT: Seed {SEED}, Battery {TEST_BATTERY}, CNN-LSTM")
print("=" * 80)
print()

# Load data
print(f"[{datetime.now().strftime('%H:%M:%S')}] Loading data...")
data = np.load("data/processed/sequences.npz", allow_pickle=True)
X_all = data['X']  # (556, 20, 3, 300)
y_all = data['y']  # (556,)
battery_labels = data['batteries']  # (556,) - correct key name

print(f"Data shape: X={X_all.shape}, y={y_all.shape}")

# LOBO split
test_mask = battery_labels == TEST_BATTERY
train_mask = ~test_mask

X_train_full = X_all[train_mask]
y_train_full = y_all[train_mask]
X_test = X_all[test_mask]
y_test = y_all[test_mask]

print(f"Train: {X_train_full.shape[0]} samples, Test: {X_test.shape[0]} samples")

# Split train into train/val (80/20)
np.random.seed(SEED)
n_train = X_train_full.shape[0]
indices = np.random.permutation(n_train)
split_idx = int(0.8 * n_train)

train_indices = indices[:split_idx]
val_indices = indices[split_idx:]

X_train = X_train_full[train_indices]
y_train = y_train_full[train_indices]
X_val = X_train_full[val_indices]
y_val = y_train_full[val_indices]

print(f"Split: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}")

# Normalize per channel
scaler = StandardScaler()
X_train_norm = np.zeros_like(X_train)
X_val_norm = np.zeros_like(X_val)
X_test_norm = np.zeros_like(X_test)

for channel in range(3):
    # Fit on train only
    train_channel = X_train[:, :, channel, :].reshape(-1, 300)
    scaler.fit(train_channel)

    # Transform all splits
    X_train_norm[:, :, channel, :] = scaler.transform(
        X_train[:, :, channel, :].reshape(-1, 300)
    ).reshape(-1, 20, 300)

    X_val_norm[:, :, channel, :] = scaler.transform(
        X_val[:, :, channel, :].reshape(-1, 300)
    ).reshape(-1, 20, 300)

    X_test_norm[:, :, channel, :] = scaler.transform(
        X_test[:, :, channel, :].reshape(-1, 300)
    ).reshape(-1, 20, 300)

print("Normalization complete")

# Create DataLoaders
train_dataset = TensorDataset(
    torch.FloatTensor(X_train_norm),
    torch.FloatTensor(y_train)
)
val_dataset = TensorDataset(
    torch.FloatTensor(X_val_norm),
    torch.FloatTensor(y_val)
)
test_dataset = TensorDataset(
    torch.FloatTensor(X_test_norm),
    torch.FloatTensor(y_test)
)

train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)
test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

# Define CNN-LSTM model
class CNNLSTM(nn.Module):
    def __init__(self):
        super(CNNLSTM, self).__init__()

        # Per-cycle CNN
        self.conv1 = nn.Conv1d(3, 32, kernel_size=5, padding=2)
        self.bn1 = nn.BatchNorm1d(32)
        self.conv2 = nn.Conv1d(32, 64, kernel_size=5, padding=2)
        self.bn2 = nn.BatchNorm1d(64)
        self.pool = nn.AdaptiveAvgPool1d(1)

        # LSTM for temporal modeling
        self.lstm = nn.LSTM(64, 64, batch_first=True)

        # Regression head
        self.fc1 = nn.Linear(64, 32)
        self.fc2 = nn.Linear(32, 1)
        self.dropout = nn.Dropout(0.2)
        self.relu = nn.ReLU()
        self.sigmoid = nn.Sigmoid()

    def forward(self, x):
        batch_size, seq_len, channels, length = x.shape

        # Process each cycle with CNN
        cnn_features = []
        for t in range(seq_len):
            cycle = x[:, t, :, :]  # (batch, 3, 300)
            h = self.relu(self.bn1(self.conv1(cycle)))
            h = self.relu(self.bn2(self.conv2(h)))
            h = self.pool(h).squeeze(-1)  # (batch, 64)
            cnn_features.append(h)

        # Stack to sequence
        cnn_seq = torch.stack(cnn_features, dim=1)  # (batch, seq_len, 64)

        # LSTM
        lstm_out, _ = self.lstm(cnn_seq)
        final_hidden = lstm_out[:, -1, :]  # (batch, 64)

        # Regression
        out = self.dropout(self.relu(self.fc1(final_hidden)))
        out = self.sigmoid(self.fc2(out))

        return out.squeeze()

# Initialize model
torch.manual_seed(SEED)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
model = CNNLSTM().to(device)

print(f"Model initialized on {device}")
print(f"Parameters: {sum(p.numel() for p in model.parameters() if p.requires_grad):,}")

# Training setup
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
    optimizer, mode='min', factor=0.5, patience=5
)

# Training loop
print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Starting training...")
best_val_loss = float('inf')
patience_counter = 0
best_model_state = None

for epoch in range(EPOCHS):
    # Train
    model.train()
    train_loss = 0
    for X_batch, y_batch in train_loader:
        X_batch, y_batch = X_batch.to(device), y_batch.to(device)

        optimizer.zero_grad()
        outputs = model(X_batch)
        loss = criterion(outputs, y_batch)
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 5.0)
        optimizer.step()

        train_loss += loss.item()

    train_loss /= len(train_loader)

    # Validate
    model.eval()
    val_loss = 0
    with torch.no_grad():
        for X_batch, y_batch in val_loader:
            X_batch, y_batch = X_batch.to(device), y_batch.to(device)
            outputs = model(X_batch)
            loss = criterion(outputs, y_batch)
            val_loss += loss.item()

    val_loss /= len(val_loader)

    # Learning rate scheduling
    scheduler.step(val_loss)

    # Early stopping
    if val_loss < best_val_loss:
        best_val_loss = val_loss
        best_model_state = model.state_dict().copy()
        patience_counter = 0
    else:
        patience_counter += 1

    if epoch % 20 == 0 or patience_counter == PATIENCE:
        print(f"Epoch {epoch:3d}: Train Loss={train_loss:.6f}, Val Loss={val_loss:.6f}, Patience={patience_counter}")

    if patience_counter >= PATIENCE:
        print(f"Early stopping at epoch {epoch}")
        break

# Load best model
model.load_state_dict(best_model_state)

# Evaluate on test set
print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Evaluating on test set...")
model.eval()
all_predictions = []
all_targets = []

with torch.no_grad():
    for X_batch, y_batch in test_loader:
        X_batch = X_batch.to(device)
        outputs = model(X_batch)
        all_predictions.extend(outputs.cpu().numpy().tolist())
        all_targets.extend(y_batch.numpy().tolist())

predictions = np.array(all_predictions)
targets = np.array(all_targets)

# Calculate metrics
mae = mean_absolute_error(targets, predictions)
rmse = np.sqrt(mean_squared_error(targets, predictions))
r2 = r2_score(targets, predictions)

print(f"\nTest Results:")
print(f"  MAE:  {mae:.6f}")
print(f"  RMSE: {rmse:.6f}")
print(f"  R²:   {r2:.6f}")

# Save result
metrics = {
    "MAE": float(mae),
    "RMSE": float(rmse),
    "R2": float(r2)
}

result = {
    "seed": SEED,
    "battery": TEST_BATTERY,
    "model": "cnn_lstm",
    "metrics": metrics,
    "predictions": predictions.tolist(),
    "targets": targets.tolist(),
    "timestamp": datetime.now().isoformat()
}

filename = f"seed_{SEED}_{TEST_BATTERY}_cnn_lstm.json"
filepath = RAW_RESULT_DIR / filename

with open(filepath, 'w') as f:
    json.dump(result, f, indent=2)

print(f"\n[{datetime.now().strftime('%H:%M:%S')}] Saved: {filename}")
print("\n" + "=" * 80)
print("EXPERIMENT COMPLETE")
print("=" * 80)

# Cleanup
del model, optimizer, scheduler
cleanup_memory()
