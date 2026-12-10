# Báo cáo Sprint Script & Cổng QC (T4) · Nhóm LQK

- **Phụ trách:** TA (Script lead kiêm điều phối)
- **Nguồn số liệu:** `ket-qua/checks.py` (12 luật, gồm `R_EXTENT` bản v1 theo ĐX-04), `ket-qua/script_eval_r1.json`, `ket-qua/script_eval_r2.json`, `ket-qua/flags_eval_r1.csv`, `ket-qua/flags_eval_r2.csv`, `ket-qua/audit_log_r1.csv`, `ket-qua/audit_log_r2.csv`, `ket-qua/qc_gate_r2.csv`, `ket-qua/metrics.json`.

## Danh mục 12 luật trong `checks.py`

Phạm vi áp dụng: mọi cuboid có tâm trong bán kính ngang `≤ 50 m` (lọc trong `load_snapshot`). Bộ script gồm **3 luật mẫu** từ `checks_starter.py` và **9 luật mới** do nhóm xây dựng (5 luật đợt 1 tạo baseline 8 luật + 4 luật đợt 2 khắc phục điểm yếu baseline).

| # | Luật (`checks.py`) | Hàm | Nguồn | Mã lỗi | Ngưỡng & điều kiện phát cờ |
| ---: | --- | --- | --- | :---: | --- |
| 1 | `R_DAY` | `rule_day` | Mẫu | E2 | Đáy hộp `z - h/2` lệch `ground_z` (bách phân vị thứ 5 — p5 — điểm vòng ngoài `+4 m`, cần `≥ 12` điểm và `≥ 12` điểm trong `[p5 - 0,1; p5 + 0,15]`) `> 0,3 m`. |
| 2 | `R_SIZE` | `rule_size` | Mẫu | E3 | Một trong ba chiều `l, w, h` nằm ngoài khoảng Bảng 4.3 ± 15 % (`[0,85·min; 1,15·max]` theo lớp). |
| 3 | `R_PTS` | `rule_pts` | Mẫu | E6 | Số điểm LiDAR nằm bên trong hộp `< 5`. |
| 4 | `R_HEADING` | `rule_heading` | Mới (đợt 1) | E1 | `Car/Truck/Bus`, cụm điểm trong hộp mở rộng `+0,3 m` (`z ∈ [bottom + 0,2; top]`, `≥ 30` điểm) có tỷ số trục chính XY `√(λ₁/λ₂) ≥ 1,6` và góc trục lệch `yaw` `> 30°` (mod `180°`). |
| 5 | `R_DUP` | `rule_dup` | Mới (đợt 1) | E6 | Tồn tại hộp khác trong cùng frame có `BEV-IoU > 0,3`. |
| 6 | `R_CENTER` | `rule_center` | Mới (đợt 1) | E7 | Cụm điểm trong hộp mở rộng `+0,5 m` (`z ∈ [bottom + 0,2; top]`, `≥ 20` điểm) có độ trải `≥ 0,8·l` (hoặc `≥ 0,8·w`) và trung điểm lệch tâm hộp `> 0,3 m`. |
| 7 | `R_CLASS` | `rule_class` | Mới (đợt 1) | E4 | Lệch kích thước đặc trưng lớp: `Car` (`l > 5,6 m` & `h > 2,2 m`); `Truck` (`l < 4,0 m` & `h < 1,8 m`); `Cyclist` (`l < 1,0 m` & `w < 1,0 m`); `Pedestrian` (`l > 1,3 m`); `Bus` (`l < 9,0 m`). |
| 8 | `R_HEADING_ROW` | `rule_heading_row` | Mới (đợt 1) | E1 | `Car` có `≥ 3` xe `Car` lân cận trong bán kính `12 m` song song (`< 20°` mod `180°`) và `yaw` ngược chiều (`> 150°`) với tất cả các xe đó. |
| 9 | `R_GROUND_BAND` | `rule_ground_band` | Mới (đợt 2) | E2 | Đáy hộp lệch `> 0,3 m` so với trung vị dải điểm nền `[p5 - 0,05; p5 + 0,25]` trong vòng ngoài `+2 m` (cần `≥ 20` điểm vòng và `≥ 12` điểm trong dải). |
| 10 | `R_VEG` | `rule_veg` | Mới (đợt 2) | E6 | `Car/Truck/Bus`, `≥ 20` điểm trong hộp mở rộng `+0,3 m` (`z ∈ [g + 0,15; g + 4,0]`): bụi cây (`max < 1,30 m` & `median < 1,0 m`) hoặc tán cây (`> 10 %` điểm có `z - g > h + 0,8 m`). |
| 11 | `R_EXTENT` | `rule_extent` | Mới (đợt 2, cập nhật v1 / ĐX-04) | E3 | `Car/Truck/Bus`, `≥ 30` điểm trong hộp mở rộng `+0,4 m` (`z ∈ [max(bottom, g) + 0,2; top + 0,2]`), trên trục thấy đủ (`ext ≥ 0,8·size`) và trong biên lớp (`ext + 0,1 ≤ max_size`): trong `≤ 30 m` cờ khi vượt `> 5 %` và chênh `≥ 0,2 m` (`ext > 1,05·size` & `ext - size ≥ 0,2 m`); ngoài `30 m` cờ khi vượt `> 15 %` (`ext > 1,15·size`). |
| 12 | `R_OCCL` | `rule_occl` | Mới (đợt 2) | E8 | Hộp có `occluded = 0`, `≥ 95 %` góc nhìn BEV bị các hộp gần LiDAR hơn `> 1,0 m` che khuất và có `< 30` điểm bên trong. |

