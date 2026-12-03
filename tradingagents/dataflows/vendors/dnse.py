"""DNSE (Entrade) public price feeds: daily OHLCV and the latest matched price.

- Chart API ``/chart-api/v2/ohlcs/{stock|index}``: daily bars between two epoch
  seconds. Stock prices come in thousands of VND (57.1 = 57.100đ) and are
  scaled to VND here; index points keep their decimals. Prices are already
  adjusted for dividends and bonus issues by DNSE. HNX and UPCoM composite
  indices are the symbols ``HNX`` / ``UPCOM``.
- Price API (GraphQL): the last matched price of today's session, stocks only;
  and every matched tick of a session (``fetch_ticks``): price, quantity in
  KRX units of 10 shares (checked live 26/11/2026: FPT's ticks sum to the day's
  matched volume once multiplied by 10), the side that hit the book (1 the
  buyer, 2 the seller, 0 an ATO/ATC match) and the time (UTC).

The chart feed returns today's forming bar during the session; dropping it is
the loader's job, which knows the run date.
"""

from __future__ import annotations

import re
import time
from datetime import datetime, timedelta

import pandas as pd

from tradingagents.dataflows.errors import NoMarketDataError
from tradingagents.dataflows.vendors import http
from tradingagents.market import vn_rules

OHLC_BASE = "https://services.entrade.com.vn/chart-api/v2/ohlcs"
TICK_API = "https://api.dnse.com.vn/price-api/query"
PRICE_SCALE = 1000
VENDOR = "DNSE"


def _epoch(day: str, *, end: bool = False) -> int:
    dt = datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=vn_rules.VN_TZ)
    if end:
        dt += timedelta(days=1)
    return int(dt.timestamp())


