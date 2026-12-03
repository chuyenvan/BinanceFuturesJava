# PREREG_SMALL_WAVE_1203 — gate crash-buy có bỏ sót các cú sập nhỏ / vừa không (P0, chỉ đo trên DEV)

Ngày 2026-12-03 15:40 +07. Người thiết kế: MASTER. Người chạy: claw trong `~/claude_master/w3/swave/` (SAU khi ENTRY_MICRO xong).
Chỉ đạo owner 03/12: "crash buy gate đang mở cả loạt phút gần nhau có khi miss tín hiệu tốt thay vì lấy được cái ngưỡng theo đợt
để ko bỏ sót các cú sập nhỏ". Commit file này TRƯỚC khi đo.

## 0. Khác gì WAVE_GATE (02/12, đóng ở P0)
WAVE_GATE hỏi "vài đợt LỚN có chiếm đuôi q_t không" (S-A FALSE: ~14 đợt, nhờ bỏ coin đang giữ) và "đợt SÂU có bị 0 PASS không"
(S-B 14,4 %). Câu hỏi ở đây khác: **đợt NHỎ/VỪA (định nghĩa theo thị trường, độc lập với gate) có bị 0 PASS hàng loạt, và nếu vào ở
khoảnh khắc tốt nhất của đợt thì có lãi sau phí + thoát lệnh thật không.** Bằng chứng nền: GATE_SMART S4 — ô near-miss fwd 72h
+3,83 % vs pass_low +4,83 % (chưa thoát lệnh) ⇒ dưới ngưỡng vẫn có tín hiệu dương; NSEL/NUP/H1a — thêm lệnh làm loãng + chen lệnh nền.

## 1. Dữ liệu và kỳ
- DEV: entry ≤ 2024-06-16 23:59 +07 (để thoát lệnh trong ≤ 14 ngày trước 2024-07-01). Kỳ báo: 2021H2*, 2022, 2023, 2024H1
  (*2021-07..2022-09 bộ đệm q_t tái lập lệch > 1 % theo quý — WG0 P0.0; báo riêng, vẫn tính).
- Giá 1m: `~/claude_master/res1109/r1_s1/kl/kline1m-YYYY-MM.parquet` (ts, sym, close; kiểm quy ước ts trước khi dùng);
  OHLC cho engine thoát: Aerospike Oracle `test.kline_1m_opt` (127.0.0.1:3222, khoá +07 `YYYYMMDD-HHMM`, đọc bằng
  `aprobe.parse_map` trong `~/claude_master/gst1030/wt/research/analysis/`). KHÔNG tải Vision.
- Gate tái lập: `research/analysis/gate_offline.py` + `~/claude_master/w3/wave/code/wg0_lib.py` (CÓ bỏ coin đang giữ + skipFull,
  mask `full_*.npz`) cho 8 seed X14; seed chính a1.
- Engine thoát: `~/claude_master/w3/opt/b/code/exit_engine_b.py` với cấu hình NỀN (X14) như `PARITY_B.md`.

## 2. Định nghĩa đợt sập theo THỊ TRƯỜNG
- D15(t) = trung vị qua coin (loại index/stable, coin có close tại t và t−15) của close[t]/close[t−15] − 1.
- Phút nóng: D15(t) ≤ phân vị 0,5 % của D15 trong 90 ngày TRƯỚC t (nhân quả, tính lại mỗi giờ, khởi động 7 ngày) VÀ D15(t) ≤ −1,0 %.
- Đợt = chuỗi phút nóng, khoảng lặng ≤ 15′. Độ sâu = min D15 trong đợt. Bậc Q1 (nông nhất)..Q5 (sâu nhất) theo ngũ phân vị độ sâu
  toàn DEV (mô tả).
- Đối chiếu phụ: đợt theo WAVE_GATE (m(t) ≥ phân vị 0,999 của m 90 ngày) — chỉ mô tả.

## 3. Đo
- P0.1 Mỗi đợt: số PASS tái lập trong [đầu đợt − 15′, cuối đợt + 60′] (seed a1 và 8 seed); nếu 0 PASS: max r/q_t trong đợt,
  % phút sổ đầy (skipFull), số coin top-24 bị loại vì đang giữ, khoảng cách tới đợt Q5 gần nhất trước đó và q_t / trung vị q_t 90 ngày.
- P0.2 Vào giả định ở đợt 0 PASS: t* = phút có max_c r/q_t trong đợt; mua đều top-5 theo S1 (sp THẤP = TỐT) trong ứng viên t* không
  bị giữ; giá vào = close nến t* × (1 + chi phí bucket như sim); thoát bằng engine NỀN; ROI cụm sau phí + funding.
- P0.3 Đối chứng cùng cách: đợt CÓ PASS, vào ở phút PASS đầu tiên, top-5 S1, cùng engine. Kèm ROI X14 thật (printDone a1) của các
  chân đó để kiểm engine.
- P0.4 (mô tả, ý "mở cả loạt phút"): ROI chân X14 thật theo thứ tự phút PASS trong đợt (phút 1 / 2–5 / 6+), CI90 cụm ngày.
- Bootstrap: cụm theo ĐỢT, 2 000 lần, seed 20261203.

## 4. Chữ ký để đi P1 (cả 4)
- S-a: ≥ 25 % đợt bậc Q2–Q4 có 0 PASS (seed a1).
- S-b: TB ROI P0.2 ≥ 0,5 × TB ROI P0.3 VÀ cận dưới CI90 của TB ROI P0.2 > 0.
- S-c: TB ROI P0.2 > 0 ở ≥ 3/4 kỳ.
- S-d: số đợt 0 PASS dùng được ≥ 20/năm (TB).
Không đạt ⇒ ĐÓNG (ghi rõ là đóng giả thuyết "sót cú sập nhỏ"). Đạt ⇒ MASTER viết ERRATA chọn ≤ 3 biến thể theo CẤU TRÚC (ví dụ:
1 lệnh/đợt cho đợt chưa có PASS với ngưỡng r ≥ φ·q_t; ngưỡng theo phân phối max-r cấp đợt) → Java default OFF (Opus viết + A1) →
8 seed Kaggle ghép cặp; cửa như WAVE_GATE P1 (ΔCalmar MTM CI ≠ 0 & ≥ 7/8 seed, DD không sâu hơn 2 pp, không năm nào âm thêm,
đo chen lệnh nền) → VALIDATION máy → HOLDOUT 2026 owner.

## 5. Kiểm hợp lệ
V1 tái lập pass gate a1 theo quý so với printDone (giữ chuẩn WG0); V2 engine: 200 cụm a1 ngẫu nhiên (seed 20261203) ROI engine vs
printDone lệch ≤ 1e-4 ở ≥ 99 % — không đạt ⇒ dừng; V3 nhân quả D15/q (unit test chèn cực trị tương lai); V4 in 10 đợt 0 PASS sâu
nhất kèm coin/giá để MASTER soi (coin mới niêm yết, giá nhảy lỗi, delist).

## 6. Không được
Không đổi 0,5 % / −1,0 % / 15′ / top-5 / t* sau khi thấy số. Không chấm PnL hệ. Không gọi ROI giả định là kỳ vọng hệ (bỏ qua vốn,
chen lệnh, DCA tương tác).