## 1. Cách đo

- `scripts/script_eval.py` chạy `ket-qua/checks.py` trên **8 snapshot trước lượt kiểm** của cả 4 phần việc ở mỗi vòng: `r<n>_L1..L4_T.csv` (đối chiếu dòng audit lượt 2 do K1 phát hiện trên bản tác giả) và `r<n>_L1..L4_K1.csv` (đối chiếu dòng audit lượt 3 do K2 phát hiện trên bản K1), kể cả phần việc không có dòng audit.
- **Không đo trên `r<n>_L*_K2.csv`:** mọi lỗi trong `audit_log` đã được sửa trước hoặc tại lượt K2, nên đo trên bản K2 sẽ cho recall gần `0` bất kể luật tốt hay kém.
- Khóa ghép là `(snapshot, frame, box_id, ma_loi)`: nhiều luật cùng báo một mã lỗi trên cùng hộp được gộp thành **1 cờ duy nhất** ở bảng tổng và bảng theo mã lỗi (nhưng tính riêng từng luật ở bảng `theo_luat`).
- Các dòng audit không có hộp tương ứng trong snapshot trước lượt kiểm (cụ thể là `E5` — thiếu vật) được tách sang `audit_ngoai_mau` và không tính vào mẫu số recall.
- **Precision là cận dưới (`precision_toi_thieu`):** cờ không khớp `audit_log` có thể là lỗi người kiểm bỏ sót, hoặc là cờ đúng trên `_T.csv` mà K1 bỏ lọt rồi K2 mới bắt trên `_K1.csv` (nên bị đếm cờ 2 lần nhưng chỉ khớp 1 lần ở `_K1.csv`). Cần mở `scripts/bev_viz.py` hoặc đối chiếu camera trước khi kết luận cờ nhầm.

## 2. Bảng tổng vòng 1 và vòng 2

| Vòng | Snapshot chạy | Tổng audit | `audit_so_duoc` | `audit_ngoai_mau` | Số cờ duy nhất (`co`) | Số khớp (`khop`) | Recall (`khop/audit_so_duoc`) | Precision tối thiểu (`khop/co`) |
| --- | ---: | ---: | ---: | --- | ---: | ---: | --- | --- |
| Vòng 1 | 8 (`r1_L1..L4_T/K1`) | 66 | 59 | `E5: 7` | 323 | 48 | `48/59` = **0,814** | `48/323` = **0,149** |
| Vòng 2 | 8 (`r2_L1..L4_T/K1`) | 12 | 12 | 0 (`{}`) | 200 | 5 | `5/12` = **0,417** | `5/200` = **0,025** |

**Nhận xét nhanh:** Số dòng audit giảm mạnh từ `66` (vòng 1) xuống `12` (vòng 2) và recall đo trên bản trước kiểm chuyển từ `48/59` (0,814) sang `5/12` (0,417) do hai yếu tố quy trình cần nêu thẳng thắn: (i) vòng 2 bắt đầu từ bộ nhãn K2 vòng 1 (đã xử lý phần lớn lỗi hình học từ vòng 1) và chạy cổng QC ngay lượt 1 (tác giả), sửa trực tiếp **`22`** cờ (gồm `15` cờ `E3` từ `R_EXTENT` v1 theo ĐX-04, `4` cờ `E6`, `2` cờ `E1`, `1` cờ `E7`) trước khi K1 và K2 nhìn thấy bản bàn giao — vì vậy mức giảm lỗi không chỉ đến từ cải thiện cá nhân; (ii) khi lỗi hình học dễ phát hiện đã bị chặn ở lượt 1 (`E2` từ `8` xuống `0`, `E3` từ `9` xuống `0`, `E7` từ `20` xuống `2`, `E8` từ `8` xuống `3`), phần lớn `7/12` lỗi còn lại trên `r2_L*_T/K1` là lỗi ngữ nghĩa/camera mà LiDAR đơn frame không cờ được (`3/12` `E1` ngược đầu `180°`, `3/12` `E6` hộp ma ngoài tiêu chí bụi/tán cây, `1/12` `E4` `Car→Bus`), trong khi script vẫn bắt đủ `2/2` lỗi `E7` và `3/3` lỗi `E8`. Ở vòng 1, số cờ duy nhất tăng lên `323` (precision tối thiểu `48/323` = 0,149) vì `R_EXTENT` bản v1 (5 % + ≥ 0,2 m trong 30 m) phát thêm `30` cờ trên các hộp lệch kích thước 5–15 % vốn chưa bị coi là lỗi theo guideline v0 (±15 %).

