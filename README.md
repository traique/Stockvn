# TradingAgents VN trên Botkeep

Hướng dẫn chạy TradingAgents VN liên tục trên Botkeep (hoặc bất kỳ máy chủ Python nào luôn bật). Một tiến trình `main_botkeep.py` gồm:

- **Trang web**: nhập mã cổ phiếu, xem hàng đợi, đọc báo cáo HTML của các agent, sửa danh sách theo dõi.
- **Bot Telegram**: `/phantich`, `/phanbien`, `/nhanh`, `/dinhgia`, `/theodoi`, `/trangthai`, `/id`. Zoom Team Chat ngang hàng (tuỳ chọn), cùng bộ lệnh (mục **Lệnh trên Telegram và Zoom**).
- **Người đồng hành, không cần nhớ lệnh** (v1.24.0): nhắn tự nhiên trên Telegram/Zoom. Lời thường nghĩa là lệnh nào thì bot chạy ngay lệnh đó, không AI (`soi FPT`, `định giá FPT`, `FPT sao rồi?`, `giá FPT bao nhiêu`, `danh mục`, `vì sao chưa mua`, `radar`...); câu hỏi ý kiến (`FPT có nên mua không?`, `tôi đang lỗ VCB, nên làm gì?`, hoặc `/hoi ...`) được trả lời theo số liệu của bot bằng **1 lượt AI**, nhớ hội thoại 2 ngày; không có AI thì trả lời bằng số liệu. `/xem FPT` gộp tất cả về một mã lên một thẻ; `/ts mua ...`, `/stv quet`, `/bot lenh` là cách gõ gộp của `/tsmua`, `/stvquet`, `/lenh`; gõ sai lệnh bot gợi ý lệnh gần nhất; trả lời về một mã đang giữ luôn kèm vị thế. Xem mục **Người đồng hành: hỏi đáp**.
- **Giá đóng cửa 14:46** (v1.24.0): sau ATC bot kiểm tra thêm một lượt trên giá đóng cửa đã chốt - mã chạm stop/T1/T2/sàn được báo ngay, không đợi báo cáo 15:30. Ngày nghỉ lễ bot im lặng cả ngày (mọi pha phiên là đóng cửa).
- **Nến trong phiên** (v1.27.0): `GEX 1h`, `GEX 30m`, `gex 15p`, `GEX 1h 3d` trả nến 5m/10m/15m/30m/1h của phiên (thêm `3d` cho 3 phiên, tối đa 5): mỗi nến giá đóng, % so với nến trước, cao, thấp, khối lượng; nến đang chạy có ghi. Từ nến 1 phút DNSE (VCI khi DNSE lỗi), không gọi AI. VNINDEX trong phiên nay đúng giá hôm nay cả khi biểu đồ ngày của DNSE còn trễ. Xem mục **Nến trong phiên**.
- **Top khối lượng, giá trị, tăng/giảm, trần, sàn** (v1.26.0, gt/tăng/giảm từ v1.27.0): `/top kl`, `/top gt`, `/top tang`, `/top giam`, `/top tran`, `/top san` (hoặc nhắn `top trần`, `top tăng`, `top giá trị`) trả danh sách toàn thị trường từ bảng giá VCI: mã khớp nhiều nhất (khối lượng hoặc tiền), tăng/giảm mạnh nhất (mã khớp từ 1 tỷ), mã đang trần kèm dư mua trần, mã đang sàn kèm dư bán sàn, có tên công ty; thêm `hose`/`hnx`/`upcom` hoặc số mã (`/top kl hose 30`). Tin giá khi gõ mã (`GEE`) nay kèm tên công ty, sàn, giá trần/sàn và giá trị khớp. Không gọi AI. Xem mục **Top khối lượng, giá trị, tăng/giảm, trần, sàn**.
- **Đột biến khối lượng, soi nhanh một mã, dòng tiền cá mập** (v1.20.0): `/dotbien` liệt kê các mã có khối lượng phiên từ 150% trung bình 20 phiên trên toàn thị trường; `/soi FPT` trả thẻ giá/trần/sàn, khối lượng so MA20, khối ngoại, P/B, điểm RS, tiêu chí SEPA/CANSLIM, dòng tiền cá mập và nhận định nhanh; `/camap FPT` đọc lệnh lớn mua/bán chủ động theo tick khớp lệnh. Không gọi AI. Xem mục **Đột biến khối lượng, soi nhanh, cá mập**.
- **Radar sáng** (v1.23.0): 09:30 mỗi ngày giao dịch, bot quét VN100 + watchlist trên nến ngày hôm trước, chấm điểm 0-100 và gửi các mã ở điểm uốn kỹ thuật kèm "Tai mắt" (một lượt AI đọc số liệu và tin, lỗi thì dùng số liệu VCI), tin mới của CafeF, Vietstock, VnEconomy, checklist và quân lệnh. `/radar` chạy ngay. Xem mục **Radar sáng**.
- **Bản tin trưa** (v1.28.0): 11:30 khi kết thúc phiên sáng, bot gửi bản tin chiến sự thay cho bản radar thứ hai: VN-Index (điểm, %), VN30, HNX, VN30F1M; đường đi của chỉ số, mã kéo/đè điểm, độ rộng, khối ngoại (toàn thị trường, rổ VN30, mã lớn), phái sinh; tin vĩ mô sáng nay, hàng T+2 về chiều nay, xu hướng RSI/SMA; quân lệnh phiên chiều cho mã radar 09:30, hai kịch bản VN30F1M và "ngưỡng sinh tử". Chỉ tính bằng code, không gọi AI. Xem mục **Bản tin trưa**.
- **Giá coin nhiều ngày** (v1.22.0): `alt btc 7d`, `alt btc eth 14d`, `alt sol 1m` trả giá đóng cửa từng ngày trên OKX (nến ngày UTC), % mỗi ngày, khối lượng USDT, thay đổi cả kỳ, cao/thấp.
- **Giá nhiều phiên** (v1.21.0): `FPT 7d`, `FPT 14d`, `fpt hpg 7d`, `VNINDEX 1m` trả giá khớp thực tế từng phiên của N phiên gần nhất, % mỗi phiên so với tham chiếu như bảng giá, tổng thay đổi cả kỳ, cao/thấp, khối lượng.
- **Gõ mã là có giá realtime** (v1.19.0): nhắn `FPT` (hoặc `fpt hpg`, `giá FPT`, `VNINDEX`, tối đa 5 mã) trên Telegram hay Zoom, bot trả giá khớp gần nhất, +/- và % so với tham chiếu, mở/cao/thấp, khối lượng; không gọi AI. Giá coin: `alt btc`, `alt eth sol` (Telegram gõ có `/` hay không đều được), giá OKX.
- **Định giá bot tự tính** cho mọi mã (v1.17.0), không cần nhập gì: thẻ tham khảo theo bố cục hồ sơ PDF; Ke của bot 12% ngân hàng, 13% mã khác (PDF 7,94%) nên vùng có thể khác PDF; không vào quyết định.
- **Cảnh báo trong phiên**: stop, mục tiêu, vùng mua, vùng Rẻ/Đắt theo thẻ định giá, VNINDEX giảm mạnh, không gọi AI.
- **Báo cáo tự động** cho danh sách theo dõi sau giờ đóng cửa mỗi ngày giao dịch (ngày lễ tự bỏ qua).
- **Bot giao dịch** chạy ba chiến lược song song (Phòng thủ - mặc định, Quant Engine và Động lượng VN30), mỗi chiến lược một tài khoản ảo, kèm (tuỳ chọn) lệnh đề xuất cho tài khoản thật. **Mỗi đêm bot tự hiệu chỉnh ngưỡng** của Quant Engine và Động lượng (Phòng thủ giữ bộ đã kiểm định). Không bao giờ gửi lệnh tới CTCK.

Hành động (BUY / HOLD / WATCH / SELL / NO_TRADE) và mọi mức giá do **Quant Engine** chốt bằng code. Các agent AI (4 analyst, Bull/Bear, Trader, 3 risk, Portfolio Manager) diễn giải quanh quyết định đó, rồi **Output Guard** kiểm tra lại bằng code. Mỗi lần chỉ phân tích một mã để vừa gói free (2 GB RAM, 2 GB ổ đĩa).

## Hai phần: Cổ phiếu (`/`) và Altcoin (`/altcoin/`)

Cùng server còn chạy được **bot Altcoin** (futures OKX, thư mục `altcoin/`, mặc định **tắt**): một server Botkeep, một gói zip, một lệnh `python main_botkeep.py`.

| | Cổ phiếu | Altcoin |
|---|---|---|
| Trang web | `/` | `/altcoin/` (thanh "Cổ phiếu / Altcoin" ở đầu trang) |
| Mật khẩu | `WEB_PASSWORD` | cùng `WEB_PASSWORD` |
| Telegram | bot của `TELEGRAM_TOKEN` | cùng bot: `/alt <lệnh>` (`/alt close` → `/alt close xacnhan`) |
| Zoom | app `vnbot` | cùng app: `alt <lệnh>` (trong kênh `/vnbot alt <lệnh>`) |
| Thông báo | các chat báo cáo, Zoom | cùng các chat và Zoom, mở đầu `🪙 Altcoin ›`, công tắc riêng trên `/ai#kenh` |
| Dữ liệu | `data/`, `DATABASE_URL` | riêng: `data/altcoin/`, `ALT_DATABASE_URL` |
| Bật | luôn chạy | `ALTCOIN_ENABLED=1`; biến riêng mang tiền tố `ALT_` |

Altcoin là tiến trình con: khởi động sau Cổ phiếu, dừng cùng Cổ phiếu, lỗi thì tự chạy lại, không bao giờ cầm token Telegram hay khoá Zoom. Altcoin lỗi hay tắt thì Cổ phiếu vẫn chạy như thường. Cấu hình, lệnh, chuyển từ server altcoin cũ sang, chạy live, quay lui và xử lý sự cố: [`docs/ALTCOIN_TRONG_STOCKVN.md`](docs/ALTCOIN_TRONG_STOCKVN.md).

**Xem trang Altcoin:** mở `<PUBLIC_URL>/altcoin/` (ví dụ `https://vn.bot-keep.xyz/altcoin/`) hoặc bấm **Altcoin** trên thanh "Cổ phiếu | Altcoin" (dưới logo ở thanh bên; trên điện thoại ở thanh trên cùng), cùng mật khẩu `WEB_PASSWORD`, tên gì cũng được. Bấm **Cổ phiếu** để về `/`. Chữ cạnh "Altcoin" là trạng thái (trên điện thoại gọn một chữ: **(chờ)**, **(lỗi)**, **(tắt)**):

- **Altcoin** (đang chạy): các trang của bot Altcoin, mọi link nằm dưới `/altcoin/`. Chi tiết kỹ thuật ở `/altcoin/hub.json`.
- **(đang khởi động)**, **(chờ instance khác)**, **(lỗi)**, hoặc **(tắt)** khi đã bật mà cấu hình bị từ chối: `/altcoin/` là trang 503 nêu lý do kèm 50 dòng log cuối (tự tải lại khi đang khởi động).
- **(tắt)** vì `ALTCOIN_ENABLED` khác `1` (gói có code Altcoin): `/altcoin/` là trang **"Altcoin đang tắt"** của Cổ phiếu, hướng dẫn bật: đặt `ALTCOIN_ENABLED=1` trên panel Botkeep (chạy mới, ảo: thêm `ALTCOIN_FRESH_START=1` cho lần đầu; đã có bot Altcoin cũ: chuyển DB cũ sang theo mục 9 của tài liệu trên; trang ghi đúng chỗ đặt `bot.db` cũ theo `DATA_DIR`/`ALT_DATA_DIR` của server), khởi động lại server, rồi mở lại `/altcoin/` với cùng mật khẩu. Mọi đường khác dưới `/altcoin/` là 404 (không chuyển tiếp gì tới Altcoin).
- Gói không có thư mục `altcoin/`: không có thanh, `/altcoin/` là 404.

---

## 1. Chuẩn bị

