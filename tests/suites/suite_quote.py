"""Gõ mã là có giá (vnbot/quote.py), offline: DNSE faked (nến ngày và tick khớp gần nhất).

- which messages are a price lookup: "FPT", "fpt hpg", "giá FPT?", "/FPT", "/fpt@Bot", VNINDEX/VNI/VN-Index,
  VN30, HNX, UPCOM, commas; anything with another word ("FPT có nên mua", "hello", "help") is not;
- the reply: realtime only during the session (tick of today, its phase named), the last close outside
  (weekend, after 15:00, before 9:00, a holiday weekday), the session's date when it is not today;
  change and % against the previous close, open/high/low/volume, Vietnamese numbers; an index with
  decimals and no tick asked; a match today before the chart has today's bar; a new listing (no
  previous close); an unknown code said so with the coin hint; DNSE down said so; at most 5 codes;
- Telegram and Zoom: a message of codes gets the prices, a sentence the companion (suite_hoidap), a lone
  unknown command the command list as before,
  "/alt ..." with no bridge never read as codes, a stranger gets nothing;
- intraday candles (v1.27.0): "GEX 1h", "GEX 30m", "gex 30 phút", "GEX 1h 3d" from one-minute bars (DNSE,
  VCI's when DNSE fails), grouped on the clock (ATO in the first candle, ATC in the last), each against the
  candle before, the forming one marked; an index (VNINDEX) during the session from its minutes when the
  daily chart has no bar of today yet.
"""
import time

import _common  # noqa: F401 - clean env, no .env, offline, temp folder, repo on sys.path

_common.need("httpx")
import os  # noqa: E402

os.environ.update({"TELEGRAM_TOKEN": "123456789:AAHdqTcvCH1vGWJxfSeofSAs0K5PALDsawQ", "TELEGRAM_ALLOWED_IDS": "111"})
from datetime import datetime  # noqa: E402

import pandas as pd  # noqa: E402

import _web_harness as wh  # noqa: E402
from tradingagents.dataflows.errors import NoMarketDataError, VendorUnavailableError  # noqa: E402
from tradingagents.market import vn_rules  # noqa: E402
from vnbot import quote  # noqa: E402
from vnbot import telegram_bot as tb  # noqa: E402

t = _common.Checks()


def at(day, hh, mm):
    return datetime(int(day[:4]), int(day[5:7]), int(day[8:10]), hh, mm, tzinfo=vn_rules.VN_TZ)


# ── DNSE faked: BARS[code] = [(date, open, high, low, close, volume)], TICKS[(code, day)] = price ──
BARS = {
    "FPT": [("2026-11-18", 47000, 47500, 46800, 46950, 16204800), ("2026-11-19", 46950, 47950, 45600, 45700, 18437700),
            ("2026-11-20", 45600, 46000, 44650, 45000, 15670800)],
    "HPG": [("2026-11-19", 20400, 20600, 20300, 20450, 9000000), ("2026-11-20", 20300, 20500, 20150, 20450, 15650000)],
    "VNINDEX": [("2026-11-19", 1700.0, 1702.16, 1683.43, 1689.62, 642165100),
                ("2026-11-20", 1671.25, 1688.79, 1666.41, 1688.79, 719800000)],
    "NEW": [("2026-11-20", 10000, 11500, 10000, 11000, 120000)],
}
TICKS = {}
CALLS = []
DOWN = set()


def fake_bars(code, start, end):
    CALLS.append(("bars", code, start, end))
    if code in DOWN:
        raise VendorUnavailableError("DNSE request failed: timeout")
    rows = [r for r in BARS.get(code, []) if start <= r[0] <= end]
    if code not in BARS:
        raise NoMarketDataError(code, code, "DNSE does not know this symbol")
    if not rows:
        raise NoMarketDataError(code, code, "no bars")
    return pd.DataFrame(rows, columns=["Date", "Open", "High", "Low", "Close", "Volume"])


def fake_tick(code, day):
    CALLS.append(("tick", code, day))
    return TICKS.get((code, day))


quote._bars, quote._tick = fake_bars, fake_tick
STOCK_DAYS = {}                  # VNDirect's sessions as traded: code -> rows (Date, Close, Ref, High, Low, Volume)
VND_DOWN = set()


def fake_stock_days(code, start, end):
    CALLS.append(("vnd", code, start, end))
    if code in VND_DOWN:
        raise VendorUnavailableError("VNDirect request failed: timeout")
    rows = [r for r in STOCK_DAYS.get(code, []) if start <= r["Date"] <= end]
    return pd.DataFrame(rows, columns=["Date", "Exchange", "Ref", "Ceiling", "Floor", "Open", "High", "Low", "Close",
                                       "Volume", "Value", "PutThroughVolume"])


quote._stock_days = fake_stock_days
MINUTES = {}                     # one-minute bars: code -> [{time, open, high, low, close, volume}]
MIN_DOWN = {}                    # source ("dnse", "vci") -> the error it raises


def fake_minutes(code, start, end):
    CALLS.append(("minutes", code, start, end))
    if "dnse" in MIN_DOWN:
        raise MIN_DOWN["dnse"]
    rows = [b for b in MINUTES.get(code, []) if start <= b["time"].strftime("%Y-%m-%d") <= end]
    if not rows:
        raise NoMarketDataError(code, code, "no minute bars")
    return rows


def fake_minutes_vci(code, count):
    CALLS.append(("minutes_vci", code, count))
    if "vci" in MIN_DOWN:
        raise MIN_DOWN["vci"]
    rows = MINUTES.get(code, [])[-count:]
    if not rows:
        raise NoMarketDataError(code, code, "no minute bars")
    return rows


quote._minutes, quote._minutes_vci = fake_minutes, fake_minutes_vci

# ── 1. which messages are a price lookup ──
cases = {"FPT": ["FPT"], "fpt hpg": ["FPT", "HPG"], "Giá FPT?": ["FPT"], "gia fpt": ["FPT"], "/FPT": ["FPT"],
         "/fpt@VnBot": ["FPT"], "fpt, hpg, vcb": ["FPT", "HPG", "VCB"], "FPT FPT": ["FPT"], "VNINDEX": ["VNINDEX"],
         "vn-index": ["VNINDEX"], "VNI": ["VNINDEX"], "vn30 hnx": ["VN30", "HNX"], "upcom": ["UPCOM"]}
for text, want in cases.items():
    t.ok(f"{text!r} is a price lookup: {want}", quote.stock_codes(text) == want, quote.stock_codes(text))
for text in ("FPT có nên mua", "hello", "help", "ok", "", "/", "giá", "giá vàng hôm nay", "E1VFVN30", "alt status",
             "7d", "14D", "FPT có nên mua 7d"):
    t.ok(f"{text!r} is not", quote.stock_codes(text) is None, quote.stock_codes(text))

# ── 2. during the session: the tick ──
TICKS[("FPT", "2026-11-20")] = 45300
CALLS.clear()
r = quote.stocks_reply("FPT", now=at("2026-11-20", 10, 32))
t.ok("in the session: 'realtime' with the time and the phase", r.splitlines()[0] == "💹 Giá realtime lúc 10:32 20/11 (đang khớp lệnh)", r)
t.ok("...the tick, against yesterday's close, Vietnamese numbers; open/high/low/volume of the session",
     r.splitlines()[1] == "🔴 FPT: 45.300 -400 (-0,88%)"
     and r.splitlines()[2] == "   TC 45.700 · Mở 45.600 · Cao 46.000 · Thấp 44.650 · KL 15,67 triệu", r)
t.ok("...bars of the last 20 days and today's tick asked", ("bars", "FPT", "2026-10-31", "2026-11-20") in CALLS
     and ("tick", "FPT", "2026-11-20") in CALLS, CALLS)
for hh, mm, phase in ((9, 5, "phiên ATO"), (12, 0, "nghỉ trưa"), (14, 35, "phiên ATC"), (14, 50, "sau ATC, giao dịch thoả thuận")):
    head = quote.stocks_reply("FPT", now=at("2026-11-20", hh, mm)).splitlines()[0]
    t.ok(f"{hh}:{mm:02d}: {phase}", head.endswith(f"({phase})"), head)
del TICKS[("FPT", "2026-11-20")]
r = quote.stocks_reply("HPG", now=at("2026-11-20", 10, 0))
t.ok("no tick yet: the close of today's bar; unchanged is 🟡 0 (0,00%)", r.splitlines()[1] == "🟡 HPG: 20.450 0 (0,00%)", r)

# a match today, the chart not yet: price = tick, reference = the last close, no session detail
TICKS[("FPT", "2026-11-23")] = 45900
r = quote.stocks_reply("fpt", now=at("2026-11-23", 9, 20))
t.ok("a match today before the chart's bar: the tick against the last close, the reference only",
     r.splitlines()[1:] == ["🟢 FPT: 45.900 +900 (+2,00%)", "   TC 45.000"], r)
del TICKS[("FPT", "2026-11-23")]

# ── 3. outside the session: the last close, its date ──
for label, now in (("weekend", at("2026-11-21", 20, 15)), ("before 9:00", at("2026-11-23", 8, 15)),
                   ("holiday weekday 10:00 (24/11)", at("2026-11-24", 10, 0))):
    CALLS.clear()
    r = quote.stocks_reply("FPT", now=now)
    t.ok(f"{label}: no 'realtime', the last close with its session's date",
         "ngoài giờ giao dịch: giá đóng cửa phiên gần nhất" in r.splitlines()[0]
         and r.splitlines()[1] == "🔴 FPT: 45.000 -700 (-1,53%) · phiên 20/11", r)
    if label != "holiday weekday 10:00 (24/11)":
        t.ok(f"{label}: no tick asked", not [c for c in CALLS if c[0] == "tick"], CALLS)
r = quote.stocks_reply("FPT", now=at("2026-11-20", 16, 0))
t.ok("after 15:00 the same day: the close, no date (it is today's)",
     "ngoài giờ" in r.splitlines()[0] and r.splitlines()[1] == "🔴 FPT: 45.000 -700 (-1,53%)", r)

# ── 4. an index, a new listing, unknown, DNSE down, too many ──
CALLS.clear()
r = quote.stocks_reply("vnindex", now=at("2026-11-20", 10, 32))
t.ok("an index: points with decimals, no tick asked", r.splitlines()[1] == "🔴 VNINDEX: 1.688,79 điểm -0,83 (-0,05%)"
     and r.splitlines()[2].startswith("   TC 1.689,62 · Mở 1.671,25") and not [c for c in CALLS if c[0] == "tick"], r)
r = quote.stocks_reply("NEW", now=at("2026-11-20", 16, 0))
t.ok("a first session (no previous close): the price, no change", r.splitlines()[1] == "⚪ NEW: 11.000"
     and r.splitlines()[2] == "   Mở 10.000 · Cao 11.500 · Thấp 10.000 · KL 120.000", r)
r = quote.stocks_reply("XYZ FPT", now=at("2026-11-20", 16, 0))
t.ok("an unknown code: said so, the others answered, the coin hint at the end",
     "❔ XYZ: không có mã này trên HOSE/HNX/UPCoM" in r and "🔴 FPT: 45.000" in r
     and r.splitlines()[-1] == "Giá coin: gõ alt btc. Danh sách lệnh: /trogiup.", r)
DOWN.add("FPT")
r = quote.stocks_reply("FPT HPG", now=at("2026-11-20", 16, 0))
DOWN.clear()
t.ok("DNSE down for one: said so, the other answered, no coin hint",
     "⚠️ FPT: chưa lấy được giá (nguồn giá DNSE không trả lời), thử lại sau ít phút" in r and "HPG: 20.450" in r
     and "Giá coin" not in r, r)
