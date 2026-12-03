"""Bản tin trưa của radar (11:30, kết thúc phiên sáng): the morning session as a war report, code only.

The scheduler's noon send (``DailyScheduler._radar``, slot "noon") and ``/radar`` during the lunch break
(11:30-13:00 of a session day) send this instead of the morning's stock blocks, which went out at 09:30:

- the head: the day, the time, VN-Index (points and %), VN30, HNX and VN30F1M at the end of the morning,
  then one line that names the state of the battle (``headline``);
- "Chiến sự": VN-Index's morning from its one-minute bars (open, the round levels it broke, its low or
  high and when, the close and the bounce); the stocks that moved it most (its points shared by the
  change of market value on HOSE, an estimate); the breadth; the foreign investors' net value of the
  session (the whole market, the VN30 basket, the biggest names), from VCI's price board; HNX against
  HOSE; VN30F1M's morning and its basis to VN30;
- "Đối chiếu quân báo": the macro headlines of the morning (Vietstock's feed), the shares bought two
  sessions ago that settle this afternoon (T+2), the trend (RSI(14), SMA20, SMA50 with the morning's
  close) and how close the key level is;
- "Quân lệnh phiên chiều": the morning radar's stocks against its own rules (VN-Index down
  ``radar.VNI_HARD_PCT`` or more: no buy; the support broken: dropped; else wait for the close), two
  VN30F1M scenarios at the levels the morning left (a fixed stop, R:R 2), and the key level of
  VN-Index ("ngưỡng sinh tử": the lowest low of ``radar.LEVEL_SESSIONS`` sessions, or the morning's
  low when that is far or broken);
- the disclaimer.

Every source is optional except VN-Index: a missing one drops its line. Nothing here is a trading
decision of the bot.
"""

from __future__ import annotations

import logging
import re
from datetime import date, datetime, timedelta

logger = logging.getLogger(__name__)

FUTURE = "VN30F1M"
WEEKDAYS = ("Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật")
ROUND_STEP = 10                # VN-Index's round levels named in the morning's path
KEY_FAR_PCT = 3.0              # the 30-session low further than this under the close: the morning's low is the key
NEAR_PCT = 1.5                 # the close this close to the key level: "sát mép vực"
FLAT_PCT = 0.3                 # HNX within this: "đứng yên"
CONTRIB_MIN = 2.0              # VN-Index points moved before the movers are named
FOREIGN_MIN = 10e9             # a name in the foreign line from 10 tỷ net
FUT_GAP = 5.0                  # a futures level at least this far from the price
FUT_STOP = 10.0                # points
FUT_RR = 2
FUT_RISK_NAV = 0.3             # % of NAV a futures order risks
FUT_CLOSE_BY = "14h10"
FUT_DAYS = 5                   # the futures' previous sessions read for levels
LAST_HOUR = 60                 # minutes: "đỉnh hồi" / "đáy hồi" of the morning's last hour
NEWS_SHOWN = 2
MACRO_RSS = "https://vietstock.vn/761/kinh-te/vi-mo.rss"
DISCLAIMER = ("Miễn trừ trách nhiệm: Thông tin mang tính tham khảo, không phải khuyến nghị mua/bán. "
              "Người xem tự chịu trách nhiệm cho quyết định của mình.")


# ─── data (each replaceable by the tests) ────────────────────────────────────


def _minutes(code: str, start: str, end: str) -> list[dict]:
    """One-minute bars (DNSE, VCI's when DNSE fails), oldest first."""
    from vnbot import quote

    try:
        return quote._minutes(code, start, end)
    except Exception as exc:  # noqa: BLE001 - VCI's feed instead
        logger.info("Bản tin trưa: nến phút %s DNSE: %s", code, exc)
        days = max(1, (date.fromisoformat(end) - date.fromisoformat(start)).days)
        return [b for b in quote._minutes_vci(code, 250 * min(days + 1, FUT_DAYS + 3))
                if start <= b["time"].strftime("%Y-%m-%d") <= end]


def _quote(code: str, now: datetime) -> dict:
    from vnbot import quote

    return quote.stock_quote(code, now)


