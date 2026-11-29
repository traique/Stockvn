"""Phiên bản bot – một chỗ duy nhất, hiện ở web (đầu trang, cuối trang, trang /phienban),
Telegram/Zoom (lệnh `phienban`, `status`), /health, và tự báo khi bot được cập nhật.

- VERSION / RELEASED: bản phát hành; NOTES: lịch sử (mới nhất ở trên).
- build(): mã 7 ký tự tính từ toàn bộ file .py của bot (trừ file này). Cùng code → cùng mã trên mọi máy,
  nên biết server có chạy ĐÚNG và ĐỦ bản phát hành không (RELEASE_BUILD) hay upload thiếu / lẫn file cũ.
- Phát hành bản mới: tăng VERSION, thêm NOTES, rồi chạy `python -m bot.version --stamp` để ghi RELEASE_BUILD.
Chỉ dùng thư viện chuẩn.
"""
import hashlib
import platform
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

VERSION = "3.5.3"
RELEASED = "2026-11-29"
RELEASE_BUILD = "b6e5719"          # ghi bởi `python -m bot.version --stamp`
BUILD = RELEASED                   # tương thích các chỗ cũ dùng BUILD

# Mới nhất ở trên: (phiên bản, ngày, các thay đổi – câu ngắn, đọc tốt trên điện thoại)
NOTES = (
    ("3.5.3", "2026-11-29", (
        "Tab alt_signals của Google Sheets thêm cột event (CPI / FOMC khi tín hiệu trong cửa sổ sự kiện) cho báo cáo tuần",
    )),
    ("3.5.2", "2026-11-29", (
        "Google Sheets: khoá đọc được từ tệp (SHEETS_SA_FILE, mặc định DATA_DIR/botlab-key.txt hoặc .json, base64 hay JSON) – không phải chép chuỗi dài trên điện thoại; trong Stockvn dùng chung id và tệp khoá của Cổ phiếu",
    )),
    ("3.5.1", "2026-11-29", (
        "Lịch CPI / FOMC (bot/calendar.py, EVENT_DATES để thêm) và luật bóng event_window ±30 phút: chỉ đo, không chặn – bộ tự học xét như mọi luật ứng viên; /status có dòng sự kiện sắp tới",
    )),
    ("3.5.0", "2026-11-29", (
        "Sổ 'không AI' chạy ảo song song (NOAI_ENABLED): cùng ứng viên, cùng giá vào, không hỏi AI, rủi ro 1,0×, cầu dao 15% riêng, không tin từng lệnh – /alt compare và thẻ So sánh sổ (theo cặp tín hiệu, sai số theo ngày)",
        "Cột book (main / noai) cho lệnh và đường vốn; mọi số liệu sổ chính lọc book=main; lệnh ghi sid của tín hiệu, lệnh noai ghi phán quyết AI",
        "Sổ Grid spot chạy ảo (GRID_ENABLED, BTC-USDT + ETH-USDT, 100 USDT ảo mỗi sổ): khớp theo nến 1m đã đóng, giá phải đi qua mức, dừng khi phá vùng 5%, không tự đặt lại vùng (GRID_ROUND) – /alt grid, thẻ Grid, so với HODL và giữ USDT",
        "Bản sao lên Google Sheets (SHEETS_ID, SHEETS_SA_JSON; Stockvn: ALT_…): alt_trades, alt_signals, alt_equity, grid_runs, grid_fills mỗi giờ, alt_summary 07:05; không ghi trùng, lỗi thì thử lại, không đọc ngược – /alt sheets",
        "Đợt đo mới: mốc đỉnh cầu dao của sổ chính đặt lại về vốn lúc khởi động bản này (đỉnh cũ là trước đợt sụt 19,3%)",
        "Mặc định khi MODE=live: x3 và 1%/lệnh (chạy ảo giữ x10 / 3%, tham số đợt đo không đổi)",
    )),
    ("3.4.0", "2026-11-28", (
        "Cổng regime BTC khung NGÀY (BTC_DAILY_GATE): cấm long khi BTC ngày đang giảm, cấm short khi đang tăng – 29 ngày chạy ảo 320 long bóng -0,45R (t -4,2) dù cổng 1h cho qua",
        "Bối cảnh BTC thêm xu hướng ngày và % đổi 7 ngày (nến 1D đã đóng), gửi AI và lưu cùng tín hiệu; hai luật ứng viên long_btc_bear_1d / short_btc_bull_1d theo dõi bóng",
        "AI chỉ còn điều tiết khối lượng: AI_OVERRIDE_MIN_SCORE 6,5 → 5,0 – tín hiệu AI từ chối +0,36R (92 mẫu) trong khi lệnh được vào -0,02R; bộ tự học vẫn chỉnh ngưỡng phủ quyết",
        "Trang Tự học: AI đoán chuẩn không (Brier so với tỉ lệ nền, skill) – 29 ngày: 0,345 so với 0,234, AI đoán ngược chiều kết quả",
        "Cầu dao drawdown 30% → 15% (bằng ngưỡng tạm dừng & thiết kế lại của quy trình đo 4 tuần; chạy ảo đã sụt 19,3%)",
        "Backtest (tools/backtest_sessions.py) ghi regime ngày cho mỗi tín hiệu; chẩn đoán và backtest 88 ngày ở docs/chandoan_2026-11-28",
    )),
    ("3.3.1", "2026-11-05", (
        "Chạy trong Stockvn: provider dùng chung khoá với Cổ phiếu thì đếm lượt chung theo hạn mức ngày của Cổ phiếu (OpenRouter 45)",
        "Cổ phiếu cho 9Router/OpenRouter nghỉ (429, sai khoá, cổng sập) thì Altcoin cũng nghỉ và ngược lại – không gọi vào provider vừa từ chối",
        "OpenRouter: model bận 'upstream' chỉ nghỉ riêng model đó; lỗi kết nối trả lại lượt đã đếm (như Cổ phiếu)",
        "Ghi model thật đã trả lời (9Router 'auto' tự chọn): trang AI, /alt ai, quyết định gần nhất ghi '9router/auto → model'",
        "Trạng thái AI và phiên bản Altcoin gửi sang trang /ai, /trangthai, /phienban của Cổ phiếu",
    )),
    ("3.3.0", "2026-11-02", (
        "Chạy ảo vào lệnh ở giá last lúc quyết định (+ trượt giá), không ở giá đóng nến 15m cũ vài phút; chỉ bỏ khi giá khớp đã vượt SL (range: vượt TP)",
        "Cổng xét lại ở giá mới (ngược 0,5R, SL > 3 ATR, R:R range) là đổi chiến lược nên tắt sẵn – muốn dùng thì đặt FILL_RECHECK=true",
        "Chạy thật: khối lượng theo giá mới; khớp xong rủi ro vượt kế hoạch 20% (lot tối thiểu: 2×) thì cắt bớt hợp đồng hoặc đóng",
        "SL/TP1/trailing xét mọi nến 1 phút giá last đã đóng từ lần kiểm tra trước – không còn sót râu chạm SL; chạy thật cũng theo giá last thay giá mark",
        "Nến lúc bot tắt / mất quyền giao dịch chỉ khớp SL/TP đang đặt như sàn, không chốt TP1 hay đóng theo giá cũ",
        "Chạy thật: SL sàn chưa nhận thì bot tự giữ, đặt lại mỗi lượt; lỗi đọc vị thế / lệnh đóng không còn ghi đóng nhầm; huỷ cả lệnh oco",
        "Chốt TP1 làm tròn theo lot của sàn (1 hợp đồng thì giữ cả), báo giá khớp thật; cột phí ghi đủ hai chiều; risk_mult là rủi ro thật",
        "Tín hiệu bóng và bộ tự học dùng cùng giá vào, phí 0,20% và cách bỏ phút vào lệnh như lệnh chạy ảo; kết quả bóng bản cũ không dùng để học",
        "Đủ 2 lệnh mở vẫn quét và ghi tín hiệu bóng (không hỏi AI, không vào lệnh); ứng viên xếp sau lệnh vừa vào cũng được ghi bóng",
        "Lượt sau hỏi AI về tín hiệu đã ghi bóng (cùng nến 15m) thì dòng bóng thành 'Trùng' – tự học đếm mỗi tín hiệu một lần",
        "Trong lượt quét (~30 giây) lệnh mở vẫn được quản lý mỗi 20 giây; /status báo 'đủ N lệnh, chỉ ghi bóng'",
        "Chỉ quét hợp đồng crypto theo loại tài sản OKX ghi (instCategory) – bỏ cổ phiếu, dầu (trước: 9/50 mã)",
        "Trọng số trigger tự học áp dụng cả khi tín hiệu có Pullback lẫn VWAP; log ghi đúng luật chặn sẵn hay luật tự học",
        "Tự học: không học từ tín hiệu luật đang chặn, cần mẫu ≥ 7 ngày, t tính theo ngày; luật phiên theo đúng giờ bot đã xét",
        "Tham số học bằng thống kê cũ (pullback 0,82) về mặc định một lần khi chạy ảo + tự học auto (mẫu env để trống); chạy thật / suggest: chờ duyệt",
        "Bỏ cổng R:R của setup xu hướng (TP dựng ≥ 1,8R nên không bao giờ chặn); MIN_RR là mức sàn TP cố định",
        "Tín hiệu bóng ghi thêm thử nghiệm SL 2,5 ATR + bám sóng, so ở trang Tự học (bot không tự chuyển)",
        "Breakout hết bị luật volume cao trào chặn nhưng vẫn tắt (BREAKOUT_ENABLED): backtest 0 tín hiệu ngoài mẫu; vẫn ghi bóng để đo",
        "AI nhận kế hoạch thoát thật (TP1 1R + bám sóng); thua đủ 1R không là GOOD_TRADE; bỏ hồ sơ test gắt",
        "Khởi động lại giữa nến không ghi bóng trùng tín hiệu; log khởi động không còn báo 'schema' như tham số đã học",
        "Giá đã về gần SL: giữ khối lượng kế hoạch, không phóng to lệnh; chạy ảo xét SL/TP ngay sau lúc vào (nến 1 giây), trừ ký quỹ lệnh mở như sàn",
        "/close cùng lúc lượt kiểm tra không đóng, báo, cộng tiền hai lần; sàn tự đóng vị thế thì huỷ mọi SL/TP còn treo của mã",
    )),
    ("3.2.1", "2026-10-29", (
        "Chạy trong Stockvn: mục /altcoin/ trên web, lệnh /alt trên bot Telegram và app Zoom của Cổ phiếu",
        "Live: SIGTERM (server khởi động lại) rơi giữa lúc đặt lệnh trên sàn và lúc ghi DB không còn bỏ dở: ghi DB, báo tin, dời SL sau chốt TP1 xong rồi mới tắt",
        "/alt close đang chạy được chờ đóng hết các lệnh (tối đa 12 giây) rồi bot mới tắt",
        "Web: lý do, bài học, lỗi do AI trả về hiện dạng chữ thuần, không chạy được mã trên trang",
    )),
    ("3.2.0", "2026-10-28", (
        "Rút từ 211 tín hiệu bóng 23–27/10: cổng mới không đánh ngược nhịp 1h của coin (short khi vừa tăng ≥0.5%/1h: -0.72R, thắng 18%)",
        "Volume cao trào ≥1.5× và ADX 1h ≥35 bị TRỪ điểm thay vì cộng; chặn sẵn phiên 13h–19h VN và nến cao trào; cổng BTC 0.3%",
        "Rủi ro không tăng theo điểm hợp lưu (điểm ≥7 thua nặng nhất); co rủi ro từ lệnh thua thứ 3 thay vì thứ 2",
        "Bộ tự học: cần t ≥ 2.0 (trước 1.3), không bao giờ chặn cả một phía, đổi cách thoát cần ≥60 cặp, thống kê nhóm theo mốc hybrid cố định",
        "Tham số bộ tự học của bản cũ (chặn short, exit trail, MIN_SCORE 5.5, trọng số trigger) tự về mặc định 1 lần khi khởi động",
        "Bảo mật: che token/khoá/mật khẩu DB trong mọi dòng log và file sao lưu (bản cũ lộ token Telegram khi lỗi mạng) – hãy đổi token Telegram",
    )),
    ("3.1.0", "2026-10-23", (
        "Rủi ro 3%/lệnh × hệ số chất lượng (điểm KT, AI, chuỗi thua), tối đa 2 lệnh – tổng rủi ro ≤ 5%, cầu dao 12%/ngày, 30% DD",
        "Bắt nhạy hơn: điểm tối thiểu 5.0, volume 0.7, quét 50 coin, hỏi AI 3 ứng viên, trigger bật tại VWAP",
        "AI đồng ý nhưng chưa chắc (50–59%) vẫn vào với nửa rủi ro thay vì bỏ; chặn sẵn phiên 0h–7h",
        "Bộ tự học cần ≥30 mẫu và có ý nghĩa thống kê (t ≥ 1.3), 48h/lần đổi – hết nhảy qua lại",
        "AI tổng kết nhận số liệu tính sẵn (SL/ATR, R, MFE) – không bịa số",
        "Live: dời SL đặt mới trước rồi huỷ cũ (không trống SL); ghi giá khớp thật khi sàn tự đóng",
        "Log thông số in giá trị thực đang dùng",
    )),
    ("3.0.2", "2026-10-22", (
        "Zoom: gửi thông báo bằng account_id Zoom gửi kèm tin nhắn (ZOOM_ACCOUNT_ID điền nhầm Account No. gây lỗi 7004)",
        "Nhận đúng chat 1:1 để lưu địa chỉ trả lời thành công cho thông báo",
        "Cài đặt hiện account_id Zoom gửi tới và báo nếu khác biến ZOOM_ACCOUNT_ID",
    )),
    ("3.0.1", "2026-10-22", (
        "Zoom: dùng đúng Bot JID mà Zoom gửi kèm mỗi tin nhắn (sai Bot JID là nguyên nhân hay gặp của lỗi 7004)",
        "Cài đặt hiện Bot JID Zoom gửi tới và báo nếu khác biến ZOOM_BOT_JID",
        "Bỏ cách gửi không kèm user_jid (Zoom báo 7001)",
    )),
    ("3.0.0", "2026-10-22", (
        "Giao diện web mới: điều hướng Tổng quan · AI & Tự học · Cài đặt · Phiên bản",
        "Công tắc bật/tắt thông báo và trả lời lệnh cho Telegram, Zoom",
        "Nút gửi thử thông báo Zoom, tự thử nhiều cách gửi khi Zoom báo lỗi 7004",
        "Trang lịch sử phiên bản, mã bản dựng kiểm tra upload đủ file, bot tự báo khi được cập nhật",
    )),
    ("2.9.7", "2026-10-22", (
        "SL tối thiểu 2 ATR (bỏ tín hiệu nếu cấu trúc xa hơn 3 ATR)",
        "Bộ tự học cần ít nhất 20 mẫu mới điều chỉnh",
        "Zoom gửi thông báo theo đúng địa chỉ đã trả lời thành công",
    )),
    ("2.9.6", "2026-10-20", (
        "Thông số giao dịch tự cập nhật theo bản (không cần khai trên panel)",
        "Biến để trống không làm bot dừng; log in thông số đang dùng",
    )),
    ("2.9.5", "2026-10-20", ("Đọc file .env của Botkeep, ưu tiên hơn biến môi trường",)),
    ("2.9.4", "2026-10-20", ("Điểm tối thiểu 5.5 theo kết quả dò lại bộ lọc 10 ngày",)),
    ("2.9.3", "2026-10-20", ("Rủi ro mặc định 10%/lệnh",)),
    ("2.9.2", "2026-10-20", ("Bỏ chặn mặc định phiên 13h–19h (bộ tự học tự chặn lại nếu lỗ)",)),
    ("2.9.1", "2026-10-20", ("Zoom tự cập nhật account_id; lỗi mạng OKX tự thử lại",)),
    ("2.9.0", "2026-10-20", (
        "Tối ưu lợi nhuận kỳ vọng: TP1 tự học, chống đuổi giá 1 ATR, quét 40 coin",
        "Hỏi AI tới 2 ứng viên mỗi lượt; setup range theo dõi bóng",
    )),
    ("2.8.0", "2026-10-20", ("Cổng BTC, chống râu nến, SL theo cấu trúc, điểm dòng tiền OI/funding",)),
    ("2.7.0", "2026-10-20", ("Hiện phiên bản trên web; AI phản đối yếu không chặn tín hiệu mạnh",)),
)