CALLS.clear()
r = quote.stocks_reply("FPT HPG VNINDEX NEW AAA BBB CCC", now=at("2026-11-20", 16, 0))
t.ok("more than 5 codes: the first 5, said so", r.splitlines()[-2] == "(Mỗi lần tra tối đa 5 mã.)"
     and "AAA" in r and "BBB" not in r and {c[1] for c in CALLS} == {"FPT", "HPG", "VNINDEX", "NEW", "AAA"}, r)
t.ok("not a lookup: None (the command list)", quote.stocks_reply("hello") is None)

# ── 5. Telegram and Zoom ──
FIXED = at("2026-11-20", 10, 32)
vn_rules.now_vn = lambda: FIXED
TICKS[("FPT", "2026-11-20")] = 45300
SENT = []


def fake_call(method, http_timeout=30, **params):
    SENT.append((method, params))
    return {}


bot = tb.TelegramBot(wh.SETTINGS, wh.JobQueue(wh.SETTINGS), wh.Watchlist(wh.SETTINGS))
bot._call = fake_call


def last(chat):
    found = [p["text"] for m, p in SENT if m == "sendMessage" and p["chat_id"] == chat]
    return found[-1] if found else ""


def msg(user, chat, text):
    return {"chat": {"id": chat}, "from": {"id": user}, "text": text}


bot._handle(msg(111, 111, "FPT"))
t.ok("Telegram 'FPT': the price, not the command list", last(111).startswith("💹 Giá realtime lúc 10:32 20/11")
     and "🔴 FPT: 45.300 -400 (-0,88%)" in last(111), last(111))
bot._handle(msg(111, 111, "giá fpt hpg"))
t.ok("Telegram 'giá fpt hpg': both", "FPT: 45.300" in last(111) and "HPG: 20.450" in last(111), last(111))
help_text = bot._help()
for text in ("hello", "/khongcolenhnay"):
    bot._handle(msg(111, 111, text))
    t.ok(f"Telegram {text!r}: the command list as before", last(111) == help_text, last(111)[:80])
bot._handle(msg(111, 111, "FPT có nên mua không"))
t.ok("Telegram 'FPT có nên mua không': the companion (vnbot.hoidap), not the command list",
     last(111).startswith("🤝 ") and "FPT" in last(111), last(111)[:80])
t.ok("the command list names the lookup", "FPT · FPT HPG - giá realtime · FPT 7d - 7 phiên · FPT 1h - nến 1h · /alt btc · /alt btc 7d - giá coin OKX"
     in help_text, help_text[:300])
n = len(CALLS)
for text in ("/alt btc", "alt btc", "Alt BTC", "altcoin eth"):
    bot._handle(msg(111, 111, text))
    t.ok(f"no bridge: {text!r} is never read as stock codes", last(111) == help_text and len(CALLS) == n)
bot._handle(msg(222, 222, "FPT"))
t.ok("a stranger: refused, no price", last(222).startswith("Bot chưa cho phép") and len(CALLS) == n, last(222))
bot._handle(msg(111, 111, "/nhanh"))
t.ok("a stock command still runs as before (/nhanh without a code: its own error)", last(111) != help_text
     and "FPT: 45.300" not in last(111), last(111))

app, zoom, handled, _, _, sw = wh.build()
zoom.handler = bot.zoom_command
bot.zoom = zoom
zoom.pair("a@xmpp.zoom.us", "A")
from fastapi.testclient import TestClient  # noqa: E402
import json  # noqa: E402

zc = TestClient(app, raise_server_exceptions=False)
body = json.dumps({"event": "bot_notification", "payload": {
    "userJid": "a@xmpp.zoom.us", "cmd": "fpt", "userName": "A", "accountId": "acc", "toJid": "bot@xmpp.zoom.us",
    "messageId": "m1"}}).encode()
zc.post("/webhook/zoom", content=body, headers=wh.sign("zsecret", body))
end = time.monotonic() + 10
while zoom.queue.empty() and time.monotonic() < end:
    time.sleep(0.02)
got = zoom.queue.get_nowait()[1] if not zoom.queue.empty() else ""
t.ok("Zoom 'fpt' (the '/' Zoom adds): the price back to Zoom", "🔴 FPT: 45.300 -400 (-0,88%)" in got, got)

# ── 6. several sessions: "FPT 7d" ──
periods = {"FPT 7d": (["FPT"], 7), "fpt 14D": (["FPT"], 14), "fpt hpg 7d": (["FPT", "HPG"], 7), "/fpt 7d": (["FPT"], 7),
           "giá FPT 7 ngày": (["FPT"], 7), "FPT 7ngày": (["FPT"], 7), "FPT 2w": (["FPT"], 10), "FPT 2 tuần": (["FPT"], 10),
           "VNINDEX 1m": (["VNINDEX"], 22), "7d FPT": (["FPT"], 7), "FPT 10 phiên": (["FPT"], 10), "FPT": (["FPT"], None)}
for text, want in periods.items():
    t.ok(f"{text!r}: {want}", quote.parse_lookup(text) == want, quote.parse_lookup(text))
t.ok("stock_codes still gives the codes of 'FPT 7d'", quote.stock_codes("FPT 7d") == ["FPT"])

# VNDirect's sessions as traded, with each session's reference; an ex-date on 20/11 (cash dividend 1.000đ)
DAYS7 = ["2026-11-11", "2026-11-12", "2026-11-13", "2026-11-16", "2026-11-17", "2026-11-18", "2026-11-19", "2026-11-20"]
CLOSE7 = [50_000, 50_500, 51_000, 50_000, 49_000, 49_500, 48_500, 47_000]
REF7 = [49_800, 50_000, 50_500, 51_000, 50_000, 49_000, 49_500, 47_500]          # 20/11: 48.500 - 1.000
STOCK_DAYS["FPT"] = [{"Date": d, "Exchange": "HOSE", "Ref": float(r), "Ceiling": 0.0, "Floor": 0.0, "Open": float(c),
                      "High": float(c + 300), "Low": float(c - 300), "Close": float(c), "Volume": 1_000_000.0 * (i + 1),
                      "Value": 0.0, "PutThroughVolume": 0.0} for i, (d, c, r) in enumerate(zip(DAYS7, CLOSE7, REF7))]
