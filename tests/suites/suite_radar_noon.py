"""Bản tin trưa của radar (vnbot/radar_noon.py, v1.28.0), offline: the minutes, quotes, board, daily bars,
index members, the macro feed and the radar's scan faked.

- the pieces: the morning's path (open, round levels broken, low/high and when, the bounce), the key level
  (the 30-session low; the morning's low when that is broken or far), the trend (RSI, SMA20/50, its
  state), the index points shared by the change of market value, the foreign net value (all, VN30, the
  names on each side), the VN30F1M levels around the price (the nearest at least 5 points away), the
  headline by VN-Index's %, the radar's stocks against their rules (no stock; VN-Index down 1,5%: all
  postponed; the support broken: dropped; else wait for the close with the morning's volume);
- the whole bulletin as the 03/12/2026 one: the head, Chiến sự, Đối chiếu quân báo (the macro headline,
  T+2, the trend and the key level), Quân lệnh phiên chiều, the disclaimer; one Telegram message;
- a source down: its line left out; VN-Index's minutes down: the quote's figures; VN-Index unreadable: raises;
- radar.report(noon=True) and /radar during the lunch break send it, outside it the morning layout;
- the vendors: VN30F1M's minutes from DNSE's derivative feed (points, one decimal), the board's foreign
  values and listed shares carried into /top's snapshot.
"""
from datetime import datetime

import _common  # noqa: F401 - clean env, no .env, offline, temp folder, repo on sys.path

from tradingagents.dataflows import money_flows as mf  # noqa: E402
from tradingagents.market import vn_rules  # noqa: E402
from vnbot import radar, radar_noon  # noqa: E402

t = _common.Checks()
TODAY = "2026-12-03"


def at(day, hh, mm):
    return datetime(int(day[:4]), int(day[5:7]), int(day[8:10]), hh, mm, tzinfo=vn_rules.VN_TZ)


def mb(day, hh, mm, o, h, lo, c, v=0.0):
    return {"time": at(day, hh, mm), "open": o, "high": h, "low": lo, "close": c, "volume": v}


NOW = at(TODAY, 11, 30)

# ── fakes ──
DAYS = [vn_rules.prev_session(TODAY)]
while len(DAYS) < 60:
    DAYS.insert(0, vn_rules.prev_session(DAYS[0]))
CLOSES = [1_760.0 - 1.2 * i for i in range(60)]
DAILY = [{"Date": d, "Open": c, "High": c + 6, "Low": c - 6, "Close": c, "Volume": 600_000_000.0} for d, c in zip(DAYS, CLOSES)]
for b in DAILY:
    if b["Date"] == "2026-11-26":
        b["Low"] = 1_629.68                                  # the 30-session low
    if b["Date"] == "2026-11-30":
        b["Close"] = 1_652.6
    if b["Date"] == "2026-12-01":
        b.update(Close=1_676.07, Volume=592_236_928.0)
DAILY[-1]["Close"] = 1_669.74                                # 02/12, the reference


def fake_bars(code, day):
    assert code == "VNINDEX", code
    return [dict(b) for b in DAILY if b["Date"] <= day]


MINUTES = {
    "VNINDEX": [mb(TODAY, 9, 15, 1660.89, 1661.18, 1657.0, 1658.0), mb(TODAY, 9, 45, 1658.0, 1658.5, 1645.0, 1646.0),
                mb(TODAY, 10, 3, 1646.0, 1646.5, 1634.41, 1636.0), mb(TODAY, 10, 40, 1636.0, 1642.0, 1635.5, 1641.0),
                mb(TODAY, 11, 29, 1641.0, 1645.5, 1640.0, 1644.92), mb(TODAY, 13, 5, 1644.92, 1650.0, 1644.0, 1649.0)],
    "VN30F1M": [mb("2026-11-27", 14, 45, 1745.0, 1752.0, 1740.0, 1750.0), mb("2026-11-30", 14, 45, 1761.0, 1768.7, 1746.5, 1761.0),
                mb("2026-12-01", 14, 45, 1761.0, 1779.5, 1744.5, 1779.5), mb("2026-12-02", 14, 45, 1780.5, 1793.2, 1767.0, 1767.0),
                mb(TODAY, 9, 0, 1766.7, 1769.2, 1765.0, 1766.0), mb(TODAY, 10, 32, 1750.0, 1751.0, 1747.3, 1748.0),
                mb(TODAY, 11, 4, 1750.0, 1758.1, 1749.0, 1752.0), mb(TODAY, 11, 28, 1751.0, 1752.0, 1749.0, 1749.7)],
}
DOWN = set()
ASKED = []