def _snapshot(now: datetime) -> dict:
    from vnbot import top

    return top.snapshot(now)


def _members(group: str) -> list[str]:
    from tradingagents.dataflows import money_flows as mf

    return mf.index_members(group)


def _macro_news(now: datetime) -> list[tuple[datetime, str, str]]:
    """Vietstock's macro feed: (time, source, title) of the items published today before ``now``, newest first."""
    from email.utils import parsedate_to_datetime

    from tradingagents.dataflows.vendors import http, vn_news
    from tradingagents.market import vn_rules

    text = http.get_text(MACRO_RSS, vendor="Vietstock", timeout=10, retries=0)
    out = []
    for raw in re.findall(r"<item>[\s\S]*?</item>", text or "", re.IGNORECASE):
        title = vn_news._tag(raw, "title").strip()
        try:
            when = parsedate_to_datetime(vn_news._tag(raw, "pubDate")).astimezone(vn_rules.VN_TZ)
        except (TypeError, ValueError):
            continue
        if title and when.date() == now.date() and when <= now:
            out.append((when, "Vietstock", title))
    return sorted(out, reverse=True)


# ─── figures ─────────────────────────────────────────────────────────────────


def _vn(value: float, decimals: int = 0) -> str:
    from vnbot.quote import _vn as vn

    return vn(value, decimals)


def _signed(value: float, decimals: int) -> str:
    from vnbot.quote import _signed as signed

    return signed(value, decimals)


def _ddmm(day: str) -> str:
    return f"{day[8:10]}/{day[5:7]}"


def path(bars: list[dict]) -> dict | None:
    """The morning of one-minute ``bars``: open, high/low and their minute, close and its minute."""
    if not bars:
        return None
    high = max(bars, key=lambda b: b["high"])
    low = min(bars, key=lambda b: b["low"])
    return {"open": bars[0]["open"], "high": high["high"], "high_at": high["time"], "low": low["low"],
            "low_at": low["time"], "close": bars[-1]["close"], "close_at": bars[-1]["time"]}


def key_level(daily: list[dict], p: dict) -> dict:
    """VN-Index's key level for the afternoon: the lowest low of the last ``radar.LEVEL_SESSIONS``
    sessions before today (``{value, day, broken: None}``); the morning's low when it broke that one
    (``broken``: the old level) or when that one is more than ``KEY_FAR_PCT`` under the close."""
    from vnbot import radar

    past = daily[-radar.LEVEL_SESSIONS:]
    if past:
        low = min(past, key=lambda b: b["Low"])
        level = {"value": float(low["Low"]), "day": low["Date"], "broken": None}
        if p["low"] < level["value"]:
            return {"value": p["low"], "day": None, "broken": level["value"]}
        if (p["close"] - level["value"]) / p["close"] * 100 <= KEY_FAR_PCT:
            return level
    return {"value": p["low"], "day": None, "broken": None}


def trend(closes: list[float]) -> dict | None:
    """RSI(14), SMA20, SMA50 on ``closes`` and the trend they say: "downtrend" (under SMA20, SMA20
    under SMA50), "uptrend" (the other way), "đi ngang" otherwise."""
    from vnbot import radar

    if len(closes) < 50:
        return None
    sma20, sma50 = sum(closes[-20:]) / 20, sum(closes[-50:]) / 50
    close = closes[-1]
    state = ("downtrend" if close < sma20 < sma50 else "uptrend" if close > sma20 > sma50
             else "đi ngang")
    return {"rsi": radar.rsi_series(closes)[-1], "sma20": sma20, "sma50": sma50, "state": state}


def movers(rows: list[dict], delta: float) -> list[tuple[str, float]]:
    """VN-Index's ``delta`` points shared among HOSE's stocks by their change of market value (price
    - reference) x listed shares: [(code, points)], biggest first in the direction of ``delta``."""
    caps = {r["code"]: (r["price"] - r["ref"]) * r["shares"] for r in rows
            if r.get("exchange") == "HOSE" and r.get("price") and r.get("ref") and r.get("shares")}
    total = sum(caps.values())
    if not caps or not total or total * delta <= 0:
        return []
    share = sorted(((c, delta * v / total) for c, v in caps.items()), key=lambda cv: cv[1], reverse=delta > 0)
    return share


