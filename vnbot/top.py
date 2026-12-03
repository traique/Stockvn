"""Top khối lượng, giá trị, tăng, giảm, trần, sàn của toàn thị trường (HOSE, HNX, UPCoM), không gọi AI.

Telegram và Zoom (vnbot.telegram_bot); nhắn tự nhiên "top khối lượng", "top giá trị", "top tăng", "top trần",
"top sàn" cũng được (vnbot.hoidap.route):

- ``/top`` · ``/top kl`` · ``/topkl``: các mã khớp nhiều cổ phiếu nhất của phiên (mặc định ``ROWS`` mã),
  kèm giá, % so với tham chiếu, khối lượng, giá trị khớp và tên công ty; dòng cuối đếm số mã trần/sàn.
- ``/top tran`` · ``/toptran``: các mã đang ở giá trần, khớp nhiều nhất trước, kèm dư mua ở giá trần.
- ``/top san`` · ``/topsan``: các mã đang ở giá sàn, kèm dư bán ở giá sàn.
- ``/top gt`` · ``/topgt``: các mã khớp nhiều tiền nhất (giá trị khớp).
- ``/top tang`` · ``/toptang``, ``/top giam`` · ``/topgiam``: các mã tăng (giảm) mạnh nhất theo % so với tham
  chiếu, chỉ mã khớp từ ``MOVER_MIN_VALUE`` đồng (một mã UPCoM khớp 100 cổ phiếu ở giá trần không phải tin).
- Một sàn thu hẹp danh sách (``/top kl hose``, ``/top tran upcom``), một số đặt độ dài (``/top kl 30``,
  tối đa ``MAX_ROWS``). "sàn HOSE" là sàn giao dịch, không phải giá sàn.

Dữ liệu: bảng giá VCI của mọi cổ phiếu niêm yết (mã, sàn và tên từ danh sách niêm yết VCI, giữ một ngày),
``vci.BOARD_CHUNK`` mã một request - khoảng một giây cho ~1.500 mã. Chỉ cổ phiếu (không ETF, chứng quyền),
chỉ mã đã khớp trong phiên. Trong giờ giao dịch là phiên đang chạy; ngoài giờ là phiên cuối của bảng giá
(ghi ngày). Bảng giá chưa có khớp lệnh (sáng sớm, khi đã sang phiên mới) hoặc không trả lời: phiên gần nhất
VNDirect đã đăng (một request cho cả thị trường, sau ~15:11 là phiên hôm nay).
"""

from __future__ import annotations

import logging
import threading
import time
import unicodedata
from collections import Counter
from datetime import datetime

logger = logging.getLogger(__name__)

CACHE_LIVE, CACHE_CLOSED = 20.0, 60.0   # seconds a market snapshot is reused ("/top kl" then "/top tran")
_cache: dict = {}
_cache_lock = threading.Lock()

ROWS = 20                       # rows of a list by default
MAX_ROWS = 40                   # ... at most (a message stays under Telegram's 4.096 characters)
CODES_CAP = 60                  # codes beyond the rows, named on one line
NAME_CHARS = 28
EXCHANGES = {"hose": "HOSE", "hsx": "HOSE", "hnx": "HNX", "upcom": "UPCOM", "upc": "UPCOM"}
EXCHANGE_LABEL = {"HOSE": "HOSE", "HNX": "HNX", "UPCOM": "UPCoM"}
MOVER_MIN_VALUE = 1e9           # VND matched: below, a stock is left out of the gainers and losers
KINDS = {"kl": "kl", "khoiluong": "kl", "vol": "kl", "volume": "kl", "gt": "gt", "giatri": "gt", "value": "gt",
         "tang": "tang", "gainers": "tang", "giam": "giam", "losers": "giam",
         "tran": "tran", "ceiling": "tran", "san": "san", "floor": "san"}
# words a request may carry around the kind: "top 20 mã khối lượng lớn nhất hôm nay", "top trần sàn HOSE"
FILLER = {"top", "ma", "co", "phieu", "cp", "hom", "nay", "phien", "tren", "cac", "nhung", "nhat", "lon",
          "toan", "thi", "truong", "xem", "cho", "gio", "bay", "dang", "list", "danh", "sach", "manh", "khop"}
USAGE = ("Gõ: /top kl (khối lượng) · /top gt (giá trị) · /top tang · /top giam · /top tran (mã trần) · "
         "/top san (mã sàn); thêm sàn hoặc số mã: /top kl hose 30, /top tang upcom.")


def _plain(text: str) -> list[str]:
    low = (text or "").replace("đ", "d").replace("Đ", "D")
    ascii_ = unicodedata.normalize("NFD", low).encode("ascii", "ignore").decode().lower()
    return [w for w in "".join(c if c.isalnum() else " " for c in ascii_).split() if w]


def parse(args: str) -> tuple[str, str | None, int | None] | None:
    """(kind "kl"/"gt"/"tang"/"giam"/"tran"/"san", exchange or None, rows or None) of "/top ..."'s words;
    None when a word is not one of them. No kind: "kl". "tăng trần" is the ceiling list, "tăng" the gainers."""
    words = _plain(args)
    # "top kl sàn HOSE": "sàn" is the exchange when another list is named; "top sàn HNX" is the floor list
    other = any(w in KINDS and KINDS[w] != "san" for w in words) or "khoi" in words or "tri" in words
    kind = exchange = count = None
    i = 0
    while i < len(words):
        word, after = words[i], words[i + 1] if i + 1 < len(words) else ""
        i += 1
        if word == "san" and after in EXCHANGES and other:
            continue
        if (word, after) in (("khoi", "luong"), ("gia", "tri"), ("tang", "tran"), ("giam", "san")):
            word = {"khoi": "kl", "gia": "gt"}.get(word, after)
            i += 1
        if word in KINDS:
            if kind not in (None, KINDS[word]):
                return None                                   # "top trần sàn": two lists asked
            kind = KINDS[word]
        elif word in EXCHANGES:
            exchange = EXCHANGES[word]
        elif word.isdigit() and len(word) <= 3:
            count = int(word)
        elif word not in FILLER:
            return None
    return kind or "kl", exchange, count


# ─── data ────────────────────────────────────────────────────────────────────


def _listing() -> list[dict]:
    from tradingagents.dataflows import symbols as listing
    from tradingagents.dataflows.vendors import vci

    try:
        rows = vci.fetch_listing()
    except Exception as exc:  # noqa: BLE001 - the copy on disk
        logger.info("Danh sách niêm yết VCI lỗi (%s): bản đã lưu", exc)
        return listing._saved_listing() or []
    listing._save_listing(rows)                  # the copy the price lookup names companies from (vnbot.quote)
    return rows


def _board(codes: list[str]) -> dict[str, dict]:
    from tradingagents.dataflows.vendors import vci

    return vci.fetch_board(codes)


def _market_day(day: str) -> list[dict]:
    from tradingagents.dataflows.vendors import flows

    return flows.fetch_market_day(day)


def universe() -> dict[str, dict]:
    """{code: {exchange, name}} of every listed stock (HOSE, HNX, UPCoM; no ETF, warrant, bond)."""
    out = {}
    for row in _listing():
        if not isinstance(row, dict) or str(row.get("type") or "").upper() != "STOCK":
            continue
        exchange = {"HSX": "HOSE", "HOSE": "HOSE", "HNX": "HNX", "UPCOM": "UPCOM"}.get(str(row.get("board") or "").upper())
        code = str(row.get("symbol") or "").upper()
        if exchange and code:
            out[code] = {"exchange": exchange,
                         "name": str(row.get("organShortName") or row.get("organName") or "").strip()}
    return out


def _from_board(stocks: dict[str, dict]) -> list[dict]:
    rows = []
    for code, b in _board(list(stocks)).items():
        info = stocks.get(code)
        if not info or not b.get("price") or not b.get("volume"):
            continue                                          # not a stock, or no match in the session
        rows.append({"code": code, "exchange": b.get("exchange") or info["exchange"],
                     "name": b.get("short_name") or info["name"], "price": b["price"], "ref": b.get("ref"),
                     "ceiling": b.get("ceiling"), "floor": b.get("floor"), "volume": b["volume"],
                     "value": b.get("value"), "day": b.get("day"), "bid1": b.get("bid1"), "ask1": b.get("ask1"),
                     "foreign_buy": b.get("foreign_buy_value"), "foreign_sell": b.get("foreign_sell_value"),
                     "shares": b.get("listed_shares")})
    return rows


def _from_vndirect(day: str, stocks: dict[str, dict]) -> list[dict]:
    rows = []
    for r in _market_day(day):
        exchange = {"HOSE": "HOSE", "HSX": "HOSE", "HNX": "HNX", "UPCOM": "UPCOM"}.get(r.get("floor"))
        if not exchange or not r.get("volume") or not r.get("raw"):
            continue
        if stocks and r["code"] not in stocks:
            continue                                          # an ETF or a fund certificate
        rows.append({"code": r["code"], "exchange": exchange, "name": (stocks.get(r["code"]) or {}).get("name", ""),
                     "price": r["raw"], "ref": r.get("ref_price") or None, "ceiling": r.get("ceiling_price") or None,
                     "floor": r.get("floor_price") or None, "volume": r["volume"], "value": r.get("value"),
                     "day": day, "bid1": None, "ask1": None})
    return rows


