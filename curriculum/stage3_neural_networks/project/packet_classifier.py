# Stage 3 Milestone — Neural Network Packet Classifier
#
# Full neural network pipeline on KDD Cup-style network data. One row is one
# connection, not one packet.
# What it shows:
#   - Multi-layer network with dropout and batch normalisation
#   - Class weight handling for imbalanced security data
#   - Early stopping
#   - Full comparison: ML baseline vs neural network
#   - Operational deployment simulation

import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'   # set before importing tensorflow: fewer differences between PCs

import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.utils import class_weight
from sklearn.metrics import (classification_report, roc_auc_score, roc_curve,
                             confusion_matrix, ConfusionMatrixDisplay)

import tensorflow as tf
from tensorflow import keras

# A Windows pipe cannot write "─" in its default encoding, so print UTF-8
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

print("=" * 60)
print("  STAGE 3 MILESTONE: NEURAL NETWORK PACKET CLASSIFIER")
print("=" * 60)

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers

# ── 1. Generate comprehensive network packet dataset ──────────────────────────
# The classes overlap on purpose, as in the Stage 2 project: some normal
# connections get no answer, some floods are slow, and an R2L attack (remote to
# local) is a login session that looks almost like a normal one.
n_normal = 8000

def make_packets(n, attack_type='normal'):
    # 1 where the server answered, 0 where it did not
    def answered(share):
        return np.random.binomial(1, share, n)

    templates = {
        'normal': dict(
            duration=np.random.exponential(15, n).clip(0, 600),
            src_bytes=np.random.lognormal(6.5, 1.5, n),
            dst_bytes=np.random.lognormal(7.5, 1.8, n) * answered(0.9),
            land=np.zeros(n),
            wrong_fragment=np.random.poisson(0.01, n),
            urgent=np.zeros(n),
            hot=np.random.poisson(1, n),
            failed_logins=np.random.poisson(0.1, n),
            logged_in=np.random.binomial(1, 0.7, n),
            compromised=np.random.poisson(0.02, n),
            root_shell=np.zeros(n),
            srv_count=np.random.lognormal(2.7, 0.9, n).clip(1, 1000),
            same_srv_rate=np.random.beta(6, 2, n),
            diff_srv_rate=np.random.beta(1.5, 8, n),
            serror_rate=np.random.beta(0.5, 6, n),
            rerror_rate=np.random.beta(0.5, 6, n),
        ),
        'dos': dict(
            duration=np.random.exponential(2, n).clip(0, 60),
            src_bytes=np.random.lognormal(5.2, 1.0, n),
            dst_bytes=np.random.lognormal(5, 1.2, n) * answered(0.3),
            land=np.random.binomial(1, 0.02, n),
            wrong_fragment=np.random.poisson(0.2, n),
            urgent=np.zeros(n),
            hot=np.random.poisson(0.2, n),
            failed_logins=np.zeros(n),
            logged_in=np.random.binomial(1, 0.1, n),
            compromised=np.zeros(n),
            root_shell=np.zeros(n),
            srv_count=np.random.lognormal(4.6, 0.9, n).clip(1, 1000),
            same_srv_rate=np.random.beta(8, 1.5, n),
            diff_srv_rate=np.random.beta(1, 8, n),
            serror_rate=np.random.beta(2.5, 2, n),
            rerror_rate=np.random.beta(0.6, 6, n),
        ),
        'probe': dict(
            duration=np.random.exponential(1.5, n).clip(0, 60),
            src_bytes=np.random.lognormal(4.5, 1.0, n),
            dst_bytes=np.random.lognormal(4.5, 1.5, n) * answered(0.5),
            land=np.zeros(n),
            wrong_fragment=np.zeros(n),
            urgent=np.zeros(n),
            hot=np.random.poisson(0.2, n),
            failed_logins=np.zeros(n),
            logged_in=np.random.binomial(1, 0.1, n),
            compromised=np.zeros(n),
            root_shell=np.zeros(n),
            srv_count=np.random.lognormal(2.2, 0.9, n).clip(1, 1000),
            same_srv_rate=np.random.beta(2, 3, n),
            diff_srv_rate=np.random.beta(2.5, 4, n),
            serror_rate=np.random.beta(1.2, 3, n),
            rerror_rate=np.random.beta(1.2, 3, n),
        ),
        'r2l': dict(
            duration=np.random.exponential(30, n).clip(0, 1200),
            src_bytes=np.random.lognormal(6.7, 1.3, n),
            dst_bytes=np.random.lognormal(7.2, 1.6, n) * answered(0.95),
            land=np.zeros(n),
            wrong_fragment=np.zeros(n),
            urgent=np.random.binomial(1, 0.01, n),
            hot=np.random.poisson(2.5, n),
            failed_logins=np.random.poisson(1, n),
            logged_in=np.random.binomial(1, 0.6, n),
            compromised=np.random.poisson(0.4, n),
            root_shell=np.random.binomial(1, 0.05, n),
            srv_count=np.random.lognormal(2.2, 0.8, n).clip(1, 1000),
            same_srv_rate=np.random.beta(4, 2.5, n),
            diff_srv_rate=np.random.beta(1.5, 6, n),
            serror_rate=np.random.beta(0.8, 5, n),
            rerror_rate=np.random.beta(0.8, 5, n),
        ),
    }
    df = pd.DataFrame(templates[attack_type])
    df['label'] = 0 if attack_type == 'normal' else 1
    return df

