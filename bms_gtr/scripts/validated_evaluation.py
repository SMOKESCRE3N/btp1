"""
Validated BMS Evaluation Framework
Task 1: Reproducible LOBO Cross-Validation with Multiple Seeds

This script implements a rigorous evaluation protocol:
- Leave-One-Battery-Out (LOBO) cross-validation
- Multiple random seeds for reproducibility analysis
- Proper train-only normalization
- Ridge regression baseline
- Neural network models (LSTM, CNN-LSTM, Full Hybrid)
- Comprehensive metrics and error analysis
"""

from pathlib import Path
import sys
import json
from datetime import datetime

import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import TensorDataset, DataLoader, random_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

sys.path.append(str(Path(__file__).resolve().parents[1]))

from src.evaluation.metrics import calculate_metrics

# Configuration
BATTERIES = ["B0005", "B0006", "B0007", "B0018"]
SEEDS = [42, 123, 456, 789, 1024]  # Multiple seeds for reproducibility
BATCH_SIZE = 64
LEARNING_RATE = 0.001
EPOCHS = 200
PATIENCE = 20

# Ridge regression hyperparameters (will tune via inner CV)
RIDGE_ALPHAS = [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]


# ============================================================
# NEURAL NETWORK MODELS
# ============================================================

class LSTMBaseline(nn.Module):
    """Simple LSTM baseline model."""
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
    """CNN block for per-cycle feature extraction."""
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
    """CNN + LSTM model (best performer from ablation study)."""
    def __init__(self, dropout=0.2):
        super().__init__()

        self.cnn = CNNBlock()

        self.lstm = nn.LSTM(
            input_size=64,
            hidden_size=64,
            num_layers=1,
            batch_first=True
        )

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


# ============================================================
# TRAINER
# ============================================================

class Trainer:
    """Neural network trainer with early stopping."""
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
            # Training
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

            # Validation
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

            if epoch % 20 == 0 or epoch == epochs - 1:
                print(f"Epoch {epoch+1:03d}/{epochs} train={train_loss:.6f} val={val_loss:.6f}")

            # Early stopping
            if val_loss < best_loss:
                best_loss = val_loss
                best_state = {k: v.detach().cpu().clone() for k, v in self.model.state_dict().items()}
                patience_counter = 0
            else:
                patience_counter += 1

            if patience_counter >= self.patience:
                print(f"Early stopping at epoch {epoch+1}")
                break

        # Load best model
        if best_state is not None:
            self.model.load_state_dict(best_state)

        return best_loss


# ============================================================
# RIDGE REGRESSION BASELINE
# ============================================================

def evaluate_ridge_regression(X_train, y_train, X_val, y_val, X_test, y_test):
    """
    Ridge regression with hyperparameter tuning on validation set.
    Features are flattened from (batch, 20, 3, 300) to (batch, 18000).
    """
    # Flatten sequences
    X_train_flat = X_train.reshape(X_train.shape[0], -1)
    X_val_flat = X_val.reshape(X_val.shape[0], -1)
    X_test_flat = X_test.reshape(X_test.shape[0], -1)

    # Normalize features (fit on train only)
    scaler = StandardScaler()
    X_train_norm = scaler.fit_transform(X_train_flat)
    X_val_norm = scaler.transform(X_val_flat)
    X_test_norm = scaler.transform(X_test_flat)

    # Tune alpha on validation set
    best_alpha = None
    best_val_mae = float("inf")

    for alpha in RIDGE_ALPHAS:
        model = Ridge(alpha=alpha)
        model.fit(X_train_norm, y_train)
        val_pred = model.predict(X_val_norm)
        val_mae = mean_absolute_error(y_val, val_pred)

        if val_mae < best_val_mae:
            best_val_mae = val_mae
            best_alpha = alpha

    # Train final model with best alpha
    final_model = Ridge(alpha=best_alpha)
    final_model.fit(X_train_norm, y_train)

    # Test predictions
    test_pred = final_model.predict(X_test_norm)

    metrics = {
        "MAE": mean_absolute_error(y_test, test_pred),
        "RMSE": np.sqrt(mean_squared_error(y_test, test_pred)),
        "R2": r2_score(y_test, test_pred),
        "best_alpha": best_alpha
    }

    return metrics, test_pred


# ============================================================
# NEURAL NETWORK EVALUATION
# ============================================================

def evaluate_neural_model(model_class, model_name, X_train, y_train, X_val, y_val, X_test, y_test, device, seed):
    """
    Train and evaluate a neural network model.
    Features are normalized per channel.
    """
    # Normalize features (fit on train only)
    # Shape: (batch, 20, 3, 300)
    # Normalize across the batch and sequence dimensions, per channel and voltage point

    # Flatten for normalization
    batch_size_train, seq_len, n_channels, n_points = X_train.shape
    X_train_reshaped = X_train.reshape(-1, n_channels, n_points)
    X_val_reshaped = X_val.reshape(-1, n_channels, n_points)
    X_test_reshaped = X_test.reshape(-1, n_channels, n_points)

    # Normalize per channel
    X_train_norm = np.zeros_like(X_train_reshaped)
    X_val_norm = np.zeros_like(X_val_reshaped)
    X_test_norm = np.zeros_like(X_test_reshaped)

    for ch in range(n_channels):
        scaler = StandardScaler()
        X_train_norm[:, ch, :] = scaler.fit_transform(X_train_reshaped[:, ch, :])
        X_val_norm[:, ch, :] = scaler.transform(X_val_reshaped[:, ch, :])
        X_test_norm[:, ch, :] = scaler.transform(X_test_reshaped[:, ch, :])

    # Reshape back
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

    return metrics, predictions


# ============================================================
# LOBO CROSS-VALIDATION WITH MULTIPLE SEEDS
# ============================================================