def fake_minutes(code, start, end):
    ASKED.append(("minutes", code, start, end))
    if code in DOWN:
        raise RuntimeError(f"{code} down")
    return [b for b in MINUTES[code] if start <= b["time"].strftime("%Y-%m-%d") <= end]


QUOTES = {"VNINDEX": {"price": 1_644.92, "ref": 1_669.74, "open": 1_660.89, "high": 1_661.18, "low": 1_634.41, "day": TODAY},
          "VN30": {"price": 1_753.2, "ref": 1_772.48, "day": TODAY}, "HNX": {"price": 225.46, "ref": 225.36, "day": TODAY},
          "MBB": {"price": 24_500.0, "ref": 25_000.0, "volume": 4_000_000.0, "day": TODAY}}


def fake_quote(code, now):
    if "quote:" + code in DOWN:
        raise RuntimeError(f"{code} down")
    return {"volume": None, "open": None, "high": None, "low": None, **QUOTES[code]}


def row(code, price, ref, shares=None, fb=None, fs=None, exchange="HOSE", volume=1_000_000.0, ceiling=None, floor=None):
    return {"code": code, "exchange": exchange, "price": price, "ref": ref, "shares": shares, "foreign_buy": fb,
            "foreign_sell": fs, "volume": volume, "ceiling": ceiling, "floor": floor, "day": TODAY}


ROWS = [row("VIC", 230_100.0, 237_700.0, 7_762_186_429, 34_887_950_000, 310_536_351_000),
        row("VHM", 55_700.0, 59_000.0, 4_107_000_000, 10e9, 241.1e9),
        row("HPG", 20_050.0, 20_050.0, 6_400_000_000, 60e9, 27.2e9),
        row("ACB", 20_050.0, 20_350.0, 4_470_000_000, 1e9, 2e9),
        row("KLB", 14_450.0, 13_550.0, 1_000_000_000, 5e9, None, ceiling=14_450.0),
        row("SHS", 12_400.0, 12_400.0, exchange="HNX")]
SNAP = {"rows": ROWS, "day": TODAY, "live": False, "source": "VCI"}
NEWS = [(at(TODAY, 10, 15), "Vietstock", "CPI tháng 11/2026 giảm 1.41%, lạm phát cơ bản giảm 0.11% so với tháng trước")]
SIGNALS = [{"code": "ACB", "score": 80, "support": 19_350.0, "vol_avg": 3_600_000.0},
           {"code": "MBB", "score": 75, "support": 25_000.0, "vol_avg": 10_000_000.0},
           {"code": "HT1", "score": 60, "support": 12_000.0, "vol_avg": 1_000_000.0}]
SCANNED = []


def fake_scan(codes, day, bars=None):
    SCANNED.append((list(codes), day))
    return [dict(s) for s in SIGNALS], -1.0, []


def fake_snapshot(now):
    if "board" in DOWN:
        raise RuntimeError("board down")
    return SNAP


def fake_news(now):
    if "news" in DOWN:
        raise RuntimeError("Vietstock down")
    return NEWS


radar_noon._minutes, radar_noon._quote, radar_noon._snapshot = fake_minutes, fake_quote, fake_snapshot
radar_noon._macro_news = fake_news
radar_noon._members = lambda group: ["VIC", "VHM", "HPG", "ACB", "MBB"]
mf.index_members = lambda group="VN30": ["ACB", "MBB", "HT1"]

# ── 1. the pieces ──
p = radar_noon.path([b for b in MINUTES["VNINDEX"] if b["time"] <= NOW])
t.ok("path: the open, the high and low with their minute, the close (a bar after now left out)",
     (p["open"], p["high"], p["high_at"].strftime("%H:%M"), p["low"], p["low_at"].strftime("%H:%M"), p["close"])
     == (1660.89, 1661.18, "09:15", 1634.41, "10:03", 1644.92), p)
