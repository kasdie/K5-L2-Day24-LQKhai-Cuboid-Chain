# Báo cáo điểm yếu v1 · Nhóm LQK

Nguồn: `audit_log_r1.csv` (66 dòng, 18 ở lượt 2 và 48 ở lượt 3; 319 hộp sau lượt T), `audit_log_r2.csv` (12 dòng, 9 ở lượt 2 và 3 ở lượt 3; 312 hộp sau lượt T, 309 hộp v1 sau K2) và `qc_gate_r2.csv` (318 dòng cổng QC).

## Bảng 1 · Mã lỗi × tác giả

### Bảng 1a · Vòng 1 (`audit_log_r1.csv`)

| Tác giả | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA (phần L1, 76 hộp) | 1 | 1 | 1 | 1 | 1 | 1 | 2 | 4 | 12 |
| TB (phần L2, 87 hộp) | 0 | 1 | 2 | 1 | 1 | 2 | 5 | 0 | 12 |
| TC (phần L3, 71 hộp) | 0 | 2 | 2 | 0 | 4 | 0 | 7 | 2 | 17 |
| TD (phần L4, 85 hộp) | 1 | 4 | 4 | 0 | 1 | 7 | 6 | 2 | 25 |
| **Tổng** | **2** | **8** | **9** | **2** | **7** | **10** | **20** | **8** | **66** |

Phân tách theo `nguon_loi` vòng 1: `PL` = **52/66 (78,8 %)**, `T` = **10/66 (15,2 %)**, `K1` = **4/66 (6,1 %)**. Theo `audit_report_r1.json` (`loi_tac_gia`, chỉ nguồn T): TA 2/12 (1 E5, 1 E7), TB 2/12 (1 E5, 1 E7), TC 4/17 (4 E5), TD 2/25 (1 E3, 1 E5).

### Bảng 1b · Vòng 2 (`audit_log_r2.csv`)

| Tác giả | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | Tổng |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA (phần L1, 75 hộp) | 1 | 0 | 0 | 0 | 0 | 1 | 1 | 0 | 3 |
| TB (phần L2, 85 hộp) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TC (phần L3, 74 hộp) | 2 | 0 | 0 | 1 | 0 | 2 | 1 | 2 | 8 |
| TD (phần L4, 78 hộp) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 |
| **Tổng** | **3** | **0** | **0** | **1** | **0** | **3** | **2** | **3** | **12** |

Phân tách theo `nguon_loi` vòng 2: `PL` = **8/12 (66,7 %)**, `T` = **4/12 (33,3 %)**, `K1` = **0/12 (0,0 %)**. Theo `audit_report_r2.json` (`loi_tac_gia`, chỉ nguồn T): TA 1/3 (1 E7), TB 0/0, TC 3/8 (1 E7, 2 E8), TD 0/1.

## Bảng 2 · Lỗi bị bỏ lọt × người kiểm (K1 bỏ, K2 mới bắt)

### Bảng 2a · Vòng 1 (`luot = 3`, 48/66 dòng)

| Người kiểm | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | Tổng bỏ lọt | Gây thêm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA (K1 phần L4) | 1 | 0 | 0 | 0 | 1 | 7 | 4 | 2 | 15 | 2 |
| TB (K1 phần L1) | 1 | 0 | 0 | 1 | 1 | 1 | 2 | 4 | 10 | 0 |
| TC (K1 phần L2) | 0 | 0 | 0 | 1 | 0 | 2 | 5 | 0 | 8 | 0 |
| TD (K1 phần L3) | 0 | 0 | 0 | 0 | 3 | 0 | 6 | 2 | 11 | 2 |
| **Tổng** | **2** | **0** | **0** | **2** | **5** | **10** | **17** | **8** | **44** | **4** |

### Bảng 2b · Vòng 2 (`luot = 3`, 3/12 dòng, sau khi đổi chỗ K1/K2)

| Người kiểm | E1 | E2 | E3 | E4 | E5 | E6 | E7 | E8 | Tổng bỏ lọt | Gây thêm |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| TA (K1 phần L3) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 2 | 2 | 0 |
| TB (K1 phần L4) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 1 | 0 |
| TC (K1 phần L1) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| TD (K1 phần L2) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| **Tổng** | **0** | **0** | **0** | **0** | **0** | **0** | **0** | **3** | **3** | **0** |