ROOT = Path(__file__).resolve().parents[1]
STARTED = time.time()
_VN = timezone(timedelta(hours=7))


def _code_files():
    files = sorted(p for p in (ROOT / "bot").rglob("*.py") if "__pycache__" not in p.parts)
    run = ROOT / "run.py"
    out = files + ([run] if run.exists() else [])
    return [p for p in out if p.resolve() != Path(__file__).resolve()]


@lru_cache(maxsize=1)
def build():
    """7 ký tự hex: dấu vân tay của code đang chạy (đường dẫn + nội dung, bỏ khác biệt xuống dòng)."""
    h = hashlib.sha256()
    for p in _code_files():
        try:
            data = p.read_bytes().replace(b"\r\n", b"\n")
        except OSError:
            data = b"<unreadable>"
        h.update(p.relative_to(ROOT).as_posix().encode() + b"\0" + data + b"\0")
    return h.hexdigest()[:7]


def is_release():
    return build() == RELEASE_BUILD


def ddmmyyyy(day):
    return f"{day[8:10]}/{day[5:7]}/{day[:4]}" if len(day) >= 10 else day


def label():
    mark = "" if is_release() else " (khác bản phát hành)"
    return f"v{VERSION} · {ddmmyyyy(RELEASED)} · bản dựng {build()}{mark}"