t.ok("path_text down: sold from the open, the round levels broken, the low and when, the bounce",
     radar_noon.path_text(p) == "VN-Index mở cửa 1.660,89, bị bán ngay từ đầu phiên, thủng 1.660 rồi 1.640, chạm đáy "
                                "1.634,41 lúc 10:03, chốt phiên sáng 1.644,92 (hồi 10,51 điểm từ đáy).", radar_noon.path_text(p))
up = radar_noon.path([mb(TODAY, 9, 15, 1700.0, 1701.0, 1698.0, 1699.0), mb(TODAY, 9, 45, 1699.0, 1699.5, 1690.0, 1692.0),
                      mb(TODAY, 10, 0, 1692.0, 1725.4, 1691.0, 1724.0), mb(TODAY, 11, 29, 1724.0, 1724.5, 1712.0, 1713.0)])
t.ok("path_text up: pulled back first, the levels passed, the high, the fall from it",
     radar_noon.path_text(up) == "VN-Index mở cửa 1.700,00, lùi về 1.690,00 lúc 09:45 rồi được kéo lên, vượt 1.710 rồi 1.720, "
                                 "lên đỉnh 1.725,40 lúc 10:00, chốt phiên sáng 1.713,00 (rơi 12,40 điểm từ đỉnh).", radar_noon.path_text(up))
daily = fake_bars("VNINDEX", "2026-12-02")
key = radar_noon.key_level(daily, p)
t.ok("key level: the lowest low of 30 sessions, its day", key == {"value": 1_629.68, "day": "2026-11-26", "broken": None}, key)
broke = radar_noon.key_level(daily, {**p, "low": 1_620.0, "close": 1_625.0})
t.ok("...broken this morning: the morning's low, the old level named", broke == {"value": 1_620.0, "day": None, "broken": 1_629.68}, broke)
far = radar_noon.key_level(daily, {**p, "low": 1_700.0, "close": 1_710.0})
t.ok("...more than 3% under the close: the morning's low", far == {"value": 1_700.0, "day": None, "broken": None}, far)
tr = radar_noon.trend([b["Close"] for b in daily] + [1_644.92])
t.ok("trend: RSI(14) and SMA20/50 with the morning's close, a downtrend", tr["state"] == "downtrend"
     and abs(tr["sma20"] - sum(([b["Close"] for b in daily] + [1_644.92])[-20:]) / 20) < 1e-9, tr)
t.ok("...an uptrend, sideways, too short", radar_noon.trend([float(i) for i in range(60)])["state"] == "uptrend"
     and radar_noon.trend([100.0] * 60)["state"] == "đi ngang" and radar_noon.trend([1.0] * 49) is None)
mv = radar_noon.movers(ROWS, -24.82)
t.ok("movers: HOSE only, VN-Index's points shared by the change of market value, the biggest drag first",
     [c for c, _ in mv[:2]] == ["VIC", "VHM"] and abs(sum(v for _, v in mv) + 24.82) < 1e-9 and "SHS" not in dict(mv), mv[:3])
t.ok("...nothing when the market value moved against the index", radar_noon.movers(ROWS, 5.0) == [])
f = radar_noon.foreign(ROWS, {"VIC", "VHM", "HPG", "ACB"})
t.ok("foreign: the net of all, of the basket", round(f["all"] / 1e9, 3) == -469.948 and round(f["basket"] / 1e9, 3) == -474.948, f)
t.ok("foreign_text: the side, the basket, the two biggest sellers, the biggest buyer (from 10 tỷ)",
     radar_noon.foreign_text(f) == "Khối ngoại bán ròng 469,9 tỷ (rổ VN30 bán ròng 474,9 tỷ), riêng VIC 275,6 tỷ và VHM 231,1 tỷ; "
                                   "chiều ngược lại mua ròng nhiều nhất HPG 32,8 tỷ.", radar_noon.foreign_text(f))
t.ok("...no foreign figure on the board: None", radar_noon.foreign([row("X", 1.0, 1.0)], set()) is None)
fut = radar_noon.futures_levels([b for b in MINUTES["VN30F1M"] if b["time"] <= NOW], TODAY)
t.ok("futures: the morning, the close before as the reference", (fut["open"], fut["low"], fut["close"], fut["ref"])
     == (1766.7, 1747.3, 1749.7, 1767.0), fut)
