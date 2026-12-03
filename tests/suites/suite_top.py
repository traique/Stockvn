"""Top khối lượng, giá trị, tăng, giảm, trần, sàn (vnbot/top.py, v1.26.0, gt/tăng/giảm v1.27.0), offline:
VCI's listing and price board and VNDirect's market day faked.

- the words of "/top ...": kl / khối lượng / gt / giá trị / tăng / giảm / trần / tăng trần / sàn / giảm sàn,
  an exchange, a count; "sàn HOSE" is the exchange when another list is named, the floor list otherwise;
  other words refused;
- the market: stocks only (no ETF, warrant, delisted code), only those that matched, the board's session;
- top KL / GT: by matched volume (value), price, %, volume, value, short name, the market's breadth;
- top tăng / giảm: by % against the reference, stocks matched for 1 billion VND at least;
- top trần / sàn: every stock at its ceiling (floor), the most traded first, the bids queued at the
  ceiling (asks at the floor) only when the best level is that price; counts by exchange; the rest named;
- an exchange, a count, the cap; in the session (time and phase) and outside it (the session's date);
- the board without a match or down: VNDirect's last posted session, said so; both down: said so;
- a snapshot reused for 20 seconds in the session; the vendors' parsing (VCI board, VNDirect day);
- Telegram and Zoom: /top, /topkl, /topgt, /toptang, /topgiam, /toptran, /topsan, plain words ("top trần",
  "top tăng"), "TOP" still the stock's price,
  "/top hpg" a price lookup, a bad word its usage; the help (one message) and /docs list it.
"""
import json
import time
from datetime import datetime

import _common  # noqa: F401 - clean env, no .env, offline, temp folder, repo on sys.path

_common.need("httpx")
import os  # noqa: E402

os.environ.update({"TELEGRAM_TOKEN": "123456789:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsawQ", "TELEGRAM_ALLOWED_IDS": "111"})

import pandas as pd  # noqa: E402

import _web_harness as wh  # noqa: E402
from tradingagents.dataflows.errors import VendorUnavailableError  # noqa: E402
from tradingagents.market import vn_rules  # noqa: E402
from vnbot import quote, top  # noqa: E402
from vnbot import telegram_bot as tb  # noqa: E402

t = _common.Checks()


def at(day, hh, mm):
    return datetime(int(day[:4]), int(day[5:7]), int(day[8:10]), hh, mm, tzinfo=vn_rules.VN_TZ)


# ── fakes ──
LISTING = [
    {"symbol": "HPG", "type": "STOCK", "board": "HSX", "organShortName": "Hòa Phát", "organName": "Công ty Cổ phần Tập đoàn Hòa Phát"},
    {"symbol": "VIX", "type": "STOCK", "board": "HSX", "organShortName": "Chứng khoán VIX"},
    {"symbol": "SHS", "type": "STOCK", "board": "HNX", "organShortName": "Chứng khoán SG - HN"},
    {"symbol": "KLB", "type": "STOCK", "board": "HSX", "organShortName": "KienlongBank"},
    {"symbol": "SGB", "type": "STOCK", "board": "UPCOM", "organShortName": "Sài Gòn Công thương"},
    {"symbol": "POB", "type": "STOCK", "board": "UPCOM", "organShortName": "PVOIL Hưng Yên"},
    {"symbol": "VTV", "type": "STOCK", "board": "HNX", "organShortName": "Năng lượng và Môi trường VICEM Hoàng Thạch"},
    {"symbol": "KDM", "type": "STOCK", "board": "HNX", "organShortName": "Tập đoàn GCL"},
    {"symbol": "NOM", "type": "STOCK", "board": "UPCOM", "organShortName": "Chưa khớp"},
    {"symbol": "OLD", "type": "STOCK", "board": "HSX", "organShortName": "Ngừng giao dịch"},
    {"symbol": "TOP", "type": "STOCK", "board": "UPCOM", "organShortName": "Đô thị Thủ đô"},
    {"symbol": "E1VFVN30", "type": "ETF", "board": "HSX", "organShortName": "ETF VN30"},
    {"symbol": "CFPT2501", "type": "CW", "board": "HSX", "organShortName": "CW FPT"},
    {"symbol": "XYZ", "type": "STOCK", "board": "DELISTED", "organShortName": "Huỷ niêm yết"},
]
DAY = "2026-11-20"