CALLS.clear()
r = quote.stocks_reply("FPT 7d", now=at("2026-11-21", 20, 0))
lines = r.splitlines()
t.ok("FPT 7d on a weekend: the header, the last 7 sessions as traded, newest first",
     lines[0] == "📅 Giá 7 phiên gần nhất · lúc 20:00 21/11 (giá đóng cửa)"
     and lines[2].startswith("🔴 FPT: 47.000 ") and "sau 7 phiên (12/11 – 20/11)" in lines[2]
     and lines[5] == "   20/11: 47.000 🔴 -1,05% · KL 8,00 triệu · GDKHQ"
     and lines[6] == "   19/11: 48.500 🔴 -2,02% · KL 7,00 triệu" and lines[11] == "   12/11: 50.500 🟢 +1,00% · KL 2,00 triệu", r)
growth = 1.0
for c, ref in zip(CLOSE7[1:], REF7[1:]):
    growth *= c / ref
t.ok("...across an ex-date: the % compounded over each session's reference, no VND difference, the ex-date named",
     f"FPT: 47.000 {quote._signed((growth - 1) * 100, 2)}% sau 7 phiên" in lines[2]
     and lines[3] == "   Qua ngày GDKHQ 20/11: % cả kỳ cộng dồn theo giá tham chiếu từng phiên, không tính phần chia cổ tức/quyền", r)
t.ok("...high, low (with their days), the average volume", lines[4] == "   Cao nhất 51.300 (13/11) · Thấp nhất 46.700 (20/11) · KL TB 5,00 triệu", lines[4])
t.ok("...VNDirect asked, not DNSE, no tick outside the session", [c[0] for c in CALLS] == ["vnd"], CALLS)
t.ok("...the footer: traded prices, the other periods", "Giá khớp thực tế từng phiên (VNDirect)" in r and "Kỳ khác: FPT 14d" in r)
r = quote.stocks_reply("FPT 3d", now=at("2026-11-19", 20, 0))
t.ok("no ex-date in the window: the VND change against the first session's reference, and the %",
     "🔴 FPT: 48.500 -1.500 (-3,00%) sau 3 phiên (17/11 – 19/11)" in r and "Qua ngày GDKHQ" not in r and "GDKHQ" not in r, r)

# in the session: VNDirect has not posted today; DNSE's forming bar and the last match close it
# VNDirect's 18/11 and 19/11 as DNSE's fake bars have them (no ex-date)
STOCK_DAYS["FPT"] = [{"Date": d, "Exchange": "HOSE", "Ref": ref, "Ceiling": 0.0, "Floor": 0.0, "Open": o, "High": h, "Low": lo,
                      "Close": c, "Volume": v, "Value": 0.0, "PutThroughVolume": 0.0}
                     for d, ref, o, h, lo, c, v in (("2026-11-18", 47_000.0, 47_000.0, 47_500.0, 46_800.0, 46_950.0, 16_204_800.0),
                                                    ("2026-11-19", 46_950.0, 46_950.0, 47_950.0, 45_600.0, 45_700.0, 18_437_700.0))]
TICKS[("FPT", "2026-11-20")] = 45_300
CALLS.clear()
r = quote.stocks_reply("fpt 3d", now=at("2026-11-20", 10, 32))
lines = r.splitlines()
t.ok("in the session: the header says so, today's row from the last match against DNSE's previous close, '(đang khớp)'",
     lines[0] == "📅 Giá 3 phiên gần nhất · lúc 10:32 20/11 (phiên hôm nay theo giá khớp, đang chạy)"
     and lines[4] == "   20/11: 45.300 🔴 -0,88% · KL 15,67 triệu (đang khớp)", r)
t.ok("...the period against the first session's reference",
     lines[2] == "🔴 FPT: 45.300 -1.700 (-3,62%) sau 3 phiên (18/11 – 20/11)", lines[2])
t.ok("...today's high/low from the forming bar; the session's volume out of the average",
     lines[3] == "   Cao nhất 47.950 (19/11) · Thấp nhất 44.650 (20/11) · KL TB 17,32 triệu", lines[3])
t.ok("...asked: VNDirect, DNSE's bars, the tick", {c[0] for c in CALLS} == {"vnd", "bars", "tick"}, CALLS)
del TICKS[("FPT", "2026-11-20")]

# an index, VNDirect down, unknown, too many sessions
CALLS.clear()
r = quote.stocks_reply("VNINDEX 2d", now=at("2026-11-21", 20, 0))
t.ok("an index: DNSE's points, the reference the close before, VNDirect not asked",
     "🔴 VNINDEX: 1.688,79 điểm -0,83 (-0,05%) sau 1 phiên (19/11 – 20/11)" in r
     and "   20/11: 1.688,79 🔴 -0,05% · KL 719,80 triệu" in r and "   19/11: 1.689,62 · KL 642,17 triệu" in r
     and not [c for c in CALLS if c[0] == "vnd"], r)
VND_DOWN.add("FPT")
r = quote.stocks_reply("FPT 2d", now=at("2026-11-21", 20, 0))
VND_DOWN.clear()
t.ok("VNDirect down: DNSE's adjusted bars, said so", "🔴 FPT: 45.000 -1.950 (-4,15%) sau 2 phiên (19/11 – 20/11)" in r
     and "Mã ghi giá DNSE đã điều chỉnh cổ tức/thưởng" in r, r)
r = quote.stocks_reply("XYZ 7d", now=at("2026-11-21", 20, 0))
t.ok("an unknown code: said so, the coin hint", "❔ XYZ: không có mã này trên HOSE/HNX/UPCoM" in r and "Giá coin: gõ alt btc" in r, r)
r = quote.stocks_reply("FPT 100d", now=at("2026-11-21", 20, 0))
t.ok("more than 60 sessions: 60, said so", r.splitlines()[0].startswith("📅 Giá 60 phiên gần nhất")
     and "(Mỗi lần xem tối đa 60 phiên.)" in r, r[:200])