Khớp `audit_report_r2.json` (`loi_con_ton_sau_k1`): TA còn 2 E8 trên L3, TB còn 1 E8 trên L4; không có ca K1 gây thêm (0/12).

## Mỗi người một điểm yếu, một hành động

Chỉ số kiểm tra thống nhất cho hai vòng (`metrics.json`): **số lỗi người kiểm tìm thấy trong bản tác giả bàn giao, trên 10 hộp** (`errors_found / boxes_T × 10`). Tỷ lệ đạt mục tiêu = `(vòng 2 − vòng 1) / (mục tiêu − vòng 1)`, giới hạn trong đoạn `[0; 1]`.

| Thành viên | Điểm yếu (có số) | Hành động đo được ở vòng 2 | Chỉ số kiểm tra | Kết quả vòng 2 |
| --- | --- | --- | --- | --- |
| TA (L1) | E8 (che khuất) chiếm **4/12 (33,3 %)** lỗi phần L1 (4/4 nguồn PL; ngoài ra E7 chiếm 2/12). | Chạy cổng QC (`checks.py`, xử lý 100 % cờ `R_OCCL` và `R_CENTER`) kết hợp soát đáy ≤ 0,2 m mọi khoảng cách theo **ĐX-01** trước khi bàn giao phần L1. | Vòng 1: **12/76 = 1,58 lỗi/10 hộp** → Mục tiêu: **≤ 1,00 lỗi/10 hộp**. | **3/75 = 0,40 lỗi/10 hộp** (E8: 4 → 0, E7: 2 → 1); đạt `(0,40 − 1,58) / (1,00 − 1,58) = 2,034` → giới hạn **1,000 (100 %)**. |
| TB (L2) | E7 (lệch tâm > 0,3 m) chiếm **5/12 (41,7 %)** lỗi phần L2 (1/5 nguồn T, 4/5 nguồn PL). | Chạy cổng QC (`checks.py`, rà 100 % cờ `R_CENTER` — recall vòng 1 đạt 20/20 = 100 % — và cờ `R_EXTENT` v1: lệch > 5 % và ≥ 0,2 m trong 30 m, > 15 % ngoài 30 m) để căn lại tâm trên view trên (lệch ≤ 0,3 m) kết hợp ôm cụm điểm theo **ĐX-04** trước khi bàn giao phần L2. | Vòng 1: **12/87 = 1,38 lỗi/10 hộp** → Mục tiêu: **≤ 0,80 lỗi/10 hộp**. | **0/85 = 0,00 lỗi/10 hộp** (E7: 5 → 0; 0/85 lỗi ở mọi mã); đạt `(0,00 − 1,38) / (0,80 − 1,38) = 2,379` → giới hạn **1,000 (100 %)**. |
| TC (L3) | E7 (lệch tâm > 0,3 m) chiếm **7/17 (41,2 %)** lỗi phần L3 (kèm E5 chiếm 4/17 = 23,5 %, 4/4 nguồn T). | Chạy cổng QC (`checks.py`, xử lý 100 % cờ `R_CENTER` và `R_GROUND_BAND`), căn lại tâm trên view trên và rà vật thiếu/hộp ma theo R-LQK-02 (**ĐX-02**) cùng mặt đường theo **ĐX-01** trước khi bàn giao phần L3. | Vòng 1: **17/71 = 2,39 lỗi/10 hộp** → Mục tiêu: **≤ 1,20 lỗi/10 hộp**. | **8/74 = 1,08 lỗi/10 hộp** (E7: 7 → 1, E5: 4 → 0); đạt `(1,08 − 2,39) / (1,20 − 2,39) = 1,101` → giới hạn **1,000 (100 %)**. |
| TD (L4) | E6 (hộp ma bụi cây/cây) chiếm **7/25 (28,0 %)** lỗi phần L4 (7/7 nguồn PL; ngoài ra E7 chiếm 6/25, E2 chiếm 4/25). | Áp dụng **ĐX-02** (R-LQK-02) kết hợp cổng QC (`R_VEG`): mở camera kiểm 100 % hộp xe có đỉnh điểm < 1,30 m hoặc bị cờ `R_VEG` để xóa hộp ma, đồng thời kiểm đáy ≤ 0,2 m mọi khoảng cách theo **ĐX-01** trước khi bàn giao phần L4. | Vòng 1: **25/85 = 2,94 lỗi/10 hộp** → Mục tiêu: **≤ 1,50 lỗi/10 hộp**. | **1/78 = 0,13 lỗi/10 hộp** (E6: 7 → 0, E7: 6 → 0, E2: 4 → 0); đạt `(0,13 − 2,94) / (1,50 − 2,94) = 1,951` → giới hạn **1,000 (100 %)**. |