def add_features(df):
    df = df.copy()
    df['bytes_ratio']      = df['src_bytes'] / (df['dst_bytes'] + 1)
    df['bytes_per_sec']    = (df['src_bytes'] + df['dst_bytes']) / (df['duration'] + 0.001)
    df['is_short_conn']    = (df['duration'] < 1).astype(float)
    df['srv_rate_diff']    = df['same_srv_rate'] - df['diff_srv_rate']
    # A few huge transfers would dominate after scaling, so use the logarithm
    for col in ['src_bytes', 'dst_bytes', 'bytes_ratio', 'bytes_per_sec']:
        df[col] = np.log1p(df[col])
    return df

attack_n = {'dos': 1500, 'probe': 1000, 'r2l': 500}
df = pd.concat(
    [make_packets(n_normal, 'normal')] +
    [make_packets(n, t) for t, n in attack_n.items()],
    ignore_index=True
).sample(frac=1, random_state=42)

# Feature engineering
df = add_features(df)

feature_cols = [c for c in df.columns if c != 'label']
X = df[feature_cols].values.astype(np.float32)
y = df['label'].values

print(f"\nDataset: {len(df)} samples | Attack rate: {y.mean()*100:.1f}%")

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)

# ── 2. Baseline: Random Forest ────────────────────────────────────────────────
print("\n── Training Random Forest baseline ──")
rf = RandomForestClassifier(n_estimators=200, n_jobs=-1, random_state=42)
rf.fit(X_train_s, y_train)
rf_proba = rf.predict_proba(X_test_s)[:, 1]
rf_auc = roc_auc_score(y_test, rf_proba)
print(f"Random Forest AUC: {rf_auc:.4f}")

# ── 3. Neural network ─────────────────────────────────────────────────────────
cw = class_weight.compute_class_weight('balanced', classes=np.unique(y_train), y=y_train)
class_weights = {0: cw[0], 1: cw[1]}

keras.utils.set_random_seed(42)
model = keras.Sequential([
    keras.layers.Input(shape=(X_train_s.shape[1],)),
    keras.layers.Dense(128),
    keras.layers.BatchNormalization(),
    keras.layers.Activation('relu'),
    keras.layers.Dropout(0.3),
    keras.layers.Dense(64),
    keras.layers.BatchNormalization(),
    keras.layers.Activation('relu'),
    keras.layers.Dropout(0.25),
    keras.layers.Dense(32, activation='relu'),
    keras.layers.Dense(1, activation='sigmoid'),
], name='packet_classifier')

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss='binary_crossentropy',
    metrics=['accuracy']
)
model.summary()

early_stop = keras.callbacks.EarlyStopping(
    monitor='val_loss', patience=15, restore_best_weights=True
)

