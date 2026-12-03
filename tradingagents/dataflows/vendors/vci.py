"""Vietcap (VCI) public REST endpoints, called directly.

The vnstock library wraps these same endpoints; calling them directly avoids
its slow import, console banners and private package index. Endpoints (all
GET unless noted, no cookie or key):

- ``trading.vietcap.com.vn/api/chart/OHLCChart/gap-chart`` (POST): daily bars,
  prices in VND, adjusted for corporate actions. Fallback price source.
- ``trading.vietcap.com.vn/api/price/symbols/getAll``: every listed code with
  its board (HSX/HNX/UPCOM), name and ICB code.
- ``iq.vietcap.com.vn/.../v1/company/details?ticker=``: profile, sector,
  foreign ownership, live price.
- ``.../v1/company/{sym}/statistics-financial``: TTM ratios per quarter
  (pe, pb, roe, ...), oldest first.
- ``.../v1/company/{sym}/financial-statement?section=INCOME_STATEMENT|
  BALANCE_SHEET|CASH_FLOW``: statements by quarter and year, each row with the
  ``publicDate`` it was published - what makes point-in-time reads possible.
- ``.../v1/company/{sym}/financial-statement/metrics``: Vietnamese/English
  labels of every field code (isa*, bsa*, cfa*; banks use isb*/bsb*/cfb*).
- ``.../v1/events``: dividends, share issues, insider and major-holder deals,
  AGMs, each with a public date. ``.../v1/news``: company disclosures.

Verified against live responses on 13/10/2026.
"""

from __future__ import annotations

import threading
import time
from datetime import UTC, datetime

import pandas as pd

from tradingagents.dataflows.errors import NoMarketDataError
from tradingagents.dataflows.vendors import http
from tradingagents.market import vn_rules

VENDOR = "VCI"
TRADING_BASE = "https://trading.vietcap.com.vn/api"
IQ_BASE = "https://iq.vietcap.com.vn/api/iq-insight-service"
COMPANY_BASE = f"{IQ_BASE}/v1/company"
_HEADERS = {
    "Referer": "https://trading.vietcap.com.vn/",
    "Origin": "https://trading.vietcap.com.vn",
}
STATEMENT_SECTIONS = ("INCOME_STATEMENT", "BALANCE_SHEET", "CASH_FLOW")
# VCI's own codes for the indices it names differently from DNSE (checked live
# 15/10/2026: gap-chart has no bars for "HNX"/"UPCOM"/"HNXINDEX").
VCI_INDEX_CODES = {"HNX": "HNXIndex", "UPCOM": "HNXUpcomIndex"}

_CACHE_TTL = 30 * 60
_CACHE_MAX = 256
_cache: dict[tuple, tuple[float, object]] = {}
_cache_lock = threading.Lock()


def _cached(key: tuple, fetch, ttl: float = _CACHE_TTL):
    """Process-wide cache of parsed responses; only successful fetches are kept."""
    now = time.monotonic()
    with _cache_lock:
        hit = _cache.get(key)
        if hit and now - hit[0] < ttl:
            return hit[1]
    value = fetch()
    with _cache_lock:
        if len(_cache) >= _CACHE_MAX:
            oldest = min(_cache, key=lambda k: _cache[k][0])
            _cache.pop(oldest, None)
        _cache[key] = (now, value)
    return value


def clear_cache() -> None:
    with _cache_lock:
        _cache.clear()


def _get(url: str, **kwargs):
    return http.get_json(url, vendor=VENDOR, headers=_HEADERS, **kwargs)


def _data(payload, symbol: str, what: str):
    data = payload.get("data") if isinstance(payload, dict) else None
    if data is None:
        raise NoMarketDataError(symbol, symbol, f"VCI returned no {what}")
    return data


# ─── Prices ──────────────────────────────────────────────────────────────────