r = quote.stocks_reply("NEW 7d", now=at("2026-11-21", 20, 0))
t.ok("a stock listed for fewer sessions than asked: its sessions, no change without a reference",
     "⚪ NEW: 11.000 · 1 phiên từ ngày niêm yết (20/11 – 20/11)" in r and "   20/11: 11.000 · KL 120.000" in r, r)
bot._handle(msg(111, 111, "fpt 2d"))
t.ok("Telegram 'fpt 2d': the sessions", last(111).startswith("📅 Giá 2 phiên gần nhất"), last(111)[:80])

# ── 7. VCI's price board (v1.26.0): the company's name, exchange, ceiling/floor, the chart's late bar ──
BOARD = {}
BOARD_ASKED = []


def fake_board(codes):
    BOARD_ASKED.append(list(codes))
    if "DOWN" in BOARD:
        raise VendorUnavailableError("VCI request failed: timeout")
    if "SLOW" in BOARD:
        time.sleep(1.5)
    return {c: BOARD[c] for c in codes if c in BOARD}


def board_row(day, price, ref, ceiling, floor, **extra):
    row = {"price": price, "ref": ref, "exchange": "HOSE", "volume": 1_234_500.0, "ceiling": ceiling, "floor": floor,
           "open": 45_500.0, "high": 46_100.0, "low": 45_000.0, "value": 56_300_000_000.0, "day": day,
           "name": "Công ty Cổ phần FPT", "short_name": "FPT Corp", "bid1": None, "ask1": None}
    row.update(extra)
    return row


quote._board = fake_board
TICKS[("FPT", "2026-11-20")] = 45_300
BOARD["FPT"] = board_row("2026-11-20", 45_300.0, 45_700.0, 48_900.0, 42_550.0)
BOARD_ASKED.clear()
r = quote.stocks_reply("FPT VNINDEX", now=at("2026-11-20", 10, 32))
lines = r.splitlines()
t.ok("board: the company's name shortened (CTCP) and its exchange under the price", lines[1] == "🔴 FPT: 45.300 -400 (-0,88%)"
     and lines[2] == "   CTCP FPT · HOSE", r)
t.ok("...the reference, ceiling, floor on a line; DNSE's session figures and the board's value on the next",
     lines[3] == "   TC 45.700 · Trần 48.900 · Sàn 42.550"
     and lines[4] == "   Mở 45.600 · Cao 46.000 · Thấp 44.650 · KL 15,67 triệu · GT 56,30 tỷ", r)
t.ok("...one request for the stocks of the message, the index not asked; the index's lines unchanged",
     BOARD_ASKED == [["FPT"]] and lines[5].startswith("🔴 VNINDEX: 1.688,79 điểm") and "Trần" not in lines[6], (BOARD_ASKED, r))

# the reported case: a match today, DNSE's chart without today's bar - the board's open/high/low/volume
TICKS[("FPT", "2026-11-23")] = 45_900
BOARD["FPT"] = board_row("2026-11-23", 45_900.0, 45_000.0, 48_150.0, 41_850.0)
r = quote.stocks_reply("fpt", now=at("2026-11-23", 10, 40))
t.ok("DNSE's chart late (no bar today): open/high/low/volume from the board, not the reference alone",
     r.splitlines()[1:] == ["🟢 FPT: 45.900 +900 (+2,00%)", "   CTCP FPT · HOSE", "   TC 45.000 · Trần 48.150 · Sàn 41.850",
                            "   Mở 45.500 · Cao 46.100 · Thấp 45.000 · KL 1,23 triệu · GT 56,30 tỷ"], r)
del TICKS[("FPT", "2026-11-23")]
r = quote.stocks_reply("fpt", now=at("2026-11-23", 10, 40))
t.ok("in the session, DNSE with nothing of today (no tick, no bar): the board's match and reference",
     r.splitlines()[1] == "🟢 FPT: 45.900 +900 (+2,00%)" and "phiên" not in r.splitlines()[1], r)
r = quote.stocks_reply("fpt", now=at("2026-11-23", 8, 40))
t.ok("...not before the open: the last close with its date, the board of another session adds the name only",
     r.splitlines()[1] == "🔴 FPT: 45.000 -700 (-1,53%) · phiên 20/11" and r.splitlines()[2] == "   CTCP FPT · HOSE"
     and "Trần" not in r, r)

# the ceiling and the floor, as the board's colours
TICKS[("FPT", "2026-11-20")] = 48_900
BOARD["FPT"] = board_row("2026-11-20", 48_900.0, 45_700.0, 48_900.0, 42_550.0)
r = quote.stocks_reply("FPT", now=at("2026-11-20", 10, 32))
t.ok("at the ceiling: 🟣 and 'trần'", r.splitlines()[1] == "🟣 FPT: 48.900 +3.200 (+7,00%) · trần", r)
TICKS[("FPT", "2026-11-20")] = 42_550
BOARD["FPT"] = board_row("2026-11-20", 42_550.0, 45_700.0, 48_900.0, 42_550.0)
r = quote.stocks_reply("FPT", now=at("2026-11-20", 10, 32))
t.ok("at the floor: 🔵 and 'sàn'", r.splitlines()[1] == "🔵 FPT: 42.550 -3.150 (-6,89%) · sàn", r)

# DNSE down: the board's price; the board down: as before, the name from the saved listing
DOWN.add("FPT")
r = quote.stocks_reply("FPT", now=at("2026-11-20", 16, 0))
DOWN.clear()
t.ok("DNSE down: the board's price, its session figures", r.splitlines()[1] == "🔵 FPT: 42.550 -3.150 (-6,89%) · sàn"
     and "Mở 45.500 · Cao 46.100 · Thấp 45.000 · KL 1,23 triệu" in r and "chưa lấy được giá" not in r, r)
