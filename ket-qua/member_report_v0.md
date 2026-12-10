# Báo cáo điểm yếu v0 · Nhóm LQK

Nguồn: `audit_log_r1.csv` (66 dòng, 66 lỗi tìm thấy qua 2 lượt kiểm sau lượt 3: 18/66 ở lượt 2 và 48/66 ở lượt 3; tổng 319 hộp sau lượt tác giả).

## Bảng 1 · Mã lỗi × tác giả

| Tác giả | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA (phần L1, 76 hộp) | 1 | 1 | 1 | 1 | 1 | 1 | 2 | 4 | 12 |
| TB (phần L2, 87 hộp) | 0 | 1 | 2 | 1 | 1 | 2 | 5 | 0 | 12 |
| TC (phần L3, 71 hộp) | 0 | 2 | 2 | 0 | 4 | 0 | 7 | 2 | 17 |
| TD (phần L4, 85 hộp) | 1 | 4 | 4 | 0 | 1 | 7 | 6 | 2 | 25 |
| **Tổng** | **2** | **8** | **9** | **2** | **7** | **10** | **20** | **8** | **66** |

Phân tách theo `nguon_loi` trên toàn bộ 66 dòng: `PL` (lỗi pre-label chưa được sửa ở lượt 1) = **52/66 (78,8 %)**, `T` (lỗi trực tiếp do tác giả) = **10/66 (15,2 %)**, `K1` (lỗi do người kiểm 1 gây thêm) = **4/66 (6,1 %)**. Theo `audit_report_r1.json` (`loi_tac_gia`, chỉ đếm dòng `nguon_loi = T`):
- **TA (L1)**: 2/12 dòng nguồn T (1 E5, 1 E7); 10/12 nguồn PL; 0/12 nguồn K1.
- **TB (L2)**: 2/12 dòng nguồn T (1 E5, 1 E7); 10/12 nguồn PL; 0/12 nguồn K1.
- **TC (L3)**: 4/17 dòng nguồn T (4 E5); 11/17 nguồn PL; 2/17 nguồn K1 (1 E3, 1 E7).
- **TD (L4)**: 2/25 dòng nguồn T (1 E3, 1 E5); 21/25 nguồn PL; 2/25 nguồn K1 (2 E7).

## Bảng 2 · Lỗi bị bỏ lọt × người kiểm (K1 bỏ, K2 mới bắt)

| Người kiểm | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | Tổng bỏ lọt | Gây thêm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA (K1 phần L4) | 1 | 0 | 0 | 0 | 1 | 7 | 4 | 2 | 15 | 2 |
| TB (K1 phần L1) | 1 | 0 | 0 | 1 | 1 | 1 | 2 | 4 | 10 | 0 |
| TC (K1 phần L2) | 0 | 0 | 0 | 1 | 0 | 2 | 5 | 0 | 8 | 0 |
| TD (K1 phần L3) | 0 | 0 | 0 | 0 | 3 | 0 | 6 | 2 | 11 | 2 |
| **Tổng** | **2** | **0** | **0** | **2** | **5** | **10** | **17** | **8** | **44** | **4** |

Ghi chú nguồn số liệu lượt 3 (`luot = 3`, tổng 48/66 dòng): **44/48 (91,7 %)** là lỗi K1 bỏ lọt (`nguon_loi` là T hoặc PL, khớp `loi_con_ton_sau_k1` trong `audit_report_r1.json`) và **4/48 (8,3 %)** là lỗi K1 gây thêm (`nguon_loi = K1`: TA gây thêm 2 E7 trên L4; TD gây thêm 1 E3 và 1 E7 trên L3). Tỷ lệ bỏ lọt cao ở E7 (17/20), E6 (10/10), E8 (8/8), E5 (5/7), E1 (2/2) và E4 (2/2) chịu ảnh hưởng trực tiếp từ phân lượt `guideline_v0.md`, khi K2 mới được giao soát camera ≤ 20 m, R-LQK-07 (E7), R-LQK-01 (E8) và vật thiếu 30–50 m (E5).

## Mỗi người một điểm yếu, một hành động

Chỉ số kiểm tra thống nhất cho cả 4 thành viên (đo trên cùng định nghĩa ở hai vòng, theo `metrics.json`): **số lỗi người kiểm tìm thấy trong bản tác giả bàn giao, trên 10 hộp** (`errors_found / boxes_T × 10`). Mục tiêu vòng 2 được chốt trước khi chạy vòng 2.

| Thành viên | Điểm yếu (có số) | Hành động đo được ở vòng 2 | Chỉ số kiểm tra |
| --- | --- | --- | --- |
| TA (L1) | E8 (thuộc tính che khuất) chiếm **4/12 (33,3 %)** lỗi phần L1 (4/4 nguồn PL; ngoài ra E7 chiếm 2/12). | Chạy cổng QC (`checks.py`, xử lý 100 % cờ `R_OCCL` và `R_CENTER`) kết hợp soát đáy ≤ 0,2 m mọi khoảng cách theo **ĐX-01** trước khi bàn giao phần L1. | Vòng 1: **12/76 hộp = 1,58 lỗi/10 hộp** → Mục tiêu vòng 2: **≤ 1,00 lỗi/10 hộp**. |
| TB (L2) | E7 (lệch tâm hộp > 0,3 m) chiếm **5/12 (41,7 %)** lỗi phần L2 (1/5 nguồn T, 4/5 nguồn PL). | Chạy cổng QC (`checks.py`, rà 100 % cờ `R_CENTER` — recall vòng 1 đạt 20/20 = 100 % — và cờ `R_EXTENT` v1: lệch > 5 % và ≥ 0,2 m trong 30 m, > 15 % ngoài 30 m) để căn lại tâm trên view trên (lệch ≤ 0,3 m) kết hợp ôm cụm điểm theo **ĐX-04** trước khi bàn giao phần L2. | Vòng 1: **12/87 hộp = 1,38 lỗi/10 hộp** → Mục tiêu vòng 2: **≤ 0,80 lỗi/10 hộp**. |
| TC (L3) | E7 (lệch tâm hộp > 0,3 m) chiếm **7/17 (41,2 %)** lỗi phần L3 (kèm E5 thiếu người đi bộ chiếm 4/17 = 23,5 %, 4/4 nguồn T). | Chạy cổng QC (`checks.py`, xử lý 100 % cờ `R_CENTER` và `R_GROUND_BAND`), căn lại tâm trên view trên và rà vật thiếu/hộp ma theo R-LQK-02 (**ĐX-02**) cùng mặt đường theo **ĐX-01** trước khi bàn giao phần L3. | Vòng 1: **17/71 hộp = 2,39 lỗi/10 hộp** → Mục tiêu vòng 2: **≤ 1,20 lỗi/10 hộp**. |
| TD (L4) | E6 (hộp ma bụi cây/cây) chiếm **7/25 (28,0 %)** lỗi phần L4 (7/7 nguồn PL; ngoài ra E7 chiếm 6/25, E2 chiếm 4/25). | Áp dụng **ĐX-02** (R-LQK-02) kết hợp cổng QC (`R_VEG`): mở camera kiểm 100 % hộp xe có đỉnh điểm < 1,30 m hoặc bị cờ `R_VEG` để xóa hộp ma, đồng thời kiểm đáy ≤ 0,2 m mọi khoảng cách theo **ĐX-01** trước khi bàn giao phần L4. | Vòng 1: **25/85 hộp = 2,94 lỗi/10 hộp** → Mục tiêu vòng 2: **≤ 1,50 lỗi/10 hộp**. |

## Lỗi lặp lại cả nhóm → đề xuất đổi quy tắc đã gửi

| Mã lỗi | Số lần | Quy tắc gây ra | Mã đề xuất đổi quy tắc |
| --- | ---: | --- | --- |
| E6 | 10/66 (15,2 %) | `R-LQK-02` v0 chỉ lọc < 5 điểm, chưa có tiêu chí hộp ma bụi cây/tán cây (85–953 điểm) và K1 chưa mở camera | **ĐX-02** (`da_duyet`) |
| E3 | 9/66 (13,6 %) | `R-LQK-06` v0 dùng dung sai ±15 %, chưa đáp ứng Đơn A của khách (±5 % / ±10 %, tối thiểu 0,2 m trong 30 m; luật `R_EXTENT` v1 kiểm > 5 % và ≥ 0,2 m trong 30 m, > 15 % ngoài 30 m) | **ĐX-04** (`da_duyet`) |
| E2 | 8/66 (12,1 %) | `R-LQK-04` v0 đặt ngưỡng 0,3 m và tác giả chỉ kiểm ≤ 30 m nên 8/8 lỗi PL dồn sang K1 | **ĐX-01** (`da_duyet`) |
| E8 | 8/66 (12,1 %) | `R-LQK-01` v0 yêu cầu kiểm camera; nhóm đề xuất tự bật `occluded = 1` theo góc che ≥ 95 % nhưng độ che góc chỉ khớp 2/12 ca Day 14 | **ĐX-05** (`tu_choi` — giữ R-LQK-01 v0) |
| E1 | 2/66 (3,0 %) | `R-LQK-03` v0 chỉ giao K2 đối chiếu camera ≤ 20 m; đợt rà 221 xe ≤ 40 m phát hiện thêm 5 hộp ngược đầu ở 20–34 m | **ĐX-03** (`da_duyet`) |

Ghi chú: **E7** (20/66 = 30,3 %) và **E5** (7/66 = 10,6 %) không thay đổi câu chữ ngưỡng trong `cr_form.csv` vì ngưỡng `R-LQK-07` (≤ 0,3 m) và `R-LQK-02` (≥ 10 điểm người / ≥ 40 điểm xe) đã phù hợp; nhóm xử lý bằng cách chuyển `R-LQK-07` và quét vật thiếu lên ngay lượt K1 trong phân lượt `guideline_v1.md`, đồng thời dùng `R_CENTER` (recall vòng 1 đạt 20/20 = 100 %) ở cổng QC vòng 2.

## Lưu ý

Báo cáo này là phản hồi nghề nghiệp, không dùng để xếp hạng.