**Điểm cải thiện của nhóm (thang 7 theo rubric):** cả 4/4 thành viên đều vượt mục tiêu nên tỷ lệ đạt từng người được giới hạn ở `1,000 (100 %)`; trung bình = `(1,000 + 1,000 + 1,000 + 1,000) / 4 = 4,000 / 4 = 1,000 (100 %)` → `7 × 1,000 =` **7,00 / 7 điểm** (khớp `metrics.json`: `improvement_points = 7,0`).

## Lỗi lặp lại cả nhóm → đề xuất đổi quy tắc đã gửi

| Mã lỗi | Số lần (V1 → V2) | Quy tắc gây ra | Mã đề xuất đổi quy tắc |
| --- | ---: | --- | --- |
| E6 | 10/66 → 3/12 | `R-LQK-02` v0 chỉ lọc < 5 điểm, chưa có tiêu chí hộp ma bụi cây/tán cây và K1 chưa mở camera (V2 cổng QC `R_VEG` sửa thêm 4 ca ở lượt 1) | **ĐX-02** (`da_duyet`) |
| E3 | 9/66 → 0/12 | `R-LQK-06` v0 dùng dung sai ±15 %; Đơn A siết ±5 % / ±10 % (tối thiểu 0,2 m) trong 30 m; luật `R_EXTENT` v1 (> 5 % và ≥ 0,2 m trong 30 m; > 15 % ngoài 30 m) đã bắt và sửa 15 ca ngay ở cổng QC lượt 1 | **ĐX-04** (`da_duyet`) |
| E2 | 8/66 → 0/12 | `R-LQK-04` v0 đặt ngưỡng 0,3 m và tác giả chỉ kiểm ≤ 30 m | **ĐX-01** (`da_duyet`) |
| E8 | 8/66 → 3/12 | `R-LQK-01` v0 yêu cầu kiểm camera; đề xuất tự bật `occluded = 1` theo góc che bị từ chối | **ĐX-05** (`tu_choi` — giữ R-LQK-01 v0) |
| E1 | 2/66 → 3/12 | `R-LQK-03` v0 chỉ kiểm camera ≤ 20 m; V2 mở rộng K1 kiểm camera ≤ 50 m nên bắt thêm 3 ca PL ở 20–50 m (ngoài 2 ca `R_HEADING_ROW` đã sửa ở cổng QC lượt 1) | **ĐX-03** (`da_duyet`) |

## Kết luận vòng 2

1. **Tổng số lỗi giảm mạnh trên mọi mã trọng tâm vòng 1:** tổng dòng nhật ký giảm từ **66** dòng (trên 319 hộp = 2,07 lỗi/10 hộp) xuống **12** dòng (trên 312 hộp = 0,38 lỗi/10 hộp), giảm **54/66 (81,8 %)**. Các lỗi trọng tâm vòng 1 đều giảm sâu: E7 từ 20 → 2 (giảm 18/20 = 90,0 %), E6 từ 10 → 3 (giảm 7/10 = 70,0 %), E3 từ 9 → 0 (giảm 9/9 = 100 % nhờ cập nhật `R_EXTENT` v1 theo **ĐX-04** bắt và sửa 15 ca ngay ở cổng QC lượt 1), E2 từ 8 → 0 (8/8 = 100 %), E5 từ 7 → 0 (7/7 = 100 %), E8 từ 8 → 3 (giảm 5/8 = 62,5 %); 7/12 (58,3 %) ca còn lại ở vòng 2 thuộc nhóm cần đối chiếu camera (3 E1, 3 E6, 1 E4).
2. **Lỗi K1 bỏ lọt và gây thêm giảm sát mức 0:** số lỗi K1 bỏ lọt để K2 mới bắt giảm từ **44/66 (66,7 %)** xuống **3/12 (25,0 %)** (giảm **41/44 = 93,2 %**), đồng thời tỷ lệ lỗi phát hiện ngay ở lượt K1 tăng từ **18/66 (27,3 %)** lên **9/12 (75,0 %)**; cả 3/3 ca còn tồn sau K1 ở vòng 2 đều là E8 mức nhẹ (phân lượt v1 vẫn giao K2 kiểm R-LQK-01); số lỗi do K1 gây thêm giảm từ **4/66 (6,1 %)** xuống **0/12 (0,0 %)**.
3. **Tác động cổng QC (`R_EXTENT` v1) và hiệu năng script ở vòng 2:** cổng QC ghi nhận **318** dòng cờ (`qc_gate_r2.csv`): **22/318 (6,9 %)** sửa ngay ở lượt 1 trước khi chuyền sang K1 — gồm **15** E3 từ `R_EXTENT` v1 (lệch > 5 % và ≥ 0,2 m trong 30 m; > 15 % ngoài 30 m), **4** E6 (`R_VEG`), **2** E1 (`R_HEADING_ROW`) và **1** E7 (`R_CENTER`) — và **296/318 (93,1 %)** giữ lại có ghi lý do. Trên nhật ký vòng 2, **5/12 (41,7 %)** lỗi có `co_bi_script_co = co` (2 E7, 3 E8); recall `script_eval_r2` đạt **5/12 (41,7 %)** và precision tối thiểu đạt **5/200 (2,5 %)**, so với vòng 1 (`script_eval_r1.json`, đo lại với `R_EXTENT` v1) là recall **48/59 (81,4 %)** và precision tối thiểu **48/323 (14,9 %)** (`R_EXTENT` v1: 7/37 = 18,9 %); 7/12 ca vòng 2 không bị script gắn cờ đều thuộc nhóm cần ảnh camera (3 E1, 3 E6, 1 E4).

## Lưu ý

- Báo cáo này là phản hồi nghề nghiệp, không dùng để xếp hạng.
- **Thừa kế đầu vào sạch hơn ở vòng 2:** vòng 2 xuất phát từ bộ snapshot K2 vòng 1 (đã sửa 66 lỗi của vòng 1), nên số lỗi vòng 2 giảm mạnh xuống 12 dòng là kết quả kỳ vọng một phần do nền đầu vào đã sạch hơn, không tách riêng hoàn toàn khỏi nỗ lực cá nhân.
- **Cổng QC ở lượt tác giả lọc trước nhiều cờ và tác động đa nhân tố:** ở vòng 2, cổng QC (`checks.py`, với luật `R_EXTENT` v1 kiểm > 5 % và ≥ 0,2 m trong 30 m, > 15 % ngoài 30 m theo ĐX-04) đã giúp tác giả phát hiện và sửa ngay **22/318 (6,9 %)** cờ ở lượt 1 (15 E3, 4 E6, 2 E1, 1 E7) trước khi người kiểm K1/K2 nhìn thấy bản bàn giao. Do đó, mức giảm từ 66 → 12 dòng lỗi (44 → 3 lỗi K1 bỏ lọt và 4/4 thành viên vượt mục tiêu đạt 7,00/7 điểm) phản ánh tác động cộng gộp của **nền đầu vào vòng 1 K2**, **cổng QC ở lượt tác giả**, **guideline v1** (ĐX-01..04 và chuyển kiểm camera R-LQK-02/03/05 cùng R-LQK-07 lên lượt K1) và **đổi lịch chuyền K1/K2** (`schedule_r2.csv`), không chỉ riêng sự cải thiện cá nhân.
- **Giới hạn đo lường:** nhật ký chỉ phản ánh lỗi mà người kiểm phát hiện được (đồng thuận giữa các lượt không chứng minh khớp nhãn chuẩn); số liệu đối chiếu gold ẩn ở T8 chưa có số trong báo cáo này.
