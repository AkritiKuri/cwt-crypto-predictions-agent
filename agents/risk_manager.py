"""
Agent 4: Risk Manager
Uses the Kelly criterion to size a position given a predicted probability
of winning and the market's payout odds (from Polymarket/Kalshi prices).
"""
from config import KELLY_FRACTION


def kelly_fraction(win_prob, payout_odds):
    """
    Standard Kelly formula: f* = (b*p - q) / b
    where b = payout odds (e.g. 1.0 for even money), p = win probability,
    q = 1 - p (loss probability).
    Returns the fraction of bankroll to bet (can be negative -> don't bet).
    """
    if not (0 < win_prob < 1):
        raise ValueError("win_prob must be between 0 and 1")
    q = 1 - win_prob
    f_star = (payout_odds * win_prob - q) / payout_odds
    return max(f_star, 0)  # never bet negative Kelly (means "don't bet")


def position_size(bankroll, win_prob, payout_odds, fraction=None):
    """
    Returns the dollar amount to bet, using half-Kelly (or configured
    fraction) as a hedge against model overconfidence - full Kelly is
    mathematically optimal only if win_prob is perfectly accurate, which
    a small forecasting model's estimate never is in practice.
    """
    fraction = fraction if fraction is not None else KELLY_FRACTION
    f_star = kelly_fraction(win_prob, payout_odds)
    bet_fraction = f_star * fraction
    return round(bankroll * bet_fraction, 2)


def prediction_to_bet(direction, confidence, market_yes_price, bankroll=1000):
    """
    Converts a Kronos direction prediction + confidence into a concrete
    bet size on a binary Yes/No prediction market.

    market_yes_price: current price of the "Yes" contract (0 to 1) -
    this represents the market's implied probability, and its inverse
    gives us payout odds if we buy the side matching our prediction.
    """
    if direction == "up":
        win_prob = confidence
        entry_price = market_yes_price
    else:
        win_prob = confidence
        entry_price = 1 - market_yes_price  # No contract price

    if entry_price <= 0 or entry_price >= 1:
        return {"bet_size": 0, "reason": "invalid market price, skipping"}

    payout_odds = (1 - entry_price) / entry_price  # binary market payout odds
    bet_size = position_size(bankroll, win_prob, payout_odds)

    return {
        "bet_size": bet_size,
        "win_prob": win_prob,
        "entry_price": entry_price,
        "payout_odds": round(payout_odds, 4),
    }


if __name__ == "__main__":
    # Example: Kronos predicted "up" with (illustrative) 65% confidence,
    # market currently prices "Yes" at 0.50 (even odds)
    result = prediction_to_bet(direction="up", confidence=0.65, market_yes_price=0.50, bankroll=1000)
    print(result)