def row(price, ref, ceiling, floor, volume, value=None, day=DAY, bid1=None, ask1=None, exchange="HOSE"):
    return {"price": price, "ref": ref, "exchange": exchange, "volume": volume, "ceiling": ceiling, "floor": floor,
            "open": ref, "high": price and max(price, ref), "low": price and min(price, ref), "value": value, "day": day,
            "name": None, "short_name": None, "bid1": bid1, "ask1": ask1}


BOARD = {
    "HPG": row(20_150.0, 20_050.0, 21_450.0, 18_650.0, 12_950_000.0, 262_200_000_000.0),
    "VIX": row(11_850.0, 11_950.0, 12_750.0, 11_150.0, 10_710_000.0, 126_670_000_000.0),
    "SHS": row(12_400.0, 12_400.0, 13_600.0, 11_200.0, 1_730_000.0, 21_330_000_000.0, exchange="HNX"),
    "KLB": row(14_450.0, 13_550.0, 14_450.0, 12_650.0, 2_040_000.0, 29_050_000_000.0, bid1=(14_400.0, 9_000.0)),
    "SGB": row(16_600.0, 14_500.0, 16_600.0, 12_400.0, 326_800.0, bid1=(16_600.0, 2_200.0), exchange="UPCOM"),
    "POB": row(34_500.0, 30_000.0, 34_500.0, 25_500.0, 100.0, exchange="UPCOM"),
    "VTV": row(5_200.0, 5_700.0, 6_200.0, 5_200.0, 994_300.0, ask1=(5_200.0, 33_000.0), exchange="HNX"),
    "KDM": row(11_500.0, 12_700.0, 13_900.0, 11_500.0, 100.0, ask1=(11_500.0, 475_500.0), exchange="HNX"),
    "NOM": row(None, 10_000.0, 11_500.0, 8_500.0, None, exchange="UPCOM"),
    "OLD": row(9_000.0, 9_000.0, 9_630.0, 8_370.0, 50_000.0, day="2026-10-01"),
    "TOP": row(5_000.0, 5_000.0, 5_750.0, 4_250.0, 1_000.0, exchange="UPCOM"),
}
BOARD["HPG"]["short_name"] = "Hòa Phát (bảng giá)"
STATE = {"board_down": False, "listing_down": False, "vnd_down": False, "no_match": False}
ASKED = []


def fake_listing():
    ASKED.append(("listing",))
    if STATE["listing_down"]:
        raise VendorUnavailableError("VCI request failed: timeout")
    return LISTING


def fake_board(codes):
    ASKED.append(("board", sorted(codes)))
    if STATE["board_down"]:
        raise VendorUnavailableError("VCI request failed: timeout")
    out = {c: dict(BOARD[c]) for c in codes if c in BOARD}
    if STATE["no_match"]:
        for r in out.values():
            r.update(price=None, volume=None, day="2026-11-23")
    return out


VND = [
    {"code": "HPG", "floor": "HOSE", "close": 20_000, "raw": 20_150, "value": 262e9, "volume": 12_950_000.0,
     "ref_price": 20_050, "ceiling_price": 21_450, "floor_price": 18_650},
    {"code": "SGB", "floor": "UPCOM", "close": 16_600, "raw": 16_600, "value": 5e9, "volume": 326_800.0,
     "ref_price": 14_500, "ceiling_price": 16_600, "floor_price": 12_400},
    {"code": "E1VFVN30", "floor": "HOSE", "close": 30_000, "raw": 30_000, "value": 9e10, "volume": 99_000_000.0,
     "ref_price": 29_000, "ceiling_price": 31_000, "floor_price": 27_000},
    {"code": "VTV", "floor": "HNX", "close": 5_200, "raw": 5_200, "value": 5e9, "volume": 994_300.0,
     "ref_price": 5_700, "ceiling_price": 6_200, "floor_price": 5_200},
]


def fake_market_day(day):
    ASKED.append(("vnd", day))
    if STATE["vnd_down"]:
        raise VendorUnavailableError("VNDirect request failed: timeout")
    return [dict(r) for r in VND]


from tradingagents.dataflows import symbols as symbols_mod  # noqa: E402
from tradingagents.dataflows.vendors import vci  # noqa: E402

vci.fetch_listing = fake_listing
symbols_mod._saved_listing = lambda: None
symbols_mod._save_listing = lambda rows: None
top._board = fake_board
top._market_day = fake_market_day


def fresh():
    top._cache.clear()
    ASKED.clear()


# ── 1. the words of "/top ..." ──
cases = {"": ("kl", None, None), "kl": ("kl", None, None), "khối lượng": ("kl", None, None), "KL hôm nay": ("kl", None, None),
         "trần": ("tran", None, None), "tran": ("tran", None, None), "tăng trần": ("tran", None, None),
         "sàn": ("san", None, None), "giảm sàn": ("san", None, None), "sàn HNX": ("san", "HNX", None),
         "san hnx 5": ("san", "HNX", 5), "kl sàn hose 30": ("kl", "HOSE", 30), "khối lượng sàn UPCOM": ("kl", "UPCOM", None),
         "trần sàn hnx": ("tran", "HNX", None), "hose": ("kl", "HOSE", None), "30": ("kl", None, 30),
         "20 mã khối lượng lớn nhất hôm nay": ("kl", None, 20), "trần upcom": ("tran", "UPCOM", None),
         "gt": ("gt", None, None), "giá trị": ("gt", None, None), "giá trị sàn hnx": ("gt", "HNX", None),
         "tăng": ("tang", None, None), "tang manh nhat": ("tang", None, None), "giảm hose 5": ("giam", "HOSE", 5),
         "giảm mạnh sàn UPCOM": ("giam", "UPCOM", None), "tăng sàn hose": ("tang", "HOSE", None)}
for text, want in cases.items():
    t.ok(f"/top {text!r}: {want}", top.parse(text) == want, top.parse(text))
for text in ("tăng giảm", "giá", "trần sàn", "fpt", "7d", "kl trần", "nên mua", "gt kl"):
    t.ok(f"/top {text!r}: not a list", top.parse(text) is None, top.parse(text))

# ── 2. top KL in the session ──
NOW = at(DAY, 10, 40)
fresh()
r = top.command("kl", now=NOW)
lines = r.splitlines()
t.ok("top KL: the header with the session's time and phase", lines[0] == "📊 Top 9 khối lượng · HOSE+HNX+UPCoM · lúc 10:40 20/11 (đang khớp lệnh)", lines[0])
t.ok("...by matched volume: price, %, volume, value, the board's short name before the listing's",
     lines[1] == "1. 🟢 HPG 20.150 +0,50% · KL 12,95 triệu · GT 262,20 tỷ · Hòa Phát (bảng giá)"
     and lines[2] == "2. 🔴 VIX 11.850 -0,84% · KL 10,71 triệu · GT 126,67 tỷ · Chứng khoán VIX", r)
t.ok("...the ceiling 🟣, the floor 🔵, unchanged 🟡; no value on the board: price × volume",
     "5. 🔵 VTV 5.200 -8,77% · KL 994.300 · GT 5,17 tỷ · Năng lượng và Môi trường VI…" in lines
     and "3. 🟣 KLB 14.450 +6,64% · KL 2,04 triệu · GT 29,05 tỷ · KienlongBank" in lines
     and "4. 🟡 SHS 12.400 0,00% · KL 1,73 triệu · GT 21,33 tỷ · Chứng khoán SG - HN" in lines, r)
codes = [line.split()[2] for line in lines[1:10]]
t.ok("...stocks that matched in the board's session only: no ETF, warrant, delisted, unmatched or stale code",
     codes == ["HPG", "VIX", "KLB", "SHS", "VTV", "SGB", "TOP", "KDM", "POB"], codes)
t.ok("...the board asked for the listed stocks only", ("board", ["HPG", "KDM", "KLB", "NOM", "OLD", "POB", "SGB", "SHS",
                                                              "TOP", "VIX", "VTV"]) in ASKED, ASKED)
