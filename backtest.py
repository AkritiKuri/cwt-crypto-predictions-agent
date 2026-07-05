"""
Backtest: walks through historical bars, using only data available at
each point in time to predict the next bar's direction (no lookahead),
then compares against what actually happened. This is a simple but
honest way to measure Kronos's directional accuracy on real market data.
"""
import pandas as pd
from agents.data_fetcher import fetch_bars
from agents.predictor import predict_next_move
from config import KRONOS_MAX_CONTEXT


def run_backtest(asset="BTC", interval="5m", total_bars=550, lookback=100, step=10):
    """
    total_bars: how much history to pull in total
    lookback: how many bars of context Kronos sees before each prediction
              (kept small relative to KRONOS_MAX_CONTEXT for speed)
    step: how many bars to skip between each backtest point (skipping
          speeds this up significantly since each prediction re-runs
          the full model)
    """
    bars = fetch_bars(asset, interval=interval, limit=total_bars)
    results = []

    for i in range(lookback, len(bars) - 1, step):
        context = bars.iloc[i - lookback:i].reset_index(drop=True)
        actual_next_close = bars.iloc[i]["close"]
        last_close = context["close"].iloc[-1]

        pred = predict_next_move(context, pred_len=1)
        predicted_up = pred["predicted_close"] > last_close
        actual_up = actual_next_close > last_close

        results.append({
            "index": i,
            "last_close": last_close,
            "predicted_close": pred["predicted_close"],
            "actual_close": actual_next_close,
            "predicted_direction": "up" if predicted_up else "down",
            "actual_direction": "up" if actual_up else "down",
            "correct": predicted_up == actual_up,
        })
        print(f"[{i}] predicted={'up' if predicted_up else 'down'} "
              f"actual={'up' if actual_up else 'down'} "
              f"{'✓' if predicted_up == actual_up else '✗'}")

    df = pd.DataFrame(results)
    accuracy = df["correct"].mean() if len(df) else 0
    print(f"\n{asset} backtest: {df['correct'].sum()}/{len(df)} correct "
          f"({accuracy*100:.1f}% directional accuracy)")
    return df


if __name__ == "__main__":
    df = run_backtest(asset="BTC", interval="5m", total_bars=550, lookback=100, step=10)
    df.to_csv("backtest_results.csv", index=False)
    print("\nSaved detailed results to backtest_results.csv")