## 3. Bảng theo mã lỗi, theo luật và giải thích `null`

### 3.1. Theo mã lỗi (vòng 1 và vòng 2)

| Mã lỗi | V1 audit | V1 cờ | V1 khớp | V1 Recall | V1 Prec. tối thiểu | V2 audit | V2 cờ | V2 khớp | V2 Recall | V2 Prec. tối thiểu |
| :---: | ---: | ---: | ---: | --- | --- | ---: | ---: | ---: | --- | --- |
| E1 | 2 | 24 | 0 | `0/2` = 0,000 | `0/24` = 0,000 | 3 | 19 | 0 | `0/3` = 0,000 | `0/19` = 0,000 |
| E2 | 8 | 105 | 8 | `8/8` = 1,000 | `8/105` = 0,076 | 0 | 89 | 0 | **`null` (`0/0`)** | `0/89` = 0,000 |
| E3 | 9 | 40 | 8 | `8/9` = 0,889 | `8/40` = 0,200 | 0 | 2 | 0 | **`null` (`0/0`)** | `0/2` = 0,000 |
| E4 | 2 | 0 | 0 | `0/2` = 0,000 | **`null` (`0/0`)** | 1 | 0 | 0 | `0/1` = 0,000 | **`null` (`0/0`)** |
| E6 | 10 | 86 | 4 | `4/10` = 0,400 | `4/86` = 0,047 | 3 | 72 | 0 | `0/3` = 0,000 | `0/72` = 0,000 |
| E7 | 20 | 52 | 20 | `20/20` = 1,000 | `20/52` = 0,385 | 2 | 12 | 2 | `2/2` = 1,000 | `2/12` = 0,167 |
| E8 | 8 | 16 | 8 | `8/8` = 1,000 | `8/16` = 0,500 | 3 | 6 | 3 | `3/3` = 1,000 | `3/6` = 0,500 |
| *E5* | *7 (ngoài mẫu)* | *—* | *—* | *—* | *—* | *0* | *—* | *—* | *—* | *—* |

### 3.2. Theo từng luật (đủ 12 luật)

Lưu ý: tổng số lượt cờ theo luật là `357` ở vòng 1 (trùng `34` cờ `E2` giữa `R_DAY` và `R_GROUND_BAND` so với `323` cờ duy nhất) và `229` ở vòng 2 (trùng `29` cờ `E2` giữa `R_DAY` và `R_GROUND_BAND` so với `200` cờ duy nhất).

| Luật | Mã lỗi | Nhóm | V1 cờ | V1 khớp | V1 Prec. tối thiểu | V2 cờ | V2 khớp | V2 Prec. tối thiểu |
| --- | :---: | --- | ---: | ---: | --- | ---: | ---: | --- |
| `R_OCCL` | E8 | Mới (đợt 2) | 16 | 8 | `8/16` = **0,500** | 6 | 3 | `3/6` = **0,500** |
| `R_CENTER` | E7 | Mới (đợt 1) | 52 | 20 | `20/52` = **0,385** | 12 | 2 | `2/12` = **0,167** |
| `R_SIZE` | E3 | Mẫu | 3 | 1 | `1/3` = **0,333** | 2 | 0 | `0/2` = 0,000 |
| `R_GROUND_BAND` | E2 | Mới (đợt 2) | 42 | 8 | `8/42` = **0,190** | 33 | 0 | `0/33` = 0,000 |
| `R_EXTENT` | E3 | Mới (đợt 2, v1) | 37 | 7 | `7/37` = **0,189** | 0 | 0 | **`null` (`0/0`)** |
| `R_VEG` | E6 | Mới (đợt 2) | 86 | 4 | `4/86` = 0,047 | 72 | 0 | `0/72` = 0,000 |
| `R_DAY` | E2 | Mẫu | 97 | 4 | `4/97` = 0,041 | 85 | 0 | `0/85` = 0,000 |
| `R_HEADING` | E1 | Mới (đợt 1) | 16 | 0 | `0/16` = 0,000 | 15 | 0 | `0/15` = 0,000 |
| `R_HEADING_ROW` | E1 | Mới (đợt 1) | 8 | 0 | `0/8` = 0,000 | 4 | 0 | `0/4` = 0,000 |
| `R_PTS` | E6 | Mẫu | 0 | 0 | **`null` (`0/0`)** | 0 | 0 | **`null` (`0/0`)** |
| `R_DUP` | E6 | Mới (đợt 1) | 0 | 0 | **`null` (`0/0`)** | 0 | 0 | **`null` (`0/0`)** |
| `R_CLASS` | E4 | Mới (đợt 1) | 0 | 0 | **`null` (`0/0`)** | 0 | 0 | **`null` (`0/0`)** |

### 3.3. Giải thích mọi giá trị `null`

