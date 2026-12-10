# Phân công công việc · Day 24 · Nhóm LQK

- **Mã nhóm:** LQK (fork `K5-L2-Day24-LQKhai-Cuboid-Chain`) · **Lớp:** K5 · L2
- **Số thành viên:** 4 (bí danh `TA`, `TB`, `TC`, `TD`) · **SEED:** `2424`
- **Phạm vi dữ liệu:** 24 frame rút từ Data-VF chia đều thành 4 phần việc `L1`–`L4` (`6` frame/phần việc, tổng `319` hộp pre-label `r0`, `309` hộp bản `v1`).

## 1. Bảng ánh xạ bí danh → họ tên

| Bí danh | Thứ tự | Vai phụ trách cố định | Họ và tên | MSSV |
| --- | :---: | --- | --- | --- |
| TA | 1 | Script lead kiêm điều phối | Lê Quang Khải | 2A202603237 |
| TB | 2 | Guideline owner | Nguyễn Đức Anh | 2A202604049 |
| TC | 3 | Audit lead | Dương Quốc Huy | 2A202603311 |
| TD | 4 | QA lead | Đặng Trung Hiếu | 2A202603248 |

## 2. Lịch chuyền dây chuyền 3 lượt (`TEAM.md`, `schedule.csv`, `schedule_r2.csv`)

Mọi thành viên đều làm đủ 3 vai **Tác giả (T) → Người kiểm 1 (K1) → Người kiểm 2 (K2)** trên các phần việc khác nhau; vòng 2 giữ nguyên tác giả và frame, đổi chỗ K1/K2.

| Phần việc | Danh sách 6 frame | Số hộp r0 | T | K1 vòng 1 | K2 vòng 1 | K1 vòng 2 | K2 vòng 2 |
| --- | --- | ---: | :---: | :---: | :---: | :---: | :---: |
| L1 | `s03f41 s01f34 s03f30 s01f27 s04f19 s05f07` | 76 | TA | TB | TC | TC | TB |
| L2 | `s02f55 s01f02 s04f27 s04f32 s02f03 s05f09` | 87 | TB | TC | TD | TD | TC |
| L3 | `s02f12 s01f20 s01f52 s03f32 s04f36 s02f31` | 71 | TC | TD | TA | TA | TD |
| L4 | `s03f54 s02f07 s05f05 s03f56 s04f52 s05f06` | 85 | TD | TA | TB | TB | TA |

## 3. Phân công trách nhiệm cố định

| Trách nhiệm | Vai | Thành viên | Sản phẩm chính trong `ket-qua/` |
| --- | --- | :---: | --- |
| Sprint script & điều phối | Script lead kiêm điều phối | TA | `session.md`, `schedule.csv`, `schedule_r2.csv`, `checks.py`, `script_eval_r1.json`, `script_eval_r2.json`, `script_report.md`, `qc_gate_r2.csv`, checklist nộp |
| Guideline và mã lỗi | Guideline owner | TB | `guideline_v0.md`, `cr_form.csv`, `guideline_v1.md` |
| Gom audit và snapshot | Audit lead | TC | `audit_log_r1.csv`, `audit_log_r2.csv`, `audit_report_r1.json`, `audit_report_r2.json`, `member_report_v0.md`, `member_report_v1.md` |
| Nghiệm thu QC 5 | QA lead | TD | `qc5.csv`, `qc5-frames.csv`, `decision.md` |
| Sản phẩm chung cả nhóm | Cả 4 thành viên | TA, TB, TC, TD | `snapshots/` (`r0_L<k>.csv`, `r1_L<k>_{T,K1,K2}.csv`, `r2_L<k>_{T,K1,K2}.csv`), `gold_report.md`, `present.pdf` (5 slide) |

## 4. Chi tiết công việc theo từng thành viên

### TA · Script lead kiêm điều phối
- **Phần việc tác giả:** `L1` (`6` frame, `76` hộp `r0`).
- **Phần việc kiểm:** Vòng 1: K1 của `L4`, K2 của `L3` · Vòng 2: K1 của `L3`, K2 của `L4`.
- **Sản phẩm nhóm phụ trách:** `ket-qua/session.md`, `ket-qua/schedule.csv`, `ket-qua/schedule_r2.csv`, `ket-qua/checks.py`, `ket-qua/script_eval_r1.json`, `ket-qua/script_eval_r2.json`, `ket-qua/script_report.md`, `ket-qua/qc_gate_r2.csv`, `ket-qua/PHAN_CONG.md`, 7 snapshot của `L1`.
- **Sản phẩm cá nhân:** `ket-qua/ca-nhan/2A202603237_LeQuangKhai.md`, phiếu tự kiểm cá nhân (`ngay-24/phieu-ca-nhan.md`), exit ticket (3 câu).