t.ok("...the market's breadth (stocks that matched), the other lists", "Tăng 4 · Giảm 3 · Trần 3 · Sàn 2 (HOSE+HNX+UPCoM, mã đã khớp)" in lines
     and lines[-1] == "Khác: /top kl · gt · tang · giam · tran · san · thêm sàn hoặc số mã: /top kl hose 30", r)

# ── 2b. top GT, top tăng, top giảm (v1.27.0) ──
r = top.command("giá trị", now=NOW)
lines = r.splitlines()
codes = [line.split()[2] for line in lines[1:10]]
t.ok("top GT: by matched value (the board's, else price × volume)", lines[0] == "💰 Top 9 giá trị khớp · HOSE+HNX+UPCoM · lúc 10:40 20/11 (đang khớp lệnh)"
     and codes == ["HPG", "VIX", "KLB", "SHS", "SGB", "VTV", "TOP", "POB", "KDM"]
     and lines[5] == "5. 🟣 SGB 16.600 +14,48% · KL 326.800 · GT 5,42 tỷ · Sài Gòn Công thương", r)
r = top.command("tăng", now=NOW)
lines = r.splitlines()
t.ok("top tăng: by % against the reference, matched for 1 billion at least (POB's 100 shares at the ceiling left out)",
     lines[0] == "🚀 Top 3 tăng mạnh · HOSE+HNX+UPCoM · lúc 10:40 20/11 (đang khớp lệnh)"
     and lines[1] == "1. 🟣 SGB 16.600 +14,48% · KL 326.800 · GT 5,42 tỷ · Sài Gòn Công thương"
     and lines[2].startswith("2. 🟣 KLB 14.450 +6,64%") and lines[3].startswith("3. 🟢 HPG 20.150 +0,50%")
     and "POB" not in r and "Theo % so với tham chiếu; chỉ mã khớp từ 1 tỷ đồng trở lên." in lines, r)
r = top.command("giảm mạnh", now=NOW)
lines = r.splitlines()
t.ok("top giảm: the losers, the floor's 🔵; KDM's 100 shares left out", lines[0].startswith("📉 Top 2 giảm mạnh · HOSE+HNX+UPCoM")
     and lines[1].startswith("1. 🔵 VTV 5.200 -8,77% · KL 994.300 · GT 5,17 tỷ") and lines[2].startswith("2. 🔴 VIX 11.850 -0,84%")
     and "KDM" not in r, r)
r = top.command("tang hnx", now=NOW)
t.ok("no gainer there: said so", r.splitlines()[0] == "🚀 Không có mã tăng · HNX · lúc 10:40 20/11 (đang khớp lệnh)", r)
r = top.command("giam 1", now=NOW)
t.ok("a count", r.splitlines()[0].startswith("📉 Top 1 giảm mạnh") and "2. " not in r, r)

# ── 3. top trần, top sàn ──
r = top.command("trần", now=NOW)
lines = r.splitlines()
t.ok("top trần: the count, by exchange", lines[0] == "🟣 3 mã tăng trần · HOSE+HNX+UPCoM · lúc 10:40 20/11 (đang khớp lệnh)"
     and lines[1] == "   HOSE 1 · UPCoM 2", r)
t.ok("...the most traded first; the bids at the ceiling only when the best bid is the ceiling",
     lines[2] == "🟣 KLB 14.450 +6,64% · KL 2,04 triệu · KienlongBank"
     and lines[3] == "🟣 SGB 16.600 +14,48% · KL 326.800 · dư mua 2.200 · Sài Gòn Công thương"
     and lines[4] == "🟣 POB 34.500 +15,00% · KL 100 · PVOIL Hưng Yên", r)
t.ok("...what the queue means", "Xếp theo khối lượng khớp; dư mua: lệnh mua chờ ở giá trần." in lines, r)
t.ok("...the snapshot reused: one board download for the two lists", [a[0] for a in ASKED].count("board") == 1, ASKED)
r = top.command("giảm sàn", now=NOW)
lines = r.splitlines()
t.ok("top sàn: the asks queued at the floor", lines[0] == "🔵 2 mã giảm sàn · HOSE+HNX+UPCoM · lúc 10:40 20/11 (đang khớp lệnh)"
     and lines[1] == "   HNX 2" and lines[2] == "🔵 VTV 5.200 -8,77% · KL 994.300 · dư bán 33.000 · Năng lượng và Môi trường VI…"
     and lines[3] == "🔵 KDM 11.500 -9,45% · KL 100 · dư bán 475.500 · Tập đoàn GCL"
     and "dư bán: lệnh bán chờ ở giá sàn" in r, r)