t.ok("...the nearest levels at least 5 points away: the last hour's high over, the low of 01/12 under",
     fut["resistance"] == (1758.1, "đỉnh hồi 11:04") and fut["support"] == (1744.5, "đáy 01/12"), (fut["resistance"], fut["support"]))
t.ok("...no session today: None", radar_noon.futures_levels(MINUTES["VN30F1M"][:4], TODAY) is None)
t.ok("futures_orders: a short into the resistance, a long off the support, stop 10, R:R 2, the risk rule",
     radar_noon.futures_orders(fut) == [
         "- VN30F1M 1.749,7:",
         "  - Hồi về 1.755,1–1.758,1 (đỉnh hồi 11:04) rồi bị đạp → Short 1.756,1, stop 1.766,1, target 1.736,1, R:R 2.",
         "  - Về 1.744,5 (đáy 01/12) rồi rút chân rõ → Long 1.746,5, stop 1.736,5, target 1.766,5, R:R 2.",
         "  - Mỗi lệnh rủi ro ≤0,3% NAV, đóng trước 14h10."], radar_noon.futures_orders(fut))
heads = {(-1.49, None): "Thành ngoài đã vỡ, lui về giữ ải 1.630", (-0.5, None): "Địch ép sát thành, ta giữ ải 1.630",
         (0.1, None): "Hai bên giằng co, chưa bên nào phá được trận", (0.6, None): "Quân ta nhích lên, chưa phải lúc dốc toàn lực",
         (1.8, None): "Quân ta phá vây, giữ thành quả chờ ATC",
         (-2.0, 1_629.68): "Ải 1.629,68 đã vỡ, quân lui về giữ đáy sáng 1.629,68"}
for (pct, broken), want in heads.items():
    got = radar_noon.headline(pct, {"value": 1_629.68, "day": None, "broken": broken})
    t.ok(f"headline {pct}%: {want}", got == want, got)
named = SIGNALS[:2]
prices = {"ACB": {"price": 20_050.0, "ref": 20_350.0, "volume": 1_000_000.0}, "MBB": {"price": 24_500.0, "ref": 25_000.0}}
t.ok("stock_orders: no stock named", radar_noon.stock_orders([], {}, -0.5)
     == ["- Cổ phiếu: radar 09:30 không có mã đạt chuẩn (70/100), không mua mới."])
t.ok("...VN-Index down 1,5% or more: no buy, every stock postponed", radar_noon.stock_orders(named, prices, -1.6)
     == ["- Cổ phiếu: không mua mới. VN-Index -1,60% chạm luật bán mạnh (giảm từ 1,5% là án binh) nên ACB, MBB hoãn."])
lines = radar_noon.stock_orders(named, prices, -1.49)
t.ok("...else each against its support: kept with the morning's volume, or dropped",
     lines == ["- Cổ phiếu radar 09:30 (ACB, MBB): chờ ATC xác nhận, không mua đuổi trong phiên.",
               "  - ACB 20.050 (-1,47%): còn trên hỗ trợ 19.350; chỉ mua thăm dò khi đóng cửa giữ trên đó với KL từ 1,5x MA20 "
               "(sáng nay 28% MA20).",
               "  - MBB 24.500 (-2,00%): thủng hỗ trợ 25.000 → bỏ, nền đã bị phá."], lines)

# ── 2. the bulletin of 03/12/2026 ──
r = radar_noon.bulletin(NOW, ["ACB"], bars=fake_bars, scan_fn=fake_scan)
lines = r.splitlines()
t.ok("the head: the day, the time, VN-Index in points and %, VN30, HNX, VN30F1M",
     lines[0] == "Thứ Năm 03/12 11h30 | Phiên sáng: VN-Index 1.644,92 (-24,82 điểm, -1,49%), VN30 1.753,20 (-1,09%), "
                 "HNX 225,46 (+0,04%), VN30F1M 1.749,7 (-0,98%)", lines[0])