def fetch_ohlcv(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """Daily bars ``[start_date, end_date]`` as Date/Open/High/Low/Close/Volume in VND."""
    start = pd.Timestamp(start_date)
    end = pd.Timestamp(end_date)
    count_back = len(pd.bdate_range(start, end)) + 5
    to_epoch = int((end + pd.Timedelta(days=1)).tz_localize(vn_rules.VN_TZ).timestamp())
    code = vn_rules.INDEX_ALIASES.get(symbol, symbol)
    code = VCI_INDEX_CODES.get(code, code)
    payload = http.post_json(
        f"{TRADING_BASE}/chart/OHLCChart/gap-chart",
        vendor=VENDOR,
        headers=_HEADERS,
        json={"timeFrame": "ONE_DAY", "symbols": [code], "to": to_epoch, "countBack": count_back},
    )
    if isinstance(payload, dict):
        payload = payload.get("data")
    if not isinstance(payload, list) or not payload or not isinstance(payload[0], dict):
        raise NoMarketDataError(symbol, code, "VCI has no bars for this symbol")
    bars = payload[0]
    rows = []
    for i, ts in enumerate(bars.get("t") or []):
        try:
            close = float(bars["c"][i])
            if not close > 0:
                continue
            day = datetime.fromtimestamp(int(ts), tz=UTC).strftime("%Y-%m-%d")
            rows.append((
                day,
                float(bars["o"][i] or close),
                float(bars["h"][i] or close),
                float(bars["l"][i] or close),
                close,
                float(bars["v"][i] or 0),
            ))
        except (IndexError, KeyError, TypeError, ValueError):
            continue
    frame = pd.DataFrame(rows, columns=["Date", "Open", "High", "Low", "Close", "Volume"])
    frame = frame[(frame["Date"] >= start_date) & (frame["Date"] <= end_date)]
    if frame.empty:
        raise NoMarketDataError(symbol, code, f"VCI has no bars between {start_date} and {end_date}")
    frame = frame.drop_duplicates("Date", keep="last").sort_values("Date").reset_index(drop=True)
    prices = ["Open", "High", "Low", "Close"]
    frame[prices] = frame[prices].round(2 if vn_rules.is_index(symbol) else 0)
    return frame


def fetch_minutes(symbol: str, count: int) -> list[dict]:
    """The last ``count`` one-minute bars (gap-chart ``ONE_MINUTE``, up to now), oldest first, in the
    shape of ``dnse.minute_rows``: prices in VND, index points as they are. The fallback of DNSE's."""
    from tradingagents.dataflows.vendors import dnse

    code = vn_rules.INDEX_ALIASES.get(symbol, symbol)
    code = VCI_INDEX_CODES.get(code, code)
    payload = http.post_json(
        f"{TRADING_BASE}/chart/OHLCChart/gap-chart", vendor=VENDOR, headers=_HEADERS, timeout=15, retries=0,
        json={"timeFrame": "ONE_MINUTE", "symbols": [code], "to": int(time.time()) + 60, "countBack": int(count)},
    )
    if isinstance(payload, dict):
        payload = payload.get("data")
    if not isinstance(payload, list) or not payload or not isinstance(payload[0], dict):
        raise NoMarketDataError(symbol, code, "VCI has no minute bars for this symbol")
    rows = dnse.minute_rows(payload[0], scale=1, index=vn_rules.is_index(symbol) or dnse.is_future(symbol))
    if not rows:
        raise NoMarketDataError(symbol, code, "VCI has no minute bars for this symbol")
    return rows


# ─── Listing ─────────────────────────────────────────────────────────────────


BOARD_CHUNK = 400
BOARD_VOLUME_KEYS = ("accumulatedVolume", "totalVolume", "matchVol", "accumulatedVol")


def fetch_board(symbols) -> dict[str, dict]:
    """The price board of many stocks at once (one request per ``BOARD_CHUNK``): ``{symbol:
    {price, ref, exchange, volume, ceiling, floor, open, high, low, value, day, name, short_name,
    bid1, ask1}}`` - the last matched price (None before the first match), the session's
    reference price (adjusted on an ex-date), HOSE/HNX/UPCOM, the session's matched volume so
    far; its ceiling and floor, open/high/low, matched value (VND), the session's day
    (YYYY-MM-DD, the board's ``tradingDate``), the company's name and short name, the best
    bid and ask as (price, shares), the foreign investors' buy and sell value of the session so
    far (``foreign_buy_value``, ``foreign_sell_value``, VND) and the listed shares - None when the
    board has no such field."""
    wanted = list(dict.fromkeys(str(s).upper() for s in symbols if s))
    out: dict[str, dict] = {}
    for i in range(0, len(wanted), BOARD_CHUNK):
        rows = http.post_json(f"{TRADING_BASE}/price/symbols/getList", vendor=VENDOR, headers=_HEADERS,
                              json={"symbols": wanted[i:i + BOARD_CHUNK]}, timeout=20, retries=0)
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict):
                continue
            info = row.get("listingInfo") if isinstance(row.get("listingInfo"), dict) else {}
            match = row.get("matchPrice") if isinstance(row.get("matchPrice"), dict) else {}
            symbol = str(info.get("symbol") or match.get("symbol") or "").upper()
            if not symbol:
                continue

            def num(value):
                try:
                    value = float(value)
                except (TypeError, ValueError):
                    return None
                return value if value > 0 else None

            board = str(info.get("board") or "").upper()
            # The session's matched volume so far, under whichever name the board gives it
            # (``vnbot.dotbien`` in the session); None when the board has no such field.
            volume = next((num(match.get(k)) for k in BOARD_VOLUME_KEYS if match.get(k) is not None), None)
            value = num(match.get("accumulatedValue"))           # millions of VND on the board
            book = row.get("bidAsk") if isinstance(row.get("bidAsk"), dict) else {}

            def best(book, side):
                levels = book.get(side) if isinstance(book.get(side), list) else []
                top = levels[0] if levels and isinstance(levels[0], dict) else {}
                price, shares = num(top.get("price")), num(top.get("volume"))
                return (price, shares) if price and shares else None

            out[symbol] = {"price": num(match.get("matchPrice")), "ref": num(info.get("refPrice")),
                           "exchange": {"HSX": "HOSE", "HOSE": "HOSE", "HNX": "HNX"}.get(board, "UPCOM" if board else None),
                           "volume": volume,
                           "ceiling": num(info.get("ceiling") or match.get("ceilingPrice")),
                           "floor": num(info.get("floor") or match.get("floorPrice")),
                           "open": num(match.get("openPrice")), "high": num(match.get("highest")),
                           "low": num(match.get("lowest")), "value": value * 1e6 if value else None,
                           "day": str(info.get("tradingDate") or "")[:10] or None,
                           "name": str(info.get("organName") or "").strip() or None,
                           "short_name": str(info.get("organShortName") or "").strip() or None,
                           "bid1": best(book, "bidPrices"), "ask1": best(book, "askPrices"),
                           "foreign_buy_value": num(match.get("foreignBuyValue")),
                           "foreign_sell_value": num(match.get("foreignSellValue")),
                           "listed_shares": num(info.get("listedShare"))}
    return out