def uptime(now=None):
    s = max(int((now or time.time()) - STARTED), 0)
    d, s = divmod(s, 86400)
    h, s = divmod(s, 3600)
    return (f"{d} ngày " if d else "") + (f"{h} giờ " if d or h else "") + f"{s // 60} phút"


def started_text():
    return datetime.fromtimestamp(STARTED, _VN).strftime("%d/%m %H:%M")


def status_line():
    if is_release():
        return "✅ đúng bản phát hành"
    return f"⚠️ khác bản phát hành v{VERSION} ({RELEASE_BUILD}): upload thiếu file hoặc lẫn file cũ"


def info():
    return {"version": VERSION, "released": RELEASED, "build": build(), "release_build": RELEASE_BUILD,
            "release": is_release(), "started": int(STARTED), "uptime": uptime(),
            "notes": [{"version": v, "day": d, "notes": list(n)} for v, d, n in NOTES]}


# /alt phienban qua bot Cổ phiếu: vnbot.altcoin_bridge cắt mỗi tin ở PART = 3500 ký tự, trả lời bắt đầu bằng
# "🪙 Altcoin › phienban\n" – chừa chỗ cho phần đó và cho độ dài đổi theo thời gian chạy / trạng thái bản dựng
TEXT_MAX = 3400


def text(history=3, limit=TEXT_MAX):
    """Lệnh `phienban` trên Telegram/Zoom: bản đang chạy và tối đa `history` bản gần nhất – bản cũ hơn bản mới nhất chỉ
    thêm khi cả tin còn ≤ `limit` ký tự (vừa MỘT tin qua bot Cổ phiếu); đủ lịch sử ở trang Phiên bản."""
    lines = [f"🏷️ OKX Altcoin Bot v{VERSION} (phát hành {ddmmyyyy(RELEASED)})",
             f"Bản dựng {build()} · {status_line()}",
             f"Chạy từ {started_text()} ({uptime()}) · Python {platform.python_version()}"]
    tail = ["", "Trên web: trang Phiên bản"]
    for i, (v, day, notes) in enumerate(NOTES[:history]):
        block = ["", f"{'Có gì mới ở ' if v == VERSION else ''}v{v} ({ddmmyyyy(day)}):"] + [f"• {n}" for n in notes]
        if i and len("\n".join(lines + block + tail)) > limit:
            break
        lines += block
    return "\n".join(lines + tail)