t.ok("...the headline", lines[2] == "⚔️ Thành ngoài đã vỡ, lui về giữ ải 1.630", lines[2])
war = lines[lines.index("Chiến sự") + 1]
mv = radar_noon.movers(ROWS, 1_644.92 - 1_669.74)
t.ok("Chiến sự: the path, the two biggest drags, the breadth, the foreign, HNX standing still, VN30F1M and its basis",
     war.startswith("VN-Index mở cửa 1.660,89, bị bán ngay từ đầu phiên, thủng 1.660 rồi 1.640")
     and f"VIC và VHM lấy đi {radar_noon._vn(-(mv[0][1] + mv[1][1]), 1)} điểm (VIC {radar_noon._signed(mv[0][1], 1)}, " in war
     and "Toàn thị trường 1 mã tăng, 3 mã giảm (1 trần, 0 sàn)." in war
     and "Khối ngoại bán ròng 469,9 tỷ (rổ VN30 bán ròng 474,9 tỷ), riêng VIC 275,6 tỷ và VHM 231,1 tỷ" in war
     and "HNX đứng yên (+0,04%), lực bán dồn cả vào HOSE." in war
     and war.endswith("VN30F1M mở 1.766,7, đáy 1.747,3 lúc 10:32, chốt sáng 1.749,7, thấp hơn VN30 3,5 điểm."), war)
i = lines.index("Đối chiếu quân báo")
t.ok("Đối chiếu quân báo: the macro headline with its source and time, T+2 with that session",
     lines[i + 1] == "• Vietstock 10:15: CPI tháng 11/2026 giảm 1.41%, lạm phát cơ bản giảm 0.11% so với tháng trước"
     and lines[i + 2] == "Hàng mua phiên 01/12 về tài khoản chiều nay (T+2); phiên đó VN-Index +1,42%, KL 592 triệu cp.", lines[i:i + 3])
t.ok("...the trend kept, RSI and SMA20 with the morning, the key level close: the warning",
     lines[i + 3].startswith(f"Bối cảnh downtrend giữ nguyên: RSI(14) {radar_noon._vn(tr['rsi'], 2)}, chỉ số dưới SMA20 "
                             f"{radar_noon._vn(tr['sma20'], 2)}")
     and lines[i + 3].endswith("Cách ngưỡng 1.629,68 chỉ 0,9%: sát mép vực thì đừng cầu may."), lines[i + 3])
j = lines.index("Quân lệnh phiên chiều")
t.ok("Quân lệnh phiên chiều: the radar's stocks (ACB on the board, MBB from its quote), VN30F1M, the key level",
     lines[j + 1] == "- Cổ phiếu radar 09:30 (ACB, MBB): chờ ATC xác nhận, không mua đuổi trong phiên."
     and lines[j + 3] == "  - MBB 24.500 (-2,00%): thủng hỗ trợ 25.000 → bỏ, nền đã bị phá."
     and lines[j + 4] == "- VN30F1M 1.749,7:"
     and "- Ngưỡng sinh tử: 1.629,68 (đáy 26/11). Giữ → hồi về 1.648. Thủng → rút quân, án binh." in lines, lines[j:])
t.ok("...the disclaimer last; one Telegram message", lines[-1] == radar_noon.DISCLAIMER and len(r) < 3_900, len(r))
t.ok("...the scan on the signal day (the session before), the radar's universe; no minute after now",
     SCANNED[-1] == (["ACB", "MBB", "HT1"], "2026-12-02") and "13:05" not in r and "1.650,00" not in r, SCANNED[-1])

# ── 3. sources down ──
DOWN.update({"VN30F1M", "board", "news", "quote:VN30"})
r = radar_noon.bulletin(NOW, ["ACB"], bars=fake_bars, scan_fn=fake_scan)
DOWN.clear()
t.ok("futures, board, news, VN30 down: their lines left out, the rest sent",
     "VN30F1M" not in r and "Khối ngoại" not in r and "Vietstock" not in r and "VN30 1.753" not in r
     and "Toàn thị trường" not in r and "HNX 225,46 (+0,04%)" in r and "Ngưỡng sinh tử: 1.629,68" in r, r)
DOWN.add("VNINDEX")
QUOTES["VNINDEX"]["day"] = TODAY
r = radar_noon.bulletin(NOW, ["ACB"], bars=fake_bars, scan_fn=fake_scan)
t.ok("VN-Index's minutes down: the quote's figures, no path", "VN-Index 1.644,92 (-24,82 điểm, -1,49%)" in r.splitlines()[0]
     and "VN-Index chốt phiên sáng 1.644,92." in r and "thủng 1.660" not in r, r[:400])
QUOTES["VNINDEX"]["day"] = "2026-12-02"
try:
    radar_noon.bulletin(NOW, ["ACB"], bars=fake_bars, scan_fn=fake_scan)
    t.ok("VN-Index without a price today: raises (the scheduler tries again)", False)
