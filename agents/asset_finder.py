"""
Agent 1: Asset Finder
Searches Polymarket (via Apify actor - direct API is geo-blocked in some
regions, so we run the query on Apify's servers instead) and Kalshi
(direct - public API works fine) for BTC/ETH prediction markets.
"""
import requests
from apify_client import ApifyClient
from config import APIFY_API_TOKEN, POLYMARKET_ACTOR_ID

KALSHI_URL = "https://external-api.kalshi.com/trade-api/v2/markets"

apify_client = ApifyClient(APIFY_API_TOKEN)

def find_polymarket_crypto_markets(keyword="bitcoin", limit=20):
    """Query Polymarket data via an Apify actor (avoids direct geo-blocking)."""
    run_input = {
        "searchQueries": [keyword],
        "maxItemsPerSource": 500,
        "maxItemsTotal": limit,
        "dedupe": False,  # snapshot every run - avoids empty results during testing
    }
    run = apify_client.actor(POLYMARKET_ACTOR_ID).call(run_input=run_input)
    items = list(apify_client.dataset(run.default_dataset_id).iterate_items())
    return items

def find_kalshi_crypto_markets(series_ticker=None, limit=20):
    """Query Kalshi via Apify's generic Cheerio Scraper (Kalshi is also
    geo-blocked from some regions, same issue as Polymarket)."""
    params = f"?limit={limit}&status=open"
    if series_ticker:
        params += f"&series_ticker={series_ticker}"
    target_url = KALSHI_URL + params

    run_input = {
        "startUrls": [{"url": target_url}],
        "pageFunction": """async function pageFunction(context) {
            const { body } = context;
            try {
                return JSON.parse(body);
            } catch (e) {
                return { error: 'parse_failed', raw: body.slice(0, 500) };
            }
        }""",
    }
    run = apify_client.actor("apify/cheerio-scraper").call(run_input=run_input)
    items = list(apify_client.dataset(run.default_dataset_id).iterate_items())
    if items and "markets" in items[0]:
        return items[0]["markets"]
    return items

def find_all_crypto_prediction_markets():
    results = {"polymarket": {}, "kalshi": {}}
    for asset, keyword in [("BTC", "bitcoin"), ("ETH", "ethereum")]:
        results["polymarket"][asset] = find_polymarket_crypto_markets(keyword)
    for asset, ticker in [("BTC", "KXBTC"), ("ETH", "KXETH")]:
        results["kalshi"][asset] = find_kalshi_crypto_markets(series_ticker=ticker)
    return results


if __name__ == "__main__":
    data = find_all_crypto_prediction_markets()
    for platform, assets in data.items():
        for asset, markets in assets.items():
            print(f"{platform} / {asset}: {len(markets)} markets found")
            if markets:
                print("  Example:", markets[0])