def snapshot(now: datetime) -> dict:
    """The market's session: ``{rows, day, live, source}`` - one row a stock that matched, ``day`` the
    session (YYYY-MM-DD), ``live`` whether it is still running, ``source`` "VCI" or "VNDirect". ``rows``
    is empty when neither source has a session. Reused for ``CACHE_LIVE`` seconds in the session,
    ``CACHE_CLOSED`` outside it (one board download for a few lists in a row)."""
    with _cache_lock:
        cached = _cache.get("snap")
        if cached and time.monotonic() - cached[0] < (CACHE_LIVE if cached[1]["live"] else CACHE_CLOSED) \
                and cached[2] == now.strftime("%Y-%m-%d %H"):
            return cached[1]
        snap = _snapshot(now)
        if snap["rows"]:
            _cache["snap"] = (time.monotonic(), snap, now.strftime("%Y-%m-%d %H"))
        return snap


def _snapshot(now: datetime) -> dict:
    from tradingagents.market import vn_rules
    from vnbot import dotbien

    today = now.strftime("%Y-%m-%d")
    stocks = universe()
    rows: list[dict] = []
    if stocks:
        try:
            rows = _from_board(stocks)
        except Exception as exc:  # noqa: BLE001 - VNDirect's posted session instead
            logger.warning("Bảng giá VCI cho /top: %s", exc)
    if rows:
        days = Counter(r["day"] for r in rows if r["day"])
        day = days.most_common(1)[0][0] if days else today
        rows = [r for r in rows if r["day"] in (day, None)]  # a stock left on an older session: not this one's
        source = "VCI"
    else:
        day, source = dotbien.through_day(now), "VNDirect"
        try:
            rows = _from_vndirect(day, stocks)
        except Exception as exc:  # noqa: BLE001 - the caller says no source answered
            logger.warning("VNDirect cho /top %s: %s", day, exc)
    live = bool(rows) and day == today and vn_rules.is_session_day(today) and vn_rules.is_market_hours(now)
    return {"rows": rows, "day": day, "live": live, "source": source}


def at_ceiling(row: dict) -> bool:
    return bool(row.get("ceiling")) and row["price"] >= row["ceiling"]


def at_floor(row: dict) -> bool:
    return bool(row.get("floor")) and row["price"] <= row["floor"]


# ─── text ────────────────────────────────────────────────────────────────────


def _when(snap: dict, now: datetime) -> str:
    from tradingagents.market import vn_rules
    from vnbot.quote import _PHASES

    if snap["live"]:
        return f"lúc {now:%H:%M %d/%m} ({_PHASES.get(vn_rules.session_phase(now), 'trong phiên')})"
    day = snap["day"]
    return f"phiên {day[8:10]}/{day[5:7]} (đã đóng cửa)"


def _line(rank: int | None, row: dict, kind: str) -> str:
    from vnbot.quote import _icon, _signed, _vn, _vn_volume

    change = row["price"] - row["ref"] if row.get("ref") else None
    icon = "🟣" if at_ceiling(row) else "🔵" if at_floor(row) else _icon(change)
    text = f"{icon} {row['code']} {_vn(row['price'])}"
    if change is not None:
        text += f" {_signed(change / row['ref'] * 100, 2)}%"
    text += f" · KL {_vn_volume(row['volume'])}"
    if kind not in ("tran", "san") and _value(row):
        text += f" · GT {_vn_volume(_value(row))}"
    queue = row.get("bid1") if kind == "tran" else row.get("ask1") if kind == "san" else None
    level = row.get("ceiling") if kind == "tran" else row.get("floor")
    if queue and level and queue[0] == level:
        text += f" · dư {'mua' if kind == 'tran' else 'bán'} {_vn_volume(queue[1])}"
    name = row.get("name") or ""
    if name:
        text += " · " + (name if len(name) <= NAME_CHARS else name[:NAME_CHARS - 1].rstrip() + "…")
    return (f"{rank}. " if rank is not None else "") + text


def _value(row: dict) -> float:
    """Matched value (VND): the board's, else price × volume."""
    return row.get("value") or (row["price"] * row["volume"])


def _change(row: dict) -> float | None:
    return row["price"] / row["ref"] - 1 if row.get("ref") else None


def _counts(rows: list[dict]) -> str:
    by = Counter(r["exchange"] for r in rows)
    return " · ".join(f"{EXCHANGE_LABEL[e]} {by[e]}" for e in ("HOSE", "HNX", "UPCOM") if by[e])