del TICKS[("FPT", "2026-11-20")]
BOARD["DOWN"] = True
r = quote.stocks_reply("FPT", now=at("2026-11-20", 16, 0))
t.ok("the board down, no saved listing: the reply as before v1.26.0",
     r.splitlines()[1:] == ["🔴 FPT: 45.000 -700 (-1,53%)", "   TC 45.700 · Mở 45.600 · Cao 46.000 · Thấp 44.650 · KL 15,67 triệu"], r)
from tradingagents.dataflows import symbols as symbols_mod  # noqa: E402

saved_listing = symbols_mod._saved_listing
symbols_mod._saved_listing = lambda: [{"symbol": "FPT", "organName": "Công ty Cổ phần FPT", "organShortName": "FPT Corp"}]
r = quote.stocks_reply("FPT", now=at("2026-11-20", 16, 0))
symbols_mod._saved_listing = saved_listing
del BOARD["DOWN"]
t.ok("...with the listing saved on disk: the name, no exchange, no ceiling", r.splitlines()[2] == "   CTCP FPT"
     and "Trần" not in r, r)
BOARD["SLOW"] = True
quote.BOARD_WAIT, wait = 0.2, quote.BOARD_WAIT
started = time.monotonic()
r = quote.stocks_reply("FPT", now=at("2026-11-20", 16, 0))
elapsed = time.monotonic() - started
quote.BOARD_WAIT = wait
del BOARD["SLOW"]
t.ok("a board slower than BOARD_WAIT never holds the reply: the price without it", elapsed < 1.2
     and r.splitlines()[1] == "🔴 FPT: 45.000 -700 (-1,53%)" and "CTCP" not in r, (round(elapsed, 2), r))
t.ok("company names shortened like the board", quote.company("Ngân hàng Thương mại Cổ phần Ngoại thương Việt Nam")
     == "NH TMCP Ngoại thương Việt Nam" and quote.company("Tổng Công ty Cổ phần Dịch vụ Kỹ thuật Dầu khí Việt Nam")
     == "TCT CP Dịch vụ Kỹ thuật Dầu khí Việt Nam" and quote.company("Công ty Cổ phần Xuất nhập khẩu Y tế Thành phố Hồ Chí Minh")
     == "CTCP Xuất nhập khẩu Y tế TP.HCM")
BOARD.clear()
TICKS.clear()

# ── 8. intraday candles (v1.27.0): "GEX 1h", "GEX 30m", "GEX 1h 3d" ──
frames = {"GEX 1h": (["GEX"], None, 60), "gex 30m": (["GEX"], None, 30), "GEX 30p": (["GEX"], None, 30),
          "gex 30 phút": (["GEX"], None, 30), "gex 1 giờ": (["GEX"], None, 60), "GEX 1g": (["GEX"], None, 60),
          "gex 15ph": (["GEX"], None, 15), "GEX 5m": (["GEX"], None, 5), "GEX 1h 3d": (["GEX"], 3, 60),
          "giá GEX 1h": (["GEX"], None, 60), "gex hpg 15m": (["GEX", "HPG"], None, 15), "/gex 1h": (["GEX"], None, 60),
          "VNINDEX 1m": (["VNINDEX"], 22, None), "GEX 4m": (["GEX"], 88, None), "FPT 6m": (["FPT"], 132, None),
          "FPT 12m": (["FPT"], 264, None), "GEX 60m": (["GEX"], None, 60), "GEX 20p": (["GEX"], None, 20),
          "GEX 2h": (["GEX"], None, 120)}
for text, want in frames.items():
    t.ok(f"{text!r}: {want}", quote.parse_request(text) == want, quote.parse_request(text))
for text in ("1h", "GEX 1h nên mua", "30 phút"):
    t.ok(f"{text!r}: no lookup", quote.parse_request(text) is None, quote.parse_request(text))
t.ok("parse_lookup and stock_codes of 'GEX 1h': the code, no period",
     quote.parse_lookup("GEX 1h") == (["GEX"], None) and quote.stock_codes("GEX 1h") == ["GEX"])


def mb(day, hh, mm, o, h, lo, c, v):
    return {"time": at(day, hh, mm), "open": float(o), "high": float(h), "low": float(lo), "close": float(c), "volume": float(v)}


MINUTES["GEX"] = [
    mb("2026-11-18", 9, 15, 59_000, 59_000, 59_000, 59_000, 50_000), mb("2026-11-18", 14, 45, 60_000, 60_000, 60_000, 60_000, 60_000),
    mb("2026-11-19", 9, 15, 60_000, 60_000, 60_000, 60_000, 40_000), mb("2026-11-19", 10, 20, 60_000, 61_000, 59_900, 60_800, 90_000),
    mb("2026-11-19", 14, 45, 60_500, 60_500, 60_500, 60_500, 70_000),
    mb("2026-11-20", 9, 15, 60_000, 60_200, 59_800, 60_100, 100_000),     # ATO
    mb("2026-11-20", 9, 30, 60_100, 60_400, 60_000, 60_300, 50_000), mb("2026-11-20", 10, 10, 60_300, 60_300, 59_500, 59_600, 80_000),
    mb("2026-11-20", 11, 29, 59_600, 59_700, 59_400, 59_500, 20_000), mb("2026-11-20", 13, 5, 59_500, 59_900, 59_500, 59_800, 30_000),
    mb("2026-11-20", 14, 20, 59_800, 59_900, 58_900, 58_900, 70_000),
    mb("2026-11-20", 14, 45, 58_900, 58_900, 58_900, 58_900, 150_000)]   # ATC
session = [b for b in MINUTES["GEX"] if b["time"].day == 20]
c1h, c30, c15 = quote.candles(session, 60), quote.candles(session, 30), quote.candles(session, 15)
t.ok("1h candles on the clock: 09:00 (with the ATO), 10:00, 11:00, 13:00, 14:00 (with the ATC)",
     [c["start"] for c in c1h] == ["09:00", "10:00", "11:00", "13:00", "14:00"]
     and (c1h[0]["open"], c1h[0]["high"], c1h[0]["low"], c1h[0]["close"], c1h[0]["volume"]) == (60_000, 60_400, 59_800, 60_300, 150_000)
     and (c1h[-1]["open"], c1h[-1]["close"], c1h[-1]["volume"]) == (59_800, 58_900, 220_000), c1h)
