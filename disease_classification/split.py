import matplotlib.pyplot as plt
import numpy as np

classes = ["BS", "LB", "MV", "YLCV", "LM", "SLS", "TS", "SM", "H"]
totals = np.array([2127, 1909, 500, 5357, 952, 1771, 1404, 1676, 1591])
train = (totals * 0.70).astype(int)
val = (totals * 0.15).astype(int)
test = totals - train - val

# sort descending by total
order = np.argsort(-totals)
classes_s = [classes[i] for i in order]
train_s = train[order]
val_s = val[order]
test_s = test[order]

y = np.arange(len(classes_s))
fig, ax = plt.subplots(figsize=(10, 6))
ax.barh(y, train_s, label="Train", color="tab:green")
ax.barh(y, val_s,   left=train_s, label="Val", color="tab:orange")
ax.barh(y, test_s,  left=train_s + val_s, label="Test", color="tab:blue")

ax.set_yticks(y)
ax.set_yticklabels(classes_s)
ax.set_xlabel("Number of Images")
ax.set_title("Per-Class Split: Train / Val / Test (70 / 15 / 15)")

# Legend inside top right
ax.legend(loc="upper right", bbox_to_anchor=(0.98, 0.98))

plt.tight_layout()
plt.show()