### TB · Guideline owner
- **Phần việc tác giả:** `L2` (`6` frame, `87` hộp `r0`).
- **Phần việc kiểm:** Vòng 1: K1 của `L1`, K2 của `L4` · Vòng 2: K1 của `L4`, K2 của `L1`.
- **Sản phẩm nhóm phụ trách:** `ket-qua/guideline_v0.md`, `ket-qua/cr_form.csv`, `ket-qua/guideline_v1.md`, 7 snapshot của `L2`.
- **Sản phẩm cá nhân:** `ket-qua/ca-nhan/2A202604049_NguyenDucAnh.md`, phiếu tự kiểm cá nhân (`ngay-24/phieu-ca-nhan.md`), exit ticket (3 câu).

### TC · Audit lead
- **Phần việc tác giả:** `L3` (`6` frame, `71` hộp `r0`).
- **Phần việc kiểm:** Vòng 1: K1 của `L2`, K2 của `L1` · Vòng 2: K1 của `L1`, K2 của `L2`.
- **Sản phẩm nhóm phụ trách:** `ket-qua/audit_log_r1.csv`, `ket-qua/audit_log_r2.csv`, `ket-qua/audit_report_r1.json`, `ket-qua/audit_report_r2.json`, `ket-qua/member_report_v0.md`, `ket-qua/member_report_v1.md`, 7 snapshot của `L3`.
- **Sản phẩm cá nhân:** `ket-qua/ca-nhan/2A202603311_DuongQuocHuy.md`, phiếu tự kiểm cá nhân (`ngay-24/phieu-ca-nhan.md`), exit ticket (3 câu).

### TD · QA lead
- **Phần việc tác giả:** `L4` (`6` frame, `85` hộp `r0`).
- **Phần việc kiểm:** Vòng 1: K1 của `L3`, K2 của `L2` · Vòng 2: K1 của `L2`, K2 của `L3`.
- **Sản phẩm nhóm phụ trách:** `ket-qua/qc5.csv`, `ket-qua/qc5-frames.csv`, `ket-qua/decision.md`, 7 snapshot của `L4`.
- **Sản phẩm cá nhân:** `ket-qua/ca-nhan/2A202603248_DangTrungHieu.md`, phiếu tự kiểm cá nhân (`ngay-24/phieu-ca-nhan.md`), exit ticket (3 câu).

## 5. Việc trong từng chặng T1–T9 (lịch 240 phút)