t.ok("30m: the ATC alone in 14:30; 15m: the ATO alone in 09:15", [c["start"] for c in c30][-2:] == ["14:00", "14:30"]
     and c30[-1]["volume"] == 150_000 and c15[0]["start"] == "09:15" and c15[0]["volume"] == 100_000, (c30, c15[:1]))

BOARD["GEX"] = board_row("2026-11-20", 58_900.0, 60_500.0, 64_700.0, 56_300.0, name="Công ty Cổ phần Tập đoàn GELEX")
CALLS.clear()
r = quote.stocks_reply("GEX 1h", now=at("2026-11-20", 16, 0))
t.ok("GEX 1h after the close: the session's candles newest first, each against the candle before (the first: the reference)",
     r.splitlines() == ["🕐 Nến 1h · lúc 16:00 20/11 (ngoài giờ giao dịch: phiên gần nhất)", "",
                        "🔴 GEX: 58.900 -1.600 (-2,64%)", "   CTCP Tập đoàn GELEX · HOSE",
                        "   TC 60.500 · Cao 60.400 (09:00) · Thấp 58.900 (14:00) · KL 500.000",
                        "   14:00  58.900 🔴 -1,51% · Cao 59.900 · Thấp 58.900 · KL 220.000",
                        "   13:00  59.800 🟢 +0,50% · Cao 59.900 · Thấp 59.500 · KL 30.000",
                        "   11:00  59.500 🔴 -0,17% · Cao 59.700 · Thấp 59.400 · KL 20.000",
                        "   10:00  59.600 🔴 -1,16% · Cao 60.300 · Thấp 59.500 · KL 80.000",
                        "   09:00  60.300 🔴 -0,33% · Cao 60.400 · Thấp 59.800 · KL 150.000", "",
                        "% mỗi nến so với giá đóng của nến trước (nến đầu phiên: tham chiếu); nến đầu phiên gồm ATO, nến cuối gồm ATC.",
                        "Khung khác: GEX 15m · GEX 30m · GEX 1h · GEX 1h 3d (3 phiên) · GEX 7d (nến ngày)"], r)
t.ok("...DNSE's minutes from three sessions back (the reference), VCI not asked",
     ("minutes", "GEX", "2026-11-17", "2026-11-20") in CALLS and not [c for c in CALLS if c[0] == "minutes_vci"], CALLS)
r = quote.stocks_reply("gex 30m", now=at("2026-11-20", 10, 32))
lines = r.splitlines()
t.ok("in the session: the minutes so far only, the last candle still forming",
     lines[0] == "🕐 Nến 30m · lúc 10:32 20/11 (đang khớp lệnh)" and lines[2] == "🔴 GEX: 59.600 -900 (-1,49%)"
     and lines[4] == "   TC 60.500 · Cao 60.400 (09:30) · Thấp 59.500 (10:00) · KL 230.000"
     and lines[5] == "   10:00  59.600 🔴 -1,16% · Cao 60.300 · Thấp 59.500 · KL 80.000 (đang chạy)"
     and lines[7] == "   09:00  60.100 🔴 -0,66% · Cao 60.200 · Thấp 59.800 · KL 100.000" and r.count("đang chạy") == 1, r)
r = quote.stocks_reply("gex 15m", now=at("2026-11-20", 12, 0))
t.ok("the lunch break: no candle forming; 15m: the ATO's candle 09:15",
     r.splitlines()[0] == "🕐 Nến 15m · lúc 12:00 20/11 (nghỉ trưa)" and "đang chạy" not in r
     and "   11:15  59.500 🔴 -0,17% · Cao 59.700 · Thấp 59.400 · KL 20.000" in r
     and "   09:15  60.100 🔴 -0,66% · Cao 60.200 · Thấp 59.800 · KL 100.000" in r, r)
r = quote.stocks_reply("GEX 1h 3d", now=at("2026-11-21", 20, 0))
lines = r.splitlines()
t.ok("GEX 1h 3d on a weekend: the last session's date, high/low with their days, a line per session",
     lines[0] == "🕐 Nến 1h · 3 phiên · lúc 20:00 21/11 (ngoài giờ giao dịch: phiên gần nhất)"
     and lines[2] == "🔴 GEX: 58.900 -1.600 (-2,64%) · phiên 20/11"
     and lines[4] == "   Cao 61.000 (10:00 19/11) · Thấp 58.900 (14:00 20/11) · KL 810.000 (3 phiên)"
     and lines[5] == "   📆 20/11: 58.900 🔴 -2,64% · KL 500.000" and "   📆 19/11: 60.500 🟢 +0,83% · KL 200.000" in lines
     and "   10:00  60.800 🟢 +1,33% · Cao 61.000 · Thấp 59.900 · KL 90.000" in lines, r)
quote.CANDLE_LINES, keep = 5, quote.CANDLE_LINES
r = quote.stocks_reply("GEX 1h 3d", now=at("2026-11-21", 20, 0))
quote.CANDLE_LINES = keep
t.ok("more candles than a reply shows: the newest, the rest counted",
     "   … còn 5 nến cũ hơn (khung lớn hơn hoặc ít phiên hơn để xem hết)" in r and "📆 19/11" not in r, r)
r = quote.stocks_reply("GEX 1h 10d", now=at("2026-11-21", 20, 0))
t.ok("more than 5 sessions: 5, said so", r.splitlines()[0].startswith("🕐 Nến 1h · 5 phiên")
     and "(Nến trong phiên xem tối đa 5 phiên.)" in r, r[:200])
t.ok("a frame not offered: the ones that are", quote.stocks_reply("GEX 2h", now=at("2026-11-20", 16, 0))
     == "Khung nến chưa hỗ trợ: 2h. Gõ một trong: GEX 5m · GEX 10m · GEX 15m · GEX 30m · GEX 1h (thêm 3d để xem 3 phiên).")
