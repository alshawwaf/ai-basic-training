# Overfitting

You draw the training curves and then train for 100 epochs to find the point where more training stops helping. The code continues `03_compile_and_train.py` from the lab of the step The Training Loop. Plan about 10 minutes.

## Task 3: plot the training curves

Loss and accuracy have different scales, so each gets its own chart. Each chart shows the training rows and the validation rows.

```python
print("\n" + "=" * 60)
print("TASK 3 — Plot Training Curves")
print("=" * 60)

fig, axes = plt.subplots(1, 2, figsize=(12, 4))
for ax, key, name in [(axes[0], 'loss', 'loss'),
                      (axes[1], 'accuracy', 'accuracy')]:
    ax.plot(history.history[key], label=f'Train {name}')
    ax.plot(history.history['val_' + key], label=f'Val {name}')
    ax.set_xlabel('Epoch')
    ax.set_ylabel(name.capitalize())
    ax.set_title(f'Training & Validation {name.capitalize()}')
    ax.legend()

plt.tight_layout()
plt.savefig('lesson3_1_ex3_training_curves.png')
plt.show()
print("Plot saved to lesson3_1_ex3_training_curves.png")
```

Look at the loss. The training line falls to the end, and the validation line runs almost flat from about epoch 5. Close the chart window, or the script waits. The solution writes the two charts out line by line; the picture is the same.

## Task 4 (bonus): train longer and find the turning point

Build a fresh model and give it 100 epochs. `verbose=0` keeps the output short.

```python
print("\n" + "=" * 60)
print("TASK 4 (BONUS) — Train Longer and Find the Peak")
print("=" * 60)

keras.utils.set_random_seed(42)
model_long = keras.Sequential([
    keras.layers.Dense(64, activation='relu', input_shape=(X_train_s.shape[1],)),
    keras.layers.Dense(32, activation='relu'),
    keras.layers.Dense(1, activation='sigmoid')
])
model_long.compile(optimizer='adam', loss='binary_crossentropy',
                   metrics=['accuracy'])
history_long = model_long.fit(
    X_train_s, y_train, epochs=100, batch_size=32,
    validation_split=0.2, verbose=0
)
```

Now find the best epoch twice: once by accuracy, once by loss. The lists start at 0 and the epochs at 1, hence the `+ 1`.

```python
val_accs = history_long.history['val_accuracy']
val_losses = history_long.history['val_loss']
best_epoch = int(np.argmax(val_accs)) + 1
best_loss_epoch = int(np.argmin(val_losses)) + 1

print(f"Best val accuracy:  {max(val_accs):.4f} at epoch {best_epoch}")
print(f"Final val accuracy: {val_accs[-1]:.4f} at epoch 100")
print(f"Overtraining cost:  {max(val_accs) - val_accs[-1]:.4f}")
print(f"Lowest val loss:    {min(val_losses):.4f} at epoch {best_loss_epoch}")
print(f"Final val loss:     {val_losses[-1]:.4f}")
```

```text
Best val accuracy:  0.9375 at epoch 53
Final val accuracy: 0.9312 at epoch 100
Overtraining cost:  0.0063
Lowest val loss:    0.2388 at epoch 8
Final val loss:     0.3211
```

The two measures disagree. Trust the loss: it is lowest at epoch 8 and climbs from there. The accuracy peak at epoch 53 rests on two of the 320 validation rows.

**Try it:** train a third fresh model for only 8 epochs and compare its last validation loss with 0.2388. With the same seed the first 8 epochs are the same as before.

> **Warning:** Do not use the test rows to choose the number of epochs. They must stay unseen until the final comparison in the step Neural Net vs Baseline.

## Check your work

Your file is complete. Compare it with `solution_compile_and_train.py` in the Compare tab: it has the same tasks and prints the same numbers.

The outputs shown here come from a real run with TensorFlow 2.22 on a processor without a graphics card. Another version or processor can change the last digits.
