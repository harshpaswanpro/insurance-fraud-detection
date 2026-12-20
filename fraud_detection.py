"""Insurance Claims Fraud Detection - end-to-end workflow.

Run:  python fraud_detection.py
Outputs: charts + metrics in ./outputs
"""
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (classification_report, confusion_matrix,
                             roc_auc_score, roc_curve, precision_score, recall_score)
from sklearn.model_selection import train_test_split, StratifiedKFold, cross_val_score

RANDOM_STATE = 42
DATA_PATH = "data/insurance_claims.csv"
OUT = "outputs"

# ---------- 1. Load & clean ----------
df = pd.read_csv(DATA_PATH)
df = df.loc[:, ~df.columns.str.startswith("_c")]            # stray empty column in some copies
df["fraud"] = (df["fraud_reported"] == "Y").astype(int)
df = df.drop(columns=["fraud_reported"])

# '?' means "unknown" in this dataset -> keep it as its own category
df = df.replace("?", "Unknown")
for c in df.columns:
    if not pd.api.types.is_numeric_dtype(df[c]):
        df[c] = df[c].fillna("Unknown")

print(f"Rows: {len(df)} | Fraud rate: {df['fraud'].mean():.1%}")

# ---------- 2. EDA ----------
sev = df.groupby("incident_severity")["fraud"].mean().sort_values(ascending=False) * 100
inc = df.groupby("incident_type")["fraud"].mean().sort_values(ascending=False) * 100
col = df.groupby("collision_type")["fraud"].mean().sort_values(ascending=False) * 100
print("\nFraud rate by severity (%):\n", sev.round(1))
print("\nFraud rate by incident type (%):\n", inc.round(1))
print("\nFraud rate by collision type (%):\n", col.round(1))

fig, ax = plt.subplots(1, 2, figsize=(11, 4))
sev.plot.bar(ax=ax[0], color="#c0392b"); ax[0].set_title("Fraud rate by incident severity"); ax[0].set_ylabel("%")
inc.plot.bar(ax=ax[1], color="#2c3e50"); ax[1].set_title("Fraud rate by incident type"); ax[1].set_ylabel("%")
for a in ax: a.tick_params(axis="x", rotation=30)
plt.tight_layout(); plt.savefig(f"{OUT}/eda_fraud_rates.png", dpi=150); plt.close()

# ---------- 3. Feature prep ----------
id_date_cols = ["policy_number", "policy_bind_date", "incident_date",
                "insured_zip", "incident_location"]          # identifiers / dates
X = df.drop(columns=id_date_cols + ["fraud"])
X = pd.get_dummies(X, drop_first=True)                       # one-hot encoding
y = df["fraud"]

# ---------- 4. Stratified 75/25 split + class-weighted RF ----------
X_tr, X_te, y_tr, y_te = train_test_split(
    X, y, test_size=0.25, stratify=y, random_state=RANDOM_STATE)

model = RandomForestClassifier(
    n_estimators=200, class_weight="balanced",
    random_state=RANDOM_STATE, n_jobs=-1)
model.fit(X_tr, y_tr)

# ---------- 5. Evaluate ----------
proba = model.predict_proba(X_te)[:, 1]
pred = (proba >= 0.5).astype(int)
auc = roc_auc_score(y_te, proba)
prec, rec = precision_score(y_te, pred), recall_score(y_te, pred)
tn, fp, fn, tp = confusion_matrix(y_te, pred).ravel()

print(f"\nROC-AUC: {auc:.3f} | Precision(fraud): {prec:.1%} | Recall(fraud): {rec:.1%}")
print(f"Frauds caught: {tp} of {tp + fn} test-set frauds")
print(classification_report(y_te, pred, target_names=["Legit", "Fraud"]))

fpr, tpr, _ = roc_curve(y_te, proba)
plt.figure(figsize=(5, 4.5)); plt.plot(fpr, tpr, label=f"RF (AUC={auc:.2f})")
plt.plot([0, 1], [0, 1], "--", color="grey"); plt.xlabel("False positive rate"); plt.ylabel("True positive rate")
plt.title("ROC curve"); plt.legend(); plt.tight_layout(); plt.savefig(f"{OUT}/roc_curve.png", dpi=150); plt.close()

cm = confusion_matrix(y_te, pred)
fig, ax = plt.subplots(figsize=(4.5, 4))
ax.imshow(cm, cmap="Blues")
ax.set_xticks([0, 1], ["Legit", "Fraud"]); ax.set_yticks([0, 1], ["Legit", "Fraud"])
ax.set_xlabel("Predicted"); ax.set_ylabel("Actual"); ax.set_title("Confusion matrix (test set)")
for i in range(2):
    for j in range(2):
        ax.text(j, i, cm[i, j], ha="center", va="center",
                color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=14)
plt.tight_layout(); plt.savefig(f"{OUT}/confusion_matrix.png", dpi=150); plt.close()

# Robustness check: single splits are noisy on 1,000 rows, so also report 5-fold CV AUC
cv_auc = cross_val_score(
    RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=RANDOM_STATE, n_jobs=-1),
    X, y, cv=StratifiedKFold(5, shuffle=True, random_state=RANDOM_STATE), scoring="roc_auc")
print(f"5-fold CV ROC-AUC: {cv_auc.mean():.3f} +/- {cv_auc.std():.3f}")

# ---------- 6. Feature importance ----------
imp = pd.Series(model.feature_importances_, index=X.columns).sort_values(ascending=False)
print("\nTop 10 features:\n", imp.head(10).round(4))
imp.head(15)[::-1].plot.barh(figsize=(7, 5), color="#16a085")
plt.title("Top 15 feature importances"); plt.tight_layout()
plt.savefig(f"{OUT}/feature_importance.png", dpi=150); plt.close()

json.dump({"roc_auc": round(auc, 3), "precision_fraud": round(prec, 3),
           "recall_fraud": round(rec, 3), "frauds_caught": int(tp),
           "frauds_in_test": int(tp + fn), "test_size": len(y_te),
           "cv_auc_mean": round(cv_auc.mean(), 3), "cv_auc_std": round(cv_auc.std(), 3)},
          open(f"{OUT}/metrics.json", "w"), indent=2)