def text(kind: str, exchange: str | None, count: int | None, snap: dict, now: datetime) -> str:
    """The list of ``kind`` ("kl", "gt", "tang", "giam", "tran", "san") for the snapshot."""
    where = EXCHANGE_LABEL[exchange] if exchange else "HOSE+HNX+UPCoM"
    if not snap["rows"]:
        return ("⚠️ Chưa lấy được bảng giá toàn thị trường (VCI và VNDirect không trả lời, hoặc phiên chưa khớp "
                "lệnh). Thử lại sau ít phút.")
    rows = [r for r in snap["rows"] if not exchange or r["exchange"] == exchange]
    limit = max(1, min(count or ROWS, MAX_ROWS))
    capped = bool(count) and count > MAX_ROWS
    when = _when(snap, now)
    if kind in ("kl", "gt"):
        key = (lambda r: (-r["volume"], r["code"])) if kind == "kl" else (lambda r: (-_value(r), r["code"]))
        chosen = sorted(rows, key=key)[:limit]
        title = "khối lượng" if kind == "kl" else "giá trị khớp"
        lines = [f"{'📊' if kind == 'kl' else '💰'} Top {len(chosen)} {title} · {where} · {when}"]
        lines += [_line(i, r, kind) for i, r in enumerate(chosen, 1)]
        ceilings, floors = sum(map(at_ceiling, rows)), sum(map(at_floor, rows))
        up = sum(1 for r in rows if (_change(r) or 0) > 0)
        down = sum(1 for r in rows if (_change(r) or 0) < 0)
        lines += ["", f"Tăng {up} · Giảm {down} · Trần {ceilings} · Sàn {floors} ({where}, mã đã khớp)"]
    elif kind in ("tang", "giam"):
        sign = 1 if kind == "tang" else -1
        movers = [r for r in rows if _change(r) is not None and sign * _change(r) > 0 and _value(r) >= MOVER_MIN_VALUE]
        chosen = sorted(movers, key=lambda r: (-sign * _change(r), r["code"]))[:limit]
        word, icon = ("tăng mạnh", "🚀") if kind == "tang" else ("giảm mạnh", "📉")
        if not chosen:
            lines = [f"{icon} Không có mã {word.split()[0]} · {where} · {when}"]
        else:
            lines = [f"{icon} Top {len(chosen)} {word} · {where} · {when}"]
            lines += [_line(i, r, kind) for i, r in enumerate(chosen, 1)]
        lines += ["", f"Theo % so với tham chiếu; chỉ mã khớp từ {MOVER_MIN_VALUE / 1e9:g} tỷ đồng trở lên."]
    else:
        hit = at_ceiling if kind == "tran" else at_floor
        word, icon = ("tăng trần", "🟣") if kind == "tran" else ("giảm sàn", "🔵")
        chosen = sorted((r for r in rows if hit(r)), key=lambda r: (-r["volume"], r["code"]))
        if not chosen:
            lines = [f"{icon} Không có mã {word} · {where} · {when}"]
        else:
            lines = [f"{icon} {len(chosen)} mã {word} · {where} · {when}"]
            if not exchange:
                lines.append(f"   {_counts(chosen)}")
            lines += [_line(None, r, kind) for r in chosen[:limit]]
            rest = [r["code"] for r in chosen[limit:]]
            if rest:
                lines.append(f"Còn {len(rest)} mã: " + ", ".join(rest[:CODES_CAP]) + (" ..." if len(rest) > CODES_CAP else ""))
        lines.append("")
        lines.append("Xếp theo khối lượng khớp; " + ("dư mua: lệnh mua chờ ở giá trần" if kind == "tran"
                                                   else "dư bán: lệnh bán chờ ở giá sàn") + ".")
    if capped:
        lines.append(f"(Mỗi lần xem tối đa {MAX_ROWS} mã.)")
    if snap["source"] == "VNDirect":
        lines.append("Bảng giá VCI chưa có khớp lệnh: số liệu phiên gần nhất VNDirect đã đăng.")
    lines.append("Khác: /top kl · gt · tang · giam · tran · san · thêm sàn hoặc số mã: /top kl hose 30")
    return "\n".join(lines)


def command(args: str, now: datetime | None = None) -> str:
    """/top [kl|gt|tang|giam|tran|san] [hose|hnx|upcom] [N]; ValueError(USAGE) for other words."""
    from tradingagents.market import vn_rules

    parsed = parse(args)
    if parsed is None:
        raise ValueError(USAGE)
    now = (now or vn_rules.now_vn()).astimezone(vn_rules.VN_TZ)
    kind, exchange, count = parsed
    return text(kind, exchange, count, snapshot(now), now)
