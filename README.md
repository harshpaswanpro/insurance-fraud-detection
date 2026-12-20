[README.md](https://github.com/user-attachments/files/36613216/README.md)
<h1 align="center">🛡️ Insurance Claims Fraud Detection</h1>

<p align="center">
  An end-to-end machine-learning workflow that flags potentially fraudulent auto-insurance claims.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.9%2B-blue?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/pandas-data%20wrangling-150458?logo=pandas&logoColor=white" alt="pandas">
  <img src="https://img.shields.io/badge/scikit--learn-Random%20Forest-F7931E?logo=scikitlearn&logoColor=white" alt="scikit-learn">
  <img src="https://img.shields.io/badge/ROC--AUC-0.81%20(CV%200.85)-brightgreen" alt="ROC-AUC">
</p>

---

## 📌 Table of Contents
1. [Overview](#-overview)
2. [Key Results](#-key-results)
3. [Project Structure](#-project-structure)
4. [Dataset](#-dataset)
5. [Methodology](#-methodology)
6. [Visual Results](#-visual-results)
7. [How to Run](#-how-to-run)
8. [Limitations & Next Steps](#-limitations--next-steps)

---

## 🔎 Overview
Insurance fraud is costly and hard to catch by manual review alone. This project builds a
reproducible pipeline that cleans claims data, explores which claim characteristics are linked
to fraud, and trains a **class-weighted Random Forest** to rank claims by fraud likelihood so
investigators can prioritise their time.

## 🏆 Key Results

| Metric | Value |
|---|---|
| Claims analysed | 1,000 (24.7% fraud) |
| ROC-AUC (hold-out, 25% stratified split) | **0.81** |
| 5-fold cross-validated ROC-AUC | **0.85 ± 0.01** |
| Precision (fraud class) | **61%** |
| Recall (fraud class) | **57%** — 35 of 62 test-set frauds caught |

**Business insights from EDA**
- 🔴 **Major Damage** claims have a **60.5%** fraud rate vs. 6.7–12.9% for every other severity level.
- 🚗 Collision claims run at **27–29%** fraud vs. under **10%** for parked-car and theft claims.
- 💰 Incident severity and claim amounts (vehicle, property, total) rank among the top predictors.

## 📂 Project Structure

```text
insurance-fraud-detection/
├── data/
│   └── insurance_claims.csv        # Raw dataset (1,000 claims, 39 columns)
├── outputs/
│   ├── eda_fraud_rates.png         # Fraud rate by severity & incident type
│   ├── roc_curve.png               # ROC curve of the final model
│   ├── confusion_matrix.png        # Test-set confusion matrix
│   ├── feature_importance.png      # Top 15 predictors
│   └── metrics.json                # Machine-readable evaluation metrics
├── fraud_detection.py              # Full pipeline: clean → EDA → train → evaluate
├── requirements.txt                # Python dependencies
├── .gitignore
└── README.md
```

## 🗃️ Dataset
- **Size:** 1,000 auto-insurance claims, 39 features, binary target `fraud_reported` (Y/N).
- **Class balance:** 24.7% fraud, 75.3% legitimate (imbalanced).
- **Source:** [mwitiderrick/insurancedata](https://github.com/mwitiderrick/insurancedata/blob/master/insurance_claims.csv)
  (also published on Kaggle and Mendeley Data).

## ⚙️ Methodology

```mermaid
flowchart LR
    A[Raw claims CSV] --> B[Clean data<br/>'?' → Unknown]
    B --> C[EDA<br/>fraud rate by segment]
    C --> D[Feature prep<br/>drop ID/date cols<br/>one-hot encode]
    D --> E[Stratified 75/25 split]
    E --> F[Class-weighted<br/>Random Forest]
    F --> G[Evaluate<br/>AUC · P/R · CV]
    G --> H[Feature importance]
```

1. **Clean** – treat `?` as an explicit `Unknown` category; drop stray empty columns.
2. **EDA** – compare fraud rates across severity, incident type and collision type.
3. **Feature preparation** – drop identifiers and dates (`policy_number`, `policy_bind_date`,
   `incident_date`, `insured_zip`, `incident_location`), then one-hot encode categoricals.
4. **Model** – `RandomForestClassifier(n_estimators=200, class_weight="balanced")` on a
   stratified 75/25 split (`random_state=42`) to handle class imbalance.
5. **Evaluate** – ROC-AUC, precision/recall on the fraud class, confusion matrix and
   5-fold stratified cross-validation.

## 📊 Visual Results

### Exploratory Data Analysis
![Fraud rate by severity and incident type](outputs/eda_fraud_rates.png)

### Model Performance
<p align="center">
  <img src="outputs/roc_curve.png" width="46%" alt="ROC curve">
  <img src="outputs/confusion_matrix.png" width="46%" alt="Confusion matrix">
</p>

### What Drives the Predictions?
![Top 15 feature importances](outputs/feature_importance.png)

## 🚀 How to Run

```bash
# 1. Clone
git clone https://github.com/harshpaswanpro/insurance-claims-fraud-detection.git
cd insurance-claims-fraud-detection

# 2. Create a virtual environment
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the pipeline
python fraud_detection.py
```
Charts and `metrics.json` are regenerated in `outputs/`.

## ⚠️ Limitations & Next Steps
- With only 1,000 rows, a single split is noisy (hold-out AUC ranges ~0.81–0.88 across random
  seeds), so the cross-validated score is the more reliable estimate.
- The dataset is a public teaching dataset; real-world fraud patterns and base rates will differ.
- **Next steps:** threshold tuning to trade precision for recall, gradient boosting (XGBoost/LightGBM),
  SHAP explanations, and cost-sensitive evaluation using claim amounts.

---
<p align="center">Built by <a href="https://github.com/harshpaswanpro">Harsh Paswan</a></p>