t.ok("...'20p' too; 'FPT 6m' is still 6 months of sessions (60 at most)",
     quote.stocks_reply("GEX 20p", now=at("2026-11-20", 16, 0)).startswith("Khung nến chưa hỗ trợ: 20m.")
     and quote.stocks_reply("FPT 6m", now=at("2026-11-21", 20, 0)).startswith("📅 Giá 60 phiên gần nhất"))
BOARD["GEX"] = board_row("2026-11-20", 58_900.0, 59_500.0, 63_650.0, 58_900.0, name="Công ty Cổ phần Tập đoàn GELEX")
r = quote.stocks_reply("GEX 1h", now=at("2026-11-20", 16, 0))
t.ok("the board's reference of the session (an ex-date) and its floor: the head, TC and the first candle on it",
     r.splitlines()[2] == "🔵 GEX: 58.900 -600 (-1,01%) · sàn" and r.splitlines()[4].startswith("   TC 59.500 ·")
     and "   09:00  60.300 🟢 +1,34% · Cao 60.400" in r, r)
del BOARD["GEX"]

MIN_DOWN["dnse"] = VendorUnavailableError("DNSE request failed: timeout")
CALLS.clear()
r = quote.stocks_reply("GEX 1h", now=at("2026-11-20", 16, 0))
t.ok("DNSE down: VCI's minutes, the same candles", ("minutes_vci", "GEX", 1000) in CALLS
     and "   14:00  58.900 🔴 -1,51% · Cao 59.900 · Thấp 58.900 · KL 220.000" in r and "🔴 GEX: 58.900 -1.600 (-2,64%)" in r, (CALLS, r))
MIN_DOWN["vci"] = VendorUnavailableError("VCI request failed: timeout")
r = quote.stocks_reply("GEX 1h", now=at("2026-11-20", 16, 0))
t.ok("both down: said so", "⚠️ GEX: chưa lấy được nến (DNSE và VCI không trả lời), thử lại sau ít phút" in r, r)
MIN_DOWN.clear()
r = quote.stocks_reply("XYZ 1h", now=at("2026-11-20", 16, 0))
t.ok("an unknown code: said so, the coin hint", "❔ XYZ: không có mã này trên HOSE/HNX/UPCoM" in r and "Giá coin: gõ alt btc" in r, r)
bot._handle(msg(111, 111, "gex 1h"))
t.ok("Telegram 'gex 1h': the candles", last(111).startswith("🕐 Nến 1h · lúc 10:32 20/11 (đang khớp lệnh)")
     and "(đang chạy)" in last(111), last(111)[:200])

# ── 9. an index during the session when the daily chart has no bar of today: its minutes (v1.27.0) ──
MINUTES["VNINDEX"] = [mb("2026-11-20", 14, 45, 1688.79, 1688.79, 1688.79, 1688.79, 30_000_000),
                      mb("2026-11-23", 9, 15, 1690.0, 1692.0, 1689.0, 1691.5, 20_000_000),
                      mb("2026-11-23", 10, 5, 1691.5, 1702.3, 1690.1, 1700.0, 30_000_000),
                      mb("2026-11-23", 10, 29, 1700.0, 1700.5, 1698.0, 1699.2, 5_000_000)]
CALLS.clear()
r = quote.stocks_reply("vnindex", now=at("2026-11-23", 10, 30))
t.ok("VNINDEX in the session, DNSE's daily chart still on 20/11: today's points from the minutes, not the day before",
     r.splitlines()[1:] == ["🟢 VNINDEX: 1.699,20 điểm +10,41 (+0,62%)",
                            "   TC 1.688,79 · Mở 1.690,00 · Cao 1.702,30 · Thấp 1.689,00 · KL 55,00 triệu"]
     and ("minutes", "VNINDEX", "2026-11-23", "2026-11-23") in CALLS, r)
MIN_DOWN["dnse"] = VendorUnavailableError("DNSE request failed: timeout")
r = quote.stocks_reply("vnindex", now=at("2026-11-23", 10, 30))
MIN_DOWN.clear()
t.ok("...the minutes down: the last session, its date, as before", r.splitlines()[1] == "🔴 VNINDEX: 1.688,79 điểm -0,83 (-0,05%) · phiên 20/11", r)
CALLS.clear()
r = quote.stocks_reply("vnindex", now=at("2026-11-23", 8, 30))
t.ok("...before the open: the last session, no minutes asked", "· phiên 20/11" in r.splitlines()[1]
     and not [c for c in CALLS if c[0] == "minutes"], (CALLS, r))
r = quote.stocks_reply("VNINDEX 2d", now=at("2026-11-23", 10, 30))
t.ok("VNINDEX 2d in the session: today's row from the minutes",
     "   23/11: 1.699,20 🟢 +0,62% · KL 55,00 triệu (đang khớp)" in r and "   20/11: 1.688,79" in r, r)
r = quote.stocks_reply("VNINDEX 1h", now=at("2026-11-23", 10, 30))
t.ok("VNINDEX 1h: points, against the close before, no board asked for an index",
     "🟢 VNINDEX: 1.699,20 điểm +10,41 (+0,62%)" in r
     and "   10:00  1.699,20 🟢 +0,46% · Cao 1.702,30 · Thấp 1.690,10 · KL 35,00 triệu (đang chạy)" in r
     and ["VNINDEX"] not in BOARD_ASKED, r)
MINUTES.clear()

# ── 10. the docs page lists it ──
from vnbot import pages  # noqa: E402

t.ok("/docs lists 'FPT · FPT HPG', 'FPT 7d · FPT 14d', 'GEX 1h · GEX 30m · GEX 1h 3d' and 'alt btc · alt eth sol'",
     "<code>FPT · FPT HPG</code>" in pages.docs_body() and "<code>FPT 7d · FPT 14d</code>" in pages.docs_body()
     and "<code>GEX 1h · GEX 30m · GEX 1h 3d</code>" in pages.docs_body()
     and "<code>alt btc · alt eth sol</code>" in pages.docs_body())

t.done()
