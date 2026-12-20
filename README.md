[README.md](https://github.com/user-attachments/files/36613080/README.md)
# Insurance Claims Fraud Detection

End-to-end machine-learning workflow that flags potentially fraudulent auto-insurance claims.

**Stack:** Python, pandas, scikit-learn, Matplotlib

## Dataset
1,000 auto-insurance claims, 39 columns, 24.7% labelled fraud (`fraud_reported`).
Source: [mwitiderrick/insurancedata](https://github.com/mwitiderrick/insurancedata/blob/master/insurance_claims.csv)
(also on Kaggle / Mendeley Data). A copy is included in `data/`.

## Approach
1. **Clean** – treat `?` as an explicit `Unknown` category, drop stray empty columns.
2. **EDA** – fraud rate by severity, incident type and collision type.
3. **Feature prep** – drop identifier/date columns (`policy_number`, `policy_bind_date`, `incident_date`, `insured_zip`, `incident_location`), one-hot encode categoricals.
4. **Model** – class-weighted Random Forest (200 trees) on a stratified 75/25 split (`random_state=42`).
5. **Evaluate** – ROC-AUC, precision/recall on the fraud class, 5-fold CV AUC, feature importances.

## Results (reproducible with `python fraud_detection.py`)
| Metric | Value |
|---|---|
| ROC-AUC (hold-out) | 0.81 |
| Precision (fraud) | 61% |
| Recall (fraud) | 57% (35 of 62 test-set frauds caught) |
| 5-fold CV ROC-AUC | 0.85 ± 0.01 |

**EDA findings**
- *Major Damage* claims: **60.5%** fraud rate vs 6.7–12.9% for other severity levels.
- Collision claims: 27–29% fraud rate vs under 10% for parked-car and theft claims.
- Incident severity and claim amounts rank among the top predictors.

> Note: with only 1,000 rows a single split is noisy (AUC varies ~0.81–0.88 across random seeds), so the CV score is the more reliable estimate.

## Run it
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fraud_detection.py
```
Charts and `metrics.json` are written to `outputs/`.

## Next steps
Threshold tuning for recall, gradient boosting, SHAP explanations, cost-sensitive evaluation.