# ── 4. an exchange, a count ──
r = top.command("kl hnx", now=NOW)
t.ok("an exchange: its stocks only, its counts", r.splitlines()[0].startswith("📊 Top 3 khối lượng · HNX ·")
     and "1. 🟡 SHS" in r and "2. 🔵 VTV" in r and "HPG" not in r and "Tăng 0 · Giảm 2 · Trần 0 · Sàn 2 (HNX, mã đã khớp)" in r, r)
r = top.command("trần hnx", now=NOW)
t.ok("no stock at the ceiling there: said so", r.splitlines()[0] == "🟣 Không có mã tăng trần · HNX · lúc 10:40 20/11 (đang khớp lệnh)", r)
r = top.command("sàn HOSE", now=NOW)
t.ok("'sàn HOSE' alone: the floor list on HOSE", r.splitlines()[0].startswith("🔵 Không có mã giảm sàn · HOSE"), r)
r = top.command("kl 2", now=NOW)
t.ok("a count: that many rows", r.splitlines()[0].startswith("📊 Top 2 khối lượng") and "3. " not in r, r)
r = top.command("tran 1", now=NOW)
t.ok("a list longer than its rows: the rest named on one line", "Còn 2 mã: SGB, POB" in r and "🟣 SGB" not in r, r)
r = top.command("kl 100", now=NOW)
t.ok("more than MAX_ROWS asked: capped, said so", f"(Mỗi lần xem tối đa {top.MAX_ROWS} mã.)" in r, r[-200:])
try:
    top.command("nên mua", now=NOW)
    t.ok("a word that is no list: its usage", False)
except ValueError as exc:
    t.ok("a word that is no list: its usage", str(exc) == top.USAGE, exc)

# ── 5. outside the session, sources down ──
fresh()
r = top.command("kl", now=at("2026-11-21", 20, 0))
t.ok("the weekend: the board's last session, its date", r.splitlines()[0] == "📊 Top 9 khối lượng · HOSE+HNX+UPCoM · phiên 20/11 (đã đóng cửa)", r)
fresh()
STATE["no_match"] = True
r = top.command("trần", now=at("2026-11-23", 8, 50))
STATE["no_match"] = False
t.ok("the board reset for the new session (no match yet): VNDirect's last posted session, said so",
     ("vnd", "2026-11-20") in ASKED and r.splitlines()[0] == "🟣 1 mã tăng trần · HOSE+HNX+UPCoM · phiên 20/11 (đã đóng cửa)"
     and "🟣 SGB 16.600 +14,48% · KL 326.800 · Sài Gòn Công thương" in r
     and "Bảng giá VCI chưa có khớp lệnh: số liệu phiên gần nhất VNDirect đã đăng." in r, r)
fresh()
STATE["board_down"] = True
r = top.command("kl", now=at(DAY, 16, 0))
t.ok("the board down after the close: VNDirect's session of today (posted from 15:15), no ETF",
     ("vnd", DAY) in ASKED and "1. 🟢 HPG 20.150 +0,50%" in r and "E1VFVN30" not in r, r)
fresh()
STATE["listing_down"] = True
r = top.command("kl", now=at(DAY, 16, 0))
t.ok("the listing down too: VNDirect's rows without names (ETF not told apart), no board asked",
     "HPG 20.150" in r and not [a for a in ASKED if a[0] == "board"], r)
fresh()
STATE["vnd_down"] = True
r = top.command("kl", now=at(DAY, 16, 0))
STATE.update(board_down=False, listing_down=False, vnd_down=False)
t.ok("every source down: said so", r.startswith("⚠️ Chưa lấy được bảng giá toàn thị trường"), r)
t.ok("...and not kept: the next request asks again", "snap" not in top._cache)

