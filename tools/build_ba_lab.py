"""Build portfolio/data/ba_lab.json for the British Airways model lab.

Repeats Model_Evaluation.ipynb from the BA-Data-Science-Simulation repo step by
step (same encoding, same 80/20 split, same seed, same Random Forest), then
saves what the page needs: the confusion matrix at every threshold, the ROC
curve, and the top features. Also turns the Task 1 lounge output into a lookup.

    python tools/build_ba_lab.py
"""
import json
from pathlib import Path

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import confusion_matrix, roc_auc_score, roc_curve
from sklearn.model_selection import train_test_split

from fetch import fetch

REPO = "BA-Data-Science-Simulation"
BASE = "Data_Science_Job_Simulation"
OUT = Path(__file__).resolve().parent.parent / "portfolio" / "data"


def model_lab():
    df = pd.read_csv(fetch(REPO, f"{BASE}/Task_2_Predictive_Modeling/customer_booking.csv"),
                     encoding="ISO-8859-1")
    df["flight_day"] = df["flight_day"].map(
        {"Mon": 1, "Tue": 2, "Wed": 3, "Thu": 4, "Fri": 5, "Sat": 6, "Sun": 7})
    y = df["booking_complete"]
    X = pd.get_dummies(df.drop("booking_complete", axis=1), drop_first=False)
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    rf = RandomForestClassifier(random_state=42, n_jobs=-1)
    rf.fit(X_train, y_train)
    proba = rf.predict_proba(X_test)[:, 1]

    # Sanity check against the notebook's printed confusion matrix at 0.5.
    tn, fp, fn, tp = confusion_matrix(y_test, rf.predict(X_test)).ravel()
    print("at default threshold:", [[tn, fp], [fn, tp]], "(notebook: [[8323, 197], [1267, 213]])")

    thresholds = []
    for i in range(101):
        t = i / 100
        pred = proba > t  # strict, like predict(): a 0.5 tie counts as "no"
        tp = int(((pred == 1) & (y_test == 1)).sum())
        fp = int(((pred == 1) & (y_test == 0)).sum())
        fn = int(((pred == 0) & (y_test == 1)).sum())
        tn = int(((pred == 0) & (y_test == 0)).sum())
        thresholds.append({"t": t, "tp": tp, "fp": fp, "fn": fn, "tn": tn})

    fpr, tpr, _ = roc_curve(y_test, proba)
    # Thin the curve to ~120 points; plenty for a 300px chart.
    step = max(1, len(fpr) // 120)
    roc = [[round(float(a), 4), round(float(b), 4)] for a, b in zip(fpr[::step], tpr[::step])]
    roc.append([1.0, 1.0])

    imp = (pd.Series(rf.feature_importances_, index=X.columns)
           .sort_values(ascending=False).head(10))
    return {
        "test_size": int(len(y_test)),
        "positives": int(y_test.sum()),
        "auc": round(float(roc_auc_score(y_test, proba)), 4),
        "thresholds": thresholds,
        "roc": roc,
        "importance": [[name, round(float(v), 4)] for name, v in imp.items()],
    }


def lounges():
    df = pd.read_csv(fetch(REPO, f"{BASE}/Task_1_Eligibility_Lookup/ba_lounge_demand_by_group.csv"))
    rows = []
    for r in df.itertuples():
        total = r.Total_Passengers
        rows.append({
            "region": r.Region, "route": r.Route_Type, "time": r.Time_Period,
            "passengers": int(total),
            "concorde": round(r.Concorde_Users / total, 4),
            "first": round(r.First_Users / total, 4),
            "club": round(r.Club_Users / total, 4),
        })
    return rows


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    data = {"model": model_lab(), "lounges": lounges()}
    path = OUT / "ba_lab.json"
    path.write_text(json.dumps(data, separators=(",", ":")))
    print("wrote", path, path.stat().st_size, "bytes")
