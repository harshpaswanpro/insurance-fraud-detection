import json
import checks


def test_rule_counts_match_the_file():
    df, out = checks.load(), json.load(open("outputs/checks.json"))
    major = df["incident_severity"] == "Major Damage"
    assert (len(df), df.fraud.sum(), major.sum(), df.fraud[major].sum()) == (out["claims"], out["fraud"], out["checks"], out["major"])


def test_every_claim_in_the_game_is_real():
    df, game = checks.load(), json.load(open("web/data.json"))["claims"]
    for c in game:
        m = df[(df.total_claim_amount == c["sum"]) & (df.months_as_customer == c["months"]) & (df.incident_severity == c["sev"])]
        assert (m.fraud == c["fraud"]).any()


def test_hobby_carries_the_model():
    out = json.load(open("outputs/checks.json"))
    assert out["model_no_hobby"] < out["major"] < out["model"]