def foreign(rows: list[dict], basket: set[str]) -> dict | None:
    """The foreign investors' net value of the session (VND): all, the basket, by code; None when the
    board gave no foreign figure."""
    net = {r["code"]: (r.get("foreign_buy") or 0) - (r.get("foreign_sell") or 0) for r in rows
           if r.get("foreign_buy") is not None or r.get("foreign_sell") is not None}
    if not net:
        return None
    return {"all": sum(net.values()), "basket": sum(v for c, v in net.items() if c in basket), "by": net}


def futures_levels(bars: list[dict], today: str) -> dict | None:
    """VN30F1M: today's morning, the close before (``ref``), and the levels around the price - over it:
    the high of the morning's last hour, the morning's high, the close before, the highs before;
    under it: the low of the last hour, the morning's low, the lows before - each ``(value, label)``."""
    by_day: dict[str, list[dict]] = {}
    for b in bars:
        by_day.setdefault(b["time"].strftime("%Y-%m-%d"), []).append(b)
    if today not in by_day:
        return None
    p = path(by_day[today])
    before = sorted(d for d in by_day if d < today)
    ref = by_day[before[-1]][-1]["close"] if before else None
    last = by_day[today][-1]["time"]
    hour = [b for b in by_day[today] if b["time"] > last - timedelta(minutes=LAST_HOUR)]
    hour_high, hour_low = max(hour, key=lambda b: b["high"]), min(hour, key=lambda b: b["low"])
    above = [(hour_high["high"], f"đỉnh hồi {hour_high['time']:%H:%M}"), (p["high"], f"đỉnh sáng {p['high_at']:%H:%M}")]
    below = [(hour_low["low"], f"đáy {hour_low['time']:%H:%M}"), (p["low"], f"đáy sáng {p['low_at']:%H:%M}")]
    if ref:
        above.append((ref, f"đóng cửa {_ddmm(before[-1])}"))
    for d in reversed(before[-FUT_DAYS:]):
        above.append((max(b["high"] for b in by_day[d]), f"đỉnh {_ddmm(d)}"))
        below.append((min(b["low"] for b in by_day[d]), f"đáy {_ddmm(d)}"))
    price = p["close"]
    over = sorted((lv for lv in above if lv[0] >= price + FUT_GAP), key=lambda lv: lv[0])
    under = sorted((lv for lv in below if lv[0] <= price - FUT_GAP), key=lambda lv: -lv[0])
    return {**p, "ref": ref, "resistance": over[0] if over else (price + 2 * FUT_STOP, ""),
            "support": under[0] if under else (price - 2 * FUT_STOP, "")}


# ─── text ────────────────────────────────────────────────────────────────────


def headline(pct: float, key: dict) -> str:
    """The battle in one line, from VN-Index's % this morning and its key level."""
    ai = _vn(round(key["value"] / ROUND_STEP) * ROUND_STEP)
    if key["broken"]:
        return f"Ải {_vn(key['broken'], 2)} đã vỡ, quân lui về giữ đáy sáng {_vn(key['value'], 2)}"
    if pct <= -1.0:
        return f"Thành ngoài đã vỡ, lui về giữ ải {ai}"
    if pct <= -0.3:
        return f"Địch ép sát thành, ta giữ ải {ai}"
    if pct < 0.3:
        return "Hai bên giằng co, chưa bên nào phá được trận"
    if pct < 1.0:
        return "Quân ta nhích lên, chưa phải lúc dốc toàn lực"
    return "Quân ta phá vây, giữ thành quả chờ ATC"


