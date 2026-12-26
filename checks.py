"""What does the model add over a simple rule? Same number of checks for each. Writes outputs/checks.json and web/data.json."""
import json
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict

ROWS = ["policy_number", "policy_bind_date", "incident_date", "insured_zip", "incident_location", "fraud"]


def load():
    df = pd.read_csv("data/insurance_claims.csv")
    df = df.loc[:, ~df.columns.str.startswith("_c")]
    df["fraud"] = (df["fraud_reported"] == "Y").astype(int)
    return df.drop(columns="fraud_reported").replace("?", "Unknown").fillna("Unknown")


def score(df, without=()):
    """Every claim is scored by a model that has not seen it (five folds)."""
    x = pd.get_dummies(df.drop(columns=ROWS + list(without)), drop_first=True)
    model = RandomForestClassifier(n_estimators=200, class_weight="balanced", random_state=42, n_jobs=-1)
    return cross_val_predict(model, x, df["fraud"], cv=StratifiedKFold(5, shuffle=True, random_state=42), method="predict_proba")[:, 1]


def main():
    df = load()
    df["p"], df["p0"] = score(df), None
    df["p0"] = score(df.drop(columns=["p", "p0"]), ["insured_hobbies"])
    major = df["incident_severity"] == "Major Damage"
    n, top = int(major.sum()), lambda c: int(df.nlargest(n_, c)["fraud"].sum())
    n_ = n
    chess = df["insured_hobbies"] == "chess"
    out = {"claims": len(df), "fraud": int(df.fraud.sum()), "checks": n, "by_size": top("total_claim_amount"),
           "major": int(df.fraud[major].sum()), "model": top("p"), "model_no_hobby": top("p0"),
           "chess": int(chess.sum()), "chess_fraud": int(df.fraud[chess].sum()), "luck": round(n * df.fraud.mean())}
    json.dump(out, open("outputs/checks.json", "w"), indent=1)
    limit = df.nlargest(n, "p")["p"].min()
    pick = lambda q, k, s: df[q].sample(k, random_state=s)
    sev, f = df["incident_severity"], df["fraud"] == 1
    game = pd.concat([pick(f & major, 9, 1), pick(f & ~major, 6, 2), pick(~f & major, 5, 3), pick(~f & (sev == "Total Loss"), 4, 4),
                      pick(~f & (sev == "Minor Damage"), 4, 5), pick(~f & (df.incident_type == "Vehicle Theft"), 2, 6)])
    rows = [dict(type=r.incident_type, hit=r.collision_type, sev=r.incident_severity, sum=int(r.total_claim_amount), hour=int(r.incident_hour_of_the_day),
                 wit=int(r.witnesses), rep=r.police_report_available, car=f"{r.auto_make} {r.auto_model}", year=int(r.auto_year), months=int(r.months_as_customer),
                 hobby=r.insured_hobbies, fraud=int(r.fraud), model=int(r.p >= limit)) for r in game.itertuples()]
    json.dump({"facts": out, "claims": rows}, open("web/data.json", "w"))
    print(out)


if __name__ == "__main__":
    main()
