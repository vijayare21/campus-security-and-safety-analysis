import numpy as np
from sklearn.ensemble import IsolationForest
import joblib

# Synthetic normal dataset: columns [motion_count, person_count, suspicious_flag]
X = []
for _ in range(2000):
    motion = np.random.poisson(1)
    person = np.random.binomial(1, 0.2)
    suspicious = 0
    X.append([motion, person, suspicious])
X = np.array(X)
clf = IsolationForest(n_estimators=100, contamination=0.01, random_state=42)
clf.fit(X)
joblib.dump(clf, "iforest.joblib")
print("Model saved -> iforest.joblib")