| Chặng (Phút) | TA (Script + Điều phối) | TB (Guideline) | TC (Audit) | TD (QA) |
| --- | --- | --- | --- | --- |
| **Điểm danh** (0–10) | Chạy `session.py`, chốt `session.md` và `schedule.csv` | Xác nhận thứ tự & vai | Xác nhận thứ tự & vai | Xác nhận thứ tự & vai |
| **T1** (10–30) | Canh giờ, chốt lịch chuyền vòng 1, góp ý tiêu chí đo được | Chủ trì viết `guideline_v0.md` (≤ 1 trang, `7` Rule ID), chốt mã lỗi E1–E8 | Kiểm tra mẫu cột nhật ký khớp `guideline_v0.md` | Rà tiêu chí đo được cho mẫu QC 5 |
| **T2** (30–45) | Chạy PointPillars `best_config.json` cho `L1`, xuất `r0_L1.csv` | Chạy PointPillars cho `L2`, xuất `r0_L2.csv` | Chạy PointPillars cho `L3`, xuất `r0_L3.csv` | Chạy PointPillars cho `L4`, xuất `r0_L4.csv` |
| **T3** (45–90) | Tác giả `L1` → K1 `L4` → K2 `L3`; canh giờ 3×15′; xuất snapshot | Tác giả `L2` → K1 `L1` → K2 `L4`; xuất snapshot | Tác giả `L3` → K1 `L2` → K2 `L1`; gom `audit_log_r1.csv` (`66` dòng) | Tác giả `L4` → K1 `L3` → K2 `L2`; xuất snapshot |
| **T4** (90–125) | Chủ trì `checks.py`, chạy `script_eval.py`, viết `script_report.md` | Viết/rà luật khớp Rule ID (`R_VEG`, `R_HEADING`…) | Cung cấp thống kê lỗi lặp từ `audit_log_r1.csv` | Thử kiểm cờ không khớp, góp ý luật giảm cờ nhầm |
| **T5** (125–145) | Tự chốt điểm yếu & mục tiêu vòng 2 (`1,58 → 1,00`) | Lập `cr_form.csv` (`5` ĐX), trình coach duyệt; chốt mục tiêu (`1,38 → 0,80`) | Chạy `audit_report.py`, soạn `member_report_v0.md`; chốt mục tiêu (`2,39 → 1,20`) | Tự chốt điểm yếu & mục tiêu vòng 2 (`2,94 → 1,50`) |
| **Đổi yêu cầu** (145–150) | Tạo `schedule_r2.csv`, cập nhật `session.md` và luật `R_EXTENT` v1 trong `checks.py` theo ĐX-04 (`5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`) | Cập nhật `guideline_v1.md` kèm changelog (ĐX-01..ĐX-04 duyệt, ĐX-05 từ chối) | Cập nhật mẫu `audit_log_r2.csv` (thêm cột `co_bi_script_co`) | Kiểm tra thay đổi phạm vi/sai số đơn A cho QC 5 |
| **T6** (150–190) | Tác giả `L1` → K1 `L3` → K2 `L4`; vận hành cổng QC `qc_gate_r2.csv` (`318` dòng) | Tác giả `L2` → K1 `L4` → K2 `L1`; tuân thủ `guideline_v1.md` & cổng QC | Tác giả `L3` → K1 `L1` → K2 `L2`; gom `audit_log_r2.csv` (`12` dòng), soạn `member_report_v1.md` | Tác giả `L4` → K1 `L2` → K2 `L3`; qua cổng QC trước khi chuyền |
| **T7** (190–200) | Xác nhận đủ bộ snapshot `r2_*_K2.csv` | Đối chiếu căn cứ lỗi theo `guideline_v1.md` | Cung cấp đối chiếu 2 vòng audit | Khóa snapshot `v1`, rút mẫu ≥ 60 hộp (`qc5.csv`), quét E5 (`qc5-frames.csv`), ký `decision.md` |
| **T8** (200–215) | Ghi số đối chiếu Gold phần script & chuyển tiếp | Ghi nhận xét Gold liên quan quy tắc | Ghi nhận xét Gold về lỗi bỏ lọt/gây thêm | Ghi nhận xét Gold đối chiếu với quyết định QC 5 (chung `gold_report.md`) |
| **T9** (215–235) | Slide 2 & Slide 4 (`present.pdf`), điều phối giờ trình bày | Slide 1 & hỗ trợ tình huống khách trả lô | Slide 3 (điểm yếu → hành động → vòng 2) | Slide 5 (quyết định QC 5 + bài học Gold) |
| **Exit ticket** (235–240) | Tự làm 3 câu trắc nghiệm cá nhân | Tự làm 3 câu trắc nghiệm cá nhân | Tự làm 3 câu trắc nghiệm cá nhân | Tự làm 3 câu trắc nghiệm cá nhân |

## 6. Checklist trước khi commit

- [ ] Chạy `python -m labkit --checkpoint submit` và xử lý hết lỗi cấu trúc/thiếu tệp.
- [ ] Không có dữ liệu `Data-VF`, ảnh camera, ảnh chụp CVAT, ảnh BEV, `local/frames.txt` hoặc file Gold trong `ket-qua/` và trong toàn bộ fork công khai.
- [ ] Đủ 28 snapshot trong `ket-qua/snapshots/` (`r0_L1..4.csv`, `r1_L1..4_{T,K1,K2}.csv`, `r2_L1..4_{T,K1,K2}.csv`), đặt tên đúng quy ước.
- [ ] Mọi kết luận trong báo cáo và `ket-qua/present.pdf` (đủ 5 slide, chỉ dùng bảng/biểu đồ/sơ đồ) đều có số liệu kèm tử số/mẫu số; không xếp hạng người kiểm; mọi thay đổi quy tắc đều có mã trong `cr_form.csv`.
- [x] Đã điền đủ họ tên vào Mục 1 của `PHAN_CONG.md`; cả 4 thành viên đã hoàn thành phiếu tự kiểm cá nhân (`ngay-24/phieu-ca-nhan.md`) sau khi làm `docs/lab/nhap-mon-day-24.html`.
