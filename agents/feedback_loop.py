"""
Agent 5: Feedback Loop
Logs every prediction made, and later reconciles it against the actual
outcome once the bar closes - this is the mechanism that lets the system
track its own accuracy over time and (eventually) adjust confidence.
"""
import csv
import os
from datetime import datetime, timezone

LOG_PATH = os.path.join(os.path.dirname(__file__), "..", "predictions_log.csv")

FIELDS = ["timestamp", "asset", "direction", "last_close", "predicted_close",
          "bet_size", "actual_close", "correct"]


def log_prediction(asset, prediction_result, bet_result):
    """Append a new prediction to the log, actual_close/correct left blank
    until reconcile_outcome() fills them in later."""
    file_exists = os.path.isfile(LOG_PATH)
    with open(LOG_PATH, mode="a", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "asset": asset,
            "direction": prediction_result["direction"],
            "last_close": prediction_result["last_close"],
            "predicted_close": prediction_result["predicted_close"],
            "bet_size": bet_result["bet_size"],
            "actual_close": "",
            "correct": "",
        })


def reconcile_outcome(actual_close_by_row_index):
    """
    Fills in actual_close/correct for rows that don't have them yet.
    actual_close_by_row_index: dict {row_index: actual_close_value}
    In a real deployment this would run on a timer, fetching the true
    close price once each predicted bar has actually finished.
    """
    if not os.path.isfile(LOG_PATH):
        return
    with open(LOG_PATH, newline="") as f:
        rows = list(csv.DictReader(f))

    for idx, actual_close in actual_close_by_row_index.items():
        row = rows[idx]
        row["actual_close"] = actual_close
        predicted_up = float(row["predicted_close"]) > float(row["last_close"])
        actually_up = float(actual_close) > float(row["last_close"])
        row["correct"] = str(predicted_up == actually_up)

    with open(LOG_PATH, mode="w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)


def accuracy_summary():
    """Prints overall prediction accuracy from completed (reconciled) rows."""
    if not os.path.isfile(LOG_PATH):
        print("No predictions logged yet.")
        return
    with open(LOG_PATH, newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["correct"] != ""]
    if not rows:
        print("No reconciled predictions yet.")
        return
    correct = sum(1 for r in rows if r["correct"] == "True")
    print(f"Accuracy: {correct}/{len(rows)} ({100*correct/len(rows):.1f}%)")


if __name__ == "__main__":
    from agents.predictor import predict_next_move
    from agents.risk_manager import prediction_to_bet
    from agents.data_fetcher import fetch_bars

    bars = fetch_bars("BTC", interval="5m", limit=500)
    pred = predict_next_move(bars, pred_len=1)
    bet = prediction_to_bet(pred["direction"], confidence=0.65, market_yes_price=0.50)

    log_prediction("BTC", pred, bet)
    print("Logged prediction:", pred["direction"], pred["predicted_close"])
    accuracy_summary()