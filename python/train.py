# train.py
"""Train a Random Forest on targets.csv and test it on the last recording session."""
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.tree import DecisionTreeClassifier

df = pd.read_csv("targets.csv")
features = ["width", "dist", "depth_std", "speed"]

test_session = df["session"].max()          # hold out the last session
train = df[df["session"] != test_session]
test = df[df["session"] == test_session]

model = RandomForestClassifier(n_estimators=200, random_state=0)
model.fit(train[features], train["label"])
pred = model.predict(test[features])

print("Accuracy:", accuracy_score(test["label"], pred))
print(confusion_matrix(test["label"], pred, labels=model.classes_))
print(dict(zip(features, model.feature_importances_.round(2))))

# baseline: a single rule (a decision tree of depth 1)
base = DecisionTreeClassifier(max_depth=1).fit(train[features], train["label"])
print("Baseline accuracy:", accuracy_score(test["label"], base.predict(test[features])))