def run_lobo_evaluation(seed):
    """
    Run Leave-One-Battery-Out cross-validation for all models with given seed.
    """
    print(f"\n{'='*80}")
    print(f"RUNNING EVALUATION WITH SEED={seed}")
    print(f"{'='*80}\n")

    # Set seeds
    torch.manual_seed(seed)
    np.random.seed(seed)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device}\n")

    # Load data
    data = np.load("data/processed/sequences.npz")
    X = data["X"].astype(np.float32)
    y = data["y"].astype(np.float32)
    batteries = data["batteries"]

    print(f"Dataset: X={X.shape}, y={y.shape}")
    print(f"Batteries: {', '.join(BATTERIES)}\n")

    # Store results
    results = {
        "seed": seed,
        "ridge": {},
        "lstm": {},
        "cnn_lstm": {}
    }

    # Iterate over test batteries
    for test_battery in BATTERIES:
        print(f"\n{'-'*80}")
        print(f"Test Battery: {test_battery}")
        print(f"{'-'*80}\n")

        # Split data
        train_val_mask = batteries != test_battery
        test_mask = batteries == test_battery

        X_train_val = X[train_val_mask]
        y_train_val = y[train_val_mask]

        X_test = X[test_mask]
        y_test = y[test_mask]

        # Further split train_val into train and validation (80/20)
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

        print(f"Split: Train={len(X_train)}, Val={len(X_val)}, Test={len(X_test)}\n")

        # Evaluate Ridge Regression
        print("Evaluating Ridge Regression...")
        ridge_metrics, ridge_pred = evaluate_ridge_regression(
            X_train, y_train, X_val, y_val, X_test, y_test
        )
        results["ridge"][test_battery] = {
            "metrics": ridge_metrics,
            "predictions": ridge_pred.tolist(),
            "targets": y_test.tolist()
        }
        print(f"Ridge: MAE={ridge_metrics['MAE']:.6f}, R²={ridge_metrics['R2']:.6f}, alpha={ridge_metrics['best_alpha']}\n")

        # Evaluate LSTM Baseline
        print("Evaluating LSTM Baseline...")
        lstm_metrics, lstm_pred = evaluate_neural_model(
            LSTMBaseline, "LSTM", X_train, y_train, X_val, y_val, X_test, y_test, device, seed
        )
        results["lstm"][test_battery] = {
            "metrics": lstm_metrics,
            "predictions": lstm_pred.tolist(),
            "targets": y_test.tolist()
        }
        print(f"LSTM: MAE={lstm_metrics['MAE']:.6f}, R²={lstm_metrics['R2']:.6f}\n")

        # Evaluate CNN-LSTM
        print("Evaluating CNN-LSTM...")
        cnn_lstm_metrics, cnn_lstm_pred = evaluate_neural_model(
            CNNLSTM, "CNN-LSTM", X_train, y_train, X_val, y_val, X_test, y_test, device, seed
        )
        results["cnn_lstm"][test_battery] = {
            "metrics": cnn_lstm_metrics,
            "predictions": cnn_lstm_pred.tolist(),
            "targets": y_test.tolist()
        }
        print(f"CNN-LSTM: MAE={cnn_lstm_metrics['MAE']:.6f}, R²={cnn_lstm_metrics['R2']:.6f}\n")

    return results


# ============================================================
# MAIN
# ============================================================

def main():
    """Run multi-seed evaluation and save results."""

    output_dir = Path("results/task1_bms_validation")
    output_dir.mkdir(parents=True, exist_ok=True)

    print("\n" + "="*80)
    print("BMS VALIDATED EVALUATION FRAMEWORK")
    print("Task 1: Reproducible LOBO Cross-Validation")
    print("="*80)

    all_results = []

    # Run evaluation for each seed
    for seed in SEEDS:
        results = run_lobo_evaluation(seed)
        all_results.append(results)

    # Save complete results
    results_file = output_dir / "complete_results.json"
    with open(results_file, "w") as f:
        json.dump(all_results, f, indent=2)

    print(f"\n{'='*80}")
    print(f"EVALUATION COMPLETE")
    print(f"{'='*80}")
    print(f"\nResults saved to: {results_file}")
    print(f"Seeds evaluated: {SEEDS}")
    print(f"Batteries: {BATTERIES}")
    print(f"Models: Ridge, LSTM, CNN-LSTM")

    # Compute aggregate statistics
    print(f"\n{'='*80}")
    print("AGGREGATE STATISTICS ACROSS SEEDS")
    print(f"{'='*80}\n")

    for model_name in ["ridge", "lstm", "cnn_lstm"]:
        print(f"\n{model_name.upper()} Results:")
        print(f"{'-'*80}")

        for battery in BATTERIES:
            mae_values = [r[model_name][battery]["metrics"]["MAE"] for r in all_results]
            r2_values = [r[model_name][battery]["metrics"]["R2"] for r in all_results]

            print(f"{battery}: MAE={np.mean(mae_values):.6f}±{np.std(mae_values):.6f}, "
                  f"R²={np.mean(r2_values):.6f}±{np.std(r2_values):.6f}")

        # Overall average
        all_mae = []
        all_r2 = []
        for battery in BATTERIES:
            all_mae.extend([r[model_name][battery]["metrics"]["MAE"] for r in all_results])
            all_r2.extend([r[model_name][battery]["metrics"]["R2"] for r in all_results])

        print(f"{'Overall'}: MAE={np.mean(all_mae):.6f}±{np.std(all_mae):.6f}, "
              f"R²={np.mean(all_r2):.6f}±{np.std(all_r2):.6f}")

    print(f"\n{'='*80}\n")


if __name__ == "__main__":
    main()