def fetch_listing() -> list[dict]:
    """Every listed code: ``symbol``, ``board`` (HSX/HNX/UPCOM/...), ``type``, names, ``icbCode2``."""
    def fetch():
        payload = http.get_json(
            f"{TRADING_BASE}/price/symbols/getAll", vendor=VENDOR, headers=_HEADERS, timeout=15.0
        )
        if not isinstance(payload, list):
            raise NoMarketDataError("*", "*", "VCI returned no listing")
        return payload

    return _cached(("listing",), fetch, ttl=24 * 3600)


# ─── Company data ────────────────────────────────────────────────────────────


def fetch_details(symbol: str) -> dict:
    """Company profile and live market fields (present-day values only)."""
    return _cached(
        ("details", symbol),
        lambda: _data(_get(f"{COMPANY_BASE}/details", params={"ticker": symbol}), symbol, "company details"),
    )


def fetch_ratios(symbol: str) -> list[dict]:
    """TTM ratio rows per quarter, oldest first (``yearReport``, ``quarter``, ``pe``, ``pb``, ...)."""
    def fetch():
        rows = _data(_get(f"{COMPANY_BASE}/{symbol}/statistics-financial"), symbol, "ratios")
        if not isinstance(rows, list):
            raise NoMarketDataError(symbol, symbol, "VCI returned no ratio rows")
        return sorted(rows, key=lambda r: (r.get("yearReport") or 0, r.get("quarter") or 0))

    return _cached(("ratios", symbol), fetch)


