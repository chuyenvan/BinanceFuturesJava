# PROGRAM_IDLE (01/12/2026) - sleeve "don lenh LIMIT" khi he long hien tai KHONG co cua vao
MASTER viet TRUOC khi co bat ky so ket qua nao. Khung chuong trinh; nguong / tham so cu the cua tung pha se duoc chot bang ERRATA
commit TRUOC khi pha do chay tren du lieu that.

## 0. Y tuong owner (01/12, dien giai)
Khi he long (crash-buy alt, gate GDV2) KHONG o trang thai vao lenh va thi truong KHONG phai big-down: phan loai thi truong dang
SIDEWAY hay dang TANG; chon tap coin phu hop (selector / S1 hoac phuong phap khac); dat lenh don san bang LIMIT: sideway thi
short o gia tren + long o gia duoi; khi khop dat ngay TP / SL theo ti le k; uu tien LIMIT de tranh phi taker + truot gia; HUY TOAN
BO lenh cho khi thi truong vao khung cua he hien tai. Owner: "lam ki co the ra alpha moi".

## 1. Luat chung (ke thua PROGRAM_OPT R0-R6)
- KHONG doc du lieu thi truong >= 2026-01-01 (2026 = holdout dong bang; >= 2026-10-01 niem phong them). Nghien cuu tren 2021-2025.
- Nhan qua: moi quyet dinh tai t chi dung nen da DONG truoc t; nguong la dang TRUOT (phan vi / z cua cua so qua khu), khong hang so
  fit tren toan mau.
- Moi pha: dac ta + nguong + tieu chi qua cua commit TRUOC khi chay that; khong doi sau khi thay so; doi = ERRATA kem ly do.
- Bao cao so chi sau khi MASTER kiem doc lap (tinh lai >= 3 so tu du lieu goc + doc code cac ham then chot).
- Luat dung som: pha R2 khong co canh (sau chi phi) => bao owner, de nghi dung.

## 2. Dinh nghia khung (chot o ERRATA R0)
- ACTIVE(t) = "he long dang / sap o khung vao lenh": co nhan qua tinh tu thi truong (vd so coin giam manh 15 / 60 phut, chi so
  EW alt). Hieu chinh bang ledger he long (`~/claude_master/w3/opt/b/out/clusters_unique.parquet`, 6 896 cum): chon quy tac co
  thoi gian ACTIVE NHO NHAT voi dieu kien >= 95 % phut vao leg dau cua cum nam trong ACTIVE da bat TRUOC / DUNG phut do, chon tren
  2021-2023, kiem 2024-2025. IDLE = khong ACTIVE (+ dem lui sau khi ACTIVE tat).
- Che do trong IDLE: UP / SIDEWAY / KHAC theo BTC + chi so EW alt (loi suat 24 / 72 gio, efficiency ratio, bien dong thuc), nguong
  phan vi truot 365 ngay. V1 chi giao dich SIDEWAY (2 chieu) va UP (chi long).
- Vu tru: USDT-M perp, tuoi >= 30 ngay, top-N theo volume quote 24 gio truot, bo cua so delist; KHONG trung coin dang trong ung
  vien he long (moi xung dot da bi huy boi ACTIVE).
- Chon coin: v1 = diem "di ngang" theo tung coin (band width / efficiency ratio / variance ratio truot); S1 / selector chi dung neu
  du doan lich su la NGOAI MAU (walk-forward) va co du 2021-2025 - neu la trong mau => KHONG dung (nhin truoc).

## 3. Co che lenh v1 (chot tham so o ERRATA R2 / R3)
- SIDEWAY: post-only LIMIT BUY o duoi band, post-only LIMIT SELL (short) o tren band; band = tam (MA / VWAP L) +- m x ATR_L;
  lam moi moi T_r phut (huy / dat lai). UP: chi LIMIT BUY o duoi band. Moi coin toi da 1 vi the.
