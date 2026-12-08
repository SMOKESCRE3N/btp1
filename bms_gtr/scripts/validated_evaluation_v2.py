"""
Memory-Efficient Validated BMS Evaluation (Version 2)
Task 1: Resumable LOBO Cross-Validation with Incremental Saves

Key improvements over v1:
- Saves results after EACH experiment (not at end)
- Explicit memory cleanup between experiments
- Resume capability (skips completed experiments)
- PCA dimensionality reduction for Ridge regression
- Progress tracking and logging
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
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.evaluation.metrics import calculate_metrics

# Configuration
BATTERIES = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 123, 456]  # Start with 3 seeds (expandable to 789, 1024)
BATCH_SIZE = 64
LEARNING_RATE = 0.001
EPOCHS = 200
PATIENCE = 20

# Ridge regression with PCA for memory efficiency
RIDGE_ALPHAS = [0.01, 0.1, 1.0, 10.0, 100.0]
PCA_COMPONENTS = 100  # Reduce from 18,000 to 100 dimensions

# Output directories
RESULT_DIR = Path("results/task1_bms_validation")
RAW_RESULT_DIR = RESULT_DIR / "raw_results"
RAW_RESULT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def log_message(msg):
    """Print with timestamp."""
    timestamp = datetime.now().strftime("%H:%M:%S")
    # Use ASCII-safe characters for Windows console
    msg_safe = msg.replace('→', '->').replace('✓', 'OK').replace('✗', 'X').replace('⊘', 'SKIP')
    print(f"[{timestamp}] {msg_safe}")


def cleanup_memory():
    """Explicit memory cleanup."""
    if torch.cuda.is_available():
        torch.cuda.empty_cache()
    gc.collect()


def save_experiment_result(seed, battery, model_name, metrics, predictions, targets):
    """Save single experiment result immediately."""
    result = {
        "seed": seed,
        "battery": battery,
        "model": model_name,
        "metrics": metrics,
        "predictions": predictions.tolist() if isinstance(predictions, np.ndarray) else predictions,
        "targets": targets.tolist() if isinstance(targets, np.ndarray) else targets,
        "timestamp": datetime.now().isoformat()
    }

    filename = f"seed_{seed}_{battery}_{model_name}.json"
    filepath = RAW_RESULT_DIR / filename

    with open(filepath, 'w') as f:
        json.dump(result, f, indent=2)

    log_message(f"✓ Saved: {filename}")


def load_existing_results():
    """Load completed experiments for resume capability."""
    if not RAW_RESULT_DIR.exists():
        return {}

    completed = {}
    for filepath in RAW_RESULT_DIR.glob("seed_*_*.json"):
        try:
            # Parse filename: seed_42_B0005_ridge.json
            parts = filepath.stem.split('_')
            seed = int(parts[1])
            battery = parts[2]
            model_name = '_'.join(parts[3:])

            # Verify file is valid JSON
            with open(filepath) as f:
                data = json.load(f)

            if seed not in completed:
                completed[seed] = {}
            if battery not in completed[seed]:
                completed[seed][battery] = set()

            completed[seed][battery].add(model_name)
        except Exception as e:
            log_message(f"Warning: Could not load {filepath.name}: {e}")

    return completed


def is_experiment_completed(seed, battery, model_name, completed_dict):
    """Check if experiment already completed."""
    return (seed in completed_dict and
            battery in completed_dict[seed] and
            model_name in completed_dict[seed][battery])


# ============================================================
# NEURAL NETWORK MODELS (same as v1)
# ============================================================

class LSTMBaseline(nn.Module):
    def __init__(self, input_size=3*300, hidden_size=64, num_layers=1, dropout=0.2):
        super().__init__()
        self.input_projection = nn.Sequential(
            nn.Linear(input_size, 128),
            nn.ReLU(),
            nn.Dropout(dropout)
        )
        self.lstm = nn.LSTM(
            input_size=128,
            hidden_size=hidden_size,
            num_layers=num_layers,
            batch_first=True,
            dropout=dropout if num_layers > 1 else 0
        )
        self.regressor = nn.Sequential(
            nn.Linear(hidden_size, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )
        self._initialize_weights()

    def _initialize_weights(self):
        for module in self.modules():
            if isinstance(module, nn.Linear):
                nn.init.xavier_uniform_(module.weight)
                if module.bias is not None:
                    nn.init.zeros_(module.bias)

    def forward(self, x):
        batch_size, sequence_length, channels, length = x.shape
        x = x.reshape(batch_size, sequence_length, channels * length)
        x = self.input_projection(x)
        x, _ = self.lstm(x)
        x = x[:, -1, :]
        output = self.regressor(x)
        return output.squeeze(-1)


class CNNBlock(nn.Module):
    def __init__(self, in_channels=3, hidden_channels=64):
        super().__init__()
        self.conv1 = nn.Conv1d(in_channels, 32, kernel_size=5, padding=2)
        self.bn1 = nn.BatchNorm1d(32)
        self.conv2 = nn.Conv1d(32, hidden_channels, kernel_size=5, padding=2)
        self.bn2 = nn.BatchNorm1d(hidden_channels)
        self.pool = nn.AdaptiveAvgPool1d(1)

    def forward(self, x):
        import torch.nn.functional as F
        x = F.relu(self.bn1(self.conv1(x)))
        x = F.relu(self.bn2(self.conv2(x)))
        x = self.pool(x).squeeze(-1)
        return x


class CNNLSTM(nn.Module):
    def __init__(self, dropout=0.2):
        super().__init__()
        self.cnn = CNNBlock()
        self.lstm = nn.LSTM(input_size=64, hidden_size=64, num_layers=1, batch_first=True)
        self.regressor = nn.Sequential(
            nn.Linear(64, 32),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(32, 1),
            nn.Sigmoid()
        )

    def forward(self, x):
        batch_size, sequence_length, channels, length = x.shape
        features = []
        for t in range(sequence_length):
            cycle = x[:, t, :, :]
            feature = self.cnn(cycle)
            features.append(feature)
        x = torch.stack(features, dim=1)
        x, _ = self.lstm(x)
        x = x[:, -1, :]
        output = self.regressor(x)
        return output.squeeze(-1)


class Trainer:
    def __init__(self, model, optimizer, criterion, scheduler, device, patience=20):
        self.model = model
        self.optimizer = optimizer
        self.criterion = criterion
        self.scheduler = scheduler
        self.device = device
        self.patience = patience

    def fit(self, train_loader, val_loader, epochs):
        best_loss = float("inf")
        best_state = None
        patience_counter = 0

        for epoch in range(epochs):
            self.model.train()
            train_losses = []

            for X_batch, y_batch in train_loader:
                X_batch = X_batch.to(self.device)
                y_batch = y_batch.to(self.device)

                self.optimizer.zero_grad()
                prediction = self.model(X_batch)
                loss = self.criterion(prediction, y_batch)
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 5.0)
                self.optimizer.step()
                train_losses.append(loss.item())

            self.model.eval()
            val_losses = []

            with torch.no_grad():
                for X_batch, y_batch in val_loader:
                    X_batch = X_batch.to(self.device)
                    y_batch = y_batch.to(self.device)
                    prediction = self.model(X_batch)
                    loss = self.criterion(prediction, y_batch)
                    val_losses.append(loss.item())

            train_loss = np.mean(train_losses)
            val_loss = np.mean(val_losses)
            self.scheduler.step(val_loss)

            if epoch % 20 == 0:
                log_message(f"  Epoch {epoch+1:03d}/{epochs} train={train_loss:.6f} val={val_loss:.6f}")

            if val_loss < best_loss:
                best_loss = val_loss
                best_state = {k: v.detach().cpu().clone() for k, v in self.model.state_dict().items()}
                patience_counter = 0
            else:
                patience_counter += 1

            if patience_counter >= self.patience:
                log_message(f"  Early stopping at epoch {epoch+1}")
                break

        if best_state is not None:
            self.model.load_state_dict(best_state)

        return best_loss


# ============================================================
# EVALUATION FUNCTIONS
# ============================================================

def evaluate_ridge_pca(X_train, y_train, X_val, y_val, X_test, y_test):
    """Ridge regression with PCA dimensionality reduction."""
    # Flatten sequences
    X_train_flat = X_train.reshape(X_train.shape[0], -1)
    X_val_flat = X_val.reshape(X_val.shape[0], -1)
    X_test_flat = X_test.reshape(X_test.shape[0], -1)

    # Standardize
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train_flat)
    X_val_scaled = scaler.transform(X_val_flat)
    X_test_scaled = scaler.transform(X_test_flat)

    # PCA dimensionality reduction (18000 → 100)
    pca = PCA(n_components=min(PCA_COMPONENTS, X_train_scaled.shape[0]-1, X_train_scaled.shape[1]))
    X_train_pca = pca.fit_transform(X_train_scaled)
    X_val_pca = pca.transform(X_val_scaled)
    X_test_pca = pca.transform(X_test_scaled)

    log_message(f"  PCA: {X_train_flat.shape[1]} → {X_train_pca.shape[1]} dims, "
                f"variance retained: {pca.explained_variance_ratio_.sum():.3f}")

    # Tune alpha
    best_alpha = None
    best_val_mae = float("inf")

    for alpha in RIDGE_ALPHAS:
        model = Ridge(alpha=alpha)
        model.fit(X_train_pca, y_train)
        val_pred = model.predict(X_val_pca)
        val_mae = mean_absolute_error(y_val, val_pred)

        if val_mae < best_val_mae:
            best_val_mae = val_mae
            best_alpha = alpha

    # Train final model
    final_model = Ridge(alpha=best_alpha)
    final_model.fit(X_train_pca, y_train)
    test_pred = final_model.predict(X_test_pca)

    metrics = {
        "MAE": mean_absolute_error(y_test, test_pred),
        "RMSE": np.sqrt(mean_squared_error(y_test, test_pred)),
        "R2": r2_score(y_test, test_pred),
        "best_alpha": best_alpha,
        "pca_components": int(X_train_pca.shape[1]),
        "variance_retained": float(pca.explained_variance_ratio_.sum())
    }

    return metrics, test_pred


def evaluate_neural_model(model_class, X_train, y_train, X_val, y_val, X_test, y_test, device, seed):
    """Train and evaluate neural network."""
    # Normalize per-channel
    batch_size_train, seq_len, n_channels, n_points = X_train.shape
    X_train_reshaped = X_train.reshape(-1, n_channels, n_points)
    X_val_reshaped = X_val.reshape(-1, n_channels, n_points)
    X_test_reshaped = X_test.reshape(-1, n_channels, n_points)

    X_train_norm = np.zeros_like(X_train_reshaped)
    X_val_norm = np.zeros_like(X_val_reshaped)
    X_test_norm = np.zeros_like(X_test_reshaped)

    for ch in range(n_channels):
        scaler = StandardScaler()
        X_train_norm[:, ch, :] = scaler.fit_transform(X_train_reshaped[:, ch, :])
        X_val_norm[:, ch, :] = scaler.transform(X_val_reshaped[:, ch, :])
        X_test_norm[:, ch, :] = scaler.transform(X_test_reshaped[:, ch, :])

    X_train_norm = X_train_norm.reshape(X_train.shape)
    X_val_norm = X_val_norm.reshape(X_val.shape)
    X_test_norm = X_test_norm.reshape(X_test.shape)

    # Create datasets
    train_dataset = TensorDataset(
        torch.tensor(X_train_norm, dtype=torch.float32),
        torch.tensor(y_train, dtype=torch.float32)
    )
    val_dataset = TensorDataset(
        torch.tensor(X_val_norm, dtype=torch.float32),
        torch.tensor(y_val, dtype=torch.float32)
    )
    test_dataset = TensorDataset(
        torch.tensor(X_test_norm, dtype=torch.float32),
        torch.tensor(y_test, dtype=torch.float32)
    )

    train_loader = DataLoader(train_dataset, batch_size=BATCH_SIZE, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=BATCH_SIZE, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=BATCH_SIZE, shuffle=False)

    # Initialize model
    model = model_class().to(device)
    criterion = nn.MSELoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=LEARNING_RATE)
    scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
        optimizer, mode="min", factor=0.5, patience=5
    )

    # Train
    trainer = Trainer(model, optimizer, criterion, scheduler, device, patience=PATIENCE)
    trainer.fit(train_loader, val_loader, EPOCHS)

    # Test
    model.eval()
    predictions = []
    targets = []

    with torch.no_grad():
        for X_batch, y_batch in test_loader:
            X_batch = X_batch.to(device)
            prediction = model(X_batch)
            predictions.extend(prediction.cpu().numpy())
            targets.extend(y_batch.numpy())

    predictions = np.asarray(predictions)
    targets = np.asarray(targets)

    metrics = calculate_metrics(targets, predictions)

    # Explicit cleanup
    del model, optimizer, criterion, scheduler, trainer
    del train_dataset, val_dataset, test_dataset
    del train_loader, val_loader, test_loader
    cleanup_memory()

    return metrics, predictions


# ============================================================
# MAIN EXPERIMENT LOOP
# ============================================================

def run_single_experiment(seed, battery, model_name, X, y, batteries_array, device):
    """Run one LOBO experiment for given seed/battery/model."""
    log_message(f"\n{'='*60}")
    log_message(f"Seed={seed}, Battery={battery}, Model={model_name}")
    log_message(f"{'='*60}")

    # Set seed
    torch.manual_seed(seed)
    np.random.seed(seed)

    # LOBO split
    train_val_mask = batteries_array != battery
    test_mask = batteries_array == battery

    X_train_val = X[train_val_mask]
    y_train_val = y[train_val_mask]
    X_test = X[test_mask]
    y_test = y[test_mask]

    # 80/20 train/val split
    n_train_val = len(X_train_val)
    indices = np.arange(n_train_val)
    np.random.shuffle(indices)

    split_idx = int(0.8 * n_train_val)
    train_indices = indices[:split_idx]
    val_indices = indices[split_idx:]

    X_train = X_train_val[train_indices]
    y_train = y_train_val[train_indices]
    X_val = X_train_val[val_indices]
    y_val = y_train_val[val_indices]

    log_message(f"Split: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}")

    # Run model-specific evaluation
    if model_name == "ridge":
        log_message("Evaluating Ridge + PCA...")
        metrics, predictions = evaluate_ridge_pca(
            X_train, y_train, X_val, y_val, X_test, y_test
        )
    elif model_name == "lstm":
        log_message("Evaluating LSTM Baseline...")
        metrics, predictions = evaluate_neural_model(
            LSTMBaseline, X_train, y_train, X_val, y_val, X_test, y_test, device, seed
        )
    elif model_name == "cnn_lstm":
        log_message("Evaluating CNN-LSTM...")
        metrics, predictions = evaluate_neural_model(
            CNNLSTM, X_train, y_train, X_val, y_val, X_test, y_test, device, seed
        )
    else:
        raise ValueError(f"Unknown model: {model_name}")

    log_message(f"Results: MAE={metrics['MAE']:.6f}, R²={metrics['R2']:.6f}")

    # Save immediately
    save_experiment_result(seed, battery, model_name, metrics, predictions, y_test)

    # Cleanup
    cleanup_memory()

    return metrics


def main():
    """Main execution with resume capability."""
    log_message("\n" + "="*60)
    log_message("BMS VALIDATED EVALUATION (Memory-Efficient v2)")
    log_message("="*60)

    # Check for existing results
    completed = load_existing_results()

    total_experiments = len(SEEDS) * len(BATTERIES) * 3  # 3 models
    completed_count = sum(
        len(models)
        for seed_data in completed.values()
        for models in seed_data.values()
    )

    log_message(f"\nProgress: {completed_count}/{total_experiments} experiments completed")

    if completed_count > 0:
        log_message("Found existing results - will resume from last checkpoint")

    # Setup
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    log_message(f"Device: {device}")

    # Load data
    data = np.load("data/processed/sequences.npz")
    X = data["X"].astype(np.float32)
    y = data["y"].astype(np.float32)
    batteries_array = data["batteries"]

    log_message(f"Dataset: X={X.shape}, y={y.shape}\n")

    # Experiment loop
    models = [("ridge", None), ("lstm", None), ("cnn_lstm", None)]

    for seed in SEEDS:
        log_message(f"\n{'#'*60}")
        log_message(f"# SEED {seed}")
        log_message(f"{'#'*60}")

        for battery in BATTERIES:
            for model_name, _ in models:
                # Skip if already completed
                if is_experiment_completed(seed, battery, model_name, completed):
                    log_message(f"⊘ Skipping {seed}/{battery}/{model_name} (already complete)")
                    continue

                try:
                    run_single_experiment(seed, battery, model_name, X, y, batteries_array, device)
                except Exception as e:
                    log_message(f"✗ ERROR in {seed}/{battery}/{model_name}: {e}")
                    import traceback
                    traceback.print_exc()
                    # Continue with next experiment

    log_message(f"\n{'='*60}")
    log_message("EVALUATION COMPLETE")
    log_message(f"{'='*60}")
    log_message(f"\nAll results saved to: {RAW_RESULT_DIR}")
    log_message("Run assemble_results.py to create complete_results.json")


if __name__ == "__main__":
    main()