def changes_since(previous):
    names = [v for v, _, _ in NOTES]
    if previous in names:
        return list(NOTES[:names.index(previous)])
    return list(NOTES[:1])


def update_notice(last):
    """Tin báo lúc khởi động khi phiên bản/bản dựng đổi so với lần chạy trước (`last` = "phiên_bản bản_dựng")."""
    prev_v, prev_b = ((last or "").split() + ["", ""])[:2]
    if prev_v == VERSION and prev_b == build():
        return None
    if prev_v == VERSION:
        return (f"⚠️ Code của bot vừa đổi nhưng vẫn ghi v{VERSION}: bản dựng {prev_b} → {build()}\n"
                f"Bản dựng {build()} · {status_line()}")
    head = f"🆕 Bot đã cập nhật: v{prev_v} → v{VERSION}" if prev_v else f"🏷️ Bot đang chạy v{VERSION}"
    lines = [head, f"Bản dựng {build()} · {status_line()}"]
    for v, day, notes in changes_since(prev_v):
        lines += ["", f"v{v} ({ddmmyyyy(day)}):"] + [f"• {n}" for n in notes]
    return "\n".join(lines)


def stamp():
    build.cache_clear()
    value = build()
    path = Path(__file__)
    src = path.read_text(encoding="utf-8")
    new, n = re.subn(r'^RELEASE_BUILD = "[0-9a-f]*"', f'RELEASE_BUILD = "{value}"', src, count=1, flags=re.M)
    if n != 1:
        raise RuntimeError("không tìm thấy dòng RELEASE_BUILD")
    path.write_text(new, encoding="utf-8")
    return value


if __name__ == "__main__":
    if "--stamp" in sys.argv[1:]:
        print(f"v{VERSION}: RELEASE_BUILD = {stamp()}")
    else:
        print(text())
