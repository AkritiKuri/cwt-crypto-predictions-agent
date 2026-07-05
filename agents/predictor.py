"""
Agent 3: Predictor
Uses Kronos (pretrained foundation model for candlestick data) to predict
the next bar's direction (up/down) given recent OHLCV history.
"""
import sys
import os
import pandas as pd

# make the cloned Kronos repo importable
sys.path.append(os.path.join(os.path.dirname(__file__), "..", "kronos_lib"))
from model import Kronos, KronosTokenizer, KronosPredictor

from config import KRONOS_MODEL, KRONOS_TOKENIZER, KRONOS_MAX_CONTEXT

_tokenizer = None
_model = None
_predictor = None


def _load_kronos():
    """Lazy-load Kronos once (downloads weights from Hugging Face on first call)."""
    global _tokenizer, _model, _predictor
    if _predictor is None:
        _tokenizer = KronosTokenizer.from_pretrained(KRONOS_TOKENIZER)
        _model = Kronos.from_pretrained(KRONOS_MODEL)
        _predictor = KronosPredictor(_model, _tokenizer, max_context=KRONOS_MAX_CONTEXT)
    return _predictor


def predict_next_move(bars_df, pred_len=1):
    """
    bars_df: DataFrame with columns open, high, low, close, volume, open_time
    Returns: dict with predicted direction ('up'/'down'), predicted close, and last known close
    """
    predictor = _load_kronos()

    lookback = min(len(bars_df), KRONOS_MAX_CONTEXT)
    df = bars_df.tail(lookback).reset_index(drop=True)

    x_df = df[["open", "high", "low", "close", "volume"]]
    x_timestamp = df["open_time"]

    # build future timestamps at the same bar interval as the input
    interval = df["open_time"].iloc[1] - df["open_time"].iloc[0]
    last_time = df["open_time"].iloc[-1]
    y_timestamp = pd.Series([last_time + interval * (i + 1) for i in range(pred_len)])

    pred_df = predictor.predict(
        df=x_df,
        x_timestamp=x_timestamp,
        y_timestamp=y_timestamp,
        pred_len=pred_len,
        T=1.0,
        top_p=0.9,
        sample_count=1,
    )

    last_close = df["close"].iloc[-1]
    predicted_close = pred_df["close"].iloc[-1]
    direction = "up" if predicted_close > last_close else "down"

    return {
        "direction": direction,
        "last_close": last_close,
        "predicted_close": predicted_close,
        "pred_df": pred_df,
    }


if __name__ == "__main__":
    from agents.data_fetcher import fetch_bars
    bars = fetch_bars("BTC", interval="5m", limit=500)
    result = predict_next_move(bars, pred_len=1)
    print(f"Last close: {result['last_close']}")
    print(f"Predicted close: {result['predicted_close']}")
    print(f"Direction: {result['direction']}")