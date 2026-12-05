import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    confusion_matrix,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import train_test_split

FEATURES = ["files_changed", "lines_changed", "deps_updated"]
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

for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    precision = precision_score(y_test, pred)
    recall = recall_score(y_test, pred)
    false_alarm = fp / (fp + tn)
    # ROC-AUC uses probabilities of the "failed" class, not hard predictions
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    print(f"{name}: precision={precision:.2f} recall={recall:.2f} "
          f"false_alarm_rate={false_alarm:.2f} roc_auc={auc:.2f}")

# Largest feature importances of the random forest, descending
forest = models["forest"]
ranked = sorted(zip(FEATURES, forest.feature_importances_),
                key=lambda t: t[1], reverse=True)[:3]
print("Top feature importances (forest):")
for feature, value in ranked:
    print(f"  {feature}: {value:.3f}")

joblib.dump(models["logreg"], "ml/model.joblib")
print("saved ml/model.joblib")