def fetch_statement(symbol: str, section: str) -> dict:
    """``{"quarters": [...], "years": [...]}`` rows of one statement, each with ``publicDate``."""
    if section not in STATEMENT_SECTIONS:
        raise ValueError(f"unknown statement section {section!r}")

    def fetch():
        data = _data(
            _get(f"{COMPANY_BASE}/{symbol}/financial-statement", params={"section": section}),
            symbol,
            section.lower(),
        )
        if not isinstance(data, dict):
            raise NoMarketDataError(symbol, symbol, f"VCI returned no {section.lower()}")
        return {"quarters": data.get("quarters") or [], "years": data.get("years") or []}

    return _cached(("statement", symbol, section), fetch)


def fetch_metric_labels(symbol: str) -> dict[str, list[dict]]:
    """Per section, the ordered field list ``{field, titleVi, titleEn, level, parent}``.

    The field codes depend on the company type (bank, securities, insurer,
    other), so labels are fetched per symbol.
    """
    def fetch():
        data = _data(_get(f"{COMPANY_BASE}/{symbol}/financial-statement/metrics"), symbol, "labels")
        return data if isinstance(data, dict) else {}

    return _cached(("labels", symbol), fetch, ttl=24 * 3600)


def fetch_events(
    symbol: str, from_date: str, to_date: str, codes: str = "DIV,ISS,DDIND,DDINS,DDRP,AGME,AGMR,EGME",
    size: int = 50, *, timeout: float = http.DEFAULT_TIMEOUT, retries: int = 2,
) -> list[dict]:
    """Corporate events whose ``publicDate`` or ex-date (``exrightDate``) is between two dates
    (YYYY-MM-DD), newest first.

    Checked live 29/10/2026: CTG's 44,6% stock dividend, published 10/12/2025 and ex on 17/12, is
    in 17/12-17/12 and not in 11/12-16/12; VCB's 450đ dividend, published 30/09/2025 and ex on
    03/10, is in 03/10-03/10 and not in 04/10-30/12. Codes: DIV dividends, ISS share issues,
    DDIND/DDINS/DDRP insider and major-holder deals, AGME/AGMR/EGME shareholder meetings.
    """
    def fetch():
        payload = _get(
            f"{IQ_BASE}/v1/events",
            params={
                "ticker": symbol,
                "fromDate": from_date.replace("-", ""),
                "toDate": to_date.replace("-", ""),
                "eventCode": codes,
                "page": 0,
                "size": size,
            },
            timeout=timeout,
            retries=retries,
        )
        data = payload.get("data") if isinstance(payload, dict) else None
        return (data or {}).get("content") or [] if isinstance(data, dict) else []

    return _cached(("events", symbol, from_date, to_date, codes, size), fetch)


def fetch_news(symbol: str, from_date: str, to_date: str, size: int = 20) -> list[dict]:
    """Company disclosures between two dates (YYYY-MM-DD), newest first."""
    def fetch():
        payload = _get(
            f"{IQ_BASE}/v1/news",
            params={
                "ticker": symbol,
                "fromDate": from_date.replace("-", ""),
                "toDate": to_date.replace("-", ""),
                "languageId": 1,
                "page": 0,
                "size": size,
            },
        )
        data = payload.get("data") if isinstance(payload, dict) else None
        return (data or {}).get("content") or [] if isinstance(data, dict) else []

    return _cached(("news", symbol, from_date, to_date, size), fetch)
