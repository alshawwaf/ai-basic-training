# Exercise 4 — Early Stopping
#
# EarlyStopping monitors val_loss each epoch and halts training when
# it stops improving. With restore_best_weights=True, the model
# automatically reverts to its best epoch — no manual checkpoint needed.
#
# Prerequisite: pip install tensorflow scikit-learn matplotlib

import os
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'   # set before importing tensorflow: fewer differences between PCs

import time
import numpy as np
import matplotlib.pyplot as plt
import tensorflow as tf
from tensorflow import keras
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import roc_auc_score

print("=" * 60)
print("EXERCISE 4 — Early Stopping")
print("=" * 60)

keras.utils.set_random_seed(42)                  # Python, NumPy and TensorFlow seeds
tf.config.experimental.enable_op_determinism()   # same run, same numbers

# ── Dataset setup (same as exercises 1-3) ────────────────────────────────────────
X, y = make_classification(
    n_samples=2000, n_features=10, n_informative=6,
    weights=[0.9, 0.1], flip_y=0.05, random_state=42
)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
scaler = StandardScaler()
X_train_s = scaler.fit_transform(X_train)
X_test_s  = scaler.transform(X_test)
input_dim = X_train_s.shape[1]

# ── Helper: build the Dropout(0.3) model (from exercise 2) ─────────────────────
def build_model():
    """Returns a fresh 3x256 model with Dropout(0.3)."""
    return keras.Sequential([
        keras.layers.Dense(256, activation='relu', input_shape=(input_dim,)),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(256, activation='relu'),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(256, activation='relu'),
        keras.layers.Dropout(0.3),
        keras.layers.Dense(1,   activation='sigmoid')
    ])

# ── TASK 1 — Train with EarlyStopping ───────────────────────────────────────────
# patience=5: stop after 5 consecutive non-improving epochs.
# restore_best_weights=True: rewind to the epoch with lowest val_loss.
# Set epochs=200 as an upper bound — early stopping will halt well before 200.
print("\n" + "=" * 60)
print("TASK 1 — Train with EarlyStopping")
print("=" * 60)

keras.utils.set_random_seed(42)

model = build_model()
model.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

# Create the EarlyStopping callback
early_stop = keras.callbacks.EarlyStopping(
    monitor='val_loss',           # watch validation loss each epoch
    patience=5,                   # wait 5 non-improving epochs before stopping
    restore_best_weights=True,    # rewind to the best epoch automatically
    verbose=1                     # print a message when stopping
)

start_time = time.time()
history = model.fit(
    X_train_s, y_train,
    epochs=200,                   # upper bound — early stopping will halt sooner
    batch_size=32,
    validation_split=0.2,
    callbacks=[early_stop],       # pass it in a list
    verbose=0
)
train_time = time.time() - start_time

epochs_run = len(history.history['loss'])
final_val_loss = history.history['val_loss'][-1]
final_val_acc  = history.history['val_accuracy'][-1]

print(f"Stopped at epoch: {epochs_run}  (out of 200)")
print(f"Final val_loss:   {final_val_loss:.4f}")
print(f"Final val_acc:    {final_val_acc:.4f}")
best = int(np.argmin(history.history['val_loss']))   # the epoch that was restored
print(f"Restored epoch:    {best + 1}")
print(f"Restored val_loss: {history.history['val_loss'][best]:.4f}")
print(f"Restored val_acc:  {history.history['val_accuracy'][best]:.4f}")
print(f"Training time:    {train_time:.1f}s")

# ── TASK 2 — Plot with Stop Marker ──────────────────────────────────────────────
# Vertical dashed line at the actual stop epoch.
# Gold dot at the epoch where val_loss reached its minimum.
print("\n" + "=" * 60)
print("TASK 2 — Plot with Stop Marker")
print("=" * 60)

val_losses = history.history['val_loss']
best_epoch = int(np.argmin(val_losses))  # 0-indexed
best_val_loss = val_losses[best_epoch]

fig, ax = plt.subplots(figsize=(10, 5))
ax.plot(history.history['loss'],     label='Train loss', color='steelblue')
ax.plot(history.history['val_loss'], label='Val loss', color='crimson')

# Mark the best epoch with a gold dot
ax.plot(best_epoch, best_val_loss, 'o', color='gold', markersize=10,
        zorder=5, label=f'Best val_loss (epoch {best_epoch + 1})')

# Vertical line at stop epoch
ax.axvline(x=epochs_run - 1, color='grey', linestyle='--', alpha=0.7,
           label=f'Training stopped (epoch {epochs_run})')

ax.set_xlabel('Epoch')
ax.set_ylabel('Loss')
ax.set_title('Early Stopping — Training Halted at the Right Time')
ax.legend()

plt.tight_layout()
plt.savefig('lesson3_2_ex4_early_stopping.png')
plt.show()
print("Plot saved to lesson3_2_ex4_early_stopping.png")

# ── TASK 3 — Training Efficiency Report ─────────────────────────────────────────
# Calculate how many epochs were saved and estimate time savings.
# On real datasets with millions of samples, early stopping can save hours.
print("\n" + "=" * 60)
print("TASK 3 — Training Efficiency Report")
print("=" * 60)

scheduled = 200
saved     = scheduled - epochs_run
# Estimate time per epoch from actual training
time_per_epoch  = train_time / epochs_run
est_time_saved  = saved * time_per_epoch

print(f"Scheduled epochs: {scheduled}")
print(f"Epochs ran:       {epochs_run}")
print(f"Epochs saved:     {saved}")
print(f"Time per epoch:   {time_per_epoch:.2f}s")
print(f"Estimated time saved: {est_time_saved:.1f}s")

# ── TASK 4 (BONUS) — Compare Patience Values ────────────────────────────────────
# patience=1: stops very aggressively — may stop before converging.
# patience=5: standard balanced choice.
# patience=20: lenient — rides out plateaus but costs more epochs.
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Compare Patience Values (1, 5, 20)")
print("=" * 60)

patience_results = {}

for p in [1, 5, 20]:
    keras.utils.set_random_seed(42)

    m = build_model()
    m.compile(optimizer='adam', loss='binary_crossentropy', metrics=['accuracy'])

    es = keras.callbacks.EarlyStopping(
        monitor='val_loss', patience=p,
        restore_best_weights=True, verbose=0
    )
    h = m.fit(
        X_train_s, y_train, epochs=200, batch_size=32,
        validation_split=0.2, callbacks=[es], verbose=0
    )

    ep = len(h.history['loss'])
    b = int(np.argmin(h.history['val_loss']))   # the epoch that was restored
    patience_results[p] = (ep, b + 1, h.history['val_loss'][b],
                           h.history['val_accuracy'][b])

print(f"{'Patience':>10} | {'Epochs ran':>10} | {'Best epoch':>10} | {'Val loss':>8} | {'Val accuracy':>12}")
print("-" * 62)
for p, (ep, b, vl, va) in patience_results.items():
    print(f"{p:>10} | {ep:>10} | {b:>10} | {vl:>8.4f} | {va:>12.4f}")

print("\npatience=1 stops at the first bad epoch, so it can miss a better one.")
print("patience=5 is the standard balanced choice.")
print("patience=20 searches longest and costs the most epochs. The best epoch is")
print("restored, so the extra epochs do not make the final model worse.")

print("\n--- Lesson 3.2 done. All exercises complete! ---")