1. **`E4.precision_toi_thieu = null` ở vòng 1 (`0/0`) và vòng 2 (`0/0`)** (tương ứng `R_CLASS` phát `0` cờ ở cả hai vòng): mẫu số (số cờ E4) bằng `0`. Các ca sai lớp thật (`s05f07 #1075` xe tải gán `Car`, `s01f02 #2016` xe máy gán `Car` ở V1; `s01f20 #3013` hộp `Car` nằm trên thân xe buýt ở V2) đều giữ kích thước hộp `Car` thông thường của pre-label nên không chạm ngưỡng cực đoan của `R_CLASS` (`Car` dài `> 5,6 m` & cao `> 2,2 m`).
2. **`E2.recall = null` ở vòng 2 (`0/0`)**: mẫu số (số lỗi E2 trong `audit_log_r2.csv`) bằng `0`. Sau ĐX-01 (tác giả kiểm đáy ở mọi khoảng cách `≤ 0,2 m` theo trung vị dải nền), K1 và K2 không còn ghi nhận lỗi E2 nào (`0/12` dòng).
3. **`E3.recall = null` ở vòng 2 (`0/0`)**: mẫu số (số lỗi E3 trong `audit_log_r2.csv`) bằng `0`. Sau khi cập nhật `R_EXTENT` bản v1 theo ĐX-04 (5 % + ≥ 0,2 m trong 30 m; 15 % ngoài 30 m), cổng QC ở lượt 1 (tác giả) đã phát cờ và sửa trực tiếp toàn bộ `15` ca `E3` trước khi xuất `r2_L*_T.csv`, nên không còn lỗi `E3` nào lọt sang lượt K1 và K2 (`0/12` dòng).
4. **Các luật không xuất hiện trong `theo_luat` (`0/0 = null`)**:
   - `R_PTS` (V1, V2): tác giả đã xóa hết hộp `< 5` điểm ở lượt 1 trước khi xuất `*_T.csv`.
   - `R_DUP` (V1, V2): không có cặp hộp cùng frame nào chồng lấp `BEV-IoU > 0,3` trong các snapshot `_T` và `_K1`.
   - `R_CLASS` (V1, V2): giải thích như mục E4 ở trên.
   - `R_EXTENT` (V2): toàn bộ `15` cờ `R_EXTENT` v1 phát sinh ở vòng 2 đã được tác giả sửa ngay tại cổng QC lượt 1 trước khi lưu `r2_L*_T.csv`, nên không còn cờ `R_EXTENT` nào trên các snapshot `_T` và `_K1` của vòng 2.
5. **`E5` không nằm trong `theo_ma_loi`** (`7` dòng ngoài mẫu ở V1, `0` ở V2): E5 là vật chưa có hộp trong snapshot, nên bộ kiểm theo từng hộp không thể phát cờ.

## 4. Tiến trình sprint script

1. **Mốc baseline (8 luật đầu tiên):** `R_DAY`, `R_SIZE`, `R_PTS` (mẫu) + `R_HEADING`, `R_DUP`, `R_CENTER`, `R_CLASS`, `R_HEADING_ROW` (mới đợt 1).
   - Kết quả đo trên bản nhật ký vòng 1 ban đầu: recall `39/75` = **0,520**, precision tối thiểu `39/158` = **0,247**.
   - **Lưu ý cơ sở so sánh:** số baseline `39/75` và `39/158` được đo trên phiên bản nhật ký vòng 1 **trước khi sửa lỗi tooling** (khác mẫu số `59` lỗi so được của `audit_log_r1.csv` bản cuối), nên dùng để định hướng ưu tiên viết luật, không cộng trừ trực tiếp với bộ số vòng 1 cuối.
   - 4 điểm yếu chính từ baseline:
     - `E6` recall `2/12` (16,7 %): `R_PTS` (`< 5` điểm) bỏ lọt hộp ma trên bụi cây/tán cây vì các hộp này có `85–953` điểm.
     - `R_DAY` precision `8/78` (10,3 %): ước lượng mặt đường bằng p5 trong vòng `4 m` kéo nền xuống thấp hơn mặt đường thật `~0,1 m`.
     - `E3` recall `2/11` (18,2 %): `R_SIZE` chỉ kiểm biên Bảng 4.3 ±15 %, không phát hiện hộp ôm thiếu cụm điểm thật.
     - `E8` recall `0/8` (0 %): chưa có luật kiểm thuộc tính `occluded`.