- Khi khop: TP = LIMIT (maker) tai tam band hoac entry +- k x R; SL = STOP_MARKET (taker) tai entry -+ R; time-stop H.
- GHI CHU MASTER (lech y owner "tat ca limit"): SL KHONG the chi la limit (khong dam bao thoat khi gia chay nhanh) => SL la
  stop-market, tinh phi taker + truot gia; maker ap cho lenh vao va TP. Bien the stop-limit chi mo ta (kem xac suat khong khop).
- Khi ACTIVE bat: huy MOI lenh cho; vi the dang mo dong o OPEN nen ke (taker) - chinh; bien the "giu toi TP / SL" chi mo ta.
- Von: sleeve rieng; toi da N vi the dong thoi; kich co co dinh % sleeve; one-way mode cung tai khoan => dong het khi ACTIVE.

## 4. Mo hinh khop (bao thu, bat buoc)
- LIMIT chi khop khi nen 1 phut SAU luc dat co gia DI QUA muc limit it nhat max(1 tick, 0,02 %) (cham khong tinh); post-only bi tu
  choi neu luc dat da khop ngay; bo qua xep hang / khop mot phan (do nhay: khop ngau nhien 50 %).
- Cung nen cham ca TP va SL => SL truoc. SL khop = muc te hon giua gia stop va OPEN nen ke.
- Phi: maker 0,02 %, taker 0,05 % (VIP0; do nhay 0,018 / 0,045). Funding that theo moc 8 gio. Tick size theo exchangeInfo.

## 5. Cac pha + cua qua
- R0 du lieu + ACTIVE / IDLE map (mo ta). R1 che do trong IDLE: ti le thoi gian, do ben, xac suat pha vo (mo ta).
- R2 NGHIEN CUU SU KIEN (chua phai chien luoc): moi lan gia di qua band cua coin duoc chon trong SIDEWAY / UP => ket qua theo don
  vi R (cham TP truoc SL? MFE / MAE, thoi gian), sau chi phi, so voi doi chung khop cap (cung coin, thoi diem ngau nhien cung
  bien dong) + placebo. Cua qua R3 (chot gia tri o ERRATA R2): ky vong rong / lenh >= +0,10 R o >= 3 / 4 nam 2022-2025 trong it
  nhat mot che do, va p placebo qua BH tren cac o (che do x k) <= 0,05.
- R3 backtest vong doi lenh tren nen 1 phut (dat / huy / khop / TP / SL / huy-tat-ca khi ACTIVE), luoi nho <= 48 o dang ky truoc,
  WFO nam kiem 2023-2025; tieu chi dang tu A2 (>= 3 / 4 nam duong, Sharpe ngay ngoai mau, maxDD, bo 5 % lenh loi nhat van > 0,
  placebo). R4 ghep voi equity he long (tuong quan, von, xung dot). R5 owner quyet: chay giay (khong dat lenh) / holdout 2026.

## 6. Thuc hien
- DEV + RUN: OpenClaw (agent `main` UniDeep, DeepSeek) tren Oracle, thu muc lam viec DUY NHAT `~/claude_master/w3/idle/`.
- MASTER (Claude): thiet ke, ERRATA, kiem tung pha (tinh lai doc lap >= 3 so + doc code ham then chot + kiem nhat ky lenh shell
  cua claw); A1 Opus doc lap CHI o engine R3.

## 7. Bang chung truoc / rui ro da biet (phai doc kem moi ket qua)
- Short LEVZ (6 tang), FAMILY2B (long SL / TP co dinh, 0 / 24 o), A2 (long / short BTC) deu KHONG dat.
- Limit di ngang tren alt bi chon nguoc (adverse selection): lenh cho hay khop dung luc gia bat dau pha band. Mo hinh khop tren
  nen 1 phut lac quan hon thuc te (xep hang). Canh phai lon hon nhieu lan chi phi moi lenh (~0,02 % + 0,05 % + truot SL).