print("\n── Training Neural Network ──")
history = model.fit(
    X_train_s, y_train,
    epochs=150,
    batch_size=128,
    validation_split=0.15,
    class_weight=class_weights,
    callbacks=[early_stop],
    verbose=1
)

nn_proba = model.predict(X_test_s, verbose=0).flatten()
nn_pred  = (nn_proba >= 0.5).astype(int)
nn_auc   = roc_auc_score(y_test, nn_proba)

# ── 4. Final evaluation ───────────────────────────────────────────────────────
print("\n── Results ──")
print(f"Random Forest AUC : {rf_auc:.4f}")
print(f"Neural Network AUC: {nn_auc:.4f}  ({nn_auc-rf_auc:+.4f})")
print("\nNeural Network Classification Report:")
print(classification_report(y_test, nn_pred, target_names=['Normal', 'Attack']))

# ── 5. Deployment simulation ──────────────────────────────────────────────────
# More than a quarter of the training data is an attack. A real network sees far
# fewer. Send 20,000 new connections with 1% attacks through the same pipeline
# and count what an analyst would get.
print("── Deployment simulation: 20,000 connections, 1% attacks ──")
live = pd.concat([make_packets(19800, 'normal'), make_packets(100, 'dos'),
                  make_packets(66, 'probe'), make_packets(34, 'r2l')], ignore_index=True)
X_live = scaler.transform(add_features(live)[feature_cols].values.astype(np.float32))
y_live = live['label'].values
live_proba = model.predict(X_live, verbose=0).flatten()

print(f"{'Threshold':>9} | {'Alerts':>6} | {'Real attacks':>12} | {'False alarms':>12} | {'Missed':>6}")
for t in (0.5, 0.9, 0.99):
    alert = live_proba >= t
    real  = int(y_live[alert].sum())
    print(f"{t:>9.2f} | {alert.sum():>6} | {real:>12} | {alert.sum() - real:>12} | {y_live.sum() - real:>6}")

# ── 6. Plots ───────────────────────────────────────────────────────────────────
fig, axes = plt.subplots(2, 2, figsize=(14, 10))

# Loss curves
axes[0, 0].plot(history.history['loss'],     label='Train')
axes[0, 0].plot(history.history['val_loss'], label='Val')
axes[0, 0].set_title('Training Loss')
axes[0, 0].set_xlabel('Epoch')
axes[0, 0].legend()

# ROC curves
for name, proba, auc, colour in [('Random Forest',  rf_proba, rf_auc, 'steelblue'),
                                 ('Neural Network', nn_proba, nn_auc, 'crimson')]:
    fpr, tpr, _ = roc_curve(y_test, proba)
    axes[0, 1].plot(fpr, tpr, label=f'{name} (AUC={auc:.3f})', color=colour)
axes[0, 1].set_xlabel('False Positive Rate')
axes[0, 1].set_ylabel('True Positive Rate')
axes[0, 1].set_title('ROC Curve Comparison')
axes[0, 1].legend()

# Confusion matrix
cm = confusion_matrix(y_test, nn_pred)
ConfusionMatrixDisplay(cm, display_labels=['Normal', 'Attack']).plot(
    ax=axes[1, 0], cmap='Blues', colorbar=False)
axes[1, 0].set_title('Neural Network Confusion Matrix')

# Probability distribution, with the same bins for both classes
bins = np.linspace(0, 1, 51)
axes[1, 1].hist(nn_proba[y_test == 0], bins=bins, alpha=0.6, label='Normal', color='steelblue')
axes[1, 1].hist(nn_proba[y_test == 1], bins=bins, alpha=0.8, label='Attack', color='crimson')
axes[1, 1].axvline(0.5, color='black', linestyle='--', label='Threshold (0.5)')
axes[1, 1].set_xlabel('P(Attack)')
axes[1, 1].set_title('Prediction Confidence Distribution')
axes[1, 1].legend()

plt.tight_layout()
plt.savefig('milestone_packets.png')
plt.show()
print("\nPlot saved to milestone_packets.png")
print("\n" + "=" * 60)
print("  MILESTONE COMPLETE")
print("=" * 60)