2. **Bổ sung 4 luật đợt 2 (tổng 12 luật)** nhắm trực tiếp vào 4 điểm yếu trên:
   - `R_GROUND_BAND` (→ E2): ước lượng mặt đường bằng trung vị dải điểm nền `[p5 - 0,05; p5 + 0,25]` trong vòng `2 m`. Trên bản vòng 1 cuối, số cờ giảm từ `97` (`R_DAY`) xuống `42` nhưng số ca E2 bắt được tăng từ `4/8` lên `8/8`, nâng precision tối thiểu từ `4/97` (0,041) lên `8/42` (0,190).
   - `R_VEG` (→ E6): hiệu chỉnh trên **17 hộp ma đã xác minh** so với **204 xe thật** (tổng 221 hộp `Car/Truck/Bus` trong `40 m` có `≥ 40` điểm):
     - Tiêu chí bụi cây (`max < 1,30 m` & `median < 1,0 m`): `7` hộp ma bắt trúng / `14` cờ nhầm trên xe thật (`7/17` và `14/204`).
     - Tiêu chí tán cây (`> 10 %` điểm cao hơn nóc `+ 0,8 m`): `1` bắt trúng / `1` cờ nhầm (`1/17` và `1/204`).
     - Tiêu chí mặt phẳng đỉnh (*flat top*): chỉ đạt `1` bắt trúng / `1` cờ nhầm (`1/17` và `1/204`) → **đã loại bỏ** khỏi `rule_veg` sau hiệu chỉnh.
     - Trên vòng 1 cuối, `R_VEG` đưa recall `E6` lên `4/10` (0,400), precision tối thiểu `4/86` (0,047).
   - `R_EXTENT` (→ E3): bản đầu (v0, ngưỡng `> 15 %`) đạt `7/7` cờ đúng trên vòng 1 (ghi trong `cr_form.csv`). Sau khi duyệt ĐX-04 (Đơn A), luật được cập nhật bản v1: trên trục thấy đủ (`≥ 0,8·size`) trong `30 m` cờ khi vượt `> 5 %` và chênh `≥ 0,2 m`, ngoài `30 m` giữ `> 15 %`. Chạy lại bản v1 trên vòng 1 cho `7/37` (0,189) — `30` cờ tăng thêm là các hộp lệch `5–15 %` chưa bị coi là lỗi ở v0 — kết hợp `R_SIZE` (`1/3` = 0,333) giữ recall `E3` vòng 1 ở `8/9` (0,889) và precision tối thiểu `8/40` (0,200); sang vòng 2, `R_EXTENT` v1 giúp phát hiện và sửa trực tiếp `15` ca `E3` ngay tại cổng QC lượt 1.
   - `R_OCCL` (→ E8): kiểm góc bị che BEV `≥ 95 %` và `< 30` điểm khi `occluded = 0` → đạt recall `E8` `8/8` (1,000) và precision tối thiểu `8/16` (0,500) ở vòng 1.

3. **Kết quả sau sprint (12 luật bản v1, đo trên vòng 1 bản cuối):** recall `48/59` = **0,814**, precision tối thiểu `48/323` = **0,149**.

## 5. Ví dụ cờ đúng và cờ nhầm (`flags_eval_r1.csv` ghép `audit_log_r1.csv`)

### 5.1. Ba ví dụ cờ đúng (`khop_audit = 1`)

| # | Snapshot | Frame | `box_id` | Mã lỗi | Luật | `ghi_chu` trong `audit_log_r1.csv` & ý nghĩa |
| ---: | --- | --- | ---: | :---: | --- | --- |
| 1 | `r1_L1_T.csv` | `s03f41` | `1034` | E3 | `R_EXTENT` | `[R-LQK-06] kích thước: l điểm 4.28>3.54` (Car, K1=TB, nguồn PL). Minh họa luật mới `R_EXTENT`: hộp `l = 3,54 m` vẫn nằm trong biên `R_SIZE` (Car `[3,23; 6,10] m`), nhưng cụm điểm trải dài `4,28 m > 1,15 × 3,54 m`. |
| 2 | `r1_L1_T.csv` | `s01f27` | `1018` | E2 | `R_GROUND_BAND` | `[R-LQK-04] đáy chìm 0.35 m so với mặt đường (view bên)` (Cyclist, K1=TB, nguồn PL). Minh họa luật mới `R_GROUND_BAND`: bắt đúng ca đáy chìm `0,35 m` mà `R_DAY` bỏ lọt trên cùng snapshot `r1_L1_T.csv`. |
| 3 | `r1_L4_K1.csv` | `s03f54` | `4030` | E6 | `R_VEG` | `[R-LQK-02] hộp ma: bụi cây, đỉnh điểm 1,18 m` (Car, K2=TB, nguồn PL). Minh họa luật mới `R_VEG`: cụm điểm bụi cây dày nên `R_PTS` (`< 5` điểm) không cờ, còn `R_VEG` bắt được nhờ đỉnh cụm điểm `1,18 m < 1,30 m`. |

*Ghi chú minh họa các luật mới còn lại:* hai luật mới khác có ca khớp thật trên dữ liệu vòng 1 là `R_CENTER` (ví dụ `r1_L2_K1.csv`, `s01f02`, `#2015`, E7 — `[R-LQK-07] tâm lệch 0.66 m so với cụm điểm (view trên)`) và `R_OCCL` (ví dụ `r1_L1_K1.csv`, `s03f41`, `#1036`, E8 — `[R-LQK-01] bị che 100% góc nhìn, chỉ 9 điểm; occluded 0→1`). Bốn luật mới còn lại (`R_HEADING`, `R_HEADING_ROW`, `R_DUP`, `R_CLASS`) có `0` ca khớp thật trên dữ liệu vòng 1 (bảng mục 3.2).

