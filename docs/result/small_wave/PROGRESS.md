# PROGRESS — SMALL_WAVE SW0 (03/12/2026)

- 16:37 nhận việc; đọc prereg + WG0 + engine + Aerospike notes.
- 16:45 xác nhận: res1109 ts = đầu nến UTC (3 ví dụ khớp Aerospike key +07); Aerospike local 127.0.0.1:3222 ns=test, kline_1m_opt/funding_data đọc được; disk 12.1 GB.
- 16:50 bắt đầu SW0.0: tái lập gate 8 seed (dùng cache WG0 read-only + full mask WG0 read-only).
- 16:46 SW0.0 xong: gate_min.parquet 12.27M dòng (8 seed); V1 tái lập WG0 đúng từng quý (max dev pass 13,6/35,4/18,0/8,1/7,9/11,0/17,8/13,1 %; dev_seen 0,37 %) ⇒ V1 TRUOT theo chuẩn WG0 1%/quý (0/8). pred.bin 7 seed đã bị xoá khỏi đĩa sau WG0 ⇒ dùng dots_<ARM>.npz của WG0 + lock printDone (ghi [MO-SW0-1]).
- 16:51 SW0.1 xong: D15 từ res1109 2021-12..2024-06; 6.555 phút nóng; 1.094 đợt, giữ 1.083 (entry<=2024-06-16); Q1..Q5 = 215/215/218/218/217 (chia hạng do ties -1%); WAVE_GATE mô tả 108 đợt, 1.002/1.083 đợt D15 chồng lấn.
- 16:52 SW0.2 xong: 0 PASS a1 906/1.083 (83,7%); Q2-Q4 89,9% ⇒ S-a DAT. P0.2 target 870 đợt/4.291 chân; P0.3 177 đợt/710 chân.
- 16:56 V3 DAT (chèn cực trị tương lai: D15/q/hot trước t_c không đổi); V4 xong 10 đợt 0 PASS sâu nhất (2 new listing, 3 delist suspect, 0 jump>50%).
- 16:53-17:1x tải OHLC Aerospike 36 tháng×275 mã vào tmp/ohlc (read-only).
- 17:27 tải xong 36 tháng OHLC (1,5 GB) + funding 275 mã; tick size từ exchange_info_pin.json.
- 17:35 engine P0.2/P0.3 xong: 4.291/4.291 chân P0.2 ok; 710/710 P0.3 ok.
- 17:37 V2 200/200 DAT (max |ΔROI| 9,4e-9; status/minute/price 100 %). Replay 296 cụm P0.3 khớp ledger: median 1,2e-9, 99,3 % ≤1e-4.
- 17:36 ROI: P0.2 +1,594 % CI [+1,167,+2,020]; P0.3 +2,949 % CI [+1,984,+3,816]; ratio 0,541; S-a 89,9 %; S-c 3/4; S-d 342/năm ⇒ ĐẠT cả 4 ⇒ P1_GO.
- 17:38 P0.4: phút 1 +4,364 %, 2-5 +0,271 %, 6+ +3,514 %.
- 17:40 hoàn thiện REPORT_SW0.md, CHOICES_SW0.md, out/sw0_result.json, SHA256SUMS_SW0.txt.
