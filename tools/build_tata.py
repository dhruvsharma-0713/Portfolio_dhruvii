"""Build portfolio/data/tata.json for the Tata iQ credit-risk explorer.

Reads Delinquency_Dataset.xlsx from the Micro_Internship_at_TATA-IQ repo and
works out the delinquency rate for each group of every feature worth looking
at. The model scores are copied from the printed outputs of
Task_2_Model_Training/01_Model_Selection.ipynb, not re-run.

    python tools/build_tata.py
"""
import json
from pathlib import Path

import pandas as pd

from fetch import fetch

OUT = Path(__file__).resolve().parent.parent / "portfolio" / "data" / "tata.json"

# From the notebook's test-set output (100 rows, 16 delinquent).
MODELS = [
    {"name": "Logistic Regression", "auc": 0.460, "recall": 0.31, "precision": 0.14},
    {"name": "Decision Tree", "auc": 0.509, "recall": 0.38, "precision": 0.14},
    {"name": "Random Forest (tuned)", "auc": 0.502, "recall": 0.06, "precision": 0.50},
]


def rates(df, column, order=None):
    g = df.groupby(column, observed=True)["Delinquent_Account"].agg(["mean", "count"])
    if order:
        g = g.reindex([o for o in order if o in g.index])
    return [{"group": str(k), "rate": round(float(r["mean"]), 4), "n": int(r["count"])}
            for k, r in g.iterrows()]


def main():
    df = pd.read_excel(fetch("Micro_Internship_at_TATA-IQ", "Task_1_EDA/Delinquency_Dataset.xlsx"))

    # Same clean-up as the EDA notebook: one spelling per employment status.
    df["Employment_Status"] = (df["Employment_Status"].str.strip()
                               .replace({"EMP": "Employed", "employed": "Employed", "retired": "Retired"}))
    df["Missed payments"] = df["Missed_Payments"].clip(upper=6).astype(str).replace({"6": "6+"})
    df["Credit utilisation"] = pd.cut(df["Credit_Utilization"], [0, .2, .4, .6, .8, 1.01],
                                      labels=["0–0.2", "0.2–0.4", "0.4–0.6", "0.6–0.8", "0.8–1"],
                                      include_lowest=True)
    df["Credit score"] = pd.cut(df["Credit_Score"], [0, 450, 550, 650, 750, 900],
                                labels=["< 450", "450–549", "550–649", "650–749", "750+"])
    df["Age"] = pd.cut(df["Age"], [17, 29, 39, 49, 59, 120], labels=["18–29", "30–39", "40–49", "50–59", "60+"])

    features = {
        "Missed payments": rates(df, "Missed payments", ["0", "1", "2", "3", "4", "5", "6+"]),
        "Credit utilisation": rates(df, "Credit utilisation"),
        "Credit score": rates(df, "Credit score"),
        "Employment status": rates(df, "Employment_Status"),
        "Card type": rates(df, "Credit_Card_Type"),
        "Age": rates(df, "Age"),
        "Location": rates(df, "Location"),
    }
    data = {
        "rows": int(len(df)),
        "delinquent": int(df["Delinquent_Account"].sum()),
        "base_rate": round(float(df["Delinquent_Account"].mean()), 4),
        "missing": {c: int(n) for c, n in df[["Income", "Credit_Score", "Loan_Balance"]].isna().sum().items()},
        "features": features,
        "models": MODELS,
        "test_rows": 100,
        "test_delinquent": 16,
    }
    OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("wrote", OUT, OUT.stat().st_size, "bytes")
    print("employment groups:", [g["group"] for g in features["Employment status"]])
    print("base rate:", data["base_rate"], "missing:", data["missing"])


if __name__ == "__main__":
    main()