### 5.2. Hai ví dụ cờ nhầm (`khop_audit = 0`)

| # | Snapshot | Frame | `box_id` | Mã lỗi | Luật | Bằng chứng cờ nhầm |
| ---: | --- | --- | ---: | :---: | --- | --- |
| 1 | `r1_L3_K1.csv` (và `r1_L3_T.csv`) | `s02f12` | `3030` | E1 | `R_HEADING_ROW` | `R_HEADING_ROW` đạt `0/8` khớp ở vòng 1 (`0/4` ở vòng 2). Đối chiếu camera xác nhận `s02f12 #3030` là xe đang chạy ra xa và đã gán đúng hướng; cờ nhầm do xe đi ngược chiều với nhóm `≥ 3` xe song song trong `12 m`. |
| 2 | `r1_L1_T.csv` (và `r1_L1_K1.csv`) | `s01f34` | `1022` | E2 | `R_DAY` | `R_DAY` chỉ khớp `4/97` ở vòng 1 (`0/85` ở vòng 2). Nguyên nhân: `R_DAY` lấy mặt đường tại bách phân vị thứ 5 (p5) thấp hơn mặt đường thật `~0,1 m`; trên cùng hộp `#1022`, `R_GROUND_BAND` không cờ và cổng QC vòng 2 xác nhận đạt `≤ 0,3 m`, giữ nguyên. |

## 6. Cổng QC vòng 2

### 6.1. Tổng hợp `qc_gate_r2.csv` (318 dòng cờ qua 3 lượt × 4 phần việc)

Trước mỗi lần chuyền ở vòng 2, người thực hiện chạy `checks.py` (bản v1) và xử lý toàn bộ cờ: sửa (`da_sua`) hoặc ghi lý do giữ lại (`giu_lai`). Tất cả `296/296` dòng giữ lại đều có lý do cụ thể; không có phần việc nào chuyền khi còn cờ chưa giải trình. Do vòng 2 khởi đầu từ bộ nhãn K2 vòng 1 và cổng QC lượt 1 đã sửa `22` cờ trước khi chuyển sang K1, mức giảm lỗi vòng 2 phản ánh cả điểm xuất phát và tác dụng của cổng QC chứ không chỉ cải thiện cá nhân.

| Lượt | E1 (sửa/giữ) | E2 (sửa/giữ) | E3 (sửa/giữ) | E6 (sửa/giữ) | E7 (sửa/giữ) | E8 (sửa/giữ) | Tổng sửa | Tổng giữ | Tổng dòng |
| --- | :---: | :---: | :---: | :---: | :---: | :---: | ---: | ---: | ---: |
| Lượt 1 (T) | 2 / 9 | 0 / 45 | 15 / 1 | 4 / 36 | 1 / 8 | 0 / 2 | **22** | 101 | 123 |
| Lượt 2 (K1) | 0 / 10 | 0 / 44 | 0 / 1 | 0 / 36 | 0 / 5 | 0 / 3 | **0** | 99 | 99 |
| Lượt 3 (K2) | 0 / 10 | 0 / 44 | 0 / 1 | 0 / 36 | 0 / 5 | 0 / 0 | **0** | 96 | 96 |
| **Tổng** | **2 / 29** | **0 / 133** | **15 / 3** | **4 / 108** | **1 / 18** | **0 / 5** | **22 (`6,9 %`)** | **296 (`93,1 %`)** | **318** |

- **22 ca sửa trực tiếp tại cổng (`22/318`, đều ở lượt 1):**
  - `15` ca `E3` do `R_EXTENT` v1 (5 ở L1: `s01f27 #1014`, `s04f19 #1039`, `#1055`, `s05f07 #1062`, `#1065`; 2 ở L2: `s01f02 #2012`, `s05f09 #2086`; 4 ở L3: `s01f52 #3018`, `s03f32 #3059`, `s02f31 #3044`, `#3050`; 4 ở L4: `s02f07 #4017`, `s05f05 #4058`, `s04f52 #4051`, `s05f06 #4078`);
  - `4` ca `E6` do `R_VEG` (`s05f07 #1069`, `s02f03 #2030`, `s03f32 #3056`, `s02f07 #4017`);
  - `2` ca `E1` do `R_HEADING_ROW` (`s02f12 #3038`, `s01f52 #3023`);
  - `1` ca `E7` do `R_CENTER` (`s04f52 #4051`).
  Riêng `3` ca `E8` (`R_OCCL`) giữ ở lượt 2 (`s02f31 #3074`, `#3075` và `s05f05 #4065`) đã được K2 sửa trong lượt 3 nên số cờ `E8` ở cổng lượt 3 giảm về `0`.
