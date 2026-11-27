"""Live Fiat & Crypto currency conversion using Frankfurter (ECB) and CoinGecko."""

import re
import httpx

CRYPTO_IDS = {
    "BTC": "bitcoin",
    "ETH": "ethereum",
    "SOL": "solana",
    "TON": "the-open-network",
    "USDT": "tether",
    "USDC": "usd-coin",
    "BNB": "binancecoin",
    "XRP": "ripple",
    "DOGE": "dogecoin",
    "LTC": "litecoin",
    "ADA": "cardano",
    "TRX": "tron",
    "NOT": "notcoin",
}


def parse_rate_query(query: str) -> tuple[float, str, str]:
    """Parse expressions like '100 usd eur', '0.5 btc to usd', or 'btc usd'."""
    tokens = re.findall(r"[-+]?[A-Za-z0-9.]+", query.strip())
    filtered = [tok for tok in tokens if tok.lower() not in {"to", "in", "into"}]
    if len(filtered) == 2:
        amount = 1.0
        src, dst = filtered[0].upper(), filtered[1].upper()
    elif len(filtered) >= 3:
        try:
            amount = float(filtered[0])
        except ValueError as exc:
            raise ValueError("Invalid amount. Example: `100 usd eur` or `0.5 btc usd`.") from exc
        src, dst = filtered[1].upper(), filtered[2].upper()
    else:
        raise ValueError("Format: `<amount> <from> <to>` (e.g. `100 usd eur` or `0.5 btc usd`).")

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")
    return amount, src, dst


async def _crypto_usd_price(client: httpx.AsyncClient, sym: str) -> float:
    coin_id = CRYPTO_IDS[sym]
    resp = await client.get(
        "https://api.coingecko.com/api/v3/simple/price",
        params={"ids": coin_id, "vs_currencies": "usd"},
    )
    resp.raise_for_status()
    data = resp.json()
    price = data.get(coin_id, {}).get("usd")
    if price is None:
        raise ValueError(f"Price unavailable for {sym}.")
    return float(price)


async def _fiat_convert(client: httpx.AsyncClient, amount: float, src: str, dst: str) -> float:
    if src == dst:
        return amount
    resp = await client.get(
        "https://api.frankfurter.app/latest",
        params={"amount": amount, "from": src, "to": dst},
    )
    if resp.status_code != 200:
        raise ValueError(f"Unsupported currency pair: {src} -> {dst}.")
    rates = resp.json().get("rates", {})
    if dst not in rates:
        raise ValueError(f"Unsupported target currency: {dst}.")
    return float(rates[dst])


async def convert_currency(query: str) -> dict:
    """Convert between fiat currencies and/or supported cryptocurrencies."""
    amount, src, dst = parse_rate_query(query)
    if src == dst:
        return {"amount": amount, "from": src, "to": dst, "result": amount}

    async with httpx.AsyncClient(timeout=10.0) as client:
        src_is_crypto = src in CRYPTO_IDS
        dst_is_crypto = dst in CRYPTO_IDS

        if not src_is_crypto and not dst_is_crypto:
            converted = await _fiat_convert(client, amount, src, dst)
        elif src_is_crypto and not dst_is_crypto:
            usd_val = amount * await _crypto_usd_price(client, src)
            converted = usd_val if dst == "USD" else await _fiat_convert(client, usd_val, "USD", dst)
        elif not src_is_crypto and dst_is_crypto:
            usd_val = amount if src == "USD" else await _fiat_convert(client, amount, src, "USD")
            dst_usd = await _crypto_usd_price(client, dst)
            converted = usd_val / dst_usd
        else:
            src_usd = await _crypto_usd_price(client, src)
            dst_usd = await _crypto_usd_price(client, dst)
            converted = (amount * src_usd) / dst_usd

    return {"amount": amount, "from": src, "to": dst, "result": converted}