| Cần có | Lấy ở đâu |
|---|---|
| Ít nhất một nhà cung cấp AI | 9Router (endpoint kiểu OpenAI), hoặc key Groq / OpenRouter / xAI |
| Bot Telegram (tuỳ chọn) | Chat với [@BotFather](https://t.me/BotFather) → `/newbot` → lấy token |
| Mật khẩu trang web | Tự đặt, **bắt buộc** nếu muốn dùng trang web |

Dữ liệu thị trường (DNSE, VCI, CafeF, Google News) không cần key.

## 2. Tạo gói upload

Trong thư mục mã nguồn, trên máy có **Python 3.12 hoặc 3.13** (Botkeep chạy 3.13):

```bash
python scripts/build_botkeep_bundle.py            # tạo gói
python scripts/build_botkeep_bundle.py --check    # chỉ kiểm tra, không ghi gì
```

Lệnh tạo `dist/botkeep/`, `dist/stockvn-botkeep-<phiên bản>.zip` và `dist/botkeep.json` (số file, dung lượng, chỗ còn trống, mã bản dựng). Gói hiện có 165 file trong 20 thư mục, 2,61 MB khi giải nén, zip 0,94 MB.

Gói chỉ gồm `main_botkeep.py`, `requirements.txt`, `.env.example`, README này, LICENSE, các file `.py` của `tradingagents/` và `vnbot/`, cùng 3 file ảnh (`vnbot/static/favicon.png`, `vnbot/static/logo.png`, `tradingagents/assets/tauric-logo.svg`), và phần chạy của altcoin (`altcoin/bot/`, `altcoin/run.py`, `altcoin/hosted.py`, `altcoin/requirements.txt`). Không bao giờ có `.env`, `bot.env`, `data/`, file `.db`, `__pycache__/`, `tests/`, `docs/`, script thử, `tools/` và `dist/` của altcoin.

Script dừng (thoát 1) và không ghi gì khi:

- vượt giới hạn upload của Botkeep: 250 file (tính cả thư mục), 4.000.000 B khi giải nén và 4.000.000 B file zip. Gần 85% giới hạn thì cảnh báo;
- gói thiếu file, có file bị cấm, hoặc có file `.py` lỗi cú pháp;
- mã bản dựng khác bản phát hành, tức sửa code mà quên `python -m vnbot.version --stamp` (mục 11), hoặc với altcoin `cd altcoin && python -m bot.version --stamp`;
- file được đóng gói có thay đổi chưa commit. Thêm `--allow-dirty` để bỏ qua riêng kiểm tra này;
- chạy bằng Python mới hơn 3.13: bản mới nhận cú pháp mà Botkeep báo lỗi. Thêm `--allow-python` để bỏ qua (chỉ cảnh báo).

Mọi file trong zip mang thời điểm của commit mới nhất: cùng commit cho cùng một zip, còn bản mới luôn có thời điểm mới, nên Python trên server không chạy nhầm `__pycache__/` cũ.

Zip không ghi mục thư mục, để giữ số mục dưới 250. Nếu Botkeep giải nén thiếu thư mục lồng (`vnbot/static`, `tradingagents/agents/analysts`), tạo lại gói với `--dir-entries`.

### Deploy từ GitHub: nhánh `botkeep`

Không trỏ Botkeep vào `main`: cả repo có khoảng 270 mục (file + thư mục) và 3,7 MB, vượt giới hạn 250 mục. Mỗi lần `main` đổi, GitHub Actions (`.github/workflows/botkeep-branch.yml`) tạo gói như trên, rồi đẩy **đúng nội dung gói** lên nhánh **`botkeep`** (≈186 mục, kèm một `.gitignore` cho `data/` và `.env`). Gói vượt giới hạn hoặc sai mã bản dựng thì lượt chạy báo đỏ và nhánh giữ bản cũ. File zip của mỗi lượt cũng nằm ở mục **Artifacts** trên trang Actions, tải về để upload tay khi cần.

Trên Botkeep chọn nguồn GitHub, repo `traique/Stockvn`, nhánh **`botkeep`**, lệnh khởi động `main_botkeep.py`. Trước khi bỏ cách upload zip:

- Bí mật để ở mục Secrets của panel, không để trong file `.env` trên server, vì một lần deploy lại từ GitHub có thể tạo lại thư mục code.
- Sao lưu `data/` rồi thử một lần redeploy để chắc `data/` (lịch sử, tài sản, `data/altcoin/`) còn nguyên. Nếu bị xoá, dùng `DATABASE_URL` (và `ALT_DATABASE_URL`) Postgres để dữ liệu không nằm trên ổ server, hoặc quay lại upload zip.
- Repo riêng tư thì Botkeep cần được cấp quyền đọc repo trên GitHub.

Chạy tay (ví dụ khi Actions tắt): `python scripts/build_botkeep_bundle.py && scripts/publish_botkeep_branch.sh dist/botkeep`.

## 3. Tạo server trên Botkeep

1. Tạo workload **Python 3.12 trở lên** (Botkeep hiện chạy 3.13). Nếu gói cho phép chia tài nguyên, cấp khoảng 1,5 GB RAM.
2. Upload file zip rồi giải nén vào **thư mục gốc** của server (hoặc upload nội dung `dist/botkeep/`). Kiểm tra có đủ thư mục lồng như `vnbot/static` và `tradingagents/agents/analysts`.
3. File khởi động: `main_botkeep.py`. File requirements: `requirements.txt` (Botkeep cài lại mỗi lần upload).
4. Copy `.env.example` thành `.env` (cùng thư mục với `main_botkeep.py`) và điền tối thiểu:

```env
# AI - ít nhất một dòng có key
ROUTER9_BASE_URL=https://<9router-cua-ban>/v1
ROUTER9_API_KEY=...
ROUTER9_MODEL=auto          # 9Router tự chọn model; Altcoin dùng chung
GROQ_API_KEY=...            # dự phòng, nên có
OPENROUTER_API_KEY=...      # dự phòng, nên có

# Web
WEB_PASSWORD=mat-khau-dai-kho-doan
PUBLIC_URL=https://<ten-server>.botkeep...   # địa chỉ Botkeep cấp

# Telegram
TELEGRAM_TOKEN=123456:ABC...
TELEGRAM_ALLOWED_IDS=        # để trống lúc đầu, xem bước 4

# Tuỳ chọn: AI thẩm định tín hiệu (Gemini qua 9Router, cần thêm SIEUTINHIEU=1), xem mục "AI thẩm định tín hiệu"
```

5. Bấm **Start**. Log khởi động cần có:
   - `AI provider chain: router9 -> groq -> ...` (nếu thấy `No AI provider configured` là thiếu key).
   - Nếu thấy `WEB_PASSWORD is not set` thì trang web đang khoá: thêm mật khẩu rồi khởi động lại.

Botkeep tự đặt `SERVER_PORT`; chạy nơi khác thì dùng `PORT` hoặc `APP_PORT` (mặc định 8080). Cổng web mở ngay trong 1–2 giây đầu, trước khi bot nạp thư viện: trong lúc đó `/health` trả `{"ok":true,"booting":true}` và các trang khác hiện "Đang khởi động", nên Botkeep không báo "not responding". Log khởi động có dòng `Web: listening on 0.0.0.0:<cổng>`.

## 4. Lấy Telegram id và mở quyền

1. Mở bot trên Telegram, gửi `/id`. Bot trả về id của bạn (với tài khoản chưa được phép, bot chỉ trả lời lệnh này).
2. Điền id vào `.env`: `TELEGRAM_ALLOWED_IDS=123456789` (nhiều người thì cách nhau dấu phẩy).
3. Muốn báo cáo hằng ngày gửi vào một nhóm: thêm bot vào nhóm, lấy id nhóm (số âm) và đặt `TELEGRAM_REPORT_CHAT_IDS`. Bỏ trống thì gửi cho các id trong `TELEGRAM_ALLOWED_IDS`.
4. Khởi động lại server.

## 5. Kiểm tra sau khi chạy

1. Mở `PUBLIC_URL`. Trình duyệt hỏi đăng nhập: **tên gì cũng được**, mật khẩu là `WEB_PASSWORD`.
2. Nhập `FPT`, bấm **Chỉ quyết định hệ thống**. Ra hành động và mức giá trong vài giây là server đã gọi được DNSE/VCI.
   - Báo lỗi kết nối: có thể DNSE/VCI chặn IP máy chủ Botkeep (ở nước ngoài). Khi đó không chạy được trên host này.
3. Gửi `/phantich FPT` cho bot: quyết định hệ thống tới trước, báo cáo đầy đủ (kèm file HTML và link web) tới sau vài phút.
4. `/trangthai`: xem hàng đợi và nhà cung cấp AI nào đang sẵn sàng hay đang nghỉ.
5. Góc trên trang web (cạnh logo) và lệnh `/phienban` hiện số phiên bản; mã bản dựng phải báo **đúng bản phát hành** (xem mục 11).

## 6. Cách dùng

### Bot Telegram

| Lệnh | Việc |
|---|---|
| `FPT` · `fpt hpg` · `giá FPT` · `VNINDEX` | **Giá realtime**, gõ mã là có (không cần lệnh, tối đa 5 mã; chỉ số VNINDEX/VNI, VN30, HNX, HNX30, UPCOM). Trong giờ giao dịch: giá khớp gần nhất (DNSE) lúc gửi tin, kèm tên phiên (ATO, đang khớp lệnh, nghỉ trưa, ATC); ngoài giờ: giá đóng cửa phiên gần nhất, ghi ngày phiên nếu không phải hôm nay. Kèm +/- và % so với tham chiếu, mở/cao/thấp, khối lượng; từ v1.26.0 thêm tên công ty, sàn, giá trần/sàn và giá trị khớp (bảng giá VCI). Tin có chữ khác (`FPT có nên mua`) vẫn nhận bảng lệnh |
| `FPT 7d` · `FPT 14d` · `fpt hpg 7d` · `FPT 2w` · `VNINDEX 1m` · `giá FPT 7 ngày` | **Giá nhiều phiên**: N phiên giao dịch gần nhất (`d`/ngày/phiên: 1 phiên, `w`/tuần: 5, `m`/tháng: 22; tối đa 60 phiên, 5 mã), mới nhất trước. Mỗi phiên: giá đóng cửa khớp thực tế (VNDirect, chưa điều chỉnh), % so với tham chiếu của chính phiên đó như bảng giá, khối lượng khớp; phiên có tham chiếu bị sàn điều chỉnh ghi `GDKHQ`. Đầu khối: thay đổi cả kỳ so với tham chiếu của phiên đầu (qua ngày GDKHQ thì chỉ ghi % cộng dồn theo tham chiếu, không tính phần chia cổ tức), cao/thấp nhất kèm ngày, KL trung bình. Trong giờ giao dịch phiên hôm nay là giá khớp gần nhất của DNSE, ghi `(đang khớp)`. Chỉ số và khi VNDirect lỗi: nến DNSE đã điều chỉnh cổ tức/thưởng, có ghi chú |
| `GEX 1h` · `GEX 30m` · `gex 15p` · `gex 30 phút` · `GEX 1h 3d` · `VNINDEX 1h` | **Nến trong phiên** (v1.27.0): nến 5m, 10m, 15m, 30m, 1h theo giờ đồng hồ (`h`/`g`/giờ, `m`/`p`/phút; `5m` `10m` `15m` `30m` là phút, `1m`, `6m` vẫn là số tháng), mới nhất trước: giá đóng, % so với nến trước, cao, thấp, khối lượng; thêm `3d` để xem 3 phiên (tối đa 5). Xem mục **Nến trong phiên** |
| `alt btc` · `/alt btc` · `alt eth sol` | **Giá coin realtime** trên OKX (hợp đồng USDT-SWAP, không có thì spot USDT): giá, % 24h, cao/thấp/khối lượng 24h, tối đa 5 coin. `/alt btc` kèm bối cảnh BTC của bot Altcoin. Chạy cả khi Altcoin tắt |
| `alt btc 7d` · `alt btc eth 14d` · `alt sol 2w` · `alt btc 1m` · `alt btc 7 ngày` | **Giá coin nhiều ngày** trên OKX (hợp đồng USDT-SWAP, không có thì spot USDT): N ngày gần nhất (`d`/ngày: 1 ngày lịch, crypto giao dịch cả cuối tuần; `w`/tuần: 7; `m`/tháng: 30; tối đa 90 ngày, 5 coin), mới nhất trước. Mỗi ngày: giá đóng cửa nến ngày UTC (mở 07:00 giờ VN), % so với ngày trước, khối lượng USDT; nến hôm nay còn chạy ghi `(đang chạy)`. Đầu khối: thay đổi cả kỳ so với giá đóng cửa ngày trước kỳ, cao/thấp nhất kèm ngày, KL trung bình. Không qua bot Altcoin, chạy cả khi Altcoin tắt |
| `soi FPT` · `định giá FPT` · `FPT sao rồi?` · `giá FPT bao nhiêu` · `danh mục` · `vì sao chưa mua FPT` · `radar` | **Lời thường nghĩa là lệnh** (v1.24.0): bot chạy ngay lệnh tương ứng (`/soi`, `/dinhgia`, `/xem`, `/gia`, `/ts`, `/vikhongmua`, `/radar`...), không gọi AI. Xem mục **Người đồng hành: hỏi đáp** |
| `FPT có nên mua không?` · `tôi đang lỗ VCB, nên làm gì?` · `/hoi câu hỏi` | **Người đồng hành** (v1.24.0): câu hỏi ý kiến được trả lời theo số liệu của bot (giá, Quant Engine, định giá, Tài sản, cảnh báo hôm nay, phiên) bằng 1 lượt AI; nhớ 6 lượt hội thoại trong 2 ngày, `/hoi quen` xoá |
| `/xem FPT` (hoặc `FPT sao rồi?`, `xem FPT`) | **Tất cả về một mã** trên một thẻ, không AI: giá khớp, quyết định Quant Engine, thẻ định giá, vị thế trong Tài sản (giá vốn, lãi/lỗ, cắt lỗ, T+2 chưa về, tín hiệu trang), cảnh báo hôm nay về mã đó, rồi các lệnh đi sâu. Tối đa 3 mã một lần |
| `/gia FPT` | Giá realtime, như gõ mã |
| `/ts mua FPT 100 56300` · `/stv quet` · `/bot lenh` | **Gõ gộp theo nhóm** = `/tsmua FPT 100 56300` · `/stvquet` · `/lenh`: một tiền tố cho cả họ lệnh (`/ts`, `/stv`, `/bot`), chữ đầu sau nó là lệnh con. Gõ sai lệnh (`/dinhgai FPT`) bot gợi ý `/dinhgia FPT` |
| `/phantich FPT` | Phân tích đầy đủ bằng các agent (vài phút) |
| `/phantich FPT 2026-10-01` | Phân tích tại một ngày trong quá khứ (chỉ dùng dữ liệu có đến ngày đó) |
| `/nhanh FPT` | Chỉ quyết định của Quant Engine, không gọi AI (vài giây) |
| `/soi FPT` (hoặc `/phantichnhanh`) | **Soi nhanh một mã**, không gọi AI (5-20 giây): giá khớp, tham chiếu/trần/sàn, khối lượng so MA20, khối ngoại mua/bán/ròng (CP), giá trị và khối lượng trung bình 20 phiên, P/B, điểm RS, SEPA bắt buộc, CANSLIM, dòng tiền cá mập, nhận định nhanh. Xem mục **Đột biến khối lượng, soi nhanh, cá mập** |
| `/radar` | **Radar sáng** ngay bây giờ: bản tin 09:30 (xem mục **Radar sáng**), quét 1-2 phút, một lượt AI cho mỗi mã đạt chuẩn một ngày; từ 11:30 tới 13:00 của ngày giao dịch là **bản tin trưa** (xem mục **Bản tin trưa**), không gọi AI |
| `/top kl` · `/top gt` · `/top tang` · `/top giam` · `/top tran` · `/top san` · `/top kl hose 30` (hoặc `top trần`, `top tăng`) | **Top toàn thị trường** (v1.26.0; gt, tăng, giảm từ v1.27.0), không gọi AI (2-5 giây): khối lượng khớp, giá trị khớp lớn nhất, tăng/giảm mạnh nhất (mã khớp từ 1 tỷ), mã đang ở giá trần (kèm dư mua trần), mã đang ở giá sàn (kèm dư bán sàn), có tên công ty; `/topkl` `/topgt` `/toptang` `/topgiam` `/toptran` `/topsan` là cách gõ liền. Xem mục **Top khối lượng, giá trị, tăng/giảm, trần, sàn** |
| `/dotbien` · `/dotbien 200` | **Danh sách đột biến khối lượng** toàn thị trường: khối lượng khớp của phiên ≥ 150% (hoặc ngưỡng khác, 110-1000) trung bình 20 phiên trước, xếp theo tỷ lệ; chỉ mã có thanh khoản trung bình từ 1 tỷ/phiên |
| `/camap FPT` | **Dòng tiền cá mập** của phiên: lệnh khớp chủ động gộp theo tick, chia cá mập (≥ 1 tỷ/lệnh), sói (200 triệu – 1 tỷ), cừu; mua ròng hay bán ròng, có xác nhận nhịp giá không, 5 lệnh lớn nhất |
| `/dinhgia FPT` · `/dinhgia` (gõ tắt `/dg`) | **Định giá bot tự tính** của một mã (vùng Rẻ/Hợp lý/Đắt, MOS, Bear/eab/Base/Bull, độ tin cậy, có gì đổi so với lần xem trước) · bảng các mã theo dõi xếp theo MOS. Xem mục **Định giá bot tự tính** |
| `/phanbien FPT [YYYY-MM-DD]` | AI phản biện quyết định của Quant Engine: **1 lượt gọi AI**, trả lời đồng ý/phản đối kèm lý do |
| `/phanbien` | AI phản biện đúng bao nhiêu (kết quả bóng của các lần phản biện) |
| `/theodoi FPT,HPG,VCB` | Đặt danh sách báo cáo tự động (tối đa 30 mã) |
| `/theodoi` | Xem danh sách đang theo dõi |
| `/trangthai` | Hàng đợi và trạng thái các nhà cung cấp AI (dòng đầu là phiên bản đang chạy) |
| `/phienban` | Phiên bản đang chạy, mã bản dựng (đúng bản phát hành hay không), thời gian chạy, có gì mới |
| `/danhmuc` | Danh mục cả ba tài khoản ảo (và tài khoản thật ở chế độ `signal`), kèm dòng mốc ETF mua-giữ |
| `/bangtinh` | Bản sao trên Google Sheets (v1.25.0): bật/tắt, số dòng đã ghi từng tab, lần ghi cuối, lỗi |
| `/lenh` | Lệnh bot đặt cho phiên tới |
| `/hieuchinh` | Ngưỡng Quant Engine đang dùng và kết quả tự hiệu chỉnh 5 đêm gần nhất |
| `/vikhongmua` · `/vikhongmua FPT` · `/vikhongmua dunglai 120` | **Vì sao chưa có MUA**: thị trường (regime, ngày phân phối, lọc MA200/MA100 của Phòng thủ/Động lượng), cổng chặn MUA của từng mã, mã suýt MUA, kết quả bóng · lịch sử một mã · dựng lại 120 phiên đã qua (thêm `vn100` cho rổ VN100). Xem mục **Vì sao chưa có MUA & kho dữ liệu** |
| `/chay` | Chạy ngay (kèm chạy bù) các phiên đã đóng mà bot chưa xử lý; phiên đã chạy thì bỏ qua. Trước 15:05 chỉ tính tới phiên hôm trước |
| `/von 500000000` | Đặt tiền mặt tài khoản thật (chế độ `signal`) |
| `/khop mua FPT 100 56300 [YYYY-MM-DD]` | Báo đã khớp lệnh thật (ngày mặc định hôm nay); bán: `/khop ban FPT 100 58000` (chế độ `signal`; bán được cả lô lẻ, ví dụ 1150 cp). Bot từ chối lệnh không thể xảy ra: không đủ tiền, bán cổ phiếu chưa về (mua phiên T bán được từ chiều T+2, đếm theo lịch giao dịch có ngày lễ), ngày tương lai/cuối tuần/ngày lễ, hoặc ngày trước lệnh đã ghi gần nhất |
| `/thuong FPT 150 [YYYY-MM-DD]` | Báo số cổ phiếu thưởng/cổ tức bằng cổ phiếu **đã về** tài khoản thật (số được nhận, không phải tổng đang giữ): cộng vào vị thế, giữ nguyên tổng giá vốn (chế độ `signal`) |
| `/stv` · `/stv FPT` | Siêu tín hiệu: tổng quan so với các sổ của bot · tín hiệu và lịch sử tính lại của một mã (cần `SIEUTINHIEU=1`) |
| `/stvdanhmuc` | Sổ ảo so sánh của Siêu tín hiệu (danh mục tiền thật của anh nằm ở `/ts`) |
| `/stvtheodoi` | Watchlist riêng của Siêu tín hiệu (tối đa 60 mã, mặc định đủ 60): xem · `bo NVL` · `them HAG` (khi còn chỗ) · `dat MÃ1,MÃ2,...` (đặt cả danh sách) · `macdinh` · `hoantac` (hoàn tác thay đổi vừa rồi) |
| `/stvquet` · `/stvsang` | Quét ngay danh mục Tài sản + 60 mã watchlist (mã trùng hỏi 1 lần, khoảng 2 phút) · bản tin sáng ngay bây giờ |
| `/stvthitruong` | Bot quét 300 mã thanh khoản cao nhất thị trường: mã đã qua mức đổi chiều (trong phiên: theo giá khớp; ngoài giờ: theo giá đóng cửa), so với phần trang cho xem miễn phí, và kết quả đối chiếu các phiên trước |
| `/stvdoichieu` | Đổi chiều trong phiên do bot ước tính cho danh mục + watchlist: mã đã qua mức đổi chiều, rồi mã sát mức (cách ≤ 2%). Ngoài giờ: mức giá đóng cửa sẽ làm từng mã đổi chiều ở phiên tới |
| `/thamdinh` · `/thamdinh lichsu` · `/thamdinh tuan` | AI thẩm định tín hiệu: phiên gần nhất (mã chọn, mã nên tránh, ý kiến về danh mục) và thành tích · các phiên gần đây · tổng kết tuần (cần 9Router và `SIEUTINHIEU=1`) |
| `/thamdinh chay` (hoặc `ngay`) | Chạy ngay với dữ liệu mới nhất: trong phiên (09:15-15:10) là giá khớp hôm nay, sau 15:10 là tín hiệu đã chốt của hôm nay, trước giờ mở cửa hoặc ngày nghỉ là phiên gần nhất |
| `/ts` ... | Danh mục tiền thật của anh (Tài sản): xem mục **Tài sản** bên dưới |
| `/alt <lệnh>` (hoặc `/altcoin <lệnh>`) | Bot Altcoin chạy kèm (khi `ALTCOIN_ENABLED=1`): `/alt` xem lệnh, `/alt status`, `trades`, `signals`, `ai`, `learn`, `lessons`, `btc`, `phienban`, `pause`. `/alt close`, `apply`, `resume` phải gõ thêm `/alt <lệnh> xacnhan` trong 120 giây (cùng người, cùng cuộc trò chuyện). `/alt zoomtest` gửi thử một thông báo Altcoin và báo từng kênh nhận hay không. Lệnh Altcoin gõ trần (`/close`, `/status`...) không bao giờ chạy, chỉ nhận gợi ý `/alt`. Altcoin tắt thì `/alt` trả lời "Altcoin đang tắt" |
| `/id` | Telegram id của bạn |

Mã nhận được các dạng `FPT`, `fpt`, `FPT.VN`, `HOSE:FPT`. Chỉ số (`VNINDEX`, `VN30`...) không có quyết định giao dịch nên bị từ chối.

### Lệnh trên Telegram và Zoom

Một bộ lệnh, một bộ xử lý, cùng câu trả lời. Telegram gõ có `/`. Zoom nhắn riêng app `vnbot` (1:1) gõ **không cần `/`** (có `/` cũng được). Trong kênh Zoom gõ **`/vnbot <lệnh>`**, bot trả lời vào kênh. Quyền: Telegram theo `TELEGRAM_ALLOWED_IDS`; Zoom chỉ tài khoản đã ghép đôi (hoặc trong `ZOOM_ALLOWED_USERS`).

| Việc | Telegram | Zoom 1:1 | Kênh Zoom |
|---|---|---|---|
| Danh sách lệnh | `/trogiup` (`/help`) | `trogiup` | `/vnbot trogiup` |
| Lời thường = lệnh | `soi FPT` · `FPT sao rồi?` · `danh mục` | như Telegram | `/vnbot soi FPT` |
| Hỏi đáp (người đồng hành) | `FPT có nên mua không?` · `/hoi ...` | `FPT có nên mua không?` · `hoi ...` | `/vnbot hoi FPT có nên mua không?` |
| Tất cả về một mã | `/xem FPT` | `xem FPT` | `/vnbot xem FPT` |
| Gõ gộp | `/ts mua FPT 100 56300` · `/stv quet` · `/bot lenh` | `ts mua FPT 100 56300` · `stv quet` | `/vnbot ts mua FPT 100 56300` |
| Giá realtime | `FPT` · `fpt hpg` (gõ mã, không cần `/`) | `FPT` · `fpt hpg` | `/vnbot FPT` |
| Giá nhiều phiên | `FPT 7d` · `fpt hpg 14d` | `FPT 7d` | `/vnbot FPT 7d` |
| Nến trong phiên | `GEX 1h` · `GEX 30m` · `GEX 1h 3d` | `GEX 1h` | `/vnbot GEX 1h` |
| Giá coin (OKX) | `alt btc` · `/alt btc` · `alt eth sol` | `alt btc` | `/vnbot alt btc` |
| Giá coin nhiều ngày | `alt btc 7d` · `/alt btc eth 14d` | `alt btc 7d` | `/vnbot alt btc 7d` |
| Phân tích đầy đủ | `/phantich FPT [YYYY-MM-DD]` (kèm file HTML) | `phantich FPT` (kèm link web) | `/vnbot phantich FPT` |
| Quyết định Quant | `/nhanh FPT` | `nhanh FPT` | `/vnbot nhanh FPT` |
| Soi nhanh, đột biến KL, cá mập | `/soi FPT` · `/dotbien` · `/camap FPT` | `soi FPT` · `dotbien` · `camap FPT` | `/vnbot soi FPT` · `/vnbot dotbien` |
| Top KL, GT, tăng/giảm, trần, sàn | `/top kl` · `/top gt` · `/top tang` · `/top tran` · `top trần` | `top kl` · `top tang` | `/vnbot top tran` |
| Radar sáng | `/radar` | `radar` | `/vnbot radar` |
| Định giá bot tự tính | `/dinhgia FPT` · `/dinhgia` · `/dg FPT` | `dinhgia FPT` · `dg FPT` | `/vnbot dinhgia FPT` |
| AI phản biện | `/phanbien FPT` | `phanbien FPT` | `/vnbot phanbien FPT` |
| Watchlist | `/theodoi FPT,HPG` | `theodoi FPT,HPG` | `/vnbot theodoi FPT,HPG` |
| Trạng thái, phiên bản | `/trangthai` · `/phienban` | `trangthai` · `phienban` | `/vnbot trangthai` |
| Bot giao dịch | `/danhmuc` `/lenh` `/chay` `/hieuchinh` `/khop` `/von` `/thuong` | `danhmuc`, `lenh`... | `/vnbot danhmuc`... |
| Vì sao chưa MUA | `/vikhongmua [FPT]` | `vikhongmua FPT` | `/vnbot vikhongmua` |
| Tài sản | `/ts` `/tsmua FPT 100 56300` `/tsdinhgia`... | `ts`, `tsmua FPT 100 56300`... | `/vnbot ts`... |
| Siêu tín hiệu, AI thẩm định | `/stv` `/stvquet` `/thamdinh`... | `stv`, `thamdinh`... | `/vnbot stv`... |
| Altcoin | `/alt status` (hoặc `/altcoin status`) | `alt status` | `/vnbot alt status` |
| Telegram id | `/id` | không có | không có |
| Ghép đôi Zoom | `/zoompair JID [tên]` · `/zoomxoa` · `/zoomstatus` | chỉ Telegram (bot trả "chỉ dùng được từ Telegram") | chỉ Telegram |

Ngoài hai dòng cuối, chỉ khác ở file: trên Zoom báo cáo HTML của `/phantich` và Excel của `/tsxuat` là link trang web (cần mật khẩu) thay cho file; nhập Excel (`/tsnhap` kèm file `.xlsx`) chỉ qua Telegram hoặc trang `/taisan`.

### Người đồng hành: hỏi đáp (v1.24.0)

Bot có hơn 40 lệnh; không cần nhớ. Trên Telegram hay Zoom, **nhắn tự nhiên** (`vnbot/hoidap.py`). Một tin không phải lệnh và không chỉ gồm mã (gõ mã vẫn là tra giá) đi qua ba bậc, bậc nào bắt được thì dừng:

1. **Lời thường nghĩa là lệnh** (`hoidap.route`, không AI): bot bỏ dấu, so với bảng từ (`soi`, `định giá`/`dg`, `cá mập`, `đột biến`, `radar`, `phân tích`, `phản biện`, `nhanh`, `xem`, `giá`, `theo dõi`, `lệnh`, `trạng thái`, `phiên bản`, `danh mục`/`tài sản`, `vì sao chưa mua`...) và chạy ngay lệnh tương ứng với phần còn lại làm tham số: `soi fpt` → `/soi FPT`, `Định giá FPT?` → `/dinhgia FPT`, `đột biến 200` → `/dotbien 200`, `danh mục của anh sao rồi?` → `/ts`, `vì sao chưa mua FPT` → `/vikhongmua FPT`. Mã kèm **từ hỏi thăm** (`FPT sao rồi?`, `fpt hpg hôm nay`, `VCB ra sao`) là `/xem`; mã kèm **từ hỏi giá** (`giá FPT bao nhiêu`, `FPT bao nhiêu`) là `/gia`. Mã chữ thường được nhận khi là mã đang theo dõi/đang giữ hoặc không phải từ thường (`mua cao bán thấp` không có mã nào).
2. **Câu hỏi ý kiến** → người đồng hành (1 lượt AI): có từ hỏi ý kiến (`có nên`, `nên`, `làm gì`, `vì sao`, `tại sao`, `đánh giá`, `nhận xét`, `rủi ro`, `giữ hay`, `có ổn`, `lo`...) hoặc không khớp bậc 1 - `FPT có nên mua không?`, `còn HPG thì sao?`, `hôm nay thị trường thế nào?`, `tôi đang lỗ VCB, nên làm gì?`, hoặc `/hoi câu hỏi`.
3. **Lệnh gõ sai** đứng một mình (`/dinhgai FPT`): bot gợi ý lệnh gần nhất (`Ý anh là /dinhgia FPT?`); không có lệnh nào gần thì trả bảng lệnh.

**`/xem MÃ`** (`hoidap.overview`) gộp **tất cả bot biết về một mã** lên một thẻ, không AI: giá khớp gần nhất, quyết định Quant Engine trong ngày, thẻ định giá của bot, vị thế trong Tài sản (số cổ phiếu, giá vốn, lãi/lỗ, tỷ trọng, cắt lỗ/mục tiêu hay *chưa có*, phần T+2 chưa về, tín hiệu Siêu tín hiệu), cảnh báo hôm nay về mã đó, rồi các lệnh đi sâu (`/soi`, `/dinhgia`, `/camap`, `/phanbien`) và gợi ý hỏi ý kiến. **Trả lời kéo theo thông tin liên quan**: tra giá, `/nhanh`, `/soi`, `/dinhgia MÃ` về một mã **đang giữ** trong Tài sản luôn kèm dòng vị thế (💼) và lối sang `/xem`. **Gõ gộp theo nhóm** (`telegram_bot.regroup`): `/ts mua FPT 100 56300` = `/tsmua FPT 100 56300`, `/ts kiemtra FPT` = `/tskiemtra FPT`, `/stv quet` = `/stvquet`, `/stv sang` = `/stvsang`, `/bot lenh` = `/lenh`, `/bot danhmuc` = `/danhmuc`; chữ đầu sau tiền tố không phải lệnh con thì giữ nguyên nghĩa cũ (`/stv FPT` vẫn là tín hiệu của FPT).

Khi câu hỏi tới người đồng hành, code gom số liệu trước, AI chỉ diễn đạt:

- **Phiên**: ngày giờ, pha phiên (ATO, đang khớp, nghỉ trưa, ATC, đã đóng cửa) hay lý do nghỉ (cuối tuần, nghỉ lễ) kèm phiên tới, VN-Index lúc đó;
- **từng mã được nhắc** (tối đa 3; chữ hoa `FPT`, hoặc chữ thường nếu là mã đang theo dõi/đang giữ, hoặc một từ 3 chữ không phải từ thường - mã không có trên sàn bị loại và nói rõ): giá khớp gần nhất, **quyết định Quant Engine** của ngày (`/nhanh`, vài giây, không gọi AI), **thẻ định giá** của bot, **vị thế trong Tài sản** (số cổ phiếu, giá vốn, lãi/lỗ, tỷ trọng, cắt lỗ/mục tiêu đã đặt hay *chưa có*, phần T+2 chưa về, tín hiệu Siêu tín hiệu nếu bật);
- **danh mục Tài sản** (tổng quan `/ts`) khi câu hỏi nói về danh mục/lỗ lãi/tiền mặt hoặc không nhắc mã nào;
- **cảnh báo bot đã gửi hôm nay** (trong phiên, giá đóng cửa) và watchlist.

Rồi **một lượt AI** qua chuỗi nhà cung cấp của các agent (9Router → Groq → OpenRouter → Grok, trong hạn mức ngày, `/trangthai`) với luật cứng: chỉ dùng số liệu được đưa, không bịa giá hay tin, không tự đặt mức giá mới (quyết định là của Quant Engine), nhắc luật T+2/biên độ/lô 100/phí thuế, kỷ luật trước lợi nhuận (cắt lỗ đã đặt, không bình quân giá xuống, không mua đuổi, một mã ≤ 30% tài sản), trả lời ngắn cho điện thoại, kết bằng **một việc cụ thể** anh làm tiếp và câu "tham khảo, không phải lệnh đặt". Bot nhớ **6 lượt hội thoại gần nhất trong 2 ngày** cho từng chat (`data/hoidap/`), nên `còn HPG thì sao?` nối tiếp câu trước; `/hoi quen` xoá.

Không có nhà cung cấp AI, hết hạn mức, hay mọi nhà cung cấp đang nghỉ: bot **vẫn trả lời bằng số liệu** đã gom (mở đầu 🤝 và nói rõ vì sao AI không nói), không bao giờ trả bảng lệnh thay cho câu trả lời. `HOIDAP=0` tắt (tin lạ trả bảng lệnh như trước; `/hoi` vẫn chạy). Trợ lý không bao giờ ghi gì vào sổ, nhật ký Tài sản hay cảnh báo; mọi lệnh ghi vẫn là `/tsmua`, `/tsban`, `/khop`... `/start` giờ là lời chào ngắn thay cho bảng lệnh (`/trogiup` vẫn đủ).

### Radar sáng (v1.23.0)

Mỗi ngày giao dịch lúc **09:30** (`RADAR_TIME`), bot quét **VN100 + watchlist** trên **nến ngày hôm trước** (tín hiệu chấm trên nến đã đóng; giá sáng nay chỉ là bối cảnh) rồi gửi một bản tin vào các chat báo cáo và Zoom. Lúc **11:30** (`RADAR_NOON_TIME`) gửi **bản tin trưa** (mục **Bản tin trưa** bên dưới). `/radar` gửi ngay (từ 11:30 tới 13:00 của ngày giao dịch là bản tin trưa). `RADAR=0` tắt. Bản tin không chạy được thì thử lại sau 10 phút, 3 lần; bản 09:30 bỏ qua sau 11:30, bản 11:30 bỏ qua sau 13:00.

```
Địch rũ tới chân thành. Chưa thấy tiền thật, ta chưa rút kiếm.
27/11/2026, 09:30 | VN-Index 1.629,68 (-3,42%) | PHR 27.250 (-0,73%), KL 49.200 cp

Radar quét VN100 + watchlist (103 mã) trên nến ngày 26/11: 1 mã đạt chuẩn (từ 70/100): PHR 80. Gần ngưỡng: DGC 60, VHC 50, GEX 50.

━━ PHR · 80/100 ━━
Chiến sự
Kỹ thuật: RSI(14) 27,2 quá bán, có phân kỳ dương. Giá nằm dưới EMA20 (29.070) khoảng 5,6%. Hỗ trợ 26.500, kháng cự 32.850 (30 phiên).
Lực cầu: nến phiên trước rút chân 73% với volume gấp 1,8 lần MA20, dấu hiệu bên mua chặn đà rơi (stopping volume).
So với thị trường: VN-Index mất 3,42% còn PHR chỉ mất 0,73%, tức PHR chịu đòn tốt hơn mặt bằng chung.

Tai mắt
<3 dòng AI viết từ số liệu quý mới nhất của VCI và tiêu đề tin 2 tuần, mỗi dòng có nguồn và ngày>
Tin mới liên quan:
• 25/11 Công bố thông tin (VCI): PHR: Giấy chứng nhận đăng ký doanh nghiệp thay đổi lần thứ 9
• 19/11 Chứng khoán Beta: PHR - Cập nhật KQKD Q3.2026: Doanh thu cao nhất từ năm 2022, biên lợi nhuận thu hẹp
• 15/11 CafeF: Cao su Phước Hòa (PHR) báo lãi tăng 64%, lợi nhuận từ hoạt động cốt lõi bất ngờ "lao dốc" 96%
Tín hiệu được chấm trên nến ngày 26/11. Hôm nay KL tới 09:30: 49.200 cp (4% MA20); khối ngoại phiên 26/11 bán ròng 15.200 cp.

Checklist papa
Mẫu hình + phân kỳ (A, B): ✓ ✓
Tin hỗ trợ (E): ✗
MA (G): ✗, giá đang dưới cả EMA20, chưa nói đến MA50 và MA100
Thanh khoản TB20 trên 5 tỷ (C): ✓ (12,3 tỷ)
Tổng thể: đây là điểm uốn kỹ thuật, chưa phải mã đủ chuẩn để mua theo checklist.

Quân lệnh hôm nay
PHR đóng cửa giữ trên 26.500 và volume từ 1,5x MA20 trở lên → mua thăm dò 5% NAV ở 27.050–27.300, stop 25.950, mục tiêu 29.050 (EMA20). R:R khoảng 1,6.
Thủng 26.500 → bỏ, vì nền bị phá.
VN-Index tiếp tục bị bán mạnh → án binh, không mua dù tín hiệu đẹp.
Không mua đuổi trong phiên. Không bình quân giá xuống dưới 25.950.
Lãi chủ yếu từ khoản khác, giá nằm dưới EMA20: đây là cú bật kỹ thuật, chưa phải đổi xu hướng. Chưa có xác nhận lúc ATC thì vào lệnh nghiêng về cờ bạc.
```

**Điểm 0-100**, mỗi điểm giải thích được: RSI(14) ≤ 30 là 20 điểm (≤ 35: 10); phân kỳ dương (đáy giá thấp hơn đáy 40 phiên trước mà RSI cao hơn) 20; nến rút chân (đóng cửa từ 60% biên độ trở lên) với volume ≥ 1,5× trung bình 20 phiên 20 (≥ 1,2×: 10); giảm ít hơn hoặc tăng nhiều hơn VN-Index phiên đó 10; giá trị khớp trung bình 20 phiên ≥ 5 tỷ 10; giá ≥ EMA20 10; giá ≥ MA50 10. Từ **70** mới được nêu tên (tối đa 5 mã); 3 mã gần ngưỡng chỉ ghi điểm. Hỗ trợ là đáy thấp nhất 30 phiên, kháng cự là đỉnh cao nhất 30 phiên.

**Tin** của mỗi mã là tiêu đề 14 ngày từ các nguồn bot đã có (công bố thông tin VCI, báo cáo CTCK và tin doanh nghiệp trên CafeF, Google News) cộng với **bài của chính các báo** CafeF, Vietstock, VnEconomy (hỏi Google News theo từng báo, chỉ giữ bài nêu mã). Tối đa 5 bài nêu mã, mới nhất trước, in dưới khối Tai mắt kèm nguồn và ngày để đối chiếu; AI chỉ được trích từ danh sách này.

**Tai mắt** có hai mức. Mức 2: với mỗi mã đạt chuẩn, bot gửi số liệu quý mới nhất của VCI (doanh thu, biên gộp, lợi nhuận hoạt động kinh doanh, thu nhập khác, LNST và so cùng kỳ) cùng các tiêu đề tin trên cho AI qua chuỗi 9Router → Groq → OpenRouter, một lượt một mã, nhận 3 dòng có nguồn, kèm tin có ủng hộ mua ngay không (mục E) và lãi có phải khoản một lần không. Mức 1, khi AI không trả lời hoặc trả lời sai định dạng: in chính số liệu ấy, tự đánh dấu "lãi chủ yếu không từ kinh doanh cốt lõi" khi thu nhập khác từ 50% LNST, và mục E ghi "chưa chấm". Ngân hàng, bảo hiểm không có dòng doanh thu nên chỉ nói "chưa đọc được".

**Checklist papa**: A nến rút chân, B phân kỳ, C thanh khoản, E tin hỗ trợ (AI), G giá trên cả EMA20 và MA50. **Quân lệnh** là luật: mua thăm dò 5% NAV ở 2-3% trên hỗ trợ, chỉ khi đóng cửa giữ hỗ trợ và volume ≥ 1,5× MA20; stop 2% dưới hỗ trợ; mục tiêu EMA20 (kháng cự nếu EMA20 thấp hơn vùng mua); R:R từ các mức đó, giá theo bước giá của sàn. Ngày GDKHQ trong 45 ngày (sự kiện VCI) được nêu kèm số chia để không đọc nhầm phần giá giảm.

Bot giao dịch và Quant Engine không đọc bản tin này.

### Bản tin trưa (v1.28.0, không gọi AI)

Lúc **11:30** của ngày giao dịch (`RADAR_NOON_TIME`, kết thúc phiên sáng) bot gửi bản tin chiến sự của phiên sáng vào các chat báo cáo và Zoom, thay cho bản radar thứ hai. Toàn bộ là số liệu và luật trong code, không gọi AI; mã radar 09:30 có được nhờ quét lại trên cùng nến ngày hôm trước nên trùng danh sách của bản 09:30. `/radar` từ 11:30 tới 13:00 gửi ngay bản này. Không đọc được VN-Index thì thử lại sau 10 phút (3 lần, bỏ qua sau 13:00); nguồn khác lỗi chỉ làm mất dòng của nguồn đó. Mẫu chạy thật ngày 03/12/2026:

```
Thứ Năm 03/12 12h26 | Phiên sáng: VN-Index 1.644,92 (-24,82 điểm, -1,49%), VN30 1.753,25 (-1,08%), HNX 225,46 (+0,04%), VN30F1M 1.749,7 (-0,98%)

⚔️ Thành ngoài đã vỡ, lui về giữ ải 1.630

Chiến sự
VN-Index mở cửa 1.660,89, bị bán ngay từ đầu phiên, thủng 1.660 rồi 1.640, chạm đáy 1.634,41 lúc 10:03, chốt phiên sáng 1.644,92 (hồi 10,51 điểm từ đáy). VIC và VHM lấy đi 17,8 điểm (VIC -12,2, VHM -5,6; ước theo vốn hoá). Toàn thị trường 159 mã tăng, 377 mã giảm (12 trần, 18 sàn). Khối ngoại bán ròng 637,5 tỷ (rổ VN30 bán ròng 541,2 tỷ), riêng VIC 275,6 tỷ và VHM 231,1 tỷ; chiều ngược lại mua ròng nhiều nhất HPG 32,8 tỷ. HNX đứng yên (+0,04%), lực bán dồn cả vào HOSE. VN30F1M mở 1.766,7, đáy 1.747,3 lúc 10:32, chốt sáng 1.749,7, thấp hơn VN30 3,5 điểm.

Đối chiếu quân báo
• Vietstock 10:15: CPI tháng 11/2026 giảm 1.41%, lạm phát cơ bản giảm 0.11% so với tháng trước
Hàng mua phiên 01/12 về tài khoản chiều nay (T+2); phiên đó VN-Index +1,42%, KL 592 triệu cp.
Bối cảnh downtrend giữ nguyên: RSI(14) 36,29, chỉ số dưới SMA20 1.699,83 (SMA50 1.724,96; tính cả giá phiên sáng). Cách ngưỡng 1.629,68 chỉ 0,9%: sát mép vực thì đừng cầu may.

Quân lệnh phiên chiều
- Cổ phiếu radar 09:30 (ACB): chờ ATC xác nhận, không mua đuổi trong phiên.
  - ACB 20.050 (-1,47%): còn trên hỗ trợ 19.350; chỉ mua thăm dò khi đóng cửa giữ trên đó với KL từ 1,5x MA20 (sáng nay 28% MA20).
- VN30F1M 1.749,7:
  - Hồi về 1.755,1–1.758,1 (đỉnh hồi 11:04) rồi bị đạp → Short 1.756,1, stop 1.766,1, target 1.736,1, R:R 2.
  - Về 1.744,5 (đáy 01/12) rồi rút chân rõ → Long 1.746,5, stop 1.736,5, target 1.766,5, R:R 2.
  - Mỗi lệnh rủi ro ≤0,3% NAV, đóng trước 14h10.
- Ngưỡng sinh tử: 1.629,68 (đáy 26/11). Giữ → hồi về 1.648. Thủng → rút quân, án binh.

Miễn trừ trách nhiệm: Thông tin mang tính tham khảo, không phải khuyến nghị mua/bán. Người xem tự chịu trách nhiệm cho quyết định của mình.
```

**Dòng đầu**: VN-Index (điểm và % so với tham chiếu), VN30, HNX, VN30F1M (% so với giá đóng cửa phiên trước của hợp đồng) lúc bot gửi. **Câu tiêu đề** theo % của VN-Index và ngưỡng sinh tử: thủng ngưỡng là "ải đã vỡ"; giảm từ 1% "thành ngoài đã vỡ"; giảm 0,3-1% "địch ép sát thành"; trong ±0,3% "giằng co"; tăng 0,3-1% "nhích lên"; tăng từ 1% "phá vây".

**Chiến sự**: đường đi của VN-Index từ nến 1 phút (DNSE, VCI khi DNSE lỗi): mở cửa, các mốc tròn 10 điểm bị thủng hay được vượt, đáy/đỉnh và giờ, giá chốt và nhịp hồi; hai mã kéo/đè chỉ số nhiều nhất (từ 2 điểm, chia số điểm của VN-Index theo phần vốn hoá thay đổi của từng mã HOSE: (giá − tham chiếu) × số cổ phiếu niêm yết, là ước tính); số mã tăng/giảm/trần/sàn; khối ngoại mua/bán ròng theo giá trị trên bảng giá VCI (toàn thị trường, rổ VN30, mã lớn từ 10 tỷ); HNX đứng yên hay đi ngược khi VN-Index biến động từ 0,8%; VN30F1M và chênh lệch với VN30.

**Đối chiếu quân báo**: 2 tin vĩ mô mới nhất của sáng nay (RSS Vĩ mô của Vietstock); hàng mua hai phiên trước về tài khoản chiều nay (T+2) và phiên đó VN-Index ra sao; xu hướng từ RSI(14), SMA20, SMA50 tính cả giá phiên sáng (downtrend: dưới SMA20 và SMA20 dưới SMA50; uptrend ngược lại; còn lại đi ngang), kèm cảnh báo khi chỉ số cách ngưỡng sinh tử dưới 1,5%.

**Quân lệnh phiên chiều**: mã radar 09:30 (từ 70 điểm) theo đúng luật của radar: VN-Index giảm từ 1,5% thì hoãn hết; mã thủng hỗ trợ thì bỏ; còn lại chờ ATC, chỉ mua thăm dò khi đóng cửa giữ hỗ trợ với KL từ 1,5× MA20 (kèm KL sáng nay so MA20). Hai kịch bản **VN30F1M** ở các mức gần nhất cách giá từ 5 điểm (đỉnh/đáy của giờ cuối phiên sáng, đỉnh/đáy sáng, đóng cửa và đỉnh/đáy 5 phiên trước): Short 2 điểm dưới kháng cự, Long 2 điểm trên hỗ trợ, stop 10 điểm, mục tiêu 20 điểm (R:R 2), rủi ro ≤0,3% NAV mỗi lệnh, đóng trước 14h10. Đây là luật cố định, không phải dự báo. **Ngưỡng sinh tử** là đáy thấp nhất 30 phiên trước (như hỗ trợ của radar); phiên sáng thủng nó, hoặc nó cách giá quá 3%, thì dùng đáy sáng nay. Giữ ngưỡng thì mốc hồi là giữa biên độ sáng (hoặc đỉnh sáng khi giá đã ở nửa trên).

Bot giao dịch và Quant Engine không đọc bản tin này.

### Top khối lượng, giá trị, tăng/giảm, trần, sàn (v1.26.0, không gọi AI)

Sáu danh sách của toàn thị trường (HOSE, HNX, UPCoM; chỉ cổ phiếu, không ETF hay chứng quyền), cùng trên Telegram và Zoom, đọc từ **bảng giá VCI** của mọi mã niêm yết (khoảng 1.500 mã, 4 yêu cầu, 1-2 giây; lần đầu sau khởi động thêm vài giây tải danh sách niêm yết, giữ một ngày):

| Gõ | Danh sách |
|---|---|
| `/top` · `/top kl` · `/topkl` · `top khối lượng` | 20 mã khớp nhiều cổ phiếu nhất của phiên: giá, % so với tham chiếu, khối lượng, giá trị khớp, tên công ty; dòng cuối đếm số mã tăng, giảm, trần, sàn |
| `/top gt` · `/topgt` · `top giá trị` (v1.27.0) | 20 mã khớp nhiều tiền nhất (giá trị khớp của bảng giá) |
| `/top tang` · `/toptang` · `top tăng` (v1.27.0) | 20 mã tăng mạnh nhất theo % so với tham chiếu, chỉ mã khớp từ **1 tỷ đồng** (một mã UPCoM khớp 100 cổ phiếu ở giá trần không lên đầu danh sách) |
| `/top giam` · `/topgiam` · `top giảm` (v1.27.0) | 20 mã giảm mạnh nhất, cùng điều kiện 1 tỷ |
| `/top tran` · `/toptran` · `top trần` · `top tăng trần` | Mọi mã đang ở **giá trần** 🟣, khớp nhiều nhất trước, kèm **dư mua** (lệnh mua chờ ở giá trần); đếm theo sàn |
| `/top san` · `/topsan` · `top sàn` · `top giảm sàn` | Mọi mã đang ở **giá sàn** 🔵, kèm **dư bán** (lệnh bán chờ ở giá sàn) |

- Thêm sàn giao dịch để thu hẹp (`/top kl hose`, `/top tang upcom`, `top trần upcom`, `top sàn HNX`) và một số để đổi độ dài (`/top kl 30`, tối đa 40; danh sách trần/sàn quá dài thì các mã còn lại ghi một dòng). `top kl sàn HOSE` hiểu "sàn" là sàn giao dịch; `top sàn HOSE` là các mã giá sàn trên HOSE.
- Trong giờ giao dịch là phiên đang chạy (ghi giờ và pha phiên); ngoài giờ là phiên cuối của bảng giá, ghi ngày. Bảng giá chưa có khớp lệnh (sáng sớm khi bảng giá đã sang phiên mới) hoặc không trả lời thì bot dùng phiên gần nhất VNDirect đã đăng và nói rõ.
- `top tăng trần` là danh sách mã trần, `top tăng` là danh sách tăng mạnh; `top giảm sàn` là mã sàn, `top giảm` là giảm mạnh.
- Chỉ mã đã khớp trong phiên được tính. Một danh sách vừa tải được dùng lại 20 giây trong phiên (60 giây ngoài giờ), nên `/top kl` rồi `/top tran` không tải lại.
- `TOP` cũng là một mã trên UPCoM: gõ `TOP` hoặc `giá TOP` (không có `/`) vẫn là giá mã đó; `/top hpg`, `/top 7d` vẫn là tra giá như trước. Trên Zoom, nơi mọi tin đều có `/`, gõ `giá TOP` để xem giá mã TOP.

**Tin giá khi gõ mã** (`GEE`, `fpt hpg`) dùng thêm bảng giá VCI (một yêu cầu cho mọi mã trong tin, chạy song song với DNSE):

```
💹 Giá realtime lúc 10:50 03/12 (đang khớp lệnh)
🔴 GEE: 59.000 -1.500 (-2,48%)
   CTCP Điện lực Gelex · HOSE
   TC 60.500 · Trần 64.700 · Sàn 56.300
   Mở 60.500 · Cao 60.800 · Thấp 58.600 · KL 360.700 · GT 21,39 tỷ
```

Tên công ty viết gọn như bảng giá (`CTCP`, `NH TMCP`, `TCT`), kèm sàn. Mã đang ở giá trần là 🟣 kèm chữ "trần", giá sàn 🔵 "sàn". Khi biểu đồ DNSE chưa có nến hôm nay, mở/cao/thấp/KL lấy từ bảng giá; trong phiên mà DNSE chưa có gì của hôm nay thì giá khớp của bảng giá; DNSE không trả lời thì giá của bảng giá. Bảng giá lỗi thì tin như trước, tên công ty từ danh sách niêm yết đã lưu. Chỉ số (VNINDEX...) không có trên bảng giá này nên không đổi.

**Chỉ số trong phiên** (v1.27.0): khi biểu đồ ngày của DNSE chưa có nến hôm nay (sáng 03/12/2026 VNINDEX còn hiện giá đóng cửa hôm trước, ghi `phiên 02/12`), bot dựng nến hôm nay từ nến 1 phút: giá, mở/cao/thấp, khối lượng của phiên đang chạy, so với đóng cửa phiên trước. Cả `VNINDEX 3d` cũng có phiên hôm nay. Nến phút lỗi thì như trước.

### Nến trong phiên: GEX 1h, GEX 30m (v1.27.0, không gọi AI)

Gõ mã kèm khung nến, cùng trên Telegram và Zoom: `GEX 1h`, `GEX 30m`, `gex 15p`, `gex 30 phút`, `fpt hpg 15m`, `VNINDEX 1h`. Khung có sẵn: 5m, 10m, 15m, 30m, 1h (`h`, `g`, `giờ`, `tiếng` là giờ; `m`, `p`, `ph`, `phút` là phút). Chữ `m` là phút chỉ với `5m`, `10m`, `15m`, `30m`, `60m`; số khác (`1m`, `3m`, `6m`) vẫn là số tháng của **giá nhiều phiên** như trước (`VNINDEX 1m` = 22 phiên). Thêm số phiên để xem nhiều ngày: `GEX 1h 3d` (tối đa 5 phiên).

```
🕐 Nến 1h · lúc 11:25 03/12 (đang khớp lệnh)

🔴 GEX: 18.700 -350 (-1,84%)
   CTCP Tập đoàn Gelex · HOSE
   TC 19.050 · Cao 19.100 (09:00) · Thấp 18.600 (10:00) · KL 3,79 triệu
   11:00  18.700 🟡 0,00% · Cao 18.800 · Thấp 18.650 · KL 503.500 (đang chạy)
   10:00  18.700 🔴 -0,27% · Cao 18.900 · Thấp 18.600 · KL 1,85 triệu
   09:00  18.750 🔴 -1,57% · Cao 19.100 · Thấp 18.750 · KL 1,43 triệu
```

- Nến xếp theo giờ đồng hồ: nến 1h là 09:00, 10:00, 11:00 (tới 11:30), 13:00, 14:00; nến đầu phiên gồm khớp ATO (09:15), nến cuối gồm khớp ATC (14:45). Mới nhất trước; nến còn đang khớp ghi `(đang chạy)` (giờ nghỉ trưa và sau ATC thì không).
- % mỗi nến so với giá đóng của nến trước; nến đầu phiên so với tham chiếu (bảng giá VCI, đúng cả ngày GDKHQ). Dòng đầu: giá, +/- và % cả phiên, tên công ty, trần 🟣 / sàn 🔵 như tin giá; dòng sau: tham chiếu, cao/thấp của phiên kèm giờ, tổng khối lượng.
- Nhiều phiên (`GEX 1h 3d`): mỗi phiên một dòng `📆 dd/mm` (giá đóng, % so với phiên trước, KL) rồi các nến của phiên đó. Một tin hiện tối đa 60 nến (chia đều cho các mã), còn lại ghi số nến cũ hơn. Phiên trước hôm nay so với giá đóng cửa phiên trước nó theo nến phút (ngày GDKHQ cũ không được điều chỉnh).
- Ngoài giờ là phiên gần nhất, ghi ngày. Nguồn: nến 1 phút của DNSE (một yêu cầu), DNSE lỗi thì của VCI. Nến 2h, 4h chưa hỗ trợ: bot nhắc các khung có.

### Đột biến khối lượng, soi nhanh, cá mập (v1.20.0, không gọi AI)

Ba lệnh đọc số liệu công khai (VNDirect, DNSE, VCI) và trả lời trong vài giây, cùng trên Telegram và Zoom. Chúng là **thông tin**: quyết định MUA/BÁN của bot vẫn do Quant Engine chốt (`/nhanh`).

**`/dotbien`** (hoặc `/dotbien 200` để đổi ngưỡng, 110-1000%):

```
🚀 DANH SÁCH ĐỘT BIẾN KHỐI LƯỢNG (26/11/2026)
(Tiêu chuẩn VolRelative >= 150% MA20 phiên)
━━━━━━━━━━━━━━━━━━━━━━
🔥 Các mã nổi bật: THD, HHP, TAL, KLB, VPX, LDG, CRE, HBC, PTB, VCP, HUT, …
(79 mã trong 272 mã có thanh khoản TB20 từ 1 tỷ/phiên; khối lượng khớp lệnh, không gồm thoả thuận)
━━━━━━━━━━━━━━━━━━━━━━
Chi tiết (KL phiên / TB20 · thay đổi giá):
• THD 2.269%: 335 nghìn / 15 nghìn · +9,92%
• HHP 1.013%: 14,80 triệu / 1,46 triệu · -6,92%
…
```

- Khối lượng của phiên so với **trung bình khối lượng khớp của 20 phiên trước** (không tính phiên đang xét, không tính thoả thuận), mọi mã HOSE/HNX/UPCoM; chỉ liệt kê mã có giá trị khớp trung bình từ 1 tỷ/phiên để bỏ mã gần như không giao dịch. Mã xếp theo tỷ lệ, dòng đầu tối đa 40 mã, chi tiết 15 mã.
- Sau 15:15 là danh sách chốt của phiên (VNDirect đăng ~15:11). Trong phiên (9:15-15:15) là khối lượng khớp tới lúc đó so với trung bình cả phiên, ghi "tạm tính" (cần bảng giá VCI cho khối lượng; không có thì bot nói danh sách có sau 15:15).
- Dữ liệu là lịch sử giá toàn thị trường bot đã lưu cho `/stvthitruong` (`data/external/market_closes.json`, một yêu cầu VNDirect mỗi phiên), nay lưu thêm khối lượng. Bot tự tải sau 15:30 mỗi ngày giao dịch; lần đầu `/dotbien` tải phần còn thiếu trong 60 giây (21 phiên, khoảng 1-2 giây mỗi phiên) rồi trả lời, thiếu nữa thì tải tiếp ở nền và báo "hỏi lại sau ít phút".

**`/soi FPT`** (gõ tắt `/ptn`, hay `/phantichnhanh`): thẻ một mã, bố cục cố định:

```
📊 PHÂN TÍCH NHANH: FPT · phiên 26/11
━━━━━━━━━━━━━━━━━━━━━━
🔴 Giá khớp: 44.500 (-3,37% | -1.550)
• Tham chiếu: 46.050 | Trần: 49.250 | Sàn: 42.850
• Khối lượng khớp: 13.993.100 CP (121,4% so với MA20)
• Khối ngoại: Mua 3.041.259 | Bán 2.724.576 (Ròng: +316.683 CP)
• Giá trị trung bình 20 phiên: 572,3 tỷ
• Khối lượng trung bình 20 phiên: 11.523.230 CP
• Định giá P/B hiện tại: 1,96 (sổ sách Q3/2026, giá 44.500)
• Điểm RS: 19 (xếp hạng tiêu cực, hạn chế tham gia; 1-99 so với toàn thị trường, 6 tháng, quý gần nhất tính gấp đôi)
━━━━━━━━━━━━━━━━━━━━━━
SEPA bắt buộc:
• Lợi nhuận sau thuế quý hiện tại so với quý cùng kỳ năm trước: -5,94% (Q3/2026 so với Q3/2025) ❌
• Lợi nhuận sau thuế quý hiện tại so với quý trước: +6,18% (Q3/2026 so với Q2/2026) ✅
• Tiền và tương đương tiền cuối kỳ năm gần nhất: 10.522,1 tỷ đồng (năm 2025)
• Lợi nhuận sau thuế năm gần nhất so với năm trước đó: +19,15% (năm 2025 so với 2024) ✅
• Tăng trưởng lợi nhuận sau thuế 5 quý gần nhất so với cùng kỳ: Chưa ổn định (2/5 quý dương, cần từ 3/5) ❌
• Xu hướng kỹ thuật:
  - Giá ≥ MA50: ❌ Không đạt (Giá: 44.500 | MA50: 54.811)
  - Giá ≥ MA150: ❌ Không đạt (Giá: 44.500 | MA150: 60.504)
  - Giá ≥ MA200: ❌ Không đạt (Giá: 44.500 | MA200: 63.414)

Bổ sung: Tiêu chí CANSLIM: ❌ Không Đạt (đạt khi thoả mãn tất cả tiêu chí bên trên)
━━━━━━━━━━━━━━━━━━━━━━
🦈 Dòng tiền cá mập phiên 26/11 (lệnh khớp chủ động, DNSE):
• Cá mập (≥ 1 tỷ/lệnh): mua 19,3 tỷ · bán 77,2 tỷ → ròng −57,9 tỷ (51 lệnh)
…
🔴 Dòng tiền lớn BÁN ròng chủ động 145,3 tỷ (41% giá trị lệnh lớn, lệnh lớn chiếm 56% phiên): xác nhận nhịp giảm của phiên.
━━━━━━━━━━━━━━━━━━━━━━
Nhận định nhanh: FPT đang ở mức 44.500, giảm 3,37%, nằm dưới MA20 tại 48.340 và đã thủng hỗ trợ MA50 quanh 54.811. RSI 26 ở vùng quá bán; MACD còn bearish nhẹ. …

Nếu đang giữ, … Mua mới thì …
```

- **Phiên:** sau giờ đóng cửa là số chốt của VNDirect (giá, tham chiếu, trần, sàn, khối lượng khớp, giá trị). Trong phiên là giá khớp gần nhất của DNSE (như gõ mã), khối lượng tới lúc đó, tham chiếu là giá đóng cửa phiên trước, trần/sàn tính theo biên độ sàn; tiêu đề ghi "realtime lúc HH:MM". Trước 9:00 hay ngày nghỉ: phiên gần nhất.
- **MA20 khối lượng** là trung bình 20 phiên **trước** phiên đang xét; giá trị và khối lượng trung bình cũng vậy. **Khối ngoại** theo cổ phiếu, phiên đang xét (VNDirect; chưa đăng thì ghi phiên gần nhất có số).
- **P/B** = giá đang xem × số cổ phiếu / vốn chủ công ty mẹ của quý mới nhất đã công bố (cùng sổ sách với `/dinhgia`), nên khác số của VCI tính theo giá ngày VCI cập nhật.
- **Điểm RS** 1-99: thứ hạng phần trăm của mã trong toàn bộ mã có đủ 6 tháng giao dịch, theo 2 × (% thay đổi 63 phiên gần nhất) + (% thay đổi 63 phiên trước đó), kiểu xếp hạng RS của IBD rút gọn còn 6 tháng (lịch sử bot lưu 130 phiên). ≥ 80 mạnh (nhóm dẫn dắt), 60-79 khá, 40-59 trung bình, 20-39 yếu, dưới 20 tiêu cực. Lịch sử chưa đủ 127 phiên thì dòng này ghi tiến độ tải và bot tải tiếp ở nền (lần đầu khoảng 4-5 phút).
- **SEPA bắt buộc** (Minervini) từ báo cáo đã công bố tới hôm nay (VCI): LNST quý so cùng kỳ năm trước và so quý trước (lỗ cùng kỳ thì tính theo giá trị tuyệt đối), tiền và tương đương tiền cuối năm gần nhất (ngân hàng: tiền mặt), LNST năm so năm trước, số quý tăng so cùng kỳ trong 5 quý gần nhất (đạt từ 3/5), giá so MA50/MA150/MA200 (nến DNSE đã điều chỉnh, giá đang xem là nến cuối). **CANSLIM** ghi Đạt chỉ khi mọi tiêu chí tăng trưởng và cả ba MA đều đạt; thiếu số nào thì ghi "chưa đủ số".
- **Nhận định nhanh** là văn bản ghép từ số: vị trí so MA20/MA50 (bốn trạng thái: trên cả hai, dưới cả hai, điều chỉnh còn giữ MA50, hồi qua MA20 còn dưới MA50), RSI 14 (quá bán < 30, quá mua > 70), MACD (histogram, vừa cắt), Bollinger (thắt hẹp, BB%), khối lượng so MA20 (đột biến ≥ 1,5 lần, cạn ≤ 0,7), biên độ 5 phiên, rồi hai đoạn "Nếu đang giữ" và "Mua mới" theo trạng thái. Không phải khuyến nghị.

**`/camap FPT`:** dòng tiền cá mập của phiên (trong phiên: tới lúc hỏi), từ **mọi tick khớp lệnh** của DNSE (giá, khối lượng, bên chủ động: mua, bán, hay ATO/ATC không có bên). Tick cùng mili-giây, cùng giá, cùng chiều gộp thành một lệnh; lệnh chia theo giá trị: **cá mập** ≥ 1 tỷ, **sói** 200 triệu – 1 tỷ, **cừu** dưới 200 triệu. "Dòng tiền lớn" = cá mập + sói; mua ròng hay bán ròng chủ động từ 20% giá trị lệnh lớn (và lệnh lớn từ 5% giá trị phiên) mới gọi là nghiêng một bên, kèm "xác nhận nhịp tăng/giảm" khi cùng chiều với giá, "NGƯỢC với giá" khi không. Đây là sổ lệnh công khai: thấy tiền lớn mua hay bán, không biết là quỹ hay cá nhân, không thấy thoả thuận; một lệnh lớn bị chia nhỏ hiện thành nhiều lệnh cừu.

### Tài sản (danh mục tiền thật của anh)

Sổ riêng cho tiền thật của anh, **không lẫn với các tài khoản ảo của bot hay sổ ảo so sánh Siêu tín hiệu**. Bot không bao giờ đặt lệnh hay đề xuất mua cho sổ này: anh tự mua bán trên app công ty chứng khoán rồi ghi lại. Dữ liệu nằm trong `data/taisan/`:

- `journal.jsonl`: nhật ký chỉ ghi thêm (mua, bán, cổ phiếu thưởng, nạp, rút, cổ tức tiền, điều chỉnh tiền). Ghi sai thì huỷ: bot ghi thêm một dòng huỷ, không sửa dòng cũ. Danh mục luôn được tính lại từ nhật ký (giá vốn bình quân, T+2 theo lịch giao dịch có ngày lễ: mua phiên T bán được từ chiều T+2; cổ phiếu thưởng bán được ngay). Bot từ chối dòng không thể xảy ra (bán quá số đang có hoặc cổ phiếu chưa về, ngày tương lai, mua/bán ngày nghỉ). Tiền mặt âm chỉ cảnh báo, không chặn.
- `state.json`: cắt lỗ/mục tiêu, ngưỡng tỷ trọng, các cảnh báo đã gửi và kết quả của chúng. `prices.json`: giá đóng cửa gốc (chưa điều chỉnh quyền) cho biểu đồ. `pending.json`: quyền chờ về.
- **Giá theo đúng giá anh nhập:** phí mua anh tự cộng vào giá mua; giá bán ghi đúng giá khớp; bot không tự trừ phí hay thuế ở đâu cả. Phí, thuế, lãi ký quỹ chưa ghi thì khớp một lần bằng `/tstien SỐ_DƯ_THẬT` (một dòng điều chỉnh, tính vào lãi/lỗ, không vào vốn gốc).

| Lệnh (Telegram và Zoom) | Việc |
|---|---|
| `/ts` | Tổng quan: tổng tài sản, tiền mặt, giá trị cổ phiếu, quyền chờ về, lãi/lỗ, từng mã |
| `/tsmua FPT 20 73891 [YYYY-MM-DD] [ghi chú]` | Đã mua (giá đã gồm phí). Bot báo ngày bán được (T+2) và lấy cắt lỗ/mục tiêu của Siêu tín hiệu nếu anh chưa đặt |
| `/tsban FPT 20 75000 [YYYY-MM-DD]` | Đã bán: lãi/lỗ theo giá vốn bình quân |
| `/tsthuong FPT 15` · `/tscotuc FPT 2000 [số cp]` | Cổ phiếu thưởng đã về · cổ tức tiền đã về (đồng/cp; số cp mặc định lấy từ quyền chờ về hoặc số đang giữ) |
| `/tsnap 50000000` · `/tsrut 10000000` | Nạp, rút tiền (thay đổi vốn gốc) |
| `/tstien 1268895` | Đặt tiền mặt bằng số dư thật trên app CTCK (một dòng điều chỉnh) |
| `/tscatlo FPT 52000 [60000]` · `/tscatlo FPT xoa` | Mức cắt lỗ [và mục tiêu] của anh · xoá. Hạ mức cắt lỗ thì bot ghi lại và chấm sau 5/10/20 phiên (không bao giờ hạ im lặng) |
| `/tskiemtra FPT [GIÁ] [KL] [CẮTLỖ]` | **Kiểm tra trước khi mua**: lệnh có nằm trong ngân sách rủi ro không (2% tài sản một lệnh, mọi cắt lỗ cộng lại ≤ 6%, một mã ≤ 30%); ⛔ bình quân giá xuống, mua khi trang BÁN, chưa có cắt lỗ; ⚠️ mua đuổi > 5% giá tín hiệu, cắt lỗ xa hơn 16,4% (lệnh lỗ nặng nhất của quy tắc). Bot không khuyên mua, chỉ tính |
| `/tsgiu FPT 52000 lý do ít nhất ba từ` | Giữ một mã dù bot báo ⛔/🔴: bắt buộc có cắt lỗ dưới giá hiện tại và lý do; bot ghi lại, báo ⛔ khi thủng mức đó, chấm sau 5/10/20 phiên |
| `/tssan 60000000 [lý do]` · `/tssan` | Sàn tài sản để bot nhắc khi tài sản 15:30 xuống dưới (mặc định 60% vốn gốc); chỉ nhắc một lần mỗi đợt, không khoá lệnh · xem |
| `/tsmuctieu 2026-12-24` · `/tsmuctieu xoa` · `/tsmuctieu` | Mốc hoàn vốn anh đặt; bot đặt số đo cạnh mốc (không dự báo) ở báo cáo thứ Sáu, bản tin sáng thứ Hai, trang web · về mặc định · xem |
| `/tsnhatky [n]` · `/tshuy [số]` | Nhật ký (20 dòng) · huỷ dòng cuối hoặc dòng số đó |
| `/tsbaocao` | Báo cáo ngay (như bản 15:30) |
| `/tsnguong 25 40` | Ngưỡng tỷ trọng một mã: theo dõi, nguy hiểm (%) |
| `/tsdinhgia CTG 27904 30164 33309 [eab 26039] [han 30/10/2026] [nguon ...]` · `/tsdinhgia CTG xoa` · `/tsdinhgia` | **Thẻ định giá anh nhập, tuỳ chọn** (bot đã tự tính thẻ cho watchlist và mã đang giữ, `/dinhgia`, và tự báo vùng; thẻ anh nhập **thay** thẻ của bot cho mã đó. Bear Base Bull, mã nào cũng được, không cần đang giữ): giá theo đồng, `30164`, `30.164` hay `30,164` đều là 30.164 đ (dấu chấm/phẩy chỉ ngăn hàng nghìn; `30,1` bị từ chối), cần Bear < Base < Bull, eab < Base, hạn dùng không ở quá khứ, tối đa 30 thẻ. Bot báo trong phiên khi giá vào vùng Rẻ (≤ Base) hoặc Đắt (≥ Bull) theo thẻ này thay thẻ của bot; hết hạn hoặc qua ngày GDKHQ thì báo một lần rồi quay về thẻ của bot (`/tsdinhgia MÃ xoa` cũng vậy). Chỉ để tham khảo: không đổi cắt lỗ, mục tiêu hay quyết định của bot · xoá · xem các thẻ (giá, vùng, MOS, hạn) |
| `/tsxuat` | File Excel (Telegram); Zoom trả về đường link tải trên web (cần mật khẩu web) |
| `/tsnhap` | Gửi file `.xlsx` vào bot Telegram kèm chú thích `/tsnhap`: bot cho xem trước và đối chiếu; ghi bằng `/tsnhap xacnhan` (sổ trống) hoặc `/tsnhap thaythe` (thay toàn bộ, sổ cũ lưu bản sao); bỏ: `/tsnhap huy` |

**Tab DANH MỤC (`/taisan`, cần mật khẩu web)**, bố cục như trang Danh mục của app cũ, từ trên xuống:
- **Lời chào** và biến động phiên gần nhất (không tính nạp/rút), số phiên tăng/giảm liên tiếp, số việc cần làm.
- **Cảnh báo tỷ trọng**: mã vượt ngưỡng, bấm × để ẩn trong phiên; nút xuất **XLSX** và **CSV**.
- **Tổng tài sản**: lãi/lỗ so với vốn gốc, các ô tiền mặt, giá trị thị trường, lãi/lỗ đã chốt và đang mở, cổ tức, quyền chờ về, **Rủi ro đang mở** (mọi cắt lỗ chạm thì mất bao nhiêu, % tài sản so với trần 6%, mã chưa có cắt lỗ), VN-Index.
- **Mục tiêu hoàn vốn**: số học trên số đo (cần bao nhiêu %, VNINDEX phải lên đâu, quy tắc đo được cho bao nhiêu mỗi lệnh), đặt mốc ngay trên thẻ. Không dự báo.
- **Việc cần làm phiên tới** (chỉ hiện khi có): các việc treo ⏳ (⛔/🔴 chưa xử lý, số phiên treo, cái giá của chần chừ), ❗ mã thiếu cắt lỗ, 🎯, ⚠️.
- **Thước kỷ luật**: tài sản thực và nếu bán đúng ⛔/🔴, cảnh báo xử lý trong 1 phiên, lệnh mua theo/ngoài quy tắc, bảng kết quả theo nhóm (giá 10 phiên sau). Tính ở báo cáo 15:30, đo bằng code.
- **Tỷ trọng vị thế** và **Tối ưu danh mục**: điểm đa dạng hoá, biến động năm, các thẻ Tỷ trọng (vạch cân bằng rủi ro), Ngành, Tương quan.
- **Hiệu suất danh mục**: 7N/1T/3T/6T/1N/Tất cả; bật **So sánh VN-Index** để xem % theo đơn vị quỹ, tắt để xem tổng tài sản và vốn gốc theo đồng; chạm, di chuột hoặc dùng phím mũi tên để xem từng ngày.
- **Mã đang nắm giữ**, mỗi mã một thẻ: tên công ty, số lô và số lượng, biểu đồ giá 3 tháng, giá hiện tại và thay đổi so với phiên trước, PnL, vốn trung bình, cắt lỗ/mục tiêu, **nếu chạm cắt lỗ mất bao nhiêu** (hoặc «chưa có cắt lỗ: không giới hạn»), việc treo ⛔/🔴 hay «giữ có lý do», 🟠 trong ngày, cổ phiếu chờ T+2, tín hiệu Siêu tín hiệu, tổng mua và giá trị hiện tại, nút **Đọc tin tức** và **Xem lệnh** (nhật ký lọc theo mã). Nút **Làm mới giá** lấy lại giá khớp và biểu đồ nhỏ.
- **Quyền chờ về** (nút ghi nhận khi về) và quyền sắp tới.
- Các mục thu gọn: Chi tiết danh mục, Thêm giao dịch (nút **Kiểm tra lệnh mua** = `/tskiemtra`, không ghi gì vào sổ), Nhật ký giao dịch (lọc theo loại và mã, có nút huỷ), Nạp/rút/cổ tức/điều chỉnh, Cắt lỗ & mục tiêu, Thẻ định giá anh nhập, Nhận xét & chiến lược, Báo cáo cuối ngày, Nhập file Excel, Ngưỡng cảnh báo tỷ trọng.
  - **Thẻ định giá anh nhập** (`/tsdinhgia`, tuỳ chọn: bot tự tính và tự báo, thẻ anh nhập thay thẻ của bot cho mã đó; có cả khi sổ trống): form gõ mã tự do để lưu hoặc xoá thẻ; bảng mỗi thẻ: giá, vùng hôm nay, MOS, chip hạn dùng / **HẾT HẠN** (vùng ghi «theo thẻ cũ») / **cần cập nhật** (đã qua một ngày GDKHQ sau ngày nhập: cổ tức tiền, cổ phiếu thưởng/cổ tức bằng cổ phiếu, quyền mua; ESOP, phát hành riêng lẻ, chuyển đổi trái phiếu không tính vì sở không điều chỉnh giá tham chiếu; khi đó không hiện vùng, MOS hay % lệch vì mốc theo giá cũ còn giá đã theo giá mới); thẻ của bot (mọi mã từ v1.17.0: Bear/Base/Bull, BCTC, Ke đặt tay, độ tin cậy, link `/dinhgia/MÃ`) đặt cạnh và % lệch hai Base, gắn cờ khi lệch quá 10% (thẻ của bot tính ngầm, tối đa 2 thẻ cùng lúc, không chặn trang: lần xem đầu ghi «đang tính»).
  - **Nhận xét & chiến lược**: tín hiệu Siêu tín hiệu của từng mã, nút Quant Engine và AI phản biện, kết quả cảnh báo bán và vùng định giá (cột *Đúng hướng*: giá thấp hơn sau 10 phiên, riêng 🟢 Rẻ là giá cao hơn).
  - **Báo cáo cuối ngày**: bản gửi lúc 15:30, xem bản mới nhất, nút gửi ngay qua Telegram và Zoom.
  - **Nhập file Excel**: xem trước rồi xác nhận, tối đa 1 MB.
- **Reset danh mục**: gõ `XOA` để xoá, sổ cũ được lưu bản sao.

**Biểu đồ:** một điểm mỗi phiên từ dòng đầu tiên của nhật ký, theo giá đóng cửa gốc (chưa điều chỉnh quyền, đúng với số cổ phiếu thật đang giữ). Phần trăm tính theo **đơn vị quỹ** nên nạp/rút tiền không bị tính là lãi/lỗ. Sau khi nhập Excel, bot dựng lại toàn bộ lịch sử (vài phút); sau đó mỗi phiên thêm một điểm lúc 15:30.

**Quyền chờ về:** bot đọc lịch sự kiện (VCI) của các mã đã giữ trong 120 ngày. Cổ tức tiền và cổ phiếu thưởng đã qua ngày GDKHQ mà anh chưa ghi được tính vào tổng tài sản thành dòng riêng (cổ tức ước tính sau thuế 5%); ghi `/tsthuong` hoặc `/tscotuc` khi về thì dòng chờ tự chuyển thành tài sản thật. Quyền mua phát hành thêm không tính.

**Báo cáo 15:30** (Telegram và Zoom, các ngày giao dịch; nguồn giá chưa có phiên thì chờ tới 18:00): tổng tài sản, hôm nay và từ đầu so với VNINDEX, dòng **rủi ro đang mở**; 📌 mức cắt lỗ vừa lấy theo kế hoạch của trang (mã chưa có); **việc cần làm phiên tới**: mỗi ⛔ (đóng cửa dưới cắt lỗ) và 🔴 (trang đã chốt BÁN) là một **việc treo có hạn** (bán phiên sau, ưu tiên ATO; số phiên đã treo; từ phiên thứ hai: cái giá của chần chừ bằng đồng so với giá phiên sau cảnh báo; hai lối ra: `/tsban` hoặc `/tsgiu`), ❗ mã nặng chưa có cắt lỗ, 🟠 dấu hiệu sớm trong phiên mà trang không chốt (chỉ theo dõi), 🎯, ⚠️; từng mã; phân bổ; 🛡️ **rủi ro kế hoạch** (từng cắt lỗ chạm thì mất bao nhiêu, tổng, tài sản còn lại và % cần hoàn vốn khi đó, sàn); quyền chờ về và sắp tới (14 ngày). **Thứ Sáu** thêm kết quả cảnh báo, 📏 **thước kỷ luật** và 🎯 **mục tiêu hoàn vốn**. Trước khi gửi bot hỏi lại tín hiệu ngày của các mã đang giữ. Báo cáo không bao giờ nói đến phí hay thuế: giá đúng như anh nhập. Chỉ bản chạy đúng lịch 15:30 mới ghi trạng thái (mức cắt lỗ lấy theo trang, việc treo, sàn, thước kỷ luật); `/tsbaocao` và bản trên web trong phiên chỉ đọc lại, không mở việc treo bằng giá đang khớp.

**Cảnh báo bán trong phiên** (lượt quét Siêu tín hiệu và cảnh báo trong phiên, ghi rõ "Tài sản"): ⛔ Khẩn giá thủng cắt lỗ · 🔴 Mạnh trang đã chốt BÁN · 🎯 Chốt lời chạm mục tiêu. 🟠 Sớm (đổi chiều trong phiên, chưa chốt; của trang hoặc bot ước tính) **không đẩy nữa** từ v1.5.0 (đo được: bán sớm theo 🟠 không hơn chờ trang chốt, đúng 48%): vẫn ghi lại, hiện ở báo cáo 15:30, trang web và `/stvquet`; `INTRADAY_EARLY=1` bật lại. Ngày hạn của một việc treo, **14:20** bot nhắc một lần nếu sổ chưa có lệnh bán (không phụ thuộc công tắc cảnh báo trong phiên). Mỗi cảnh báo được ghi lại và chấm **giá sau 5 và 10 phiên** (trang web và báo cáo thứ Sáu): giá thấp hơn nghĩa là bán theo cảnh báo là đúng. Chân mọi bản đẩy trong phiên: *Bot im lặng = không có việc cần làm.*

**Kỷ luật (v1.5.0, `vnbot/kyluat.py`)** - khoản lỗ đo được (24/10/2026) đến từ mua ngược tín hiệu BÁN hoặc cao hơn giá tín hiệu, giữ qua 🔴 của trang và dồn một mã quá nặng, không phải từ việc chọn mã (12 lệnh đã đóng thắng 8). Lớp này bịt đúng các lỗ đó quanh sổ tiền thật, **mọi quy tắc đều có số đo, không quy tắc nào là lệnh**:
- Cắt lỗ: mã chưa có thì lấy mức kế hoạch của trang (khi trang MUA và mức dưới giá đóng cửa); mức đã lưu không bao giờ tự hạ hay nâng (mức mới của trang chỉ ghi bên cạnh); anh hạ tay thì bot ghi lại, nói khoản lỗ-nếu-chạm tăng bao nhiêu và chấm sau 5/10/20 phiên.
- Rủi ro đang mở = tổng (giá − cắt lỗ) × khối lượng; 🟢 ≤ 5%, 🟡 đến 8%, 🔴 trên 8% hoặc có mã nặng (≥ 5% tài sản) chưa có cắt lỗ. Sàn tài sản `/tssan` chỉ nhắc và ghi (quy tắc sàn chưa được đo).
- Kiểm tra trước khi mua `/tskiemtra` và thẻ 📏 trên mọi `/tsmua`: sổ không bao giờ từ chối một lệnh, chỉ gắn nhãn (✅ trong ngân sách / ⚠️ có lưu ý / ⛔ ngoài quy tắc) để sau này so kết quả các nhóm bằng giá 10 và 20 phiên sau. Bán khi trang vẫn MUA và chưa có ⛔/🔴 được gắn «bán trước tín hiệu», cũng để đo.
- Việc treo: mỗi ⛔/🔴 có hạn bán là phiên sau (hoặc phiên đầu tiên bán được theo T+2 với cổ phiếu mới mua); đóng khi anh bán, khi anh giữ có lý do (`/tsgiu`, bắt buộc cắt lỗ), hoặc tự rút khi trang MUA lại; huỷ lệnh bán bằng `/tshuy` thì việc treo mở lại. Thước kỷ luật thứ Sáu đếm: bán trong 1 phiên / giữ có lý do / bỏ qua, và tài sản sẽ ra sao nếu mọi ⛔/🔴 được bán ở phiên sau (giá đóng cửa phiên sau, gần đúng).
- Mục tiêu hoàn vốn: số học trên số đo. Ví dụ 24/10/2026: cần +38%; VNINDEX 2022-10/2026 **chưa có cửa sổ 2 tháng nào** đạt mức đó (1.152 cửa sổ, tốt nhất +23,5%), 6 tháng 1,0% số cửa sổ, 12 tháng 9,6%; quy tắc ⛔/🔴 đo được +1,14%/lệnh (582 lệnh) nên mục tiêu 2 tháng đòi gấp ~10 lần mức đo được, hoàn vốn với mức đo được là việc ~20 tháng. Bot nói thẳng điều đó mỗi tuần thay vì «cần +x%/phiên». Chi tiết: `docs/backtest_2026-10-24/README.md`.
- **Bot không đặt lệnh; không khuyên margin hay bình quân giá xuống; không trừ phí/thuế vào giá anh nhập.** Mọi ý kiến của AI vẫn chỉ là bóng để đo (xem *AI thẩm định tín hiệu*).

**Backtest các quy tắc bán** (23/10/2026, `docs/backtest_2026-10-23/thoat_tai_san.md`; 39 mã: 13 mã anh từng giao dịch và VN30, 582 lần MUA của trang): bán khi ⛔ **hoặc** 🔴 (cách bot đang báo) cho lãi trung bình như chỉ chờ trang BÁN (+1,1% so với +1,2% mỗi lệnh) nhưng số lệnh lỗ quá 10% giảm từ 31 xuống 5; trên 13 mã của anh đây là quy tắc tốt nhất (+0,6%/lệnh). Bán sớm theo 🟠 không tốt hơn chờ trang chốt (đúng 48% số lần), nên cảnh báo 🟠 khuyên theo dõi, chỉ bán sớm khi sát mức cắt lỗ. Giữ tới khi thủng cắt lỗ bắt được vài xu hướng rất lớn (VIC, VHM) nhưng thắng 23%, lỗ trung bình −7%, và thua trên 13 mã của anh.

**Excel:** xuất 4 sheet như app cũ (*Vị thế hiện tại*, *Lịch sử giao dịch*, *Tổng quan*) thêm sheet *Tiền mặt* (nạp, rút, cổ tức, điều chỉnh), nên file xuất ra nhập lại được đầy đủ. Nhập file của app cũ: dòng "Bán … giá 0" (cổ phiếu thưởng app cũ ghi nhầm) được sửa thành cổ phiếu thưởng; số lượng bị tách lẻ (CTS 3.947 + 1.053) được gộp lại theo lịch sử; "Vốn gốc" thành một lần nạp ngày đầu tiên; phần chênh tiền mặt thành một dòng "Lỗ trước khi theo dõi". Bản xem trước đối chiếu lãi/lỗ đã chốt, từng lệnh bán, số cổ phiếu, lãi/lỗ tổng và tiền mặt với file.

### Trang web

Giao diện Coral (v1.7.0, thiết kế lại theo Hallmark): giấy xám ấm, mỗi bản ghi là một tờ giấy cotton có cạnh sáng bên trái và bóng đổ nhẹ sang phải, nút như thẻ in nổi (nút chính màu mực), lựa chọn 2-4 mục là một rãnh có thẻ trượt. Màu coral chỉ dùng cho vòng focus, gạch chân link và con dấu "Đã chọn" trên phiếu của AI thẩm định tín hiệu; xanh lá/đỏ chỉ ở lãi/lỗ; trạng thái là khung viền mực theo màu của nó. Chữ Be Vietnam Pro (vẽ riêng cho tiếng Việt), số trong bảng bằng Geist Mono; số thiếu ghi "chưa có", không dùng gạch ngang. Giao diện tối được suy ra (không đảo màu): không bóng đổ, nền sáng dần theo tầng. Trên điện thoại các bảng của trang AI thẩm định tín hiệu thành từng khối có nhãn. Thanh bên trái liệt kê mọi trang; trên điện thoại thanh này gập thành thanh 48 px với nút menu mở trang chọn toàn màn hình (hoạt động cả khi tắt JavaScript). Có giao diện sáng và tối. Toàn bộ dùng được bằng bàn phím, đạt kiểm tra truy cập WCAG 2 A/AA (axe-core) ở mọi trang, cả hai giao diện, từ màn 390 px.

- **Thanh bên:** **Tổng quan** (`/`), **Danh mục** (`/taisan`); nhóm *Công cụ*: **Định giá** (`/dinhgia`), AI & cảnh báo, AI thẩm định tín hiệu, Bot giao dịch; nhóm *Hệ thống*: **Cài đặt** (`/caidat`), Cấu hình Zoom, Phiên bản. Dưới cùng: ngày (thứ, dương lịch, âm lịch), trạng thái thị trường, nút sáng/tối, số phiên bản (đỏ nếu code khác bản phát hành).
- **Tổng quan** (`/`): dải số đầu trang (lượt AI, thị trường, cảnh báo, rổ sàng lọc), phân tích một mã (AI phản biện, quyết định định lượng, phân tích chuyên sâu), lượt gần đây, ba tài khoản ảo, watchlist, nhà cung cấp AI.
- **Danh mục** (`/taisan`): danh mục tiền thật của anh, xem mục **Tài sản** bên trên.
- **Định giá** (`/dinhgia`, `/dinhgia/FPT`): thẻ định giá bot tự tính, xem mục **Định giá bot tự tính**.
- **Cài đặt** (`/caidat`): các tham số của bot (giờ chạy, sàng lọc và hạn mức AI, cảnh báo trong phiên, bot giao dịch ảo, Siêu tín hiệu, ngân sách rủi ro Tài sản, AI thẩm định tín hiệu, kết nối), mỗi nhóm một nút Lưu. Giá trị lưu vào `data/settings.json`, được ưu tiên hơn biến môi trường trên Botkeep và giữ qua các lần khởi động lại; mỗi mục ghi rõ giá trị đang lấy từ đâu (web, biến môi trường, mặc định) và có hiệu lực ngay hay sau khi khởi động lại. Khoá và token (Telegram, 9Router, Zoom, mật khẩu web) chỉ hiện "đã đặt / chưa đặt", không sửa được trên web: đặt trên Botkeep rồi khởi động lại.
- **AI thẩm định tín hiệu** (`/thamdinh`): xem mục **AI thẩm định tín hiệu**.
- **Bot giao dịch** (`/bot`): biểu đồ NAV (kèm đường **ETF mua-giữ**, v1.25.0), các danh mục ảo, thẻ mốc ETF, **công tắc MUA breakout** của Quant Engine, thẻ **tham số đóng băng** cho đợt đo, ngưỡng và lịch sử hiệu chỉnh;
  nút **Chạy phiên ngay** như `/chay`.
- **Vì sao chưa MUA** (`/tinhieu`, trong Công cụ) và **Dữ liệu & nhật ký** (`/dulieu`, trong Hệ thống): xem mục **Vì sao chưa có MUA & kho dữ liệu**.

### Vì sao chưa có MUA & kho dữ liệu (v1.13.0, học từ bot OKX)

**Chẩn đoán ngày 28/10/2026 (dữ liệu thật tới phiên 27/10, code của bot):** chưa có MUA không phải lỗi, mà là ba lớp lọc cùng chặn:

- **Thị trường:** 250 phiên gần nhất (24/10/2025 - 27/10/2026) Quant Engine xếp VNINDEX vào **risk-off 213 phiên (85%)**, và
  phiên risk-off nào cũng có từ 4 ngày phân phối trở lên trong 25 phiên (116 phiên risk-off chỉ vì ngày phân phối). Phiên 27/10:
  9 ngày phân phối (ngưỡng 4). Risk-off chặn mọi lệnh MUA mới của engine và trừ 0,15 độ tin cậy.
- **Phòng thủ** (chiến lược mặc định của tín hiệu thật) chỉ đầu tư khi VNINDEX trên MA200, kiểm tra cuối tuần: VNINDEX dưới MA200
  từ 24/9 (27/10: 1.761,87 so với MA200 1.796,41, -1,9%) nên giữ tiền mặt. **Động lượng** dưới MA100 (1.783,30) cũng giữ tiền mặt.
- **Cổng của từng mã:** 20 phiên gần nhất trên VN100, 58% cặp (mã, phiên) đang xu hướng giảm; kể cả khi coi thị trường là trung
  tính, **không mã nào** đạt MUA: 405/600 cặp xu hướng tăng thiếu độ tin cậy 0,75, 159 cặp có R:R tới kháng cự gần nhất dưới 1,5
  (nhịp hồi trong xu hướng tăng thường nằm sát đỉnh cũ), 33 cặp phá đỉnh không còn kháng cự để đo R:R. Sàn cắt lỗ 3% (23/10) gần
  như không liên quan: bỏ nó, 250 phiên chỉ thêm 2 MUA.
- **Các cổng có đang làm mất tiền không?** Trên VN100, 250 phiên: engine ra **15 MUA** (trên 24.750 cặp), 10 phiên sau trung bình
  **-3,4%** (thua VNINDEX 3,5 điểm %); đi theo kế hoạch như sổ ảo: 14 lệnh khớp, **13 chạm cắt lỗ**, trung bình -0,90R.
  **22 MUA bị chặn chỉ vì thị trường** cũng lỗ: 10 phiên sau **-4,4%**, thắng 27%; theo kế hoạch 19/22 chạm cắt lỗ, -0,64R.
  Mẫu nhỏ, rổ VN100 hôm nay (thiên lệch sống sót), nhưng năm qua bộ lọc thị trường **không làm mất lệnh tốt**: nới cổng lúc này
  không có cơ sở; cùng chiều với backtest 23/10 (nới ngày phân phối, R:R 1,2, tin cậy 0,65/0,70 đều xấu hơn). Vì sao chính các lệnh
  MUA lỗ (so với 2023-2025, theo setup): `docs/chandoan_2026-10-28/README.md`, mục **Bổ sung**. Lệnh breakout lỗ ở cả hai giai
  đoạn, nên từ v1.14.0 có **công tắc MUA breakout** (trang `/bot`, xem mục Bot giao dịch) để thử tắt trên sổ ảo.

Vì vậy bot giờ **ghi lại và đo**, như bot OKX: mọi tín hiệu kể cả tín hiệu bị loại đều được theo dõi "bóng", và chỉ số đo mới được
dùng để quyết định đổi luật.

- **Kho dữ liệu** (`vnbot/store.py`): SQLite `data/bot.db` trên máy chủ (mặc định), hoặc **PostgreSQL dùng chung** khi đặt
  `DATABASE_URL` (Supabase/Neon free, chuỗi "Session pooler"): dữ liệu nằm ngoài máy chủ, không mất khi máy chủ bị xoá. Kiểm tra
  trước bằng `python check_db.py`. Không kết nối được thì bot tự dùng SQLite và báo trên trang `/dulieu`; kho lỗi không bao giờ làm
  dừng bot. Các file JSON (sổ ảo, Tài sản, cài đặt) vẫn là nguồn chính như trước. Bảng: `signals` (quyết định từng mã mỗi lượt quét),
  `scans` (phễu của mỗi lượt), `market` (VNINDEX mỗi phiên), `equity` và `fills` (NAV và lệnh khớp các sổ, không bị cắt ở 500 lệnh),
  `events` (nhật ký hoạt động), `kv`.
- **Cổng chặn MUA** (`policy.BUY_GATES`): mỗi quyết định ghi cổng đầu tiên mã trượt (xu hướng giảm, mâu thuẫn, chưa rõ xu hướng, độ tin
  cậy, thị trường risk-off, phiên rủi ro, dữ liệu cũ, không tính được stop, phá đỉnh chưa đo được R:R, R:R dưới ngưỡng, MUA breakout
  đang tắt) và mọi cổng nó trượt, cùng **quyết định nếu thị trường trung tính** (cùng code, chỉ nhấc cổng thị trường; mã chỉ vướng
  công tắc MUA breakout thì là quyết định khi công tắc bật). Chỉ để ghi: quyết định, lệnh và mức giá
  của bot không đổi (đã so 4.000 quyết định trên dữ liệu thật, cả mã đang giữ và chưa giữ: giống hệt bản cũ).
- **Suýt MUA:** chỉ vướng thị trường; hoặc chỉ vì MUA breakout đang tắt; hoặc độ tin cậy cách ngưỡng ≤ 0,05; R:R cách ngưỡng ≤ 0,3;
  hoặc phá đỉnh chưa đo được R:R.
- **Kết quả bóng** (`vnbot/chandoan.py`): mỗi tối, mã-phiên đủ phiên được chấm: giá 5/10/20 phiên sau tính từ giá mở cửa phiên kế
  tiếp, so với VNINDEX cùng khoảng; lệnh MUA (và MUA bị chặn vì thị trường) đi theo kế hoạch như sổ ảo: lệnh giới hạn tại cận trên
  vùng mua một phiên, bán được từ T+2, cắt lỗ (giá mở cửa dưới cắt lỗ thì bán ở giá mở cửa) hoặc mục tiêu, tối đa 30 phiên, tính bằng
  R sau phí (1R = từ cận trên vùng mua tới cắt lỗ, khoảng sổ ảo dùng để tính khối lượng). Thống kê theo nhóm (MUA thật, bị chặn vì thị trường, MUA breakout bị tắt, suýt MUA khác, theo cổng) kèm **t**: một nhóm chỉ nói lên điều gì
  khi có ≥ 30 mẫu và |t| ≥ 2 (bài học của bot OKX: học trên 13-20 mẫu là học nhiễu). **Bot không tự nới cổng nào.**
- **Dựng lại lịch sử:** trang `/dulieu` hoặc `/vikhongmua dunglai 120 [vn100]`: engine quyết định lại từng mã ở từng phiên đã qua
  (tối đa 250 phiên; giá điều chỉnh tới hôm nay, rổ mã hôm nay, không tin tức/dòng tiền), ghi với nguồn `replay` rồi chấm kết quả
  bóng, để có số đo ngay ngày đầu. VN30 120 phiên khoảng 1-3 phút.
- **Lượt sàng lọc 15:30** thêm một đoạn "🔎 Vì sao chưa có MUA": thị trường, cổng chặn nhiều nhất, mã suýt MUA.
- **Trang `/tinhieu`:** phễu của lượt mới nhất, thị trường 8 phiên, mã suýt MUA, kết quả bóng theo nhóm và theo cổng, quyết định
  từng mã, các lượt quét gần đây. **Trang `/dulieu`:** dung lượng, tải CSV (mở bằng Excel, đúng tiếng Việt) hoặc JSON từng bảng và
  bản sao lưu toàn bộ, dựng lại lịch sử, **nhật ký hoạt động** (lọc theo mức và chữ).
- **Che bí mật trong mọi dòng log** (console, kho, file tải về): token Telegram, khoá AI, mật khẩu web, `DATABASE_URL` và mật khẩu
  của nó, Bearer, `sk-...` - bot OKX từng lộ token qua file sao lưu log nên bản này che ngay từ dòng log đầu tiên.
- Biến: `DATABASE_URL` (bí mật, chỉ đặt trên Botkeep), `STORE` (1; 0 = tắt hẳn), `STORE_KEEP_DAYS` (730), `EVENTS_KEEP_DAYS` (14);
  ba biến sau sửa được ở `/caidat`, nhóm **Lưu trữ dữ liệu**.

**Những gì của bot OKX chưa đưa sang** (không hợp với bot ngày cho cổ phiếu VN hoặc cần đo trước): khoá leader cho hai máy chạy song
song (Render + Botkeep), tự điều chỉnh tham số (bot này đã có hiệu chỉnh đêm thận trọng hơn), AI rút bài học sau mỗi lệnh, đổi chặn
cứng thành giảm khối lượng (cần số đo kết quả bóng trước).

### Bản sao Google Sheets cho báo cáo tuần (v1.25.0)

Để đọc và phân tích trên điện thoại (Claude trong app đọc bảng tính qua connector Google), bot ghi **một bản sao** số liệu lên bảng tính Google Sheets `BotLab` (`vnbot/sheets.py`). Database và các file JSON vẫn là nguồn chính; bảng tính chỉ là bản sao. Phía Altcoin ghi các tab của riêng nó vào cùng bảng tính (`altcoin/bot/sheets.py`), một bên lỗi thì bên kia vẫn ghi. Từ v1.25.2 Altcoin **dùng chung** id bảng tính và khoá của Cổ phiếu khi không có `ALT_SHEETS_ID`, `ALT_SHEETS_SA_JSON` riêng.

- **Bật:** tạo bảng tính, tạo service account trên Google Cloud (bật Google Sheets API), **chia sẻ bảng tính cho `client_email` của service account** quyền chỉnh sửa, rồi đặt `SHEETS_ID` (id trong URL) và đưa khoá cho bot bằng **một trong hai cách**: (a) **tải tệp khoá lên** thư mục `data/` của server bằng File Manager của Botkeep, tên `botlab-key.txt` (base64) hoặc `botlab-key.json` (nguyên file JSON tải từ Google) – cách dễ nhất trên điện thoại, không phải sao chép chuỗi dài; tên hay chỗ khác thì đặt `SHEETS_SA_FILE`; (b) biến `SHEETS_SA_JSON` (nguyên JSON, hoặc base64 cho gọn một dòng). Biến thắng tệp. Thiếu một biến thì tính năng tắt, log một dòng lúc khởi động, bot chạy như cũ. Không cần thư viện Google: bot ký JWT RS256 bằng `cryptography` có sẵn và gọi REST API của Sheets bằng `requests`.
- **Tab và giờ ghi:** `ck_nav` (NAV mỗi phiên của ba sổ ảo, VNINDEX, NAV ETF mua-giữ và "bán hôm nay"), `ck_trades` (mọi lệnh khớp của ba sổ, lệnh bán kèm lãi/lỗ sau phí thuế theo % vốn), `ck_shadow` (kết quả bóng đã có sau 10 phiên, kèm nhóm - nhất là "MUA breakout bị tắt" - và chênh so VNINDEX), `ck_ai_pick` (mỗi phiên AI thẩm định khi mọi lệnh đã đủ 10 phiên: mã chọn, độ tin, lợi nhuận, trung bình cùng ngày, chênh), `ck_summary` (một dòng mỗi ngày: phiên bản, mã bản dựng, mã bộ tham số và ngày ảnh chụp, số tham số đã đổi, `AUTO_CALIBRATE`, công tắc breakout, NAV và lợi nhuận từng sổ, VNINDEX, ETF, số lệnh đóng, cảnh báo). Ghi lúc **18:05** các ngày giao dịch (sau nến muộn 18:00 và các lần thử lại của AI thẩm định).
- **Luật ghi:** chỉ **ghi thêm**, mỗi tab một lần gọi mỗi lượt (nhiều dòng); mỗi dòng có khoá ở cột đầu, các khoá đã ghi nhớ trong `data/results/sheets_cursor.json` nên chạy lại không ghi trùng; tab thiếu được tạo kèm dòng tiêu đề; tab nào ghi lỗi thì giữ con trỏ và ghi ở lượt sau (thử lại 4 lần một ngày rồi báo Telegram), không bao giờ làm dừng hay chậm bot. Mọi ô chữ đi qua bộ che bí mật của log. Bot **không bao giờ đọc** bảng tính ngoài danh sách tab (không đọc tab `proposals` hay cấu hình nào từ Sheets).
- **Xem:** `/bangtinh` (Telegram/Zoom): bật/tắt, số dòng đã ghi từng tab, lần ghi cuối, lỗi gần nhất.

### Báo cáo tự động

Ba lịch chạy độc lập (giờ Việt Nam):

1. **Bot giao dịch** (nếu `TRADE_MODE` khác `off`), mỗi ngày lúc `TRADE_TIME` (mặc định = `DAILY_REPORT_TIME` nếu sau 15:05, ngược lại 15:30; **không bao giờ trước 15:05**, khi nến ngày mới chốt): khớp các phiên chưa xử lý, ra quyết định, đặt lệnh cho phiên tới cho cả ba chiến lược, gửi báo cáo 🛡️ Phòng thủ, 🤖 Quant Engine, 🚀 Động lượng và 📊 so sánh qua Telegram. Sau đó **tự hiệu chỉnh** (nếu `AUTO_CALIBRATE=1`) trên phiên vừa xử lý, gửi kết quả ⚙️.
2. **Sàng lọc watchlist rồi mới gọi AI**, thứ Hai - thứ Sáu lúc `DAILY_REPORT_TIME` (có thể đặt buổi sáng; trước giờ đóng cửa phân tích dùng phiên đã đóng gần nhất). Quant Engine xét mọi mã của `SCAN_UNIVERSE` (mặc định `vn100`: rổ VN100 cộng watchlist; `vn30` hoặc `watchlist` để thu hẹp) mà không tốn lượt AI, rồi gửi một tin tóm tắt: số mã theo từng hành động, các mã được gửi AI, các mã đạt nhưng chưa gửi, và từng mã trong watchlist. Lượt quét VN100 mất vài phút vì phải tải giá, dòng tiền và tin tức của 100 mã. Ba tài khoản ảo không đổi rổ (`UNIVERSE_VN30`); chỉ `DAILY_AI_MAX` (mặc định 5) mã có hành động trong `DAILY_AI_ACTIONS` (mặc định `BUY,SELL`), xếp theo độ tin cậy của engine, mới được gửi AI, và chỉ khi hạn mức AI trong ngày còn đủ. Cách gửi theo `DAILY_AI_MODE`:
   - `critic` (mặc định, giống bot OKX): **mỗi mã 1 lượt gọi AI**. AI được giao nhiệm vụ tìm lý do để từ chối quyết định của hệ thống và trả lời đồng ý/phản đối, độ chắc, lý do, rủi ro chính. AI không đổi hành động hay mức giá, bot giao dịch không đi theo AI.
   - `full`: chuỗi agent đầy đủ như `/phantich` (khoảng 25 lượt gọi mỗi mã).
   - `off`: chỉ gửi kết quả của Quant Engine.

   **Kết quả bóng:** mỗi lần phản biện được lưu (`data/critic_log.json`) và chấm trên các phiên sau đó. Lệnh MUA: vào giá đóng cửa ngày quyết định, chạm stop trước (−1R), chạm mục tiêu (+R:R), hoặc hết 20 phiên. Lệnh BÁN: giá sau 10 phiên. Tin hằng ngày và `/phanbien` cho biết các lệnh AI phản đối kết thúc ra sao, tức AI chặn đúng bao nhiêu phần trăm. 5 kết quả gần nhất được đưa vào lời nhắc của lần phản biện sau, không tốn thêm lượt gọi.

   Mã khác muốn AI xem thì gửi `/phanbien MÃ` (1 lượt) hoặc `/phantich MÃ` (đầy đủ).
3. **Báo cáo Tài sản** (danh mục tiền thật), các ngày giao dịch lúc **15:30**, gửi Telegram và Zoom; chạy riêng, không phụ thuộc `TRADE_MODE` hay `SIEUTINHIEU`. Xem mục **Tài sản**.
4. **AI thẩm định tín hiệu** (nếu có 9Router và `SIEUTINHIEU=1`), các ngày giao dịch lúc `AI_PICK_TIME` (mặc định **15:50**), gửi Telegram và Zoom. Xem mục **AI thẩm định tín hiệu**.

- **Ngày lễ:** bot giao dịch chỉ xử lý những phiên VNINDEX thực sự có nến, nên ngày lễ tự bỏ qua; phân tích watchlist cũng bỏ qua ngày lễ khi chạy sau 15:05.
- **Chạy bù:** mỗi lần chạy (kể cả lúc server khởi động), bot xử lý lần lượt mọi phiên bị lỡ từ phiên cuối đã xử lý, mỗi phiên chỉ dùng dữ liệu tới phiên đó. Bù tối đa 20 phiên; phiên cũ hơn bị bỏ qua và lệnh chờ của chúng bị huỷ (báo cáo có ghi).
- **Lỗi dữ liệu:** bot thử lại sau 10, 20, 40, 60... phút (tối đa 6 lần/ngày), báo Telegram một lần; phiên chưa xử lý được chạy bù lần sau.
- **Nguồn giá trễ nến một mã:** nếu một mã đang giữ hoặc có lệnh chờ (kể cả tài khoản thật) chưa có nến của phiên hôm nay dù phiên trước vẫn có, hoặc một mã trong rổ sắp xếp hạng lại (VN30 của Động lượng, rổ vốn hoá của Phòng thủ) chưa có nến của phiên hôm nay dù đã giao dịch đủ 5 phiên trước đó, bot chờ và thử lại 15 phút một lần tới 18:00 (để không bỏ sót stop/lệnh và không xếp hạng thiếu mã); quá 18:00 mới coi như mã tạm ngừng giao dịch và báo cáo ghi rõ. Mã ít giao dịch (không có nến đủ 5 phiên liền) không bị chờ. Mã chưa có giá phiên hôm nay không được đề xuất MUA.
- **Không chạy trùng:** mỗi tài khoản ảo ghi lại phiên cuối đã xử lý; chạy lại (lịch, `/chay`, nút web) không khớp/đặt lệnh hai lần. Các file trạng thái được ghi nguyên tử.

### Bot giao dịch

- **Bắt đầu:** để `TRADE_MODE=paper` (mặc định) vài tháng. Theo dõi NAV ba chiến lược so với VNINDEX và với **ETF mua-giữ** trên trang `/bot` hoặc bằng `/danhmuc`.
- **Mốc ETF mua-giữ** (v1.25.0, `vnbot/etf_bench.py`): câu hỏi của đợt đo là *bot có hơn mua một quỹ ETF rồi giữ, sau phí và thuế không*. Toàn bộ vốn ảo (`PAPER_CAPITAL`) mua `BENCH_ETF` (mặc định `E1VFVN30`) **ở giá đóng cửa phiên đầu tiên bot chạy sau khi cập nhật** (hoặc `BENCH_ETF_START=YYYY-MM-DD`), lô 100, phí mua 0,15% như sổ ảo, tiền lẻ giữ lại. NAV mỗi phiên theo giá đã điều chỉnh cổ tức của DNSE (tỷ lệ so với giá lúc mua là tổng lợi nhuận gồm cổ tức; nguồn điều chỉnh lại cả chuỗi qua ngày GDKHQ thì NAV không đổi), kèm **"bán hôm nay"** sau phí bán 0,15% và thuế 0,1%. Hiện trên `/bot` (thẻ và đường trên biểu đồ), trong `/danhmuc`, cuối phần 📊 So sánh của báo cáo tối, tab `ck_nav` của bảng tính. Nguồn giá lỗi thì giữ số liệu cũ và ghi lỗi, không chặn phiên. Trạng thái: `data/results/etf_bench.json`; đổi `BENCH_ETF` thì mốc mới bắt đầu từ phiên kế.
- **Tham số đóng băng cho đợt đo** (v1.25.0, `vnbot/quant_snapshot.py`): lần chạy phiên đầu tiên sau khi cập nhật, bot **chụp** bộ ngưỡng đang dùng (`data/results/quant_params_snapshot.json`); mỗi phiên sau so lại **chỉ các ngưỡng hiệu chỉnh đêm có thể đổi** (Quant Engine và Động lượng) - công tắc MUA breakout và bộ Phòng thủ cố định không tính, nên bấm tắt breakout không bị coi là đổi tham số. Có ngưỡng đổi: ghi log, **một tin Telegram** cho mỗi bộ giá trị mới (nhắc đặt `AUTO_CALIBRATE=0` nếu hiệu chỉnh đêm đang bật), thẻ trên `/bot` tô đỏ, cột `params_changed` trong tab `ck_summary`. Muốn lấy bộ hiện hành làm mốc mới: nút **Chụp lại tham số** trên `/bot`. Đang đo thì đặt `AUTO_CALIBRATE=0`: bộ kiểm thử `quant_snapshot` xác nhận khi đó không ngưỡng nào đổi.
- **Chọn chiến lược cho tín hiệu thật:** `SIGNAL_STRATEGY=factor` (Phòng thủ, mặc định), `momentum` hoặc `engine`.
  - Phòng thủ: được chọn qua kiểm định độc lập ngày 15/10/2026 (xem README chính): 2013–10/2026 15,6%/năm, sụt giảm tối đa −26%; giai đoạn TEST 2024–2026 chỉ 8,1%/năm, thua VNINDEX (15,9%). Lợi thế chính là giảm rủi ro. **Từ v1.25.1 các con số này chạy lại được từ repo**: `research/pit` (thành phần HOSE từng phiên theo VNDirect, giá VCI, cùng ledger) cho 2013–11/2026 16,0%/năm, sụt −23,0%, Sharpe 1,17 (VNINDEX 10,5% / −45,3%); TEST 2024–11/2026 7,7% so với VNINDEX 14,0%; thiên lệch sống sót chỉ +0,3 điểm %/năm với luật này; hai phương án còn treo từ 23/10 không tốt hơn ở cả TRAIN lẫn VALID. Cách chạy lại và nhận xét: `research/README.md`, bảng `research/KET_QUA.md` (không nằm trong gói Botkeep). Chiến lược tính trên giá đã điều chỉnh cổ tức, còn VNINDEX là chỉ số giá (không gồm cổ tức), nên phần so sánh với VNINDEX có lợi cho chiến lược khoảng 1,5–2,5 điểm %/năm (ước tính); so sánh NAV tài khoản ảo với VNINDEX trên trang `/bot` và trong báo cáo cũng lệch theo cách đó. Mỗi lần dựng rổ (cuối tháng) bot đọc dữ liệu khoảng 400 mã HOSE từ VCI; lần đầu mất vài phút.
  - Động lượng: con số backtest cũ tính trên rổ VN30 hôm nay (thiên lệch sống sót); trên rổ point-in-time sụt giảm tối đa 33–49%.
  - Quant Engine: rất ít lệnh và rủi ro thấp.
- **Khi muốn nhận lệnh cho tài khoản thật:**
  1. Đặt `TRADE_MODE=signal` rồi khởi động lại.
  2. Gửi `/von <tiền mặt>`.
  3. Mỗi tối bot gửi danh sách **MUA** (mã, khối lượng, giá tối đa, stop, T1/T2) và cảnh báo **chạm stop / T1 / chuyển SELL** cho các mã bạn đang giữ.
  4. Sau khi khớp trên app CTCK, báo `/khop` để bot cập nhật danh mục thật. Stop/T1/T2 lấy theo tín hiệu BUY/HOLD gần nhất của mã đó (chỉ khi stop thấp hơn giá khớp và T1 cao hơn; tín hiệu SELL không cho stop).
  5. Mỗi tối, trước khi tính lệnh, bot định giá tài khoản thật theo giá đóng cửa (khối lượng mua đề xuất tính trên tổng tài sản theo giá thị trường, không theo giá vốn).
  6. **Cổ tức, cổ phiếu thưởng:** khi giá bị điều chỉnh quyền, bot tự chia stop/T1/T2 theo tỷ lệ điều chỉnh (như tài khoản ảo) và báo ⚖️, nhưng **không tự đổi số cổ phiếu**: khi cổ phiếu thưởng/cổ tức về tài khoản, báo `/thuong MÃ SỐ_CP`; cổ tức tiền mặt thì cập nhật `/von` khi tiền về. Nếu nguồn dữ liệu chưa điều chỉnh lịch sử giá (giá giảm vượt biên độ), bot báo ⚠️ và không báo chạm stop cho mã đó hôm ấy; sau 3 phiên vẫn chưa điều chỉnh thì bot ước tính tỷ lệ từ khoảng trống giá.
- **Đêm đầu tiên chạy lâu hơn** (khoảng 20–30 phút): bot tải lịch sử khối ngoại, tự doanh và ETF cho cả rổ, cùng khoảng 400 phiên độ rộng HOSE (mỗi phiên một lượt gọi). Dữ liệu được lưu dần, nên khởi động lại giữa chừng không mất phần đã tải.
- **Cách tự hiệu chỉnh và các giới hạn:** xem README chính, mục "Bot giao dịch tự hiệu chỉnh". Quy tắc: dữ liệu kiểm tra (60 phiên gần nhất) chỉ được dùng **một lần** - sau mỗi đêm đã đem bộ thử ra kiểm tra (đổi hay không), chiến lược đó chờ đủ 60 phiên mới mới xét tiếp; và bộ thử phải thắng bộ hiện tại hơn **2 lần mức nhiễu** (độ lệch điểm của các bộ lân cận trên cùng dữ liệu kiểm tra). Trên dữ liệu ngẫu nhiên, bản cũ đổi tham số khoảng 4 lần/năm, bản mới không đổi lần nào. Muốn tắt: `AUTO_CALIBRATE=0`. Muốn quay về ngưỡng gốc: xoá `data/results/quant_params.json`.
- **Tham số thêm ngày 23/10/2026** (mặc định = hành vi cũ; hiệu chỉnh đêm được thử từng bước; kết quả backtest trong `docs/BAO_CAO_RA_SOAT_2026-10-23.md`, mục E): `breakout_projected_ok` (0/1, MUA mã phá đỉnh không còn kháng cự, mục tiêu `projected_rr` × rủi ro), `confidence_sell_min` (ngưỡng SELL riêng khi đang giữ, mặc định 0,75), `stop_atr_mult` và `stop_min_pct` (khoảng stop = hệ số × ATR, không sát hơn % này), `buy_order_sessions` (lệnh mua giới hạn sống bao nhiêu phiên, giới hạn và stop theo quyết định mới nhất, huỷ khi engine hết BUY), `limit_fill_touch` (1 = khớp khi giá thấp nhất chạm giới hạn). Phòng thủ có thêm `fb_market_daily` + `fb_market_buffer_pct` (lọc MA200 kiểm tra hằng ngày với vùng đệm) và `fb_momentum_weight` (động lượng 6 tháng trong điểm xếp hạng), **không tự hiệu chỉnh**, chỉ đổi tay trong `quant_params.json` sau khi kiểm định.
- **Công tắc MUA breakout** (`breakout_buy`, v1.14.0; mặc định bật = như cũ): trang `/bot`, thẻ **Công tắc Quant Engine**, nút **Tắt MUA
  breakout** / **Bật lại MUA breakout**. Tắt: Quant Engine không mở MUA mới ở mã breakout (giá đóng cửa vượt kênh Donchian 20 phiên),
  kể cả mã phá đỉnh khi `breakout_projected_ok=1`; mã đó thành THEO DÕI (đang giữ: GIỮ, không kèm kế hoạch mua thêm). Áp dụng cho
  mọi quyết định của engine: sổ ảo Quant Engine, sàng lọc 15:30, phân tích, tín hiệu thật nếu `SIGNAL_STRATEGY=engine`; từ lượt quyết
  định kế tiếp (lệnh mua đã đặt cho phiên tới không bị huỷ). Lý do: dựng lại 03/2023 - 10/2026 trên VN100, lệnh breakout theo kế
  hoạch 46 lệnh, 5 chốt lời, 38 cắt lỗ, -0,68R/lệnh; pullback hoà vốn (`docs/chandoan_2026-10-28/README.md`, mục Bổ sung). Các mã bị
  tắt vẫn được chấm kết quả bóng như thể đã mua theo kế hoạch: nhóm **MUA breakout bị tắt** ở `/tinhieu` và `/vikhongmua`, để so
  với MUA thật trước khi quyết định giữ hay bật lại (cần ≥ 30 mẫu và |t| ≥ 2). Công tắc lưu trong `quant_params.json`; hiệu chỉnh đêm
  không bao giờ đổi nó, và khi lưu một thay đổi chỉ ghi tham số của chính chiến lược đó. `/hieuchinh` hiện `breakout_buy 1→0` khi tắt.

### So sánh với sieutinhieu.vn (tuỳ chọn, dùng cá nhân)

Đặt `SIEUTINHIEU=1` để theo dõi tín hiệu của sieutinhieu.vn bên cạnh bot. **Tín hiệu này không bao giờ đổi quyết định, lệnh hay mức giá của bot.**

- **Watchlist và danh mục riêng:** Siêu tín hiệu có watchlist riêng (`/stvtheodoi`, tối đa 60 mã), không dùng watchlist `/theodoi` hay rổ VN30 của bot, và danh mục riêng (`/stvdanhmuc`); `/danhmuc` của bot chỉ còn một dòng chỉ sang. Watchlist mặc định 60 mã, lập ngày 21/10/2026: VN30 tại ngày đó (để so cùng mã với bot) và 30 mã khác có giá trị giao dịch lớn nhất (trung vị 20 phiên, trong VN100, HNX30 và các mã UPCoM lớn). Danh sách này cố định: khi VN30 đổi thành phần, tự sửa bằng `/stvtheodoi`. Mặc định đã đủ 60 mã, nên muốn thêm mã thì bỏ bớt trước. Mã không có trên sàn bị từ chối. Đặt sẵn bằng biến `STV_WATCHLIST` nếu muốn.
- **Lấy dữ liệu:** mỗi tối sau giờ đóng cửa, bot hỏi lịch sử tín hiệu của từng mã đang giữ rồi từng mã trong watchlist riêng (tối đa 60 mã watchlist cộng các mã đang giữ ngoài watchlist; 60 mã mất khoảng 2 phút), đúng như trang hiển thị khi tra một mã. Không quét cả thị trường (danh sách đó là sản phẩm trả phí), không giả trình duyệt, mỗi lượt cách nhau 1,5 giây; nếu trang từ chối (401/403/429) bot ngừng hỏi 24 giờ.
- **`/nhanh MÃ`** thêm một dòng 📡: tín hiệu gần nhất của trang và việc nó cùng hay khác chiều với hệ thống.
- **Sổ ảo Siêu tín hiệu:** mua theo tín hiệu MUA mới (phát đúng ngày, không tính lịch sử trang tạo lại) ở **giá mở cửa phiên sau**, bán ở giá mở cửa phiên sau tín hiệu BÁN, chia đều 10 phần, có phí, thuế, T+2 - cùng luật với các sổ của bot. Báo cáo tối có mục 📡 (NAV, lệnh, tín hiệu mới trong watchlist kèm quyết định của bot, mã bot MUA mà trang đang BÁN).
- **Bản tin sáng (Zoom)**, các ngày giao dịch lúc `STV_MORNING_TIME` (mặc định 08:30): danh sách tín hiệu toàn thị trường của phiên trước - phần xem miễn phí (trang khoá phần còn lại cho gói Premium, bot ghi rõ bao nhiêu mã bị khoá và không tìm cách mở khoá), tín hiệu mới và trạng thái của watchlist riêng (tín hiệu MUA kèm vùng vào, mục tiêu, cắt lỗ của trang), và danh mục của anh với lãi/lỗ thực tế. Gửi vào Zoom; chưa cài Zoom hoặc Zoom gửi lỗi thì gửi Telegram. Gửi ngay: `/stvsang`. Danh sách toàn thị trường được lấy lúc chạy tối (sau 15:10, khi trang đã chốt phiên); thiếu thì bot hỏi lại 15 phút một lần tới 21:00 (tối đa 8 lần). `STV_MORNING_TIME` phải trước 11:30; cần `TRADE_MODE` khác `off`. Nếu nguồn giá chưa có phiên gần nhất, bản tin ghi cảnh báo.
- **Danh mục tiền thật của anh** nằm ở mục **Tài sản** (`/ts`, trang `/taisan`); các lệnh cũ `/stvkhop`, `/stvcosan`, `/stvvon`, `/stvthuong`, `/stvxoa` đã bỏ, gõ vào bot sẽ chỉ sang lệnh `/ts` tương ứng. Mua mới ghi bằng `/tsmua`: bot lấy cắt lỗ và mục tiêu của trang nếu anh chưa tự đặt.
- **Quét tín hiệu (danh mục + watchlist):** trong ngày giao dịch, từ 09:00 tới 17:00, cứ `STV_SCAN_MINUTES` phút (mặc định 15) bot quét; một mã có ở cả danh mục và watchlist chỉ hỏi trang một lần.
  - **Danh mục của anh:** quét cả ngày (vài mã, rất nhẹ).
  - **60 mã watchlist:** tín hiệu từng mã của trang là tín hiệu ngày, chỉ có sau giờ đóng cửa (~15:08), trong phiên không đổi (đã kiểm tra trực tiếp ngày 22/10). Vì vậy watchlist được quét từ 15:15 tới 16:00 (khoảng 3 lượt, mỗi lượt 60 mã mất chừng 2 phút) và bot nhắn ngay các tín hiệu MUA/BÁN mới của ngày, kèm vùng vào, mục tiêu, cắt lỗ; không phải chờ báo cáo tối hay bản tin sáng. Muốn quét cả trong phiên: `STV_WATCH_INTRADAY=1` (khoảng 2.000 lượt hỏi trang mỗi ngày thay vì vài trăm).
  - **Đổi chiều trong phiên:** trang có phát hiện đổi chiều ngay trong phiên (ví dụ HDB MUA → BÁN lúc 09:54), nhưng gói miễn phí chỉ cho xem 2 mã mỗi bên (phần còn lại cần Premium). Bot làm hai việc:
    - xem phần miễn phí đó mỗi lượt quét và nhắn nếu đó là mã anh đang giữ hoặc theo dõi;
    - **tự ước tính cho mọi mã đang giữ và theo dõi** (khoảng 64 mã): lấy trạng thái MUA/BÁN hiện tại của trang, tính mức giá mà nếu đóng cửa ở đó thì xu hướng ngày đổi chiều, rồi mỗi lượt quét so với giá khớp mới nhất. Qua mức là nhắn (mã đang giữ đổi sang BÁN vào mục danh mục, kèm lãi/lỗ và T+2; các mã khác vào mục "🧮 Bot ước tính"). Không hỏi thêm trang lần nào: mức tính từ giá đóng cửa công khai (nguồn giá của bot), giá khớp từ DNSE.
    - Cách tính, dò lại từ lịch sử tín hiệu công khai của trang (12 mã, 360 tín hiệu): MUA → BÁN khi giá đóng cửa dưới trung bình 20 phiên và MACD(12,26,9) dưới đường tín hiệu; BÁN → MUA khi giá trên trung bình 20 phiên, MACD trên đường tín hiệu và giá cao hơn phiên trước. Trùng ngày với trang 88% tín hiệu, lệch tối đa 2 phiên 97% (phần lệch thường là bot báo sớm 1-2 phiên). Mức của HDB và MSR ngày 22/10 chỉ lệch 0,1% so với mức trang hiện miễn phí.
    - Đây là **ước tính của bot**, ghi rõ trong tin nhắn, không phải tín hiệu của trang; trang chốt sau giờ đóng cửa (~15:08). Sau 15:15 bot báo các mã đã đổi chiều trong phiên mà đóng cửa trang không chốt ("↩️"). Mỗi mã, mỗi chiều chỉ báo một lần một ngày (trang và bot cùng thấy thì chỉ một tin). Ngày GDKHQ mà nguồn giá chưa điều chỉnh có thể báo sai; giá lệch quá biên độ so với phiên trước thì bỏ qua. Tắt: `STV_ESTIMATE=0`. Xem bảng: `/stvdoichieu`.
    - Lượt quét đầu tiên trong phiên mỗi ngày tính mức cho cả danh sách (khoảng 1-2 phút); các lượt sau chỉ đọc giá khớp: cả danh sách trong một lần hỏi bảng giá (VCI), mã nào bảng giá không có thì hỏi DNSE. Ngày GDKHQ trên HOSE/HNX, giá tham chiếu của bảng giá đưa mức về giá đã điều chỉnh (UPCoM thì không, vì giá tham chiếu UPCoM là giá bình quân phiên trước).
  - **Quét toàn thị trường (300 mã):** danh sách đầy đủ của trang cần Premium, nên bot tự quét 300 mã có giá trị giao dịch bình quân 20 phiên cao nhất (HOSE, HNX, UPCoM), cùng cách tính trên. Khác phần watchlist: trạng thái MUA/BÁN ban đầu của mỗi mã cũng do bot tính, bot không hỏi trang về các mã này.
    - Dữ liệu: giá đóng cửa toàn thị trường mỗi phiên một lần hỏi (VNDirect, lưu `data/external/market_closes.json`, khoảng 4 MB). Lần đầu tải 135 phiên (khoảng 4 phút, chia ra các lượt quét); sau đó mỗi ngày 2 lần hỏi. Giá trong phiên: một lần hỏi bảng giá cho cả 300 mã.
    - **14:46** (sau ATC): nhắn danh sách mã đổi chiều của ngày, kèm phần trang cho xem miễn phí (số lần đổi chiều trên toàn thị trường và 2 mã mỗi bên) đặt cạnh kết quả của bot.
    - **Sau 15:15**, khi trang đã chốt: nhắn bản đối chiếu. Bot (300 mã) và trang (toàn thị trường, tính cả mã đổi chiều trong phiên rồi quay lại) không cùng phạm vi, nên chỉ so được đúng-sai trên các mã anh theo dõi (trang có tín hiệu từng mã): bot đúng bao nhiêu tín hiệu của trang, báo thừa, báo sót, trạng thái khớp bao nhiêu mã. Kết quả cộng dồn qua các phiên (lưu `data/external/market_compare.json`).
    - Thử thật ngày 22/10: bot thấy 13 mã sang MUA, 2 mã sang BÁN trong 300 mã. Trên 60 mã watchlist, trang chốt 4 MUA và bot đúng cả 4, không báo thừa; trạng thái khớp 60/60.
    - Xem: `/stvthitruong`. Tắt: `STV_MARKET=0`. Đổi số mã: `STV_MARKET_SIZE` (50-500).
- **Báo bán cho danh mục Tài sản:** từng lượt quét ở trên. Khi trang có tín hiệu **BÁN** cho một mã anh đang giữ, bot nhắn Zoom (Telegram dự phòng): 🔴 Mạnh khi trang đã chốt, giá hiện tại, lãi/lỗ theo giá vốn, khối lượng bán được (tính T+2). 🟠 Sớm (mới đổi chiều trong phiên, của trang hoặc bot ước tính) từ v1.5.0 chỉ được ghi lại, không đẩy (`INTRADAY_EARLY=1` để đẩy như cũ, kèm "có thể đổi khi đóng cửa"); tín hiệu được trang chốt lúc đóng cửa vẫn đẩy 🔴. Mỗi tín hiệu chỉ báo một lần; không lấy được tín hiệu thì bot báo một lần trong ngày. Quét ngay: `/stvquet` (vẫn hiện 🟠). Cảnh báo cắt lỗ/mục tiêu trong phiên vẫn như trước.
- **Lãi/lỗ của danh mục Tài sản** (`/ts`, `/stv`, bản tin sáng): trong giờ giao dịch theo giá khớp mới nhất, ngoài giờ theo giá đóng cửa; tính theo đúng giá anh nhập (giá mua đã gồm phí do anh cộng vào, giá bán không trừ phí/thuế). Sổ ảo so sánh vẫn tính phí và thuế như các sổ của bot.
- **Tin nhắn dễ đọc trên điện thoại:** chia mục có biểu tượng (📊 toàn thị trường, 👀 watchlist, 💼 tài khoản thật), mỗi mã một dòng, chi tiết (vùng vào, mục tiêu, cắt lỗ) ở dòng thụt vào bên dưới.
- **`/stv`**: tổng quan - dòng Tài sản của anh, sổ ảo, lợi nhuận của từng sổ so với các sổ của bot. **`/stvdanhmuc`**: từng mã của sổ ảo so sánh. **`/stv MÃ`**: tín hiệu của một mã và lịch sử của nó tính lại hai cách - theo giá tín hiệu (giá đóng cửa ngày phát, chưa phí) và làm được thật (mở cửa phiên sau, có phí). Lịch sử cũ của trang được tạo lại hàng loạt (backtest), nên chỉ sổ ảo chạy từ hôm bật mới là phép so sánh công bằng.

### AI thẩm định tín hiệu (tuỳ chọn, Gemini có tìm web qua 9Router)

Câu hỏi: dùng AI đọc các lệnh MUA và danh mục thì có chọn tốt hơn, có giúp quyết định đúng lúc hơn không? Không ai biết trước, và **không backtest được**: AI đã đọc tin tức của quá khứ, hỏi nó về một tín hiệu năm 2025 là hỏi khi đã có đáp án. Vì vậy bot chỉ **ghi lại và đo từ hôm bật trở đi**. **Mọi ý kiến của AI không phải lệnh**: không đổi lệnh, sổ, nhật ký Tài sản hay cảnh báo nào; quy tắc ⛔/🔴 vẫn là quy tắc chính.

- **AI là gì:** model trên **9Router**, tức [UniRouter](https://github.com/traique/unirouter) của anh: Gemini web (đăng nhập bằng cookie trong trang quản trị UniRouter) **tự tìm tin trên web**, không tốn phí API.
- **Bật:** cần `ROUTER9_BASE_URL`, `ROUTER9_API_KEY` (chuỗi AI của bot đã dùng hai biến này) và `SIEUTINHIEU=1`, rồi khởi động lại. Trong UniRouter, nguồn *Gemini Web (cookie)* phải đang chạy; nếu key `sk-uni-…` của bot bị giới hạn nguồn thì cho phép nguồn này.
- **Hai model, tự chuyển cho nhau:** `AI_PICK_MODEL` (mặc định `gmw/gemini-pro`) chọn mã buổi chiều, 1-2 lượt mỗi ngày nên vừa hạn mức Pro của tài khoản free; `AI_PICK_MODEL_FAST` (mặc định `gmw/gemini-flash`) xem tin khi có cảnh báo và viết tổng kết tuần, những việc xảy ra nhiều lần hơn. Model đang dùng lỗi, hết hạn mức (429) hoặc quá thời gian thì bot hỏi ngay model kia trong cùng lượt; tin nhắn và trang web ghi rõ model nào đã trả lời và vì sao. Đổi cả hai ở trang `/caidat`, có hiệu lực ngay. Tên `gmw/…` là chế độ của web Gemini (Flash, Pro, Thinking), không gắn số phiên bản: Google tự đổi model phía sau. Model không phải Gemini web vẫn trả lời nhưng không tìm tin.
- **Tên cũ:** trước v1.9.0 tính năng mang tên model trả phí cũ. Khi khởi động, bot tự đổi file dữ liệu, giá trị đã lưu trên `/caidat` và biến môi trường theo tên cũ sang tên mới (`ai_pick.json`, `AI_PICK_*`), nên lịch sử đo không mất. Nên đổi tên biến trên Botkeep cho gọn.
- **Vì sao không dùng tools:** UniRouter chuyển mọi request có `tools` sang nguồn khác (Gemini web không gọi tool được), nên bot gửi câu hỏi dạng chữ kèm **JSON Schema** của câu trả lời và đọc **một khối JSON** Gemini trả về. Không phải JSON thì bot hỏi lại một lần; vẫn không được thì ghi lỗi và lần chạy sau hỏi lại.
- **Mỗi phiên lúc `AI_PICK_TIME`** (mặc định 15:50, sau khi trang chốt tín hiệu ~15:08), một lượt hỏi:
  1. **Ứng viên:** các tín hiệu MUA mới của phiên trong watchlist Siêu tín hiệu (60 mã, `/stvtheodoi`), mạnh nhất trước; rồi tới **các mã bot ước tính vừa đổi sang MUA** trong 300 mã thanh khoản cao nhất (cùng cách tính với trang, khớp ~88% ngày đổi chiều; tắt bằng `AI_PICK_BOT=0`), tối đa 25 mã.
  2. **Danh mục Tài sản:** từng mã đang giữ với khối lượng, giá vốn đúng như anh nhập (đã gồm phí, bot không trừ gì), giá đóng cửa, lãi/lỗ, tỷ trọng, cắt lỗ/mục tiêu, trạng thái của trang và **quy tắc đang báo gì** (⛔ thủng cắt lỗ hoặc 🔴 trang BÁN → BÁN; còn lại GIỮ).
  3. Kèm số liệu code tính từ giá đóng cửa (thay đổi 1/20/60 phiên, khoảng cách tới TB20/50/200, đỉnh 52 tuần, giá trị giao dịch, khối lượng) và VNINDEX. AI không tự đưa ra giá.
  4. Gemini tìm tin trên web, ưu tiên CafeF, Vietstock, VnExpress, Tin nhanh chứng khoán, VnEconomy, Báo Đầu tư, Người quan sát, HOSE, HNX, UBCKNN: phát hành thêm, cổ đông lớn mua bán, bị cảnh báo/kiểm soát, kết quả kinh doanh, pháp lý, ngày GDKHQ.
  5. Câu trả lời: **một mã chọn** (hoặc không chọn), **các mã nên tránh**, **xếp hạng mọi mã**, và **ý kiến GIỮ / CÂN NHẮC BÁN cho từng mã đang giữ**, kèm lý do và nguồn. Mã ngoài danh sách bị loại. **Nguồn** là link AI tự nêu: bot chỉ giữ link tới các trang tin trên (không xem được AI đã tìm gì), trang web ghi rõ điều đó.
  6. Bot nhắn Telegram và Zoom, ghi vào `data/ai_pick.json` (giữ tên file cũ để không mất lịch sử). Không có lệnh MUA mới nhưng có danh mục thì AI chỉ xem danh mục; không có cả hai thì không hỏi.
- **Khi có cảnh báo ⛔/🔴/🟠 cho mã đang giữ**: ngay sau cảnh báo của bot, AI tìm tin của mã đó, cho biết giá đi như vậy vì **tin riêng của mã, theo thị trường chung hay chưa rõ**, và ý kiến GIỮ / CÂN NHẮC BÁN. Tối đa `AI_PICK_ALERTS` lần mỗi ngày (mặc định 5; 0 = tắt). Cảnh báo của bot vẫn gửi ngay, không chờ AI.
- **Tổng kết tuần**, sau phiên cuối tuần: bot tự tính các dữ kiện (lệnh anh đã ghi, cảnh báo ⛔/🔴 và anh đã bán trong 2 phiên chưa, tài sản cuối tuần, thước kỷ luật), AI viết vài dòng nhận xét và một việc cho tuần tới. Tắt: `AI_PICK_WEEKLY=0`. Xem lại: `/thamdinh tuan`.
- **Chấm điểm, như nhau cho mọi ứng viên** (kể cả mã AI chọn và mã AI bảo tránh), chưa trừ phí và thuế (như nhau cho mọi lệnh nên không ảnh hưởng phép so sánh):
  - **Sau 10 phiên** (cách đo chính, có kết quả sau 2 tuần): mua ở giá mở cửa phiên sau, so với giá đóng cửa 10 phiên sau.
  - **Theo quy tắc ⛔/🔴** (chỉ lệnh của trang): bán ở giá mở cửa sau khi trang báo BÁN (đợi đủ T+2), khi giá chạm cắt lỗ của trang (từ T+2; mở cửa dưới cắt lỗ thì bán ở giá mở cửa), hoặc sau 60 phiên.
  - **Ý kiến về danh mục và về cảnh báo:** giá 5 và 10 phiên sau so với giá đóng cửa hôm đó; bot tách riêng những lần AI nói khác quy tắc.
- **So sánh:** chỉ các phiên có **từ 2 lệnh trở lên** (có lựa chọn thật) và mọi lệnh đã đủ 10 phiên. Lệnh AI chọn được so với **trung bình mọi lệnh cùng ngày** và với **lệnh mạnh nhất của trang**; **nửa trên bảng xếp hạng** của AI so với nửa dưới; lệnh **bảo tránh** so với phần còn lại.
- **AI đoán chuẩn không (Brier, v1.25.0):** độ tin AI nêu khi chọn (0-100) được đọc như xác suất mã AI chọn hơn trung bình các lệnh cùng ngày. Bot tính **Brier score** của AI và so với Brier nếu luôn đoán theo **tỉ lệ nền** (tỉ lệ thắng quan sát được): `skill = 1 - Brier AI / Brier nền`; dương là độ tin có giá trị, âm là độ tin đoán ngược chiều kết quả (như phía altcoin đã thấy). Kèm bảng **hiệu chuẩn theo độ tin** (≤60, 61-75, 76-85, >85: số phiên, độ tin trung bình, tỉ lệ thắng, chênh trung bình). Chỉ tính từ 10 phiên có lựa chọn; trước đó ghi "chưa đủ dữ liệu". Hiện trong `/thamdinh` (Telegram) và trang web `/thamdinh` (mục "AI đoán chuẩn không"), tab `ck_ai_pick` của bảng tính. Các mốc kết luận 20/40 phiên không đổi.
- **Kết luận ở mốc định sẵn:** bot chỉ kết luận ở **20 phiên có lựa chọn (sơ bộ)** và **40 phiên**, mỗi mốc tính đúng trên chừng ấy phiên đầu tiên, kèm khoảng tin cậy 90%. Xem kết quả mỗi ngày rồi dừng khi thấy đẹp dễ tưởng nhầm may mắn là tài, nên kết luận ở một mốc không đổi theo các phiên sau. Với nhiễu thực tế của lệnh MUA (±5 điểm % sau 10 phiên), mốc 20 phiên chỉ thấy được khi AI hơn trung bình khoảng 2 điểm %/lệnh trở lên. Chỉ nên cân nhắc dùng tiền thật khi kết quả rõ ràng, và vẫn giữ mức rủi ro nhỏ cho mỗi lệnh.
- **Xem:** `/thamdinh` (phiên gần nhất, ý kiến danh mục, thành tích), `/thamdinh lichsu`, `/thamdinh tuan`, trang web **AI thẩm định tín hiệu** (`/thamdinh`, trong Công cụ): mở đầu bằng **phiếu chọn của phiên** (mã được chọn in lớn, đóng dấu "Đã chọn", giá tín hiệu, cắt lỗ, mục tiêu, lý do, mã nên tránh, model đã trả lời), bảng xếp hạng mọi ứng viên, danh mục, kết quả đo, các lần AI xem cảnh báo, tổng kết tuần, lịch sử và nút chạy ngay. Lệnh và đường dẫn vẫn là `/thamdinh` để thói quen cũ không đổi. Lệnh `/chonbong` và địa chỉ `/chonbong` cũ vẫn dùng được, tự chuyển sang `/thamdinh`.
- **Chạy tay** (nút **Chạy ngay với dữ liệu mới nhất** trên trang, hoặc `/thamdinh chay`): luôn hỏi lại, kể cả khi phiên đã có kết quả, và dùng dữ liệu mới nhất lúc bấm. Dưới nút ghi sẵn bấm lúc này sẽ dùng dữ liệu nào.
  - **Trong phiên (09:15 tới 15:10):** trang sieutinhieu.vn chưa có tín hiệu của hôm nay (chốt sau 15:10), nên ứng viên là các mã **bot ước tính** vừa qua mức đổi sang MUA theo **giá khớp hiện tại** trong 300 mã thanh khoản cao (như `/stvthitruong`), và danh mục tính theo giá khớp. Kết quả ghi là **tạm**: lượt tự động lúc `AI_PICK_TIME` hỏi lại với tín hiệu đã chốt và thay nó (lần hỏi trước vẫn được ghi lại).
  - **Sau 15:10:** tín hiệu đã chốt của hôm nay.
  - **Trước giờ mở cửa hoặc ngày nghỉ:** phiên gần nhất (hôm nay chưa có dữ liệu mới), và nói rõ như vậy.
  - Sau khi bấm, trang hiện ngay dòng "Chạy tay lúc …: phiên …, dữ liệu …", tự tải lại mỗi 10 giây trong lúc chạy, rồi báo kết quả (mã AI chọn) hoặc lỗi.
- **Hạn mức và lỗi:** mỗi lượt hỏi đi qua chuỗi nhà cung cấp của các agent cho riêng 9Router, nên tính vào hạn mức ngày (`LLM_MAX_CALLS_PER_DAY`, `ROUTER9_MAX_CALLS_PER_DAY`, mặc định 60 lượt/ngày cho mọi việc AI), và 9Router lỗi thì nghỉ `ROUTER9_RETRY_SEC` giây như với các agent. Một phiên thường là 1-2 lượt, mỗi lần cảnh báo 1-2 lượt, tổng kết tuần 1 lượt. 9Router không trả lời được thì bot thử lại sau 15, 30, 45 phút rồi bỏ phiên đó và báo một lần. Gemini web có thể mất 1-3 phút một lượt (bot chờ tối đa 5 phút).
- **An toàn:** khoá 9Router không bao giờ được in ra trong tin nhắn lỗi; nội dung trang web AI đọc được coi là dữ liệu, không phải chỉ dẫn; trang web chỉ hiện link http(s) tới các trang tin đã định.

### Cảnh báo trong phiên (không gọi AI)

Các tài khoản ảo vẫn khớp lệnh theo nến ngày sau 15:05 (đúng như kiểm định). Trong phiên, bot chỉ **báo** để bạn xem ngay thay vì đợi báo cáo buổi tối. Mỗi `INTRADAY_INTERVAL_MIN` phút (mặc định 15) trong giờ khớp lệnh liên tục (9:15–11:30, 13:00–14:30), bot đọc giá khớp gần nhất (DNSE) và gửi qua Telegram/Zoom:

- ⛔ mã đang giữ có giá ≤ stop, kèm số cổ phiếu bán được theo T+2 (cổ phiếu mua phiên T chỉ tính từ phiên chiều T+2); 🎯 chạm T1; 🏁 chạm T2; 🔒 giá sàn tính từ giá đóng cửa phiên trước (có thể không bán được). Áp dụng cho tài khoản thật (chế độ `signal`) và tài khoản ảo Quant Engine. Ngày GDKHQ: nếu nguồn đã điều chỉnh lịch sử, stop/T1/T2 được so theo giá đã điều chỉnh (⚖️); nếu chưa, giá thấp hơn giá sàn tính từ giá đóng cửa hôm trước được báo là có thể GDKHQ thay vì chạm stop;
- 🛒 lệnh mua giới hạn hôm nay của Quant Engine đang trong vùng mua, hoặc ⚠️ giá đã dưới stop dự kiến (nên bỏ lệnh);
- 📉 VNINDEX giảm `INTRADAY_VNI_DROP_PCT` % (mặc định 2) và gấp đôi mức đó so với phiên trước;
- 🟢 giá vào vùng **Rẻ** (≤ Base) hoặc 🔺 vào vùng **Đắt** (≥ Bull) của **thẻ định giá bot tự tính** (v1.17.0, mục **Định giá bot tự tính**) cho mọi mã watchlist và mã đang giữ trong Tài sản, **không cần nhập gì**; mã có thẻ anh nhập (`/tsdinhgia`, cả mã không giữ) thì báo theo **thẻ của anh** thay thẻ của bot. Tin ghi rõ "thẻ của bot" (kèm kỳ BCTC, phiên tính, độ tin cậy thấp nếu có, `/dinhgia MÃ`) hay "thẻ anh nhập". Mỗi lần **vào** vùng báo một lần (không theo ngày), tối đa một Rẻ và một Đắt mỗi thẻ mỗi phiên: vùng cuối của mỗi thẻ lưu ở `data/valuation_zones.json` (thẻ của bot dưới khoá `MÃ@bot`), giữ qua ngày và qua khởi động lại; thẻ mới nhập bắt đầu từ vùng lúc lưu, thẻ của bot tính lại với mốc khác (BCTC mới, cổ tức, số cổ phiếu) bắt đầu từ vùng lúc đóng cửa (giá đã ở Rẻ thì không báo «vào vùng Rẻ»); đã báo Rẻ thì giá phải lên quá Base 0,5% mới coi là rời vùng (Đắt: xuống dưới Bull 0,5%), nên giá dao động quanh Base không báo liên tục. **Thẻ của bot** chỉ dùng khi được tính sau 16:00 phiên trước (việc 16:00, việc chạy bù, hoặc một lần xem hôm nay) và chưa tới ngày GDKHQ kế tiếp (tính theo phiên của giá: thẻ xem sáng ngày GDKHQ, giá còn của phiên trước, hết hạn ngay hôm đó); việc 16:00 tính lại mỗi phiên (BCTC mới, qua GDKHQ), không hỏi VCI trong phiên (chỉ thẻ đã lưu và giá khớp); thẻ nào bị bỏ vì chưa tính lại thì log ghi một lần mỗi ngày. Bull của thẻ của bot sát Base (ngân hàng có ROE ổn định: MBB 30/10/2026 Bull chỉ cao hơn Base 0,37%) thì bot báo 🔺 Đắt từ **Base +2%** (tin ghi rõ, thẻ `/dinhgia` cũng ghi), để giá dao động quanh Base không báo cả Rẻ lẫn Đắt. Tắt riêng phần này bằng công tắc **Vùng Rẻ/Đắt theo thẻ của bot** ở `/ai#kenh` (mặc định bật; thẻ anh nhập vẫn báo). **Thẻ anh nhập** hết hạn hoặc đã qua ngày GDKHQ từ ngày nhập (các mốc còn theo giá cũ) thì bot báo một lần rồi dùng lại thẻ của bot (đúng ngày GDKHQ thẻ của bot cũng chờ tính lại sau 16:00, tin nói rõ; không có thẻ của bot thì ngừng báo mã đó); ngày GDKHQ đã công bố được nhớ trước, nên sáng hôm đó VCI lỗi vẫn biết. Các dòng này gửi sau, thành tin riêng, để việc hỏi VCI (lịch GDKHQ của thẻ anh nhập, mỗi thẻ một lần mỗi ngày)/giá từng mã không làm chậm ⛔/🎯/🔒; VCI lỗi thì thẻ anh nhập đó hỏi lại sau một giờ và hôm đó chưa báo vùng tới khi đọc được lịch GDKHQ. Mỗi lần báo được ghi vào kết quả cảnh báo (🟢 Rẻ đúng khi giá 10 phiên sau cao hơn, 🔺 Đắt đúng khi thấp hơn) **tách theo thẻ của bot và thẻ anh nhập** để sau này so độ chính xác (mỗi loại giữ 500 dòng mới nhất riêng, không đẩy mất dòng ⛔/🔴), không gọi AI.

**Giá đóng cửa 14:46** (v1.24.0): phiên ATC khớp xong lúc 14:45 và giá đóng cửa đã chốt, bot kiểm tra **thêm một lượt** trên giá đó (từ 14:46, một lần mỗi phiên): mã chạm stop/T1/T2/giá sàn ở giá đóng cửa được báo ngay, dòng ghi rõ "giá đóng cửa" và tin mở đầu "🔔 Giá đóng cửa 14:46 chạm mức cần để ý", để anh chuẩn bị lệnh phiên tới thay vì đợi báo cáo 15:30. Dùng chung khoá "một lần mỗi ngày": mức đã báo trong phiên không báo lại ở giá đóng cửa. Cùng công tắc với cảnh báo trong phiên.

**Ngày nghỉ lễ** (Tết, 30/4, 1/5, 2/9, 24/11 và các ngày nghỉ bù trong lịch của bot): mọi pha phiên là *đóng cửa* cả ngày (v1.24.0), nên không có lượt đọc giá nào, không có cảnh báo nhầm từ giá phiên trước; tra giá ghi rõ "nghỉ lễ" hay "cuối tuần".

Mỗi cảnh báo khác gửi một lần mỗi ngày, kể cả khi khởi động lại (`data/intraday_alerts.json`). Giá đọc cách nhau vài phút nên có thể bỏ lỡ một cú xuyên stop rất ngắn. Bật/tắt bằng công tắc trên trang **AI & cảnh báo** (`INTRADAY_ALERTS` chỉ là giá trị mặc định). Bộ theo dõi này chạy ở mọi `TRADE_MODE` (kể cả `off`) vì lời nhắc 14:20 của việc treo Tài sản đi ra từ đây, không phụ thuộc công tắc.

### Định giá tham khảo (v1.17.0: bot tự tính, không cần nhập)

**Từ v1.17.0 bot tự tính thẻ theo bố cục hồ sơ PDF và tự báo, anh không phải nhập gì** (Ke của bot khác PDF nên vùng có thể khác) (chi tiết ở mục **Định giá bot tự tính** ngay dưới):

- **Mọi mã, mọi ngành**, mỗi thẻ ghi **độ tin cậy**: cao (ngân hàng, bảo hiểm, chứng khoán, kể cả khi ROE trên 20%), trung bình (doanh nghiệp), thấp (BĐS; doanh nghiệp là công nghệ, có ROE ≥ 20% hoặc vốn chủ tăng ≥ 20%/năm). Ke 12% cho ngân hàng (`VALUATION_KE_BANK`), **13%** cho mã khác (`VALUATION_KE_DEFAULT`).
- **`/dinhgia FPT`** (gõ tắt `/dg`; Zoom `dinhgia FPT`, kênh `/vnbot dinhgia FPT`): vùng, MOS, Bear/eab/Base/Bull, độ nhạy, có gì đổi so với lần xem trước. **`/dinhgia`**: các mã theo dõi xếp theo MOS.
- **Hồ sơ trên web** `/dinhgia/FPT` theo bố cục PDF: độ mới dữ liệu, "30 giây", bảng vùng, Base đứng trên gì, trục Sổ sách–eab–Bear–Base–Bull, độ nhạy, có gì đổi, chỉ số chính, nhãn và ngày từng số, miễn trừ.
- **Tự tính sau 16:00** mỗi phiên cho watchlist, mã đang giữ và mã có thẻ anh nhập; **tự báo** 🟢 Rẻ / 🔺 Đắt trong phiên (không hỏi VCI trong phiên), tắt riêng bằng công tắc **Vùng Rẻ/Đắt theo thẻ của bot** ở `/ai#kenh`.
- **Ngân hàng** so với **trung vị các ngân hàng niêm yết cùng quý** (NIM, CIR, nợ xấu, bao phủ, chi phí tín dụng, CASA, LDR) và hạng ROE 5 năm.
- **Thẻ anh nhập** (`/tsdinhgia`) chỉ còn là **tuỳ chọn**: có thì thay thẻ của bot khi báo vùng cho mã đó, hết hạn thì bot tự quay về thẻ của mình.

Phần v1.16.0 bên dưới (dòng bách phân vị, thẻ ngân hàng trong `/phantich`, `/nhanh`, Output Guard) vẫn giữ nguyên.

Chữ để **đọc**, không vào quyết định: không đổi hành động, cắt lỗ, mục tiêu, ngưỡng, cổng chặn của Quant Engine hay kết quả kiểm định/hiệu chỉnh (không module nào của engine, policy, simulator đọc nó). Ý tưởng lấy từ một hồ sơ định giá CTG (PDF); bot tự tính lại từ dữ liệu VCI, không đọc PDF.

- **Dòng bách phân vị** (báo cáo cơ bản của `/phantich`, mọi mã), ví dụ CTG 30/10/2026: *P/B phiên gần nhất có dữ liệu 1,20 (giá đóng cửa 29/10/2026: 30.700; vốn chủ sở hữu công ty mẹ tới Q2/2026, công bố 19/08/2026): rẻ hơn 74% số phiên từ 05/2018 (2.124 phiên; thấp nhất 0,83, cao nhất 2,22)*. Đọc là: 74% số phiên kể từ khi có BCTC quý có P/B **cao hơn** hôm nay; số càng cao, mã càng rẻ so với **chính lịch sử của nó** (không so với mã khác). P/B cho ngân hàng, chứng khoán, bảo hiểm, BĐS; P/E (LNST công ty mẹ 4 quý) cho mã khác. Mỗi phiên tính bằng giá chưa điều chỉnh × số cổ phiếu của chính phiên đó và sổ sách của quý đã công bố tới phiên đó, nên phân tích ngày cũ không dùng số công bố sau. *Phiên gần nhất có dữ liệu*: chưa có giá đóng cửa của ngày phân tích. Dưới 120 phiên: *chưa đủ dữ liệu*. Dòng P/E, P/B của VCI ghi rõ là theo giá lúc VCI cập nhật, không phải hôm nay.
- **Thẻ định giá ngân hàng** (cuối báo cáo Quant Engine của `/phantich`, dòng 📐 của `/nhanh`, một dòng trong báo cáo cơ bản):
  - **Base** = sổ sách/cp × P/B hợp lý, với **P/B = 1 + (ROE − Ke) / (1 + Ke − (1 − λ)(1 + g))**, λ 0,4, g 0; ROE = trung vị ROE 5 năm đã công bố. **Bear**/**Bull** theo ROE p20/p80 của chính mã (mọi năm từ 2018); **eab** = Base × (1 − 13,7%). Sổ sách/cp = vốn chủ sở hữu công ty mẹ của quý đã công bố, trừ cổ tức tiền có ngày GDKHQ sau ngày khoá sổ quý, chia số cổ phiếu lưu hành của phiên (qua ngày chia thưởng vẫn đúng).
  - Vùng: **Rẻ** khi giá ≤ Base, **Đắt** khi giá ≥ Bull, còn lại **Hợp lý**; MOS = (Base − giá)/Base.
  - **Ke** (chi phí vốn chủ sở hữu) mặc định **12%**, đổi bằng `VALUATION_KE_BANK` (%, 4-30). Base rất nhạy với Ke nên thẻ luôn in Base ở Ke ±2 điểm; hồ sơ PDF dùng 7,94%, cho Base CTG cao hơn khoảng 8,5%.
  - Mỗi dòng có **nhãn và ngày**: `[FACT dd/mm]` số trong BCTC và sự kiện, `[THỐNG KÊ dd/mm]` trung vị, phân vị, kết quả mô hình; **PHÁN ĐOÁN** chỉ dành cho chữ do AI viết (AI được dặn giữ nguyên nhãn khi trích). Đầu thẻ ghi giá phiên, kỳ BCTC, ngày công bố và **hạn dùng**: tới khi có BCTC quý mới hoặc tới ngày GDKHQ kế tiếp.
  - **Output Guard**: giá trị hợp lý, Base, Bear, Bull, eab mà AI nêu (cả trong báo cáo cơ bản) phải khớp thẻ ±0,5%, nếu không thì bị gắn cảnh báo *giá trị hợp lý không có trên thẻ định giá*. Mốc đã có trong dữ liệu (hỗ trợ, kháng cự, kế hoạch của Quant) đứng sau Bull/Bear là kịch bản, không bị bắt; mã không phải ngân hàng thì Bull/Bear là hai phe tranh luận; giá trị hợp lý VCI/CTCK nêu là quan điểm bên ngoài.
  - Ví dụ `/nhanh CTG` ngày 30/10/2026: `📐 Định giá tham khảo (không vào quyết định): Bear 26.236 · Base 27.643 · Bull 28.066 → Đắt: giá 30.700 (phiên 29/10) trên Base 11,1%. Ke 12% đặt tay (Ke 10%-14%: Base 28.749-26.619), BCTC Q2/2026`.
  - Báo cáo của `/phantich`, dòng 📐 của `/nhanh` và Output Guard: chỉ ngân hàng (ICB 8300 theo danh sách mã của VCI; ở đó Bull/Bear của mã khác là hai phe tranh luận). Từ v1.17.0 mọi mã có thẻ ở `/dinhgia` (mục dưới). Giá từ 2018 lấy một lần (lần đầu một mã khoảng 10-15 giây), sau đó mỗi ngày chỉ lấy thêm phiên mới (`data/cache/valuation/`; mã không dùng quá 30 ngày thì xoá, lần sau lấy lại). Phiên VCI chưa đăng lấy từ giá của engine, trừ ngày GDKHQ chia thưởng/cổ tức cổ phiếu/phát hành thêm (số cổ phiếu đổi đúng ngày đó): khi ấy dòng P/B và thẻ dùng phiên trước.
- **Thẻ anh nhập, tuỳ chọn** (`/tsdinhgia CTG 27904 30164 33309 [eab 26039] [han 30/10/2026] [nguon ...]` · `/tsdinhgia CTG xoa` · `/tsdinhgia`, cả trên trang `/taisan`; chi tiết ở bảng lệnh **Tài sản**): từ v1.17.0 bot tự tính thẻ và tự báo vùng (mục dưới), không cần nhập; thẻ anh nhập **thay** thẻ của bot cho mã đó. Mã nào cũng được, không cần đang giữ, bán hết vẫn còn. Trong phiên bot báo 🟢 khi giá **vào** vùng Rẻ, 🔺 khi vào vùng Đắt theo thẻ này, mỗi lần vào vùng một lần, vùng đệm 0,5% (xem **Cảnh báo trong phiên** ở trên); thẻ hết hạn hoặc đã qua ngày GDKHQ thì báo một lần rồi quay về thẻ của bot.

### Định giá bot tự tính (v1.17.0)

Bot **tự tính** thẻ định giá như hồ sơ PDF cho **mọi mã** và **tự báo** khi giá vào vùng Rẻ/Đắt, không cần nhập; thẻ anh nhập (`/tsdinhgia`) thành tuỳ chọn: nằm cạnh thẻ của bot (không bao giờ hiện như thẻ của bot) và thay thẻ của bot khi báo vùng cho mã đó. Chỉ để đọc: không đổi hành động, cắt lỗ, mục tiêu hay cổng chặn của Quant.

- **Cùng một mô hình** cho mọi mã: Base = sổ sách/cp × [1 + (ROE − Ke)/(1 + Ke − (1 − λ)(1 + g))], Bear/Bull theo ROE p20/p80 năm của chính mã, eab = Base × (1 − 13,7%), λ 0,4, g 0. Mã không phải ngân hàng: Bull không thấp hơn Base với Ke trừ 2 điểm (dòng độ nhạy), vì ROE tăng đều đặt p80 sát trung vị (FPT 30/10/2026: Bull chỉ cao hơn Base 0,17%) và vùng Hợp lý biến mất; thẻ ghi rõ khi Bull lấy theo cách này. Thẻ ngân hàng giữ cách tính v1.16.0. **Ke** ngân hàng 12% (`VALUATION_KE_BANK`), mã khác **13%** (`VALUATION_KE_DEFAULT`: thêm 1 điểm vì không có lợi thế tiền gửi và luật vốn giữ lợi nhuận, lợi nhuận chu kỳ hơn; giữa khoảng 12-15% các CTCK hay dùng, chưa kiểm chứng).
- **Hồ sơ** theo bản đồ ngành, mã ngoài bản đồ theo mã ICB của VCI: ngân hàng (8300), bảo hiểm (8500), chứng khoán (8700), bất động sản (8600), còn lại "doanh nghiệp".
- **Độ tin cậy** in trên mỗi thẻ: **cao** cho ngân hàng, bảo hiểm, chứng khoán (sổ sách là tài sản tài chính, là neo giá trị); **thấp** cho BĐS (quỹ đất, dự án ghi giá gốc, lợi nhuận theo đợt bàn giao); **trung bình** cho doanh nghiệp khác, xuống **thấp** khi là công ty công nghệ (ICB 9500), ROE bền vững ≥ 20% (lợi thế có thể bền hơn λ 0,4 giả định) hoặc vốn chủ tăng ≥ 20%/năm trong 3 năm (g 0 bỏ qua tăng trưởng); mọi hồ sơ trừ ngân hàng xuống **thấp** khi có năm ROE dưới −Ke (lỗ nặng: DLG 2023 −86,6%); thẻ ghi rõ lý do. ROE p20 thấp tới mức P/B ra âm (dưới −40%) thì Bear giữ 0 và thẻ nói vì sao.
- **Không lập thẻ** (và nói vì sao) khi vốn chủ sở hữu công ty mẹ ≤ 0, chưa đủ 3 năm ROE đã công bố, LNST công ty mẹ 4 quý ≤ 0 hoặc ROE bền vững ≤ 0.
- **`/dinhgia FPT`** (Telegram, Zoom gõ `dinhgia FPT` hoặc `/vnbot dinhgia FPT` trong kênh; gõ tắt `dg`): vùng và MOS, Bear/eab/Base/Bull, P/E và/hoặc P/B so với mọi phiên từ 2018, Base đứng trên gì, độ nhạy Ke ±2 điểm, độ tin cậy, kỳ BCTC và hạn dùng, **có gì đổi so với lần xem trước** (mốc đổi từ 0,3%, đổi vùng, BCTC mới, đổi giả định; "không đổi" nếu không có gì), thẻ anh nhập và Base lệch bao nhiêu (không tính lệch khi thẻ anh nhập đã qua ngày GDKHQ). Thẻ độ tin cậy thấp ghi "(tin cậy THẤP)" ngay cạnh vùng. **`/dinhgia`**: bảng các mã theo dõi xếp theo MOS (rẻ nhất so với Base trước, thẻ tin cậy thấp xếp sau), mã không lập thẻ kèm lý do. "⏳ Đang tính" chỉ gửi khi bot thật sự phải hỏi VCI. Tin dài tự chia theo giới hạn 3.900 ký tự của Telegram.
- **Trang web** `/dinhgia` (bảng như lệnh, ô gõ mã bất kỳ) và `/dinhgia/FPT` theo bố cục hồ sơ PDF: độ mới của dữ liệu, "30 giây" (MOS, P/B/P/E hôm nay so với lịch sử, eab, Bear), bảng vùng Rẻ/Hợp lý/Đắt, Base đứng trên gì (và ROE mà giá hôm nay ngầm định), trục Sổ sách – eab – Bear – Base – Bull, sổ sách và ROE từng năm, độ nhạy Ke, có gì đổi, chỉ số chính (ngân hàng: so với **trung vị mọi ngân hàng niêm yết cùng kỳ** và hạng ROE 5 năm), thẻ anh nhập, lời miễn trừ; số nào cũng kèm nhãn FACT/THỐNG KÊ và ngày. Mã chưa tính thì trang chờ tối đa 8 giây rồi báo "đang tính" và tự tải lại.
- **Sau 16:00 mỗi phiên** bot tự tính thẻ của watchlist, mã đang giữ trong Tài sản và mã có thẻ anh nhập (luồng riêng, 2 mã một lúc, qua cầu dao VCI; mã đã tính với giá phiên hôm nay, hoặc không lập thẻ khi tính sau 16:00, thì bỏ qua; mã lỗi hoặc chưa có giá hôm nay thử lại sau hơn 1 giờ, tối đa 3 lượt; VCI lỗi khi lấy giá lần đầu của một mã là lỗi, không phải "không lập thẻ"), rồi đọc chỉ số của mọi ngân hàng niêm yết một lần trong ngày nếu có ngân hàng trong danh sách (đọc lỗi hoặc VCI không trả ngân hàng nào thì không lưu và thử lại như mã lỗi; trang ngân hàng dùng lần đọc gần nhất). Log ghi tổng thời gian. Mã không trong danh sách này chỉ được tính khi có người xem. Một lần xem trước 16:00 (kể cả sau khi có giá đóng cửa) được việc 16:00 tính lại. Bot tắt vào tối đó (khởi động lại, triển khai) thì lần chạy sau **chạy bù** việc của phiên trước ngay, trước phiên kế tiếp, để cảnh báo vùng không im cả phiên.
- **Ngân hàng so với các ngân hàng** (đề xuất 3 của hồ sơ CTG): NIM, chi phí/thu nhập (CIR), nợ xấu (NPL), bao phủ nợ xấu, chi phí tín dụng (dự phòng/dư nợ), CASA, LDR của quý mới nhất đã công bố, kèm **cùng kỳ** năm trước, so với **trung vị các ngân hàng niêm yết (ICB 8300) đã công bố đúng quý đó** và **hạng N/M** theo chiều của chỉ số (CIR, NPL, chi phí tín dụng: thấp là tốt; LDR không xếp hạng); ngày 30/10/2026 có 15 ngân hàng đã ra Q3 và 12 ngân hàng còn Q2, nên CTG (Q2) so với 27 ngân hàng Q2, không trộn kỳ; số ngân hàng đã có kỳ mới hơn được ghi rõ. Thêm **ROE trung vị 5 năm** (chính là ROE bền vững của thẻ) và hạng trong mọi ngân hàng. Số VCI giữ nguyên định nghĩa: NIM và chi phí tín dụng là 4 quý gần nhất (nhiều báo cáo dùng quý quy năm), dấu âm VCI trả cho CIR, bao phủ, chi phí tín dụng được bỏ, số 0 (VCI chưa có số) không tính; CAR không hiện (VCI ghi 0 phần lớn các quý). Kiểm live 30/10/2026: CTG CIR 24,1% (trung vị 35,2%, hạng 3/27), NPL 1,20% (1,87%, 6/27), bao phủ 134,0% (66,8%, 3/27), ROE 5 năm 17,1% (14,9%, hạng 11/27) - số của chính CTG khớp hồ sơ PDF; trung vị là của bot, không khớp PDF tới 0,1 điểm. Việc 16:00 đọc mọi ngân hàng một lần mỗi ngày (khi watchlist, Tài sản hoặc thẻ anh nhập có một ngân hàng) và lưu kèm ngày công bố từng quý, từng năm (`data/cache/valuation/peers-8300-NGÀY.json`), nên một ngày trong quá khứ cũng được trả lời **đúng thời điểm** (chỉ quý và năm đã công bố tới ngày đó); trang, lệnh và AI không bao giờ tự hỏi VCI cho các ngân hàng khác. Có ở trang `/dinhgia/MÃ` (bảng: chỉ số · mã · trung vị cùng kỳ · hạng/ghi chú · nhãn và ngày), một dòng 🏦 trong `/dinhgia MÃ`, và hai dòng trong báo cáo cơ bản cho AI (`get_fundamentals`, chỉ để đọc).
- **Tự báo vùng trong phiên:** xem **Cảnh báo trong phiên** ở trên (thẻ của bot cho watchlist và mã đang giữ, thẻ anh nhập thay khi có, công tắc riêng ở `/ai#kenh`).
- **Tin 📐 đổi vùng** ngay khi việc 16:00 xong (Telegram và Zoom như báo cáo): các mã mà việc đó thấy **đổi vùng** so với tối trước (theo giá đóng cửa, cùng luật với cảnh báo trong phiên: Đắt từ Base +2% khi Bull sát Base, rời vùng khi qua mốc 0,5%; kèm giá, Base, Bull), một lần mỗi phiên (`data/valuation_zone_changes.json`, giữ cả vùng của từng mã); không còn nằm trong báo cáo watchlist 15:30 của phiên sau.
- **Lưu** mỗi (ngày, mã) một dòng trong bảng `valuations` của kho dữ liệu (`data/bot.db` hoặc PostgreSQL; tải CSV/JSON ở `/dulieu`); kho tắt (`STORE=0`) thì lưu `data/valuation_cards.json`. "Lần xem trước" là dòng gần nhất của một ngày trước hôm nay.

### Bật/tắt kênh thông báo và đổi vốn tài khoản ảo trên web

- Trang **AI & cảnh báo** (`/ai`), thẻ **Kênh thông báo** (`/ai#kenh`): công tắc bật/tắt thật cho *Telegram · thông báo* (báo cáo, AI phản biện, cảnh báo; lệnh Telegram vẫn được trả lời khi tắt), *Zoom · thông báo*, *Zoom · nhận lệnh*, *Cảnh báo trong phiên*, *Vùng Rẻ/Đắt theo thẻ của bot* (trong cảnh báo trong phiên; mặc định bật, thẻ anh nhập vẫn báo khi tắt) và *Altcoin · thông báo* (tin của bot Altcoin, mở đầu “🪙 Altcoin ›”, tới cùng chat Telegram và Zoom như tin Cổ phiếu; Telegram/Zoom tắt thì tin Altcoin cũng không qua kênh đó). Lưu trong `data/channels.json`, giữ qua lần khởi động lại. Kênh chưa cấu hình hiện "chưa cấu hình".
- Trang **Bot giao dịch** (`/bot`), thẻ **Vốn tài khoản ảo**: nhập vốn mới (tối thiểu 10 triệu), chọn tài khoản (Phòng thủ, Quant Engine, Động lượng), đánh dấu ô xác nhận rồi bấm **Đổi vốn**. Tài khoản được chọn bắt đầu lại từ đầu với vốn mới từ lần chạy phiên tới (bấm "Chạy phiên ngay" để bắt đầu luôn); sổ cũ được giữ lại thành `data/trading/<file>.reset-<thời điểm>`. Vốn mới lưu trong `data/trading/paper_capital.json` và thay cho `PAPER_CAPITAL`. Không đổi được khi bot đang chạy phiên.

### Zoom Team Chat

Ngang hàng Telegram, làm y như bot OKX (`vnbot/zoom.py`, `vnbot/pages.py`):

- **Thông báo** (báo cáo hằng ngày, AI phản biện, cảnh báo trong phiên) gửi vào Zoom qua Incoming Webhook (`ZOOM_WEBHOOK_URL`, `ZOOM_WEBHOOK_TOKEN`; trong kênh gõ `/inc connect vnbot`) và/hoặc chatbot tới JID đã ghép đôi.
- **Gõ lệnh trong Zoom** giống Telegram, bỏ dấu `/`: `nhanh FPT`, `dinhgia FPT`, `phanbien HPG`, `phantich FPT`, `danhmuc`, `trangthai`, `trogiup`... Trong kênh: `/vnbot nhanh FPT`. Lệnh Altcoin cũng gõ ở đây: `alt status` (trong kênh: `/vnbot alt status`). Bảng đủ: mục **Lệnh trên Telegram và Zoom**.
- **Ghép đôi đúng một tài khoản** như bot OKX: người lạ nhắn bot bị từ chối, bạn được báo JID của họ qua Telegram; gõ `/zoompair <JID> [tên]` hoặc bấm **Ghép đôi** trên trang `/zoom`. `/zoomstatus` xem, `/zoomxoa` gỡ (chỉ trên Telegram). `ZOOM_ALLOWED_USERS` (JID/email) được tự ghép đôi ở tin nhắn đầu. Gỡ app khỏi Zoom thì bot tự xoá ghép đôi.

**Các trang phục vụ Zoom** (có sẵn trong bot):

| Trang | Dùng cho ô nào trên Marketplace |
|---|---|
| `/zoom/oauth/callback` | OAuth Redirect URL + OAuth Allow List |
| `/webhook/zoom` (hoặc `/zoom/bot`) | Bot endpoint URL, Event notification endpoint, Deauthorization endpoint |
| `/privacy` | Privacy Policy URL |
| `/terms` | Terms of Use URL |
| `/support` | Support URL |
| `/docs` | Documentation URL / Home URL |
| `/data-deletion` | Hướng dẫn xoá dữ liệu |
| `/zoom/install` | Nút "Thêm vào Zoom" |
| `/zoom` | Trang cấu hình (cần mật khẩu web): đúng các URL theo `PUBLIC_URL` kèm nút Chép, kiểm tra biến môi trường, trạng thái cài đặt/ghép đôi, người đang chờ ghép đôi, 20 request Zoom gần nhất (chữ ký đúng/sai và vì sao) |

Các trang công khai song ngữ Việt–Anh, không đặt cookie. Botkeep đã có HTTPS (ví dụ `https://vn.bot-keep.xyz`) nên chatbot chạy được ngay trên Botkeep.

**Cài đặt (Local Test):**
1. Đặt `PUBLIC_URL` (ví dụ `https://vn.bot-keep.xyz`), `SUPPORT_EMAIL`, rồi Restart.
2. Đăng nhập web, mở `<PUBLIC_URL>/zoom`, làm theo 7 bước và bấm "Chép" từng URL dán vào marketplace.zoom.us (General App → bật Team Chat → Chatbot, slash command `vnbot`).
3. Điền `ZOOM_CLIENT_ID`, `ZOOM_CLIENT_SECRET` (Development), `ZOOM_BOT_JID`, `ZOOM_SECRET_TOKEN`, `ZOOM_ACCOUNT_ID`, Restart, bấm **Validate** endpoint trên Marketplace (trang `/zoom` ghi lại request Validate).
4. Local Test → **Add App Now** → Allow → về trang callback báo "Đã cài thành công".
5. Zoom → Team Chat → Apps → nhắn `trangthai` → Telegram báo JID → gõ `/zoompair <JID>` (hoặc bấm Ghép đôi trên `/zoom`).

**Một bot Telegram, một app Zoom cho cả Cổ phiếu và Altcoin:** bot Altcoin (OKX) chạy kèm trên cùng server không có token Telegram hay app Zoom riêng. Lệnh của nó gõ `/alt <lệnh>` trên bot Telegram này và `alt <lệnh>` trong app Zoom này; thông báo của nó tới cùng các chat và cùng người ghép đôi Zoom, mở đầu “🪙 Altcoin ›”. Không cần app thứ hai, không mượn app nào.

File báo cáo HTML chỉ gửi qua Telegram; trên Zoom bot gửi kèm link trang web.

## 7. Hàng đợi và bảo vệ quota

- Mỗi lúc chạy **một** mã; yêu cầu khác xếp hàng.
- Yêu cầu **trùng mã và ngày** với một lượt đang chờ/đang chạy được **gộp** vào lượt đó: ai hỏi cũng nhận kết quả, AI chỉ chạy một lần.
- Web + Telegram chỉ được có tối đa `MAX_PENDING` (mặc định 10) lượt chờ; vượt thì báo "Hàng đợi đầy". Lượt tự động hằng ngày không bị giới hạn này.
- Trang web **bắt buộc mật khẩu**; form gửi từ trang web khác bị từ chối (chống CSRF); trang không cho nhúng vào iframe.
- Bot chỉ phục vụ id trong `TELEGRAM_ALLOWED_IDS`.

## 8. Tầng AI dự phòng

Mỗi lượt gọi AI đi theo `PROVIDER_ORDER` (mặc định `router9,groq,openrouter,xai`; nhà cung cấp chưa có key tự bỏ qua):

- Lỗi kết nối, timeout, lỗi máy chủ hoặc bị từ chối yêu cầu → chuyển ngay sang nhà cung cấp kế tiếp.
- Bị 429 (hết quota) → nghỉ theo `Retry-After`, hoặc `LLM_QUOTA_COOLDOWN_SEC` (mặc định 300 s).
- Key bị từ chối → nghỉ 1 giờ. 9Router lỗi → nghỉ `ROUTER9_RETRY_SEC` (mặc định 900 s).
- Khi tất cả đang nghỉ hoặc hết hạn mức, lượt gọi **báo lỗi ngay, không gửi gì** (trước đây vẫn thử lần lượt, chính điều này làm gateway đang quá tải bị dồn thêm). `LLM_TRY_RESTING=1` để quay lại cách cũ.
- Không retry bên trong SDK: một lượt gọi chỉ gửi một yêu cầu tới mỗi nhà cung cấp.
- Tối đa `LLM_MAX_CONCURRENT` (mặc định 2) yêu cầu cùng lúc.
- Hạn mức ngày (giờ VN, giữ qua lần khởi động lại trong `data/llm_usage.json`): tổng `LLM_MAX_CALLS_PER_DAY` (mặc định 60) và riêng từng nhà cung cấp `<TÊN>_MAX_CALLS_PER_DAY` (`ROUTER9_`, `GROQ_`, `OPENROUTER_`, `XAI_`; OpenRouter mặc định 45, dưới mức 50 lượt/ngày của gói free; 0 = không giới hạn). Nhà cung cấp hết hạn mức được bỏ qua tới hôm sau; hết tổng hạn mức thì mọi lượt gọi AI báo lỗi tới hôm sau; `/phantich` bị từ chối ngay khi hạn mức còn lại dưới 25 lượt (bạn vẫn nhận quyết định của Quant Engine). `/trangthai` và trang web hiện số lượt đã dùng.

- Khoảng nghỉ tối thiểu giữa hai lượt gọi tới cùng một nhà cung cấp: `<TÊN>_MIN_INTERVAL_SEC` (mặc định 0). Các lượt gọi cùng lúc xếp hàng lần lượt, không tới dồn một lúc.

**9Router đứng sau một tài khoản ChatGPT free** (vd chatgpt2api giả lập Codex): một tài khoản free chỉ chịu được ít lượt mỗi giờ, trả lời chậm, và dễ bị đánh dấu khi nhận nhiều yêu cầu dồn dập. Nên đặt:

```
DAILY_AI_MODE=critic             # 1 lượt gọi mỗi mã, chỉ là chat thường (không tool, không JSON mode)
DAILY_AI_MAX=5
LLM_MAX_CONCURRENT=1
ROUTER9_MIN_INTERVAL_SEC=30
ROUTER9_MAX_CALLS_PER_DAY=40     # chỉnh theo mức tài khoản chịu được
ROUTER9_RETRY_SEC=1800           # 9Router lỗi thì nghỉ 30 phút, chuyển sang OpenRouter
LLM_CALL_TIMEOUT_SEC=180
```

`/phantich` (chuỗi agent) cần gọi tool và structured output, mỗi mã khoảng 25 lượt: với tài khoản free nên hạn chế, dùng `/phanbien` thay thế. Bộ giả lập nào không hỗ trợ tool calling thì lượt đó báo lỗi và chuyển sang nhà cung cấp kế tiếp.

Một lượt phân tích đầy đủ tốn khoảng 15-35 lượt gọi AI (4 analyst kèm các vòng gọi tool, Bull/Bear, Research Manager, Trader, 3 góc nhìn rủi ro, Portfolio Manager). Giảm `MAX_TOOL_ROUNDS` nếu cần tiết kiệm thêm.

`QUICK_MODEL` / `DEEP_MODEL` chọn model trên 9Router cho hai tầng (tầng deep dùng cho Research Manager và Portfolio Manager); trống là `ROUTER9_MODEL`, mặc định `auto` (9Router tự chọn model). Các nhà cung cấp khác dùng `GROQ_MODEL`, `OPENROUTER_MODEL`, `XAI_MODEL`.

**OpenRouter** mặc định `OPENROUTER_MODEL=auto`: bot đọc danh sách model `:free` OpenRouter đang có (không tốn lượt, làm mới 12 giờ, lưu ở `data/openrouter_models.json`), xếp theo cùng thứ tự với Altcoin, mỗi lượt hỏi thử tối đa `OPENROUTER_MAX_TRIES` (3) model. Model bị gỡ (404), không hợp lệ hay bị từ chối thì bỏ qua 6 giờ, model báo bận “upstream” bỏ qua 10 phút, và model kế tiếp trả lời mà OpenRouter không phải nghỉ; 429 khác (hết lượt của khoá) thì OpenRouter nghỉ như cũ. Ghi model cụ thể (`a/b:free`) để chỉ dùng model đó, thêm `,auto` để có dự phòng.

**Dùng chung với Altcoin** (`ALTCOIN_ENABLED=1`): hai bot ghi lượt gọi và lúc nghỉ của từng nhà cung cấp vào `data/ai_share/` (mỗi bot một file, không chứa khoá). Nhà cung cấp hai bot dùng **cùng khoá** thì lượt của cả hai tính chung vào hạn mức ngày của Cổ phiếu (vd OpenRouter 45, dưới 50 lượt/ngày của gói free), và bot này cho nhà cung cấp nghỉ (429, sai khoá, 9Router sập) thì bot kia cũng không gọi vào cho tới hết lúc nghỉ. `/ai`, `/trangthai` hiện lượt của Altcoin cạnh lượt của Cổ phiếu, model **thật** đã trả lời (9Router `auto` → model nó chọn) và thẻ AI của Altcoin; `/phienban` có phiên bản Altcoin.

## 9. Toàn bộ biến môi trường

Phần lớn các biến dưới đây (trừ khoá, token và mật khẩu) sửa được ngay trên trang **Cài đặt** (`/caidat`); giá trị đặt trên web được ưu tiên hơn biến môi trường.

| Biến | Mặc định | Ý nghĩa |
|---|---|---|
| `PROVIDER_ORDER` | `router9,groq,openrouter,xai` | Thứ tự dự phòng AI |
| `ROUTER9_BASE_URL`, `ROUTER9_API_KEY`, `ROUTER9_MODEL` | - / - / `auto` | 9Router (`auto`: 9Router tự chọn model; Altcoin dùng chung) |
| `GROQ_API_KEY`, `GROQ_MODEL` | - / `openai/gpt-oss-20b` | Groq |
| `OPENROUTER_API_KEY`, `OPENROUTER_MODEL` | - / `auto` | OpenRouter (`auto`: các model `:free` đang có, xếp như Altcoin) |
| `OPENROUTER_MAX_TRIES` | 3 | Số model OpenRouter thử tối đa trong một lượt hỏi |
| `XAI_API_KEY`, `XAI_MODEL` | - / `grok-4-fast` | Grok (tuỳ chọn) |
| `QUICK_MODEL`, `DEEP_MODEL` | `ROUTER9_MODEL` | Model 9Router cho từng tầng |
| `LLM_QUOTA_COOLDOWN_SEC` | 300 | Nghỉ khi 429 không có Retry-After |
| `ROUTER9_RETRY_SEC` | 900 | Nghỉ khi 9Router lỗi |
| `LLM_CALL_TIMEOUT_SEC` | 120 | Timeout mỗi lượt gọi AI |
| `LLM_MAX_CALLS_PER_DAY` | 60 | Tổng lượt gọi AI mỗi ngày (0 = không giới hạn) |
| `ROUTER9_MAX_CALLS_PER_DAY`, `GROQ_…`, `OPENROUTER_…`, `XAI_…` | 0, OpenRouter 45 | Hạn mức ngày từng nhà cung cấp (0 = không giới hạn) |
| `LLM_MAX_CONCURRENT` | 2 | Số lượt gọi AI chạy cùng lúc |
| `ROUTER9_MIN_INTERVAL_SEC`, `GROQ_…`, `OPENROUTER_…`, `XAI_…` | 0 | Số giây tối thiểu giữa hai lượt gọi tới nhà cung cấp đó |
| `LLM_TRY_RESTING` | 0 | 1 = vẫn gọi nhà cung cấp đang nghỉ khi không còn ai khác |
| `TELEGRAM_TOKEN` | - | Token bot (bỏ trống = tắt bot) |
| `TELEGRAM_ALLOWED_IDS` | - | Id được dùng bot |
| `TELEGRAM_REPORT_CHAT_IDS` | = allowed ids | Nơi nhận báo cáo hằng ngày |
| `WEB_PASSWORD` | - | **Bắt buộc** để mở trang web |
| `PUBLIC_URL` | - | Địa chỉ web, để bot gửi link báo cáo |
| `SERVER_PORT` / `PORT` / `APP_PORT` | 8080 | Cổng web (đọc theo thứ tự này) |
| `WATCHLIST` | - | Watchlist ban đầu (chỉ dùng lần chạy đầu) |
| `DAILY_REPORT_TIME` | `15:30` | Giờ phân tích watchlist tự động (HH:MM, giờ VN) |
| `INTRADAY_ALERTS` | 1 | Cảnh báo trong phiên (không gọi AI) |
| `HOIDAP` | 1 | Người đồng hành: tin nhắn tự nhiên và `/hoi` được trả lời theo số liệu của bot (1 lượt AI); 0 = tin lạ trả bảng lệnh |
| `INTRADAY_INTERVAL_MIN` | 15 | Số phút giữa hai lần kiểm tra trong phiên (tối thiểu 5) |
| `INTRADAY_VNI_DROP_PCT` | 2 | VNINDEX giảm bao nhiêu % thì báo (báo thêm khi giảm gấp đôi) |
| `INTRADAY_EARLY` | 0 | 1 = đẩy lại 🟠 (đổi chiều sớm trong phiên) cho mã đang giữ; mặc định chỉ ghi và hiện ở báo cáo 15:30 |
| `TAISAN_RISK_PCT` | 2 | Một lệnh mua được lỗ tối đa bao nhiêu % tài sản nếu chạm cắt lỗ (`/tskiemtra`) |
| `TAISAN_OPEN_RISK_PCT` | 6 | Trần của mọi cắt lỗ cộng lại (% tài sản) |
| `TAISAN_MAX_WEIGHT_NEW` | 30 | Một mã tối đa bao nhiêu % tài sản sau khi mua (không quá ngưỡng nguy hiểm `/tsnguong`) |
| `VALUATION_KE_BANK` | 12 | Ke (%/năm, 4-30) của thẻ định giá ngân hàng; chỉ đổi số tham khảo, không đổi quyết định (mục **Định giá tham khảo**) |
| `VALUATION_KE_DEFAULT` | 13 | Ke (%/năm, 4-30) của thẻ định giá mọi mã không phải ngân hàng (mục **Định giá bot tự tính**) |
| `ZOOM_WEBHOOK_URL`, `ZOOM_WEBHOOK_TOKEN` | - | Gửi thông báo vào một kênh Zoom (Incoming Webhook) |
| `ZOOM_CLIENT_ID`, `ZOOM_CLIENT_SECRET`, `ZOOM_BOT_JID`, `ZOOM_ACCOUNT_ID` | - | Chatbot Zoom (thông báo tới JID đã ghép đôi, nhận lệnh) |
| `ZOOM_TO_JID` | - | Gửi thông báo (cả của Altcoin) tới JID này thay cho JID đã ghép đôi |
| `ZOOM_SECRET_TOKEN`, `ZOOM_VERIFICATION_TOKEN` | - | Nhận lệnh gõ trong Zoom tại `/webhook/zoom` (cả lệnh `alt …` của Altcoin); Verification Token là cơ chế cũ |
| `ZOOM_ALLOWED_USERS` | - | JID/email được tự ghép đôi ở tin nhắn đầu |
| `SUPPORT_EMAIL` | - | Email liên hệ trên `/privacy`, `/support` |
| `SCAN_UNIVERSE` | `vn100` | Rổ mã lượt quét 15:30 xét, luôn cộng watchlist: `vn100`, `vn30`, `watchlist` |
| `DAILY_AI_MODE` | `critic` | Lượt tự động gọi AI thế nào: `critic` (1 lượt/mã), `full` (chuỗi agent, ~25 lượt/mã), `off` |
| `DAILY_AI_MAX` | 5 | Số mã watchlist được gửi AI mỗi ngày (0 = không gọi AI ở lượt tự động) |
| `DAILY_AI_ACTIONS` | `BUY,SELL` | Hành động của Quant Engine đáng để hỏi AI |
| `TRADE_TIME` | `DAILY_REPORT_TIME` nếu ≥ 15:05, ngược lại `15:30` | Giờ bot giao dịch + hiệu chỉnh chạy (HH:MM, giờ VN); giá trị trước 15:05 được nâng lên 15:05 |
| `MAX_PENDING` | 10 | Số lượt chờ tối đa từ web/Telegram |
| `TRADE_MODE` | `paper` | `paper` / `signal` / `off` |
| `PAPER_CAPITAL` | 1.000.000.000 | Vốn tài khoản ảo (VND) |
| `UNIVERSE_VN30` | 1 | 1 = rổ VN30 + watchlist; 0 = chỉ watchlist |
| `AUTO_CALIBRATE` | 1 | Tự hiệu chỉnh ngưỡng Quant Engine và Động lượng mỗi đêm (Phòng thủ không tự chỉnh). Đang đo: đặt `0`; ngưỡng đổi giữa đợt thì bot báo (xem *Tham số đóng băng*) |
| `BENCH_ETF` | `E1VFVN30` | Mã ETF của mốc mua-giữ (v1.25.0): toàn bộ vốn ảo mua ở giá đóng cửa phiên bắt đầu, lô 100, phí mua; NAV theo giá điều chỉnh cổ tức |
| `BENCH_ETF_START` | trống | Ngày bắt đầu mốc ETF (YYYY-MM-DD); trống = phiên đầu tiên bot chạy sau khi cập nhật |
| `SHEETS_ID` | trống | Id bảng tính Google Sheets `BotLab` (trong URL). Cùng khoá (biến `SHEETS_SA_JSON` hoặc tệp `data/botlab-key.txt`) mới bật bản sao (v1.25.0); Altcoin dùng chung khi không có `ALT_SHEETS_ID` (v1.25.2) |
| `SHEETS_SA_JSON` | trống | File JSON key của service account Google (dán nguyên, hoặc base64 của nó cho gọn một dòng); chia sẻ bảng tính cho `client_email` quyền chỉnh sửa. **Không dán key vào chat**. Không đặt thì bot tìm tệp `data/botlab-key.txt` rồi `data/botlab-key.json` (v1.25.2) |
| `SHEETS_SA_FILE` | trống | Đường dẫn tệp khoá khác mặc định (tuyệt đối, hoặc trong `DATA_DIR`), v1.25.2 |
| `SIGNAL_STRATEGY` | `factor` | Chiến lược cho tín hiệu thật: `factor` (Phòng thủ) / `momentum` / `engine` |
| `DATA_DIR` | `data` | Thư mục dữ liệu (cache, báo cáo, jobs) |
| `MAX_DEBATE_ROUNDS`, `MAX_RISK_ROUNDS` | 1 / 1 | Số vòng tranh luận |
| `MAX_TOOL_ROUNDS` | 8 | Số lượt gọi tool tối đa của mỗi analyst |
| `KEEP_REPORTS` | 60 | Số thư mục báo cáo giữ lại |
| `CACHE_MAX_AGE_DAYS` | 3 | Xoá cache giá cũ hơn số ngày này (giá từ 2018 cho định giá: 30 ngày không dùng) |
| `AI_PICK` | 1 | 0 = tắt **AI thẩm định tín hiệu** (cần 9Router và `SIEUTINHIEU=1`) |
| `AI_PICK_MODEL` | `gmw/gemini-pro` | Model chính (chọn mã buổi chiều); Gemini web (`gmw/…`) tự tìm tin trên web |
| `AI_PICK_MODEL_FAST` | `gmw/gemini-flash` | Model nhanh (cảnh báo, tổng kết tuần) và dự phòng khi model kia lỗi |
| `AI_PICK_TIME` | `15:50` | Giờ chọn mỗi ngày giao dịch (không sớm hơn 15:10) |
| `AI_PICK_BOT` | 1 | Thêm vào ứng viên các mã bot ước tính vừa đổi sang MUA (300 mã, cần `STV_MARKET=1`) |
| `AI_PICK_ALERTS` | 5 | Số lần tối đa mỗi ngày AI xem tin khi có cảnh báo ⛔/🔴/🟠 cho mã đang giữ (0 = tắt) |
| `AI_PICK_WEEKLY` | 1 | Tổng kết tuần sau phiên cuối tuần (0 = tắt) |
| `DATABASE_URL` | - | PostgreSQL dùng chung cho kho dữ liệu (Supabase "Session pooler"); trống = SQLite `data/bot.db`. Kiểm tra: `python check_db.py` |
| `STORE` | 1 | 0 = tắt kho dữ liệu (không ghi quyết định, kết quả bóng, nhật ký) |
| `STORE_KEEP_DAYS` | 730 | Số ngày giữ quyết định, lượt quét, VNINDEX, NAV |
| `EVENTS_KEEP_DAYS` | 14 | Số ngày giữ nhật ký hoạt động trên trang `/dulieu` |
| `ALTCOIN_ENABLED` | 0 | 1 = chạy bot Altcoin kèm theo (trang `/altcoin/`, lệnh `/alt`). Khác 1: thanh ghi "Altcoin (tắt)", `/altcoin/` là trang hướng dẫn bật |
| `ALTCOIN_FRESH_START` | - | 1 = cho Altcoin chạy lần đầu trên DB trống (chỉ paper); bỏ đi sau lần chạy đầu |
| `ALT_MODE`, `ALT_I_UNDERSTAND_THE_RISK`, `ALT_LIVE_ACK`, `ALT_OKX_API_KEY`, `ALT_OKX_API_SECRET`, `ALT_OKX_PASSPHRASE` | `paper` / - | Altcoin chạy thật chỉ khi `ALT_MODE=live`, `ALT_I_UNDERSTAND_THE_RISK=yes`, `ALT_LIVE_ACK` = tên instance và đủ 3 khoá OKX; thiếu một cái thì Altcoin không chạy |
| `ALT_DATABASE_URL` | - | Postgres riêng của Altcoin; trống = SQLite trong `ALT_DATA_DIR`. Không bao giờ là `DATABASE_URL` |
| `ALT_DATA_DIR`, `ALT_INSTANCE_NAME`, `ALT_PUBLIC_URL` | `data/altcoin` / `botkeep` / `<PUBLIC_URL>/altcoin` | Thư mục dữ liệu, tên instance, địa chỉ trang Altcoin |
| `ALT_OPENROUTER_API_KEY`, `ALT_NINEROUTER_*`, `ALT_OPENROUTER_MODELS` | khoá và model của Cổ phiếu | AI riêng của Altcoin; trống thì dùng chung `OPENROUTER_API_KEY`, `ROUTER9_*` và cả model (`QUICK_MODEL`/`ROUTER9_MODEL` trên cùng 9Router, `OPENROUTER_MODEL`; cả hai mặc định `auto`); cùng khoá thì lượt và lúc nghỉ tính chung, xem `docs/ALTCOIN_TRONG_STOCKVN.md` mục 4.3 |
| `ALT_<TÊN>` | - | Mọi biến khác của Altcoin, ví dụ `ALT_LEVERAGE=5`. Không có `ALT_TELEGRAM_*`, `ALT_ZOOM_*` (bị bỏ qua). Đủ danh sách: `docs/ALTCOIN_TRONG_STOCKVN.md` mục 4 |

## 10. Giới hạn và xử lý sự cố

- Một lượt phân tích đầy đủ gọi AI khoảng 15-20 lần, mất vài phút. Model miễn phí có thể chậm hoặc bị giới hạn tốc độ.
- Khởi động lại khi đang phân tích thì lượt đó bị đánh dấu lỗi; gửi lại là được.
- Cache giá cũ và báo cáo vượt `KEEP_REPORTS` được tự xoá để không đầy 2 GB.

| Triệu chứng | Cách xử lý |
|---|---|
| Botkeep báo "This application is not responding" | So cổng trong dòng log `Web: listening on 0.0.0.0:<cổng>` với *assigned port* trên panel; khác nhau thì đặt `SERVER_PORT=<assigned port>`. Không có dòng đó thì kiểm tra file khởi động là `main_botkeep.py` |
| Mọi trang báo "Khởi động lỗi", `/health` trả 500 | Bot không khởi động được; lỗi in trên trang, chi tiết (`Start failed` + traceback) trong log Botkeep |
| Trang web báo "Trang web đang khoá" | Đặt `WEB_PASSWORD`, khởi động lại |
| Bot trả "Bot chưa cho phép tài khoản này" | Thêm id vào `TELEGRAM_ALLOWED_IDS`, khởi động lại |
| `Every LLM provider failed` | Xem `/trangthai`; kiểm tra key, quota, thêm nhà cung cấp dự phòng |
| `/nhanh` báo lỗi kết nối | DNSE/VCI không truy cập được từ host |
| Không có báo cáo hằng ngày | Kiểm tra watchlist, `DAILY_REPORT_TIME`, `TRADE_TIME`, ngày lễ, và log `Daily run` / `Trading run` |
| `/khop` báo sổ tài khoản thật bị hỏng | File `real.json` hỏng đã được chuyển sang `real.json.corrupt-...` (không xoá). Đổi tên lại thành `real.json` sau khi sửa, hoặc xoá file đó để bắt đầu sổ mới |
| Link báo cáo trong Telegram thiếu | Đặt `PUBLIC_URL` |
| `/hieuchinh` báo "chưa chạy" | Hiệu chỉnh chạy sau phiên đầu tiên lúc `TRADE_TIME`; cần đủ 80 phiên lịch sử |
| Bot không đặt lệnh nhiều ngày | Bình thường khi VNINDEX risk-off hoặc dưới MA200; xem `/vikhongmua` (thị trường, cổng chặn, mã suýt MUA, kết quả bóng) hoặc trang `/tinhieu`; một mã: `/nhanh MÃ` |
| Altcoin không chạy, nhãn "Altcoin (tắt)" / "(chờ instance khác)" / "(lỗi)" | Mở `/altcoin/`: khi `ALTCOIN_ENABLED` khác 1 là trang "Altcoin đang tắt" với cách bật; khi đã bật, xem lý do ở `/altcoin/hub.json` (cần mật khẩu) hoặc trả lời của `/alt status`; bảng xử lý ở `docs/ALTCOIN_TRONG_STOCKVN.md` mục 12. Tắt hẳn: `ALTCOIN_ENABLED=0` |
| Trang `/dulieu` báo dùng SQLite dù đã đặt `DATABASE_URL` | Chuỗi kết nối sai hoặc Supabase đang tạm dừng: chạy `python check_db.py`, lấy chuỗi "Session pooler" (không phải Direct connection), mã hoá URL ký tự đặc biệt của mật khẩu |

## 11. Phiên bản

Bot ghi số phiên bản ở một chỗ (`vnbot/version.py`) và hiện ở:

- **Web:** nhãn nhỏ `v1.1.0` cuối thanh bên ở mọi trang (chuyển đỏ kèm chữ “khác bản phát hành” nếu code khác bản phát hành), dòng cuối trang, trang **`/phienban`** (bản đang chạy, mã bản dựng, thời gian chạy, lịch sử phiên bản, cách cập nhật), và `/health`.
- **Telegram / Zoom:** lệnh **`/phienban`** (các bản mới nhất vừa một tin Telegram; đủ lịch sử ở trang `/phienban`), dòng đầu của `/trogiup` và `/trangthai`.
- **Tự báo khi cập nhật:** lần khởi động đầu tiên sau khi upload bản mới, bot nhắn vào Telegram/Zoom “🆕 Bot đã cập nhật: v1.0.0 → v1.1.0” kèm những gì mới; khởi động lại bình thường thì không nhắn.

**Mã bản dựng** (7 ký tự, ví dụ `1a2b3c4`) là dấu vân tay của toàn bộ code đang chạy. Cùng một bộ file cho cùng một mã trên mọi máy, nên bot biết server có chạy **đúng bản phát hành** không. Báo **khác bản phát hành** nghĩa là upload thiếu file, lẫn file của bản cũ, hoặc code đã bị sửa: hãy upload lại đủ gói.

Bot Altcoin có phiên bản riêng (`altcoin/bot/version.py`, hiện 3.3.0; mã bản dựng của nó tính `altcoin/bot/` và `altcoin/run.py`): xem ở `/altcoin/phienban` hoặc `/alt phienban`, đóng dấu bằng `cd altcoin && python -m bot.version --stamp`. File nối `altcoin/hosted.py` nằm trong mã bản dựng của Cổ phiếu (`/phienban`).

Số phiên bản theo dạng `vMAJOR.MINOR.PATCH` (bản đầu tiên `v1.0.0`, lịch sử trước đó đã bỏ). Khi tự sửa code và muốn đánh số bản mới: tăng `VERSION`, thêm dòng vào `NOTES` trong `vnbot/version.py`, rồi chạy `python -m vnbot.version --stamp` để ghi mã bản dựng mới.

## 12. Bộ kiểm thử (chạy trước khi cập nhật bot)

Thư mục `tests/` có hơn 1.000 kiểm tra **chạy offline**. Chúng không cần mạng, không gửi Telegram/Zoom và không đọc `.env` hay dữ liệu thật của bot. Mỗi lần sửa code hoặc nhận bản mới, chạy trên máy tính (Python 3.12+) trước khi upload:

```bash
pip install -r requirements.txt -r requirements-dev.txt
python tests/run_all.py          # tất cả, khoảng 15-30 giây
python tests/run_all.py stv      # chỉ các bộ có tên chứa "stv"
python tests/run_all.py -v web   # in chi tiết một bộ
pytest -q                        # hoặc chạy qua pytest
```

Kết quả `45/45 bộ đạt` là an toàn để cập nhật. Có ❌ thì đừng upload: dòng `FAIL ...` cho biết kiểm tra nào hỏng. Thiếu `httpx` thì các bộ web bị bỏ qua (⏭️) và bộ `version` bỏ phần web, không tính là lỗi.

| Bộ | Kiểm tra |
|---|---|
| `vn_rules` | Bước giá, giá trần/sàn (chính xác tới từng giá, không lỗi làm tròn), phiên, ngày lễ, T+2 theo lịch sàn |
| `ledger_fills` | Khớp lệnh sổ ảo: gap qua stop, trần/sàn trắng bên, T+2, nến lỗi, ngày GDKHQ, thanh khoản theo tiền |
| `factor` | Chiến lược Phòng thủ: lệnh khớp phiên sau, tỷ trọng đều, khối lượng theo NAV thị trường |
| `fixes_round1`, `fixes_round2`, `catchup` | Các lỗi đã sửa: sổ thật khi có cổ tức/thưởng, NAV theo giá thị trường, hiệu chỉnh tham số, nến trễ, cảnh báo VNINDEX, chạy bù phiên |
| `stv`, `stv_catchup`, `stv_morning` | Siêu tín hiệu: lấy tín hiệu lịch sự, sổ ảo so sánh, bản tin sáng, tài khoản thật riêng, gửi Zoom rồi Telegram |
| `quote` | Gõ mã là có giá (v1.19.0) và giá nhiều phiên (v1.21.0): tin nào là tra giá, `7d`/`14D`/`2w`/`1m`/`7 ngày`, giá khớp thực tế từng phiên với tham chiếu của phiên, ngày GDKHQ (% cộng dồn, không trừ phần chia cổ tức), trong phiên (tick + nến đang chạy), chỉ số, VNDirect lỗi thì DNSE, mã lạ, quá 60 phiên, mã mới niêm yết, Telegram và Zoom; nến trong phiên (v1.27.0, nến phút giả lập): `1h`/`30m`/`30p`/`30 phút`/`1 giờ`, `1m` vẫn là tháng, gộp nến theo giờ (ATO, ATC), nến đang chạy, nghỉ trưa, nhiều phiên, cắt bớt nến, tham chiếu của bảng giá, DNSE lỗi thì VCI, khung chưa hỗ trợ; VNINDEX trong phiên từ nến phút khi biểu đồ ngày trễ |
| `top` | Top khối lượng, giá trị, tăng/giảm, trần, sàn (v1.26.0, v1.27.0, bảng giá VCI và VNDirect giả lập): đọc lệnh (`kl`/`khối lượng`/`gt`/`giá trị`/`tăng`/`giảm`/`trần`/`tăng trần`/`sàn`/`giảm sàn`, sàn giao dịch, số mã; "sàn HOSE"), chỉ cổ phiếu đã khớp, xếp theo khối lượng, giá trị, % (lọc 1 tỷ), dư mua trần / dư bán sàn, đếm theo sàn, cắt danh sách, trong phiên và ngoài giờ, VNDirect khi bảng giá chưa khớp hay lỗi, dùng lại 20 giây, lời thường (`top trần`), `TOP` vẫn là giá mã, Telegram/Zoom, trang /docs; tin giá kèm tên công ty, sàn, trần/sàn, bù nến DNSE trễ |
| `version` | Số phiên bản trên web và Telegram/Zoom, mã bản dựng, báo khi cập nhật |
| `hoidap` | Người đồng hành (v1.24.0): tin nào là câu hỏi, mã trong câu, lời thường nghĩa là lệnh (`route`: 28 câu mẫu, câu hỏi ý kiến để lại cho AI), thẻ `/xem`, khối bối cảnh (giá, Quant Engine, định giá, vị thế Tài sản, cảnh báo, phiên; nguồn lỗi thành một dòng), một lượt AI kèm bộ nhớ hội thoại, trả lời bằng số liệu khi không có AI, định tuyến Telegram/Zoom (`soi fpt` không bị đọc thành hai mã, `/hoi`, `/start`, gõ gộp `/ts mua`, gợi ý lệnh gõ sai, Zoom `/hôm nay...` không bị đọc thành `/hoi`, vị thế kèm theo tra giá, `HOIDAP=0`) |
| `intraday_close` | Lượt kiểm tra giá đóng cửa 14:46 (v1.24.0): một lần mỗi phiên, nhãn "giá đóng cửa", không lặp mức đã báo trong phiên, công tắc, ngày nghỉ lễ im lặng |
| `radar` | Radar sáng (v1.23.0): RSI theo chuỗi, phân kỳ dương, nến rút chân + volume, điểm 0-100 từng thành phần, ngưỡng 70, gần ngưỡng; Tai mắt mức 2 (AI giả lập) và mức 1 khi AI lỗi hay sai định dạng; checklist; quân lệnh theo bước giá; GDKHQ; dòng sáng nay và khối ngoại; tin gộp từ các nguồn của bot và báo CafeF/Vietstock/VnEconomy (chỉ bài nêu mã, không trùng, báo lỗi), khối "Tin mới liên quan"; mã không đọc được; lịch 09:30 và 11:30 (11:30 là bản tin trưa, không gọi AI thêm), thử lại 3 lần, stamp riêng, tắt bằng RADAR=0; `/radar` Telegram và Zoom; trợ giúp và /docs |
| `radar_noon` | Bản tin trưa (v1.28.0, nến phút, bảng giá VCI, tin và nến ngày giả lập): đường đi VN-Index ngày giảm và ngày tăng (thủng/vượt mốc tròn, đáy/đỉnh và giờ, nhịp hồi), ngưỡng sinh tử (đáy 30 phiên, đáy sáng khi bị thủng hay quá xa), xu hướng RSI/SMA, mã kéo/đè điểm theo vốn hoá, khối ngoại (toàn thị trường, rổ VN30, mã lớn), mức VN30F1M và hai kịch bản, câu tiêu đề, mã radar theo luật (VN-Index giảm mạnh, thủng hỗ trợ, chờ ATC); cả bản tin như ngày 03/12/2026 (tin vĩ mô, T+2, vừa một tin Telegram); từng nguồn lỗi chỉ mất dòng của nó, VN-Index lỗi thì báo lỗi để thử lại; `radar.report` và `/radar` theo khung giờ; DNSE phái sinh, cột khối ngoại của bảng giá VCI |
| `dotbien` | Đột biến khối lượng, soi nhanh, cá mập (v1.20.0, VNDirect/DNSE/VCI giả lập, FPT từ fixture 30/10/2026): lịch sử lưu thêm khối lượng và tải lại 21 phiên cũ thiếu khối lượng, danh sách sau giờ và trong phiên, ngưỡng, lọc thanh khoản, điểm RS theo phần trăm, SEPA/CANSLIM từ báo cáo đã công bố, nhận định theo bốn trạng thái MA, gộp tick thành lệnh và phân loại cá mập/sói/cừu, kết luận xác nhận hay ngược giá, lệnh Telegram/Zoom và trang /docs |
| `valuation`, `valuation_card` | Định giá tham khảo (dữ liệu VCI ghi ngày 29/10/2026): P/B, P/E so với mọi phiên từ 2018 theo giá chưa điều chỉnh và sổ sách đã công bố; thẻ định giá ngân hàng (Base của hồ sơ CTG tính lại khớp ±0,5%, sổ sách trừ cổ tức tiền sau ngày khoá sổ trên số cổ phiếu trước ngày GDKHQ (TPB: cổ tức tiền và cổ phiếu cùng ngày), qua ngày chia thưởng, phát hành riêng lẻ/ESOP/quyền mua, ROE năm theo ngày công bố, nhãn FACT/THỐNG KÊ, hạn dùng, thẻ ngày cũ giữ lại chỉ khi đã có phiên của ngày đó); Output Guard bắt giá trị hợp lý không có trên thẻ (kể cả có nhãn, trong bảng, trong báo cáo cơ bản, cả khoảng 28.000-29.000) nhưng không bắt nhầm stop/T1/hỗ trợ/kháng cự của Quant sau Bull/Bear, phe Bull/Bear của mã không phải ngân hàng hay giá trị hợp lý/giá mục tiêu VCI; tối ngày GDKHQ chia thưởng VCI chưa đăng thì không nối phiên mới với số cổ phiếu cũ; thẻ tính sáng ngày GDKHQ (giá phiên trước) hết hạn ngay hôm đó, cảnh báo trong phiên không dùng mốc cũ; cầu dao VCI riêng, không chặn dòng tiền của Quant; không module nào của Quant Engine đọc thẻ |
| `valuation_manual` | Thẻ định giá anh nhập (`/tsdinhgia`, Telegram và Zoom chung bộ xử lý, trang `/taisan`): số kiểu VN (`30.164`, `30,164`, `30164`; từ chối `30,1`), Bear < Base < Bull, eab, hạn dùng, lỗi; thẻ còn sau khi bán hết, huỷ dòng, reset; đường giá 30,7 → 30,1 → 30,3 → 33,4 ra đúng 2 cảnh báo, vùng đệm 0,5%, một Rẻ mỗi phiên, thẻ nhập lại bắt đầu từ vùng lúc lưu, khởi động lại không báo trùng, hôm sau không báo lại; hết hạn và qua GDKHQ thì báo một lần rồi ngừng, không hiện vùng/MOS trên mốc giá cũ; sự kiện VCI ngày 29/10/2026: ESOP, riêng lẻ, chuyển đổi trái phiếu không là GDKHQ, CTG 44,6% nhớ trước ngày GDKHQ; VCI lỗi: ⛔ gửi trước khi hỏi thẻ, không hỏi lại trong một giờ, một lần thử 5 giây sau cầu dao VCI; dòng vùng định giá không đẩy mất dòng stop/bán; chiều chấm của 🟢 Rẻ/🔺 Đắt; form web cần mật khẩu, chặn POST chéo trang, thẻ của bot cạnh thẻ ngân hàng và cờ lệch quá 10%; thẻ của bot (v1.17.0): báo cho mã watchlist và mã đang giữ, ghi «thẻ của bot», không hỏi VCI; thẻ anh nhập thay thẻ của bot; thẻ anh nhập hết hạn thì thẻ của bot thay ngay; thẻ của bot chưa tính lại sau phiên trước, qua GDKHQ hôm nay, mã không lập thẻ hay không theo dõi thì không báo; tính lại cùng mốc không báo lại, mốc khác bắt đầu từ vùng lúc đóng cửa; công tắc `zones_bot` tắt thì chỉ thẻ anh nhập báo; Bull sát Base (CTG 16/12/2025 +0,3%) báo Đắt từ Base +2%; thẻ anh nhập qua GDKHQ thì thẻ của bot báo từ khi tính lại; kết quả cảnh báo tách theo nguồn thẻ, 500 dòng riêng mỗi nguồn; Quant Engine không đọc thẻ |
| `dinhgia` | Định giá bot tự tính (dữ liệu VCI ghi ngày 30/10/2026: FPT, HPG, VHM; mọi ngân hàng niêm yết): hồ sơ và Ke, độ tin cậy (năm lỗ nặng kiểu DLG: Bear không âm, tin cậy thấp), không lập thẻ, lưu và «có gì đổi», `/dinhgia` trên Telegram/Zoom, trang `/dinhgia`, việc 16:00; ngân hàng so với trung vị **cùng kỳ** (kỳ trộn: Q3 so với các ngân hàng đã có Q3 tới ngày đó), hạng theo chiều chỉ số, dấu âm của VCI, số 0 là chưa có số, ngày cũ đúng thời điểm (18/08: Q1, 30/03: ROE 2020-2024), CTG CIR 24,1% hạng 3/27, ROE 5 năm 17,1% hạng 11/27, dòng 🏦 của `/dinhgia CTG`, bảng trên trang, báo cáo cơ bản cho AI (số 0 của ngân hàng là N/A; ngày cũ ghi ngày chạy, không ghi ngày đọc sau đó; ngày trước các quý đã lưu thì nói «không phủ»); tin đổi vùng khi việc 16:00 xong (một lần, cùng luật với cảnh báo: Đắt từ Base +2%, đệm 0,5%, nhớ vùng tối trước), thẻ xem lúc 15:35 được việc 16:00 tính lại và phiên sau dùng được, chạy bù việc bị lỡ |
| `review_2026_10_23` | Các lỗi sửa ngày 23/10/2026 (xem `docs/BAO_CAO_RA_SOAT_2026-10-23.md`): Output Guard, khối ngoại khớp lệnh, cache giá ngày nghỉ, chấm điểm bộ nhớ, hạn mức AI, Zoom |
| `store` | Kho dữ liệu (SQLite, migration, chọn dòng cho thống kê), cổng chặn MUA và quyết định khi nhấc cổng thị trường, kế hoạch bóng (T+2, khoảng trống giá, không khớp), kết quả 5/10/20 phiên, thống kê và t, che bí mật trong log, trang `/tinhieu` `/dulieu`, tải CSV/JSON, lệnh `/vikhongmua` |
| `etf_bench` | Mốc ETF mua-giữ (v1.25.0): mua giá đóng cửa phiên bắt đầu, lô 100, phí mua, NAV và "bán hôm nay" sau phí bán + thuế, ngày nghỉ không có dòng, chuỗi giá điều chỉnh lại qua GDKHQ không đổi NAV, `BENCH_ETF_START`, đổi `BENCH_ETF`, nguồn lỗi giữ số cũ, dòng `/danhmuc` và báo cáo tối |
| `quant_snapshot` | Tham số đóng băng (v1.25.0): ảnh chụp lần chạy đầu, chỉ ngưỡng hiệu chỉnh được tính (tắt breakout và `fb_*` không tính), báo một lần mỗi bộ giá trị, chụp lại, `AUTO_CALIBRATE=0` thì lịch đêm không gọi hiệu chỉnh và không ngưỡng nào đổi, thẻ ETF và thẻ ảnh chụp trên `/bot`, nút chụp lại cần mật khẩu và chặn POST chéo trang |
| `research_pit` | Bộ kiểm định point-in-time (v1.25.1, `research/pit`, dữ liệu giả): sàn theo biên độ trần đổi mốc 15/01/2013, ảnh chụp dạng mảng bằng đúng `factor.snapshot` (niêm yết muộn, thiếu dòng, giá trị trống, tạm ngừng), mã rời/lên HOSE chỉ có mặt đúng phiên, phiên VNDirect trống dùng phiên trước ≤ 5 phiên, không nhìn trước, chỉ số CAGR/sụt/Sharpe, VNINDEX gốc phiên trước, trọn vòng tệp → dataset → `factor.run` và sổ Động lượng → bảng markdown |
| `sheets` | Bản sao Google Sheets (v1.25.0, HTTP giả lập): tắt khi thiếu biến, JSON hay base64, JWT RS256 kiểm bằng khoá công khai, token giữ ~50 phút, tạo tab thiếu kèm tiêu đề, mỗi tab một lần append mỗi lượt, chạy lại không ghi trùng, tab lỗi giữ con trỏ và ghi ở lượt sau, che bí mật trong ô, dòng từng tab (sổ ảo, ETF, kết quả bóng kể cả nhóm breakout bị tắt, AI thẩm định, tổng hợp), lịch 18:05, thử lại rồi báo, `/bangtinh` |
| `breakout` | Công tắc MUA breakout: breakout thành THEO DÕI (đang giữ: GIỮ không kèm kế hoạch), pullback không đổi, kết quả bóng nhóm riêng, hiệu chỉnh đêm không đổi công tắc, nút trên trang `/bot` (mật khẩu, chặn POST chéo trang) |
| `bundle` | Gói Botkeep: chỉ file trong danh sách cho phép, không `.env`/`.db`/`data/`/`__pycache__`/`tests/` (thử với file mồi), giới hạn 250 file và 4 MB, zip tái lập được, mã bản dựng đúng bản phát hành, thay đổi chưa commit bị chặn |
| `altcoin_scripts` | Các script thử offline của altcoin (`altcoin/test_engine.py`: cả vùng găng – SIGTERM giữa đặt lệnh live và ghi DB, báo tin, dời SL sau TP1; tắt bot chờ `/alt close` đóng hết; `test_learner`, `test_risk`, `test_strategy`, `test_web`; Altcoin 3.5.0: `test_books` – cột book, sổ không AI cùng giá vào và không gọi AI, cầu dao riêng, `MODE=live` không đặt lệnh; `test_grid` – lưới, khớp khi đi qua mức, phá vùng, bù nến; `test_sheets` – JWT, ghi gộp không trùng, lỗi giữ con trỏ, che bí mật) trên bản chép tạm, không đọc `.env`/`bot.env`; `altcoin/check_db.py` chỉ đọc `.env`/`bot.env` cạnh nó (ưu tiên `ALT_DATABASE_URL`) và `ALT_DATABASE_URL` của biến môi trường, không bao giờ `DATABASE_URL` của stock. `test_smoke.py` cần OKX thật: chạy tay `cd altcoin && python test_smoke.py` |
| `ai_share` | AI dùng chung giữa Cổ phiếu và Altcoin: hai bản `ai_share.py` giống hệt nhau; lượt của bot kia tính vào hạn mức của khoá chung, ngày mới, khởi động lại, file cũ/hỏng bị bỏ; Cổ phiếu và Altcoin tôn trọng lúc nghỉ của nhau (429, sai khoá, 9Router sập; không với lỗi riêng của một lượt hỏi hay model bận “upstream”); lượt không tới provider được trả lại; OpenRouter `auto`: danh sách và thứ tự giống Altcoin, model 404/bận được bỏ qua và model kế trả lời, `OPENROUTER_MAX_TRIES`; model thật đã trả lời (9Router `auto`) ở `last_call`, `provider_status`, AI phản biện và `/alt ai` |
| `ai_share_web` | Trang `/ai` (lượt Altcoin trên khoá chung, “nghỉ theo Altcoin”, thẻ Altcoin · AI, model trả lời mỗi ý kiến phản biện), `/phienban` (phiên bản Altcoin), `/trangthai`; tắt `ALTCOIN_ENABLED` thì không hiện |
| `altcoin_host` | Altcoin là tiến trình con của stock (`ALTCOIN_ENABLED=1`): env của nó chỉ từ danh sách cho phép, không bao giờ có token Telegram/Zoom, mật khẩu web hay `DATABASE_URL` của stock; khoá kênh, Render và đăng nhập riêng trong `altcoin/bot.env` bị xoá; chỉ chạy live khi đủ `ALT_MODE`, `ALT_I_UNDERSTAND_THE_RISK`, `ALT_LIVE_ACK`, `ALT_OKX_*` (thiếu thì không chạy, không lùi về paper); chặn DB của stock, DB rỗng (`ALTCOIN_FRESH_START` chỉ cho paper, `hosted.funded`), lệnh đang mở của chế độ khác và instance thứ hai (75, cả lúc đang chạy); khung trạng thái/thông báo qua pipe; khởi động lại, backoff, dừng khi stock dừng; che bí mật trong log `[altcoin]` |
| `altcoin_proxy` | Hub trước trang web (`/altcoin/`): đường dẫn lạ (`..`, `//`, `#`, `%2e`, `%5F`…) bị chặn 400 trước mọi bước; `/altcoin/_hub*` và các đường Zoom/công tắc kênh cũ của altcoin 404 (kể cả có mật khẩu); trang công khai và `/altcoin/zoom` chuyển sang trang của stock; cùng `WEB_PASSWORD`, cùng bộ đếm khoá khi sai mật khẩu và cùng kiểm tra chống gửi form từ trang khác như stock; `/altcoin/hub.json` cần mật khẩu, không có token; altcoin không nhận `Authorization` hay `X-Hub-*` của client; body ≤ 64 KB, ≤ 8 yêu cầu cùng lúc, viết lại `Location`; trang 503 khi altcoin chưa chạy, stock vẫn chạy; altcoin tắt (không có Hub): `/altcoin` và `/altcoin/` là trang "Altcoin đang tắt" của stock, cần mật khẩu, mọi đường khác dưới `/altcoin/` 404 (kể cả `_hub`, có mật khẩu), `/health` không đổi, chỗ đặt `bot.db` cũ theo `ALT_DATA_DIR` của server; `Supervisor.sections()` (thanh chuyển mà `main_botkeep` đặt): bật, tắt có code altcoin, tắt không có code (không có thanh) |
| `altcoin_web` | Trang altcoin sau khi `hosted.py` thích nghi: mọi link nằm dưới `/altcoin/` trừ đúng 3 link sang stock (`/`, `/ai#kenh`, `/zoom`); `/altcoin/caidat` có thẻ “Kênh do Stock quản lý” thay hai thẻ kênh; altcoin chỉ nhận yêu cầu có `X-Hub-Token` (trừ `GET /health`); thanh chuyển Cổ phiếu / Altcoin ở cả hai phía, trạng thái cạnh chữ Altcoin (điện thoại: một chữ, tắt vẫn là "Altcoin (tắt)", cả trên trang "Altcoin đang tắt"), luôn một hàng; `/_hub/command` chỉ với `X-Hub-Cmd-Token`, chỉ lệnh trong danh sách, lệnh ghi chỉ khi giữ quyền giao dịch và từng lệnh một (close quá giờ chờ rồi close lần hai: "đang có lệnh", không đóng hai lần) |
| `altcoin_bridge` | Giá coin nhiều ngày (v1.22.0: `7d`, `14D`, `2w`, `1m`, `7 ngày`, nến ngày UTC, ngày trước kỳ, cao/thấp, KL trung bình bỏ nến đang chạy, cặp spot mới niêm yết, coin lạ, quá 90 ngày, OKX lỗi); lệnh `/alt` và thông báo Altcoin qua bot Telegram và app Zoom của stock: cú pháp `/alt`, `/altcoin`, Zoom `alt status`; lệnh lạ và lệnh Altcoin gõ trần không bao giờ tới altcoin; HELP, `/docs` và lệnh stock không đổi khi altcoin tắt; quyền như lệnh stock; `xacnhan` đúng người (Zoom: theo JID thật), đúng cuộc trò chuyện, trong 120 giây, một lần; câu trả lời khi altcoin tắt, đang khởi động, đang chờ, chưa giữ quyền, đang bận, quá giờ, lỗi; thông báo có tiền tố, mỗi chat một lần, lọc tin tiếp quản, chống trùng, tối đa 15 tin/phút (🛑/⚠️ luôn gửi), công tắc `altcoin`, đếm tin bỏ/lỗi, che bí mật; kênh bị treo không làm kẹt pipe; `/alt zoomtest` |
| `web`, `security_web`, `security_zoom`, `security_telegram` | Mật khẩu web, chặn POST chéo trang, giới hạn kích thước request, chữ ký Zoom, ghép đôi Zoom, chỉ người được phép mới ra lệnh Telegram, token không lộ trong log |

Một số kiểm tra so với **số đã ghi lại** (ví dụ kết quả chiến lược Phòng thủ trên dữ liệu giả lập). Sửa chiến lược **có chủ đích** thì kiểm tra đó báo đổi: xem lại số mới rồi cập nhật trong file bộ kiểm thử. Bot không bao giờ chạy bộ kiểm thử; script tạo gói Botkeep bỏ thư mục `tests/` ra (có upload kèm cũng không sao).

> Thông tin chỉ mang tính tham khảo, không phải khuyến nghị đầu tư.