- **Lý do giữ lại điển hình (`296/318`):**
  - `E2` (`133/318` dòng, `133/133` giữ): `R_DAY` đơn lẻ do mặt đường p5 thấp hơn mặt đường thật `~0,1 m` trong khi `R_GROUND_BAND` đạt `≤ 0,3 m`; nhóm có `R_GROUND_BAND` do gờ/dốc khiến việc nâng/hạ làm `> 10 %` điểm vật ra khỏi hộp hoặc lệch `> 1 m`.
  - `E6` (`108/112` giữ): đã mở camera/LiDAR xác nhận vật thật (nóc xe sau bụi cây hoặc xe đỗ dưới tán cây).
  - `E1` (`29/31` giữ): đã đối chiếu camera xác nhận mặt xe thấy được khớp hướng hộp; cờ do cụm điểm chữ L (`R_HEADING`) hoặc xe chạy ngược chiều hàng xe (`R_HEADING_ROW`).
  - `E7` (`18/19` giữ): lệch do LiDAR chỉ thấy một mặt xe nên giữ tâm theo kích thước chuẩn (`17` dòng), và `1` dòng `s03f32 #3056` hộp đã xóa ở bước khác.
  - `E8` (`5/5` giữ ở lượt 1–2): `R-LQK-01` v0 giữ nguyên do ĐX-05 bị từ chối; camera vẫn thấy `≥ 80 %` thân vật trước khi K2 rà soát lại ở lượt 3.
  - `E3` (`3/18` giữ, hộp `s01f52 #3026`, luật `R_SIZE`): kích thước trong khoảng Bảng 4.3 ±15 %, cụm điểm che một phần (37 điểm).

### 6.2. Tỷ lệ lỗi vòng 2 có bị script cờ (`audit_log_r2.csv`, cột `co_bi_script_co`)

| Phần việc | Lỗi vòng 2 | `co_bi_script_co = co` | `co_bi_script_co = khong` | Chi tiết ca có cờ |
| :---: | ---: | ---: | ---: | --- |
| L1 | 3 | `1/3` | `2/3` | `s01f27 #1014` (E7, lượt 2) |
| L2 | 0 | `0/0` | `0/0` | — |
| L3 | 8 | `3/8` | `5/8` | `s01f20 #3013` (E7, lượt 2); `s02f31 #3074`, `#3075` (E8, lượt 3) |
| L4 | 1 | `1/1` | `0/1` | `s05f05 #4065` (E8, lượt 3) |
| **Tổng** | **12** | **`5/12` (41,7 %)** | **`7/12` (58,3 %)** | **`2/2` E7 và `3/3` E8** |

Trong `7/12` lỗi không có cờ script gồm: `3/3` lỗi `E1` (ngược đầu 180° trên camera: `s04f19 #1050`, `s01f52 #3025`, `s04f36 #3070`), `3/3` lỗi `E6` (barie/gốc cây/thảm cỏ: `s01f34 #1026`, `s01f52 #3024`, `s03f32 #3059`) và `1/1` lỗi `E4` (`s01f20 #3013`, `Car→Bus`).

## 7. Đánh giá tổng kết & việc tiếp theo

### Luật nào bắt tốt nhất
1. **`R_OCCL` (E8):** ổn định nhất qua cả hai vòng — recall `8/8` (1,000), precision tối thiểu `8/16` (0,500) ở vòng 1 và `3/3` (1,000), `3/6` (0,500) ở vòng 2. Thực tế ở cả hai vòng, mọi cờ không khớp trên `_T.csv` là đúng các hộp K1 bỏ lọt mà K2 đã sửa trên `_K1.csv` (`8/8` hộp duy nhất ở vòng 1 và `3/3` hộp duy nhất ở vòng 2 đều khớp audit lượt 3). Tuy nhiên, theo bằng chứng ĐX-05 trên 197 hộp Day 14 (góc che chỉ khớp `2/12` hộp `occluded = 1` và có 23 hộp bị che `≥ 95 %` vẫn `occluded = 0`), luật này chỉ nên làm cờ nhắc kiểm camera, không tự gán.
2. **`R_CENTER` (E7):** đóng góp số ca khớp lớn nhất — recall `20/20` (1,000), precision tối thiểu `20/52` (0,385) ở vòng 1 và `2/2` (1,000), `2/12` (0,167) ở vòng 2 (chưa tính `1` ca `s04f52 #4051` được sửa ngay tại cổng QC lượt 1 vòng 2).
3. **`R_EXTENT` (E3, cập nhật v1 theo ĐX-04):** bản v0 (`> 15 %`) đạt `7/7` cờ đúng ở vòng 1; sau khi siết lên bản v1 (`> 5 %` & `≥ 0,2 m` trong `30 m`; `> 15 %` ngoài `30 m`), chạy lại trên vòng 1 vẫn giữ recall `E3` ở `8/9` (0,889) (precision `R_EXTENT` `7/37` = 0,189; tổng `E3` `8/40` = 0,200 do `30` cờ mới rơi vào nhóm lệch 5–15 % chưa tính lỗi ở v0), còn ở vòng 2 đã chặn và sửa trực tiếp `15` ca `E3` ngay tại cổng QC lượt 1, đưa lỗi `E3` lọt qua lượt kiểm về `0/12`.
4. **`R_GROUND_BAND` (E2):** vượt trội rõ rệt so với luật mẫu `R_DAY` ở vòng 1 — bắt đủ `8/8` ca E2 (so với `4/8` của `R_DAY`) trong khi cắt hơn nửa số cờ (`42` so với `97`), tăng precision tối thiểu từ `4/97` (0,041) lên `8/42` (0,190).