def fetch_ohlcv(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """Daily bars ``[start_date, end_date]`` as Date/Open/High/Low/Close/Volume in VND.

    Raises NoMarketDataError when DNSE knows no such symbol or has no bar in the
    window, VendorUnavailableError when the request itself fails.
    """
    is_index = vn_rules.is_index(symbol)
    code = vn_rules.INDEX_ALIASES.get(symbol, symbol)
    response = http.request(
        "GET",
        f"{OHLC_BASE}/{'index' if is_index else 'stock'}",
        vendor=VENDOR,
        params={
            "from": _epoch(start_date),
            "to": _epoch(end_date, end=True),
            "symbol": code,
            "resolution": "1D",
        },
        passthrough=(400, 404),
    )
    if response.status_code in (400, 404):
        raise NoMarketDataError(symbol, code, "DNSE does not know this symbol")
    try:
        data = response.json()
    except ValueError:
        data = None
    if not isinstance(data, dict) or not data.get("t"):
        raise NoMarketDataError(symbol, code, f"DNSE has no bars between {start_date} and {end_date}")
    return bars_to_frame(data, scale=1 if is_index else PRICE_SCALE, index=is_index)


def bars_to_frame(data: dict, *, scale: float, index: bool) -> pd.DataFrame:
    """DNSE's column arrays (t/o/h/l/c/v) as a clean, date-sorted frame.

    A bar that fails to parse or has no positive close is dropped alone; a
    missing high/low/open falls back to the close.
    """
    t, o, h, lo, c, v = (data.get(k) or [] for k in ("t", "o", "h", "l", "c", "v"))
    rows = []
    for i, ts in enumerate(t):
        try:
            close = float(c[i])
            if not close > 0:
                continue
            open_ = float(o[i]) if i < len(o) and o[i] else close
            high = float(h[i]) if i < len(h) and h[i] else close
            low = float(lo[i]) if i < len(lo) and lo[i] else close
            volume = float(v[i]) if i < len(v) and v[i] else 0.0
            day = datetime.fromtimestamp(int(ts), tz=vn_rules.VN_TZ).strftime("%Y-%m-%d")
        except (IndexError, TypeError, ValueError):
            continue
        rows.append((day, open_ * scale, high * scale, low * scale, close * scale, volume))
    frame = pd.DataFrame(rows, columns=["Date", "Open", "High", "Low", "Close", "Volume"])
    if frame.empty:
        return frame
    frame = frame.drop_duplicates("Date", keep="last").sort_values("Date").reset_index(drop=True)
    prices = ["Open", "High", "Low", "Close"]
    frame[prices] = frame[prices].round(2 if index else 0)
    return frame


def minute_rows(data: dict, *, scale: float, index: bool) -> list[dict]:
    """Column arrays (t/o/h/l/c/v, epoch seconds) of one-minute bars as ``[{time (VN), open, high, low,
    close, volume}]``, oldest first, one bar a minute; a bar without a positive close is dropped."""
    t, o, h, lo, c, v = (data.get(k) or [] for k in ("t", "o", "h", "l", "c", "v"))
    bars: dict[datetime, dict] = {}
    for i, ts in enumerate(t):
        try:
            close = float(c[i])
            if not close > 0:
                continue
            open_ = float(o[i]) if i < len(o) and o[i] else close
            high = float(h[i]) if i < len(h) and h[i] else close
            low = float(lo[i]) if i < len(lo) and lo[i] else close
            volume = float(v[i]) if i < len(v) and v[i] else 0.0
            at = datetime.fromtimestamp(int(ts), tz=vn_rules.VN_TZ)
        except (IndexError, TypeError, ValueError):
            continue
        digits = 2 if index else 0
        bars[at] = {"time": at, "open": round(open_ * scale, digits), "high": round(high * scale, digits),
                    "low": round(low * scale, digits), "close": round(close * scale, digits), "volume": volume}
    return [bars[k] for k in sorted(bars)]


FUTURES = re.compile(r"VN30F(?:1M|2M|1Q|2Q)")


def is_future(symbol: str) -> bool:
    """VN30 index futures by their rolling name (VN30F1M: the front month)."""
    return bool(FUTURES.fullmatch(str(symbol or "").upper()))


def fetch_minutes(symbol: str, start_date: str, end_date: str) -> list[dict]:
    """One-minute bars ``[start_date, end_date]`` (``minute_rows``), prices in VND (index points and
    futures points as they are). The session's ATO match is the 09:15 bar, its ATC the 14:45 bar; their
    volumes add up to the day's matched volume (checked live 03/12/2026). The 15/30/60-minute feeds of
    the same API miss the forming bar or the volumes: callers group these. VN30F1M (``is_future``) from
    the derivative feed. NoMarketDataError when there is none."""
    future = is_future(symbol)
    is_index = vn_rules.is_index(symbol)
    code = symbol.upper() if future else vn_rules.INDEX_ALIASES.get(symbol, symbol)
    data = http.get_json(
        f"{OHLC_BASE}/{'derivative' if future else 'index' if is_index else 'stock'}",
        vendor=VENDOR,
        # up to now rather than midnight: the index feed answered a fixed "to midnight" with a stale,
        # cut series (03/12/2026: 8 bars, then none, while "to now" had the whole morning)
        params={"from": _epoch(start_date), "to": min(_epoch(end_date, end=True), int(time.time()) + 60),
                "symbol": code, "resolution": "1"},
        timeout=10.0,
        retries=0,
    )
    points = is_index or future
    rows = minute_rows(data if isinstance(data, dict) else {}, scale=1 if points else PRICE_SCALE, index=points)
    if not rows:
        raise NoMarketDataError(symbol, code, f"DNSE has no minute bars between {start_date} and {end_date}")
    return rows


def fetch_last_match(symbol: str, day: str) -> float | None:
    """Last matched price (VND) of a stock in the session of ``day``, if any."""
    if vn_rules.is_index(symbol):
        return None
    query = (
        "query GetKrxTicksBySymbols {GetKrxTicksBySymbols("
        f'symbols: "{symbol}", date: "{day}", limit: 1, board: 2) {{ticks {{matchPrice}}}}}}'
    )
    data = http.post_json(
        TICK_API,
        vendor=VENDOR,
        json={"operationName": "GetKrxTicksBySymbols", "query": query},
        timeout=8.0,
        retries=0,
    )
    try:
        ticks = data["data"]["GetKrxTicksBySymbols"]["ticks"]
        price = float(ticks[0]["matchPrice"])
    except (KeyError, IndexError, TypeError, ValueError):
        return None
    return round(price * PRICE_SCALE) if price > 0 else None


TICK_UNIT = 10               # a KRX tick's matchQtty is in units of 10 shares
TICK_LIMIT = 300_000         # a liquid stock has ~15.000 ticks a session


def fetch_ticks(symbol: str, day: str, limit: int = TICK_LIMIT) -> list[dict]:
    """Every matched tick of a stock in the session of ``day``, oldest first: ``{time (HH:MM:SS.mmm,
    Vietnam), price (VND), shares, side (1 buyer-initiated, 2 seller-initiated, 0 ATO/ATC)}``. [] when
    the session has no tick (a holiday, an index, a code DNSE does not know)."""
    if vn_rules.is_index(symbol):
        return []
    query = (
        "query GetKrxTicksBySymbols {GetKrxTicksBySymbols("
        f'symbols: "{symbol}", date: "{day}", limit: {int(limit)}, board: 2) '
        "{ticks {matchPrice matchQtty side sendingTime}}}"
    )
    data = http.post_json(
        TICK_API, vendor=VENDOR,
        json={"operationName": "GetKrxTicksBySymbols", "query": query}, timeout=30.0, retries=1,
    )
    try:
        ticks = data["data"]["GetKrxTicksBySymbols"]["ticks"] or []
    except (KeyError, TypeError):
        return []
    out = []
    for tick in ticks:
        try:
            price = float(tick["matchPrice"])
            qty = float(tick["matchQtty"])
            when = str(tick.get("sendingTime") or "")
            sent = datetime.fromisoformat(when.replace("Z", "+00:00")).astimezone(vn_rules.VN_TZ)
        except (KeyError, TypeError, ValueError):
            continue
        if price <= 0 or qty <= 0:
            continue
        out.append({"time": sent.strftime("%H:%M:%S.") + f"{sent.microsecond // 1000:03d}",
                    "price": round(price * PRICE_SCALE), "shares": qty * TICK_UNIT,
                    "side": int(tick.get("side") or 0)})
    out.reverse()                                   # DNSE sends the newest first
    return out
