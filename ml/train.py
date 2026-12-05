import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

FEATURES = [
    "files_changed",
    "lines_changed",
    "deps_updated",
    "test_duration_trend",
    "author_recent_commits",
]
df = pd.read_csv("ml/build_history.csv")

X = df[FEATURES]
y = df["failed"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=42
)

models = {
    "logreg": LogisticRegression(max_iter=5000),
    "forest": RandomForestClassifier(random_state=42),
}

f1_scores = {}
for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    precision = precision_score(y_test, pred)
    recall = recall_score(y_test, pred)
    false_alarm = fp / (fp + tn)
    f1_scores[name] = f1_score(y_test, pred)
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    print(f"{name}: precision={precision:.2f} recall={recall:.2f} "
          f"false_alarm_rate={false_alarm:.2f} roc_auc={auc:.2f} "
          f"f1={f1_scores[name]:.2f}")

forest = models["forest"]
ranked = sorted(zip(FEATURES, forest.feature_importances_),
                key=lambda t: t[1], reverse=True)[:3]
print("Top feature importances (forest):")
for feature, value in ranked:
    print(f"  {feature}: {value:.3f}")

# Save whichever model has the higher F1 score
best = max(f1_scores, key=f1_scores.get)
joblib.dump(models[best], "ml/model.joblib")
print(f"saved ml/model.joblib ({best} has the higher F1)")