### Cờ nhầm vì sao
- **`R_DAY` (`4/97` V1; `0/85` V2):** mặt đường p5 trong vòng `4 m` lệch xuống dưới mặt đường thật `~0,1 m`, tạo nguồn nhiễu lớn nhất ở cả vòng 1 và cổng QC vòng 2 (`133/318` dòng E2 đều phải giữ lại).
- **`R_VEG` (`4/86` V1; `0/72` V2):** xe thật đỗ dưới tán cây (`> 10 %` điểm trên nóc `+ 0,8 m`) hoặc bị bụi cây che phần thấp (`max < 1,30 m`) có hình dạng điểm LiDAR trùng tiêu chí cây cối; tại cổng QC vòng 2 phải giữ lại `108/112` cờ sau khi mở camera.
- **`R_HEADING` (`0/16` V1; `0/15` V2) và `R_HEADING_ROW` (`0/8` V1; `0/4` V2):** PCA trục chính XY bị xoay lệch trên cụm điểm chữ L và không bắt được ngược đầu `180°`; còn giả định ngược chiều hàng xe của `R_HEADING_ROW` sai trên đường hai chiều hoặc xe đỗ ngược chiều (như `s02f12 #3030`).
- **`R_GROUND_BAND` (`8/42` V1; `0/33` V2) và `R_CENTER` (`20/52` V1; `2/12` V2):** mặt đường có dốc/gờ làm lệch cao độ vòng nền `2 m`; xe chỉ quét được một mặt làm trung điểm cụm điểm kéo lệch về phía LiDAR.
- **Khác chuẩn v0/v1 ở `R_EXTENT` (`7/37` V1):** `30` cờ không khớp trên vòng 1 là các hộp trong `30 m` có sai số kích thước mức `5–15 %` (hợp lệ theo v0 nhưng cần sửa theo ĐX-04 v1), không phải cờ sai hình học.
- **Nhân đôi cờ trên 2 snapshot:** cờ chưa sửa ở lượt 2 xuất hiện ở cả `*_T.csv` và `*_K1.csv`, làm mẫu số `co` tăng gấp đôi cho các cờ tồn đọng (ví dụ `3` ca `R_OCCL` vòng 2 bị đếm `6` cờ trên `*_T` và `*_K1`).

### Việc tiếp theo
1. **Mở rộng `R_EXTENT` v1 sang `Pedestrian/Cyclist`:** bản v1 đã đáp ứng ĐX-04 cho `Car/Truck/Bus` (`> 5 %` & `≥ 0,2 m` trong `30 m`; `> 15 %` ngoài `30 m`), chặn sạch `15` ca `E3` tại cổng QC lượt 1 vòng 2 (`0/12` lỗi `E3` lọt kiểm); bước tiếp theo là bổ sung nhánh `> 10 %` (tối thiểu `0,2 m`) trong `30 m` cho `Pedestrian/Cyclist` để khớp đủ `R-LQK-06` v1.
2. **Thay `R_DAY` bằng `R_GROUND_BAND` cải tiến:** bỏ `R_DAY` khỏi cổng QC để cắt phần lớn trong `85` cờ nhiễu V2; nâng cấp ước lượng mặt đường theo mặt phẳng nghiêng cục bộ kèm điều kiện không đẩy `> 10 %` điểm vật ra ngoài hộp.
3. **Bỏ `R_HEADING_ROW` ở cổng QC** (`0/8` V1, `0/4` V2) và chuyển kiểm ngược đầu `180°` sang bước đối chiếu camera bắt buộc (theo ĐX-03), vì hình học LiDAR đơn frame không phân biệt được đầu/đuôi trên các ca E1 (`0/2` V1, `0/3` V2).
4. **Tinh chỉnh `R_VEG`:** thêm điều kiện phân bố mật độ điểm thân xe (tách xe đỗ dưới tán cây khỏi bụi cây thuần) nhằm hạ tỷ lệ giữ lại `108/112` tại cổng QC mà không mất các ca bắt đúng (`4/10` V1, `4` ca sửa lượt 1 V2).
5. **Lưu trạng thái miễn trừ có bằng chứng qua các lượt ở cổng QC:** tránh lặp lại `99/99` cờ lượt 2 và `96/96` cờ lượt 3 vốn đã được xác minh giữ lại ở lượt trước.