# the cache: 20 seconds in the session
fresh()
top.command("kl", now=NOW)
top._cache["snap"] = (time.monotonic() - top.CACHE_LIVE - 1, top._cache["snap"][1], top._cache["snap"][2])
top.command("kl", now=NOW)
t.ok("a snapshot older than CACHE_LIVE in the session: fetched again", [a[0] for a in ASKED].count("board") == 2, ASKED)

# ── 6. the vendors' parsing ──
from tradingagents.dataflows.vendors import flows, http  # noqa: E402

VCI_ROW = {"listingInfo": {"symbol": "GEE", "ceiling": 64700, "floor": 56300, "refPrice": 60500, "board": "HSX",
                           "tradingDate": "2026-12-03", "organName": "Công ty Cổ phần Điện lực Gelex",
                           "organShortName": "Điện lực Gelex"},
           "bidAsk": {"bidPrices": [{"price": 58900, "volume": 1100}, {"price": 58800, "volume": 300}],
                      "askPrices": [{"price": 59000, "volume": 1700}]},
           "matchPrice": {"symbol": "GEE", "matchPrice": 58900, "accumulatedVolume": 358200, "accumulatedValue": 21246.25,
                          "openPrice": 60500, "highest": 60800, "lowest": 58600}}
real_post, real_get = http.post_json, http.get_json
http.post_json = lambda *a, **k: [VCI_ROW, {"listingInfo": {"symbol": "NEW", "board": "UPCOM"}, "matchPrice": {"matchPrice": 0}}]
board = vci.fetch_board(["GEE", "NEW"])
t.ok("VCI board: price, reference, exchange, volume as before", {k: board["GEE"][k] for k in ("price", "ref", "exchange", "volume")}
     == {"price": 58900.0, "ref": 60500.0, "exchange": "HOSE", "volume": 358200.0}, board["GEE"])
t.ok("...ceiling, floor, open/high/low, the value in VND (millions on the board), the session's day, the names, best levels",
     board["GEE"]["ceiling"] == 64700 and board["GEE"]["floor"] == 56300 and board["GEE"]["open"] == 60500
     and board["GEE"]["high"] == 60800 and board["GEE"]["low"] == 58600 and board["GEE"]["value"] == 21_246_250_000
     and board["GEE"]["day"] == "2026-12-03" and board["GEE"]["name"] == "Công ty Cổ phần Điện lực Gelex"
     and board["GEE"]["short_name"] == "Điện lực Gelex" and board["GEE"]["bid1"] == (58900, 1100)
     and board["GEE"]["ask1"] == (59000, 1700), board["GEE"])
t.ok("...a code with no match yet: None, not 0", board["NEW"]["price"] is None and board["NEW"]["volume"] is None
     and board["NEW"]["ceiling"] is None and board["NEW"]["day"] is None and board["NEW"]["bid1"] is None, board["NEW"])
http.get_json = lambda *a, **k: {"data": [
    {"code": "GEE", "floor": "HOSE", "adClose": 60.5, "close": 60.5, "nmValue": 7.17e10, "nmVolume": 1199900.0,
     "date": "2026-12-02", "basicPrice": 59.1, "ceilingPrice": 63.2, "floorPrice": 55.0},
    {"code": "OLD", "floor": "HOSE", "adClose": 9.0, "close": 9.0, "nmValue": 1e6, "nmVolume": 100.0, "date": "2026-12-02"}]}
day_rows = flows.fetch_market_day("2026-12-02")
http.post_json, http.get_json = real_post, real_get
t.ok("VNDirect's market day: the session's reference, ceiling and floor in VND; 0 when missing",
     day_rows[0]["ref_price"] == 59100 and day_rows[0]["ceiling_price"] == 63200 and day_rows[0]["floor_price"] == 55000
     and day_rows[1]["ref_price"] == 0 and day_rows[1]["ceiling_price"] == 0 and day_rows[0]["raw"] == 60500, day_rows)

# ── 7. Telegram and Zoom ──
FIXED = NOW
vn_rules.now_vn = lambda: FIXED
quote._board = lambda codes: {}
quote._bars = lambda code, start, end: pd.DataFrame(
    [("2026-11-19", 5000, 5000, 5000, 5000, 1000), ("2026-11-20", 5000, 5100, 4900, 5100, 2000)],
    columns=["Date", "Open", "High", "Low", "Close", "Volume"])