except RuntimeError as exc:
    t.ok("VN-Index without a price today: raises (the scheduler tries again)", "VN-Index chưa có giá phiên 03/12" in str(exc), exc)
QUOTES["VNINDEX"]["day"] = TODAY
DOWN.clear()
SIGNALS[0]["score"] = SIGNALS[1]["score"] = 50
MINUTES["VNINDEX"][-2] = mb(TODAY, 11, 29, 1641.0, 1645.5, 1640.0, 1642.0)
r = radar_noon.bulletin(NOW, ["ACB"], bars=fake_bars, scan_fn=fake_scan)
t.ok("no stock named; VN-Index down 1,66%: the hard rule's headline", "radar 09:30 không có mã đạt chuẩn" in r
     and "(-27,74 điểm, -1,66%)" in r.splitlines()[0], r.splitlines()[0])

# ── 4. radar.report and /radar ──
SIGNALS[0]["score"], SIGNALS[1]["score"] = 80, 75
radar_noon._minutes = fake_minutes
got = radar.report(NOW, ["ACB"], None, bars=fake_bars, scan_fn=fake_scan, noon=True)
t.ok("radar.report(noon=True): the noon bulletin", got.startswith("Thứ Năm 03/12 11h30 | Phiên sáng:") and "Quân lệnh phiên chiều" in got)
CALLED = []
real_report = radar.report
radar.report = lambda now, watchlist, llm=None, **kw: CALLED.append((now.strftime("%a %H:%M"), kw.get("noon"))) or "ok"
for when, want in ((at(TODAY, 12, 10), True), (at(TODAY, 13, 0), False), (at(TODAY, 10, 0), False), (at("2026-12-05", 12, 0), False)):
    radar.command("", ["ACB"], now=when)
    t.ok(f"/radar at {when:%a %H:%M}: noon={want}", CALLED[-1][1] is want, CALLED[-1])
radar.report = real_report

# ── 5. the vendors ──
from tradingagents.dataflows.vendors import dnse, http, vci  # noqa: E402
from vnbot import top  # noqa: E402

GOT = []
real_get, real_post = http.get_json, http.post_json
http.get_json = lambda url, **kw: GOT.append((url, kw["params"])) or {
    "t": [1764728100, 1764731520], "o": [1766.7, 1750.0], "h": [1769.2, 1751.0], "l": [1765.0, 1747.3], "c": [1766.0, 1748.05], "v": [100, 200]}
rows = dnse.fetch_minutes("VN30F1M", "2026-12-03", "2026-12-03")
t.ok("VN30F1M's minutes: DNSE's derivative feed, the symbol as is, points with decimals",
     GOT[-1][0].endswith("/derivative") and GOT[-1][1]["symbol"] == "VN30F1M" and rows[-1]["close"] == 1748.05
     and rows[0]["open"] == 1766.7, (GOT[-1], rows))
t.ok("is_future: the rolling names only", dnse.is_future("VN30F1M") and dnse.is_future("vn30f2m") and not dnse.is_future("VN30")
     and not dnse.is_future("FPT"))
http.post_json = lambda *a, **k: [{"listingInfo": {"symbol": "VIC", "board": "HSX", "refPrice": 237700, "listedShare": 7762186429,
                                                   "tradingDate": "2026-12-03"},
                                   "matchPrice": {"matchPrice": 230100, "accumulatedVolume": 2220600, "foreignBuyValue": 34887950000,
                                                  "foreignSellValue": 310536351000}}]
board = vci.fetch_board(["VIC"])
http.get_json, http.post_json = real_get, real_post
t.ok("VCI board: the foreign buy/sell value of the session and the listed shares",
     board["VIC"]["foreign_buy_value"] == 34_887_950_000 and board["VIC"]["foreign_sell_value"] == 310_536_351_000
     and board["VIC"]["listed_shares"] == 7_762_186_429, board["VIC"])
top._board = lambda codes: board
snap_rows = top._from_board({"VIC": {"exchange": "HOSE", "name": "Vingroup"}})
t.ok("...carried into /top's snapshot rows", snap_rows[0]["foreign_sell"] == 310_536_351_000 and snap_rows[0]["shares"] == 7_762_186_429,
     snap_rows)

t.done()
