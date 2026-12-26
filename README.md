# Which dent lies?

1,000 car insurance claims, 247 of them marked as fraud. An investigator has time for 276 visits. Which claims get one?

**Short answer: visit every claim with major damage. That finds 167 of 247 frauds. Machine learning finds 175, but only because it learned a quirk of this file. Without that clue it finds 145.**

**[▶ Check ten claims](https://harshpaswanpro.github.io/insurance-fraud-detection/)** · **[See all my projects](https://harshpaswanpro.github.io/)**

[![A dented car on a lift in a garage at night](assets/garage.jpg)](https://harshpaswanpro.github.io/insurance-fraud-detection/)

Ten real claims roll into a garage. You see the damage, the amount, the hour and the witnesses. Pay, or investigate?

## What I found

| Who gets the 276 visits | Frauds found, of 247 |
|---|---|
| Claims picked with closed eyes | about 68 |
| The biggest claims | 83 |
| **Every claim with major damage** | **167** |
| Random forest, all fields | 175 |
| Random forest, without the hobby field | 145 |

- **Claim size is a poor guide.** It hardly beats luck.
- **One field does most of the work.** 60.5% of claims with major damage are marked as fraud, against 7% to 13% of the rest.
- **The model leaned on hobbies.** 38 of 46 claimants who play chess are marked as fraud. That is a quirk of the file, not of chess players, so I would use the rule.
- **The usual scores hide this.** The forest has a ROC AUC of 0.85 in five folds, which looks good on its own.

## How it is built

| Path | What it does |
|---|---|
| `checks.py` | Compares each way of choosing with the same number of visits, and picks the claims for the game |
| `fraud_detection.py` | The first version: cleaning, charts, random forest, ROC curve |
| `tests/` | Checks the numbers above and that every claim in the game is a real row |
| `web/` | The 3D garage, written with three.js. The car and its dents are made in code |

```
pip install -r requirements.txt pytest
python checks.py && pytest -q
npm install && npm run build
```

Every claim is scored by a model that has not seen it (five folds).

## Be careful

- This is a small practice dataset from Kaggle and its source is not documented. The strength of the damage rule may not hold for a real insurer.
- In the game half of the claims are fraud. In the file it is one in four.
- "Marked as fraud" is a label in the file. Nobody can check it here.

By Harsh Paswan.