quote._tick = lambda code, day: None
SENT = []


def fake_call(method, http_timeout=30, **params):
    SENT.append((method, params))
    return {}


bot = tb.TelegramBot(wh.SETTINGS, wh.JobQueue(wh.SETTINGS), wh.Watchlist(wh.SETTINGS))
bot._call = fake_call


def last(chat=111):
    found = [p["text"] for m, p in SENT if m == "sendMessage" and p["chat_id"] == chat]
    return found[-1] if found else ""


def msg(text, user=111):
    return {"chat": {"id": user}, "from": {"id": user}, "text": text}


fresh()
for text, head in (("/top", "📊 Top 9 khối lượng"), ("/top kl hose", "📊 Top 3 khối lượng · HOSE"), ("/topkl", "📊 Top 9 khối lượng"),
                   ("/toptran", "🟣 3 mã tăng trần"), ("/topsan hnx", "🔵 2 mã giảm sàn · HNX"), ("/toptran sàn upcom", "🟣 2 mã tăng trần · UPCoM"),
                   ("top trần", "🟣 3 mã tăng trần"), ("Top khối lượng hôm nay?", "📊 Top 9 khối lượng"),
                   ("top sàn HNX", "🔵 2 mã giảm sàn · HNX"), ("/top@VnBot tran", "🟣 3 mã tăng trần"),
                   ("/topgt", "💰 Top 9 giá trị khớp"), ("/toptang", "🚀 Top 3 tăng mạnh"), ("/topgiam hnx", "📉 Top 1 giảm mạnh · HNX"),
                   ("/top tăng", "🚀 Top 3 tăng mạnh"), ("top tăng", "🚀 Top 3 tăng mạnh"), ("top giảm mạnh nhất", "📉 Top 2 giảm mạnh"),
                   ("top giá trị", "💰 Top 9 giá trị khớp")):
    bot._handle(msg(text))
    t.ok(f"Telegram {text!r}: {head}", last().startswith(head), last()[:80])
bot._handle(msg("TOP"))
t.ok("Telegram 'TOP' alone: still the price of the stock TOP", last().startswith("💹 Giá realtime") and "TOP: 5.100" in last(), last()[:120])
bot._handle(msg("/top hpg"))
t.ok("'/top hpg': a price lookup (TOP and HPG), as before the command", "TOP: 5.100" in last() and "HPG: 5.100" in last(), last()[:200])
bot._handle(msg("/top nên mua"))
t.ok("'/top nên mua': the usage", last() == "⚠️ " + top.USAGE, last())
bot._handle(msg("/top tran", user=222))
t.ok("a stranger: refused", last(222).startswith("Bot chưa cho phép"))
help_text = bot._help()
t.ok("the help lists /top, still one message", "/top kl|gt|tang|giam|tran|san - top thị trường" in help_text
     and len(help_text) <= tb.MAX_MESSAGE, len(help_text))
from vnbot import pages  # noqa: E402

t.ok("/docs lists it", "<code>top kl · top gt · top tang · top giam · top tran · top san</code>" in pages.docs_body())

app, zoom, handled, _, _, sw = wh.build()
zoom.handler = bot.zoom_command
bot.zoom = zoom
zoom.pair("a@xmpp.zoom.us", "A")
from fastapi.testclient import TestClient  # noqa: E402

zc = TestClient(app, raise_server_exceptions=False)
body = json.dumps({"event": "bot_notification", "payload": {
    "userJid": "a@xmpp.zoom.us", "cmd": "top tran", "userName": "A", "accountId": "acc", "toJid": "bot@xmpp.zoom.us",
    "messageId": "m1"}}).encode()
zc.post("/webhook/zoom", content=body, headers=wh.sign("zsecret", body))
end = time.monotonic() + 10
while zoom.queue.empty() and time.monotonic() < end:
    time.sleep(0.02)
got = zoom.queue.get_nowait()[1] if not zoom.queue.empty() else ""
t.ok("Zoom 'top tran': the list back to Zoom", got.startswith("🟣 3 mã tăng trần"), got[:80])

t.done()