def path_text(p: dict) -> str:
    """VN-Index's morning in one sentence: the open, the round levels broken, the extreme, the close."""
    down = p["close"] < p["open"]
    rng = p["high"] - p["low"]
    out = f"VN-Index mở cửa {_vn(p['open'], 2)}"
    if down:
        early = p["high_at"].strftime("%H:%M") <= "09:30" or p["high"] - p["open"] <= 0.2 * rng
        out += ", bị bán ngay từ đầu phiên" if early else f", lên {_vn(p['high'], 2)} lúc {p['high_at']:%H:%M} rồi bị bán ngược"
        levels = [x for x in range(int(p["open"] // ROUND_STEP) * ROUND_STEP, int(p["low"]), -ROUND_STEP) if p["low"] < x < p["open"]]
        if levels:
            out += f", thủng {_vn(levels[0])}" + (f" rồi {_vn(levels[-1])}" if len(levels) > 1 else "")
        out += f", chạm đáy {_vn(p['low'], 2)} lúc {p['low_at']:%H:%M}, chốt phiên sáng {_vn(p['close'], 2)}"
        if rng and p["close"] - p["low"] >= 0.25 * rng:
            out += f" (hồi {_vn(p['close'] - p['low'], 2)} điểm từ đáy)"
    else:
        early = p["low_at"].strftime("%H:%M") <= "09:30" or p["open"] - p["low"] <= 0.2 * rng
        out += ", được kéo lên từ đầu phiên" if early else f", lùi về {_vn(p['low'], 2)} lúc {p['low_at']:%H:%M} rồi được kéo lên"
        start = (int(p["open"] // ROUND_STEP) + 1) * ROUND_STEP
        levels = [x for x in range(start, int(p["high"]) + 1, ROUND_STEP) if p["open"] < x < p["high"]]
        if levels:
            out += f", vượt {_vn(levels[0])}" + (f" rồi {_vn(levels[-1])}" if len(levels) > 1 else "")
        out += f", lên đỉnh {_vn(p['high'], 2)} lúc {p['high_at']:%H:%M}, chốt phiên sáng {_vn(p['close'], 2)}"
        if rng and p["high"] - p["close"] >= 0.25 * rng:
            out += f" (rơi {_vn(p['high'] - p['close'], 2)} điểm từ đỉnh)"
    return out + "."


def _bn(value: float) -> str:
    return f"{_vn(abs(value) / 1e9, 1)} tỷ"


def foreign_text(f: dict) -> str:
    side = "bán ròng" if f["all"] < 0 else "mua ròng"
    out = f"Khối ngoại {side} {_bn(f['all'])} (rổ VN30 {'bán' if f['basket'] < 0 else 'mua'} ròng {_bn(f['basket'])})"
    sign = -1 if f["all"] < 0 else 1
    same = sorted((cv for cv in f["by"].items() if sign * cv[1] >= FOREIGN_MIN), key=lambda cv: -sign * cv[1])[:2]
    other = sorted((cv for cv in f["by"].items() if -sign * cv[1] >= FOREIGN_MIN), key=lambda cv: sign * cv[1])[:1]
    if same:
        out += ", riêng " + " và ".join(f"{c} {_bn(v)}" for c, v in same)
    if other:
        out += f"; chiều ngược lại {'mua' if sign < 0 else 'bán'} ròng nhiều nhất {other[0][0]} {_bn(other[0][1])}"
    return out + "."


def _pct(value: float | None, decimals: int = 2) -> str:
    return "N/A" if value is None else _signed(value, decimals) + "%"


def futures_orders(fut: dict) -> list[str]:
    """Two scenarios at the levels the morning left: a short on a bounce into the resistance that
    fails, a long on a clear rejection of the support; a fixed stop, R:R ``FUT_RR``."""
    (r, r_label), (s, s_label) = fut["resistance"], fut["support"]
    short, long_ = round(r - 2, 1), round(s + 2, 1)
    out = [f"- {FUTURE} {_vn(fut['close'], 1)}:"]
    out.append(f"  - Hồi về {_vn(r - 3, 1)}–{_vn(r, 1)}" + (f" ({r_label})" if r_label else "")
               + f" rồi bị đạp → Short {_vn(short, 1)}, stop {_vn(short + FUT_STOP, 1)}, "
               f"target {_vn(short - FUT_RR * FUT_STOP, 1)}, R:R {FUT_RR}.")
    out.append(f"  - Về {_vn(s, 1)}" + (f" ({s_label})" if s_label else "")
               + f" rồi rút chân rõ → Long {_vn(long_, 1)}, stop {_vn(long_ - FUT_STOP, 1)}, "
               f"target {_vn(long_ + FUT_RR * FUT_STOP, 1)}, R:R {FUT_RR}.")
    out.append(f"  - Mỗi lệnh rủi ro ≤{_vn(FUT_RISK_NAV, 1)}% NAV, đóng trước {FUT_CLOSE_BY}.")
    return out


def stock_orders(named: list[dict], prices: dict, vni_pct: float | None) -> list[str]:
    """The morning radar's stocks against its own rules, at the end of the morning."""
    from vnbot import radar

    if not named:
        return [f"- Cổ phiếu: radar 09:30 không có mã đạt chuẩn ({radar.SCORE_MIN}/100), không mua mới."]
    codes = ", ".join(s["code"] for s in named)
    if vni_pct is not None and vni_pct <= radar.VNI_HARD_PCT:
        return [f"- Cổ phiếu: không mua mới. VN-Index {_pct(vni_pct)} chạm luật bán mạnh "
                f"(giảm từ {_vn(abs(radar.VNI_HARD_PCT), 1)}% là án binh) nên {codes} hoãn."]
    out = [f"- Cổ phiếu radar 09:30 ({codes}): chờ ATC xác nhận, không mua đuổi trong phiên."]
    for s in named:
        q = prices.get(s["code"])
        if not q or not q.get("price"):
            out.append(f"  - {s['code']}: chưa có giá phiên sáng, giữ điều kiện của bản 09:30.")
            continue
        head = f"  - {s['code']} {_vn(q['price'])}" + (f" ({_pct((q['price'] / q['ref'] - 1) * 100)})" if q.get("ref") else "")
        if q["price"] < s["support"]:
            out.append(f"{head}: thủng hỗ trợ {_vn(s['support'])} → bỏ, nền đã bị phá.")
            continue
        vol = q.get("volume")
        ratio = f" (sáng nay {vol / s['vol_avg'] * 100:.0f}% MA20)" if vol and s.get("vol_avg") else ""
        out.append(f"{head}: còn trên hỗ trợ {_vn(s['support'])}; chỉ mua thăm dò khi đóng cửa giữ trên đó với "
                   f"KL từ {_vn(radar.STOP_VOL_RATIO, 1)}x MA20{ratio}.")
    return out


# ─── the bulletin ────────────────────────────────────────────────────────────


def bulletin(now: datetime, watchlist, *, bars=None, scan_fn=None) -> str:
    """The noon bulletin at ``now`` (the end of the morning session). ``bars``: the daily bars
    (``radar._bars`` by default), ``scan_fn``: the radar's scan, both for the tests. Raises when
    VN-Index cannot be read at all (the scheduler tries again)."""
    from tradingagents.market import vn_rules
    from vnbot import radar

    now = now.astimezone(vn_rules.VN_TZ)
    today = now.strftime("%Y-%m-%d")
    signal_day = vn_rules.prev_session(today)
    bars = bars or radar._bars

    daily = [b for b in bars(vn_rules.BENCHMARK, signal_day) if b["Date"] < today]
    ref = float(daily[-1]["Close"]) if daily else None
    try:
        p = path([b for b in _minutes(vn_rules.BENCHMARK, today, today) if b["time"] <= now])
    except Exception as exc:  # noqa: BLE001 - the quote's figures then, no path
        logger.warning("Bản tin trưa: nến phút VN-Index: %s", exc)
        p = None
    if p is None:
        q = _quote(vn_rules.BENCHMARK, now)                    # raises: nothing to report without VN-Index
        if q["day"] != today:
            raise RuntimeError(f"VN-Index chưa có giá phiên {_ddmm(today)}")
        ref = q["ref"] or ref                                  # the price's own reference
        p = {"open": q["open"] or q["price"], "high": q["high"] or q["price"], "low": q["low"] or q["price"],
             "close": q["price"], "high_at": None, "low_at": None, "close_at": now}
    delta = p["close"] - ref if ref else 0.0
    vni_pct = delta / ref * 100 if ref else None

    others = {}
    for code in ("VN30", "HNX"):
        try:
            q = _quote(code, now)
            if q["day"] == today and q["ref"]:
                others[code] = {"price": q["price"], "pct": (q["price"] / q["ref"] - 1) * 100}
        except Exception as exc:  # noqa: BLE001 - its figure left out
            logger.info("Bản tin trưa: %s: %s", code, exc)
    fut = None
    try:
        start = (now - timedelta(days=FUT_DAYS + 4)).strftime("%Y-%m-%d")
        fut = futures_levels([b for b in _minutes(FUTURE, start, today) if b["time"] <= now], today)
    except Exception as exc:  # noqa: BLE001 - the futures' lines left out
        logger.info("Bản tin trưa: %s: %s", FUTURE, exc)
    rows: list[dict] = []
    try:
        snap = _snapshot(now)
        rows = snap["rows"] if snap.get("day") == today else []
    except Exception as exc:  # noqa: BLE001 - the board's lines left out
        logger.info("Bản tin trưa: bảng giá: %s", exc)
    try:
        basket = set(_members("VN30"))
    except Exception:  # noqa: BLE001
        basket = set()

    # the head
    parts = [f"VN-Index {_vn(p['close'], 2)}" + (f" ({_signed(delta, 2)} điểm, {_pct(vni_pct)})" if ref else "")]
    parts += [f"{name} {_vn(others[c]['price'], 2)} ({_pct(others[c]['pct'])})" for c, name in (("VN30", "VN30"), ("HNX", "HNX"))
              if c in others]
    if fut:
        parts.append(f"{FUTURE} {_vn(fut['close'], 1)}" + (f" ({_pct((fut['close'] / fut['ref'] - 1) * 100)})" if fut["ref"] else ""))
    key = key_level(daily, p)
    out = [f"{WEEKDAYS[now.weekday()]} {now:%d/%m} {now:%H}h{now:%M} | Phiên sáng: " + ", ".join(parts), "",
           f"⚔️ {headline(vni_pct or 0.0, key)}", ""]

    # Chiến sự
    out.append("Chiến sự")
    war = [path_text(p) if p.get("low_at") else f"VN-Index chốt phiên sáng {_vn(p['close'], 2)}."]
    if ref and abs(delta) >= CONTRIB_MIN:
        top = movers(rows, delta)[:2]
        if top and all(v * delta > 0 for _, v in top):
            verb = "lấy đi" if delta < 0 else "góp"
            war.append(f"{' và '.join(c for c, _ in top)} {verb} {_vn(abs(sum(v for _, v in top)), 1)} điểm "
                       f"({', '.join(f'{c} {_signed(v, 1)}' for c, v in top)}; ước theo vốn hoá).")
    if rows:
        up = sum(1 for r in rows if r.get("ref") and r["price"] > r["ref"])
        down = sum(1 for r in rows if r.get("ref") and r["price"] < r["ref"])
        ceil = sum(1 for r in rows if r.get("ceiling") and r["price"] >= r["ceiling"])
        floor = sum(1 for r in rows if r.get("floor") and r["price"] <= r["floor"])
        war.append(f"Toàn thị trường {up} mã tăng, {down} mã giảm ({ceil} trần, {floor} sàn).")
    f = foreign(rows, basket) if rows else None
    if f:
        war.append(foreign_text(f))
    hnx = others.get("HNX")
    if hnx and vni_pct is not None and abs(vni_pct) >= 0.8:
        if abs(hnx["pct"]) < FLAT_PCT:
            war.append(f"HNX đứng yên ({_pct(hnx['pct'])}), lực {'bán' if vni_pct < 0 else 'mua'} dồn cả vào HOSE.")
        elif hnx["pct"] * vni_pct < 0:
            war.append(f"HNX đi ngược ({_pct(hnx['pct'])}).")
    if fut:
        line = f"{FUTURE} mở {_vn(fut['open'], 1)}, "
        line += (f"đáy {_vn(fut['low'], 1)} lúc {fut['low_at']:%H:%M}" if fut["close"] < fut["open"]
                 else f"đỉnh {_vn(fut['high'], 1)} lúc {fut['high_at']:%H:%M}")
        line += f", chốt sáng {_vn(fut['close'], 1)}"
        if "VN30" in others:
            basis = fut["close"] - others["VN30"]["price"]
            line += f", {'thấp' if basis < 0 else 'cao'} hơn VN30 {_vn(abs(basis), 1)} điểm"
        war.append(line + ".")
    out.append(" ".join(war))

    # Đối chiếu quân báo
    intel: list[str] = []
    try:
        intel += [f"• {src} {when:%H:%M}: {title}" for when, src, title in _macro_news(now)[:NEWS_SHOWN]]
    except Exception as exc:  # noqa: BLE001 - the headlines left out
        logger.info("Bản tin trưa: tin vĩ mô: %s", exc)
    t2 = vn_rules.prev_session(signal_day)
    t2_bars = [i for i, b in enumerate(daily) if b["Date"] == t2]
    if t2_bars and t2_bars[0] > 0:
        i = t2_bars[0]
        change = (daily[i]["Close"] / daily[i - 1]["Close"] - 1) * 100
        vol = daily[i].get("Volume")
        intel.append(f"Hàng mua phiên {_ddmm(t2)} về tài khoản chiều nay (T+2); phiên đó VN-Index {_pct(change)}"
                     + (f", KL {_vn(vol / 1e6)} triệu cp." if vol else "."))
    closes = [float(b["Close"]) for b in daily]
    now_t, before_t = trend(closes + [p["close"]]), trend(closes)
    if now_t:
        where = "dưới" if p["close"] < now_t["sma20"] else "trên"
        kept = "giữ nguyên" if before_t and before_t["state"] == now_t["state"] else "mới hình thành"
        text = (f"Bối cảnh {now_t['state']} {kept}: RSI(14) {_vn(now_t['rsi'], 2)}, chỉ số {where} SMA20 "
                f"{_vn(now_t['sma20'], 2)} (SMA50 {_vn(now_t['sma50'], 2)}; tính cả giá phiên sáng).")
        gap = (p["close"] - key["value"]) / p["close"] * 100
        if not key["broken"] and 0 <= gap <= NEAR_PCT:
            text += f" Cách ngưỡng {_vn(key['value'], 2)} chỉ {_vn(gap, 1)}%: sát mép vực thì đừng cầu may."
        elif now_t["state"] == "downtrend":
            text += " Nước ngược thì đừng bơi."
        elif now_t["state"] == "uptrend":
            text += " Thuận gió nhưng vẫn giữ kỷ luật."
        intel.append(text)
    if intel:
        out += ["", "Đối chiếu quân báo"] + intel

    # Quân lệnh phiên chiều
    codes, _ = radar.universe(watchlist)
    signals, _, _ = (scan_fn or radar.scan)(codes, signal_day, bars=bars)
    named = [s for s in signals if s["score"] >= radar.SCORE_MIN][:radar.MAX_NAMED]
    by_code = {r["code"]: r for r in rows}
    prices = {}
    for s in named:
        row = by_code.get(s["code"])
        if row:
            prices[s["code"]] = {"price": row["price"], "ref": row.get("ref"), "volume": row.get("volume")}
        else:
            try:
                q = _quote(s["code"], now)
                prices[s["code"]] = {"price": q["price"], "ref": q["ref"], "volume": q["volume"] if q["day"] == today else None}
            except Exception as exc:  # noqa: BLE001
                logger.info("Bản tin trưa: giá %s: %s", s["code"], exc)
    out += ["", "Quân lệnh phiên chiều"] + stock_orders(named, prices, vni_pct)
    if fut:
        out += futures_orders(fut)
    target = (p["high"] + p["low"]) / 2 if p["close"] < (p["high"] + p["low"]) / 2 else p["high"]
    where = f" (đáy {_ddmm(key['day'])})" if key["day"] else " (đáy sáng nay)"
    out.append(f"- Ngưỡng sinh tử: {_vn(key['value'], 2)}{where}. Giữ → hồi về {_vn(round(target))}. "
               "Thủng → rút quân, án binh.")
    out += ["", DISCLAIMER]
    return "\n".join(out)
