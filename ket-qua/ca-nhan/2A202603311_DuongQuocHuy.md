# Báo cáo cá nhân · Dương Quốc Huy (TC) (Audit lead)

- **Nhóm:** LQK (K5 · L2) · **Bí danh:** TC · **Họ tên:** Dương Quốc Huy · **MSSV:** 2A202603311

## 1. Vai & việc đã làm
- **Vai phụ trách:** Audit lead (gom nhật ký kiểm 2 vòng, chạy `audit_report.py`, soạn báo cáo điểm yếu v0/v1).
- **Dây chuyền:** Tác giả `L3` (`6` frame: `s02f12, s01f20, s01f52, s03f32, s04f36, s02f31`; `71` hộp `r0` → `72` hộp `v1`). Vòng 1: K1 của `L2` (ghi `4/66` dòng audit), K2 của `L1` (ghi `10/66` dòng). Vòng 2: K1 của `L1` (ghi `3/12` dòng), K2 của `L2` (ghi `0/12` dòng).
- **Sản phẩm trực tiếp phụ trách:** `ket-qua/audit_log_r1.csv` (`66` dòng), `ket-qua/audit_log_r2.csv` (`12` dòng), `ket-qua/audit_report_r1.json`, `ket-qua/audit_report_r2.json`, `ket-qua/member_report_v0.md`, `ket-qua/member_report_v1.md`, 7 bản snapshot của `L3`.

## 2. Số liệu của tôi

| Hạng mục | Vòng 1 | Mục tiêu | Vòng 2 | Ghi chú / Mức đạt |
| --- | --- | --- | --- | --- |
| Tác giả `L3` (lỗi người kiểm tìm thấy / 10 hộp) | `2,39` (`17/71` hộp) | `1,20` | `1,08` (`8/74` hộp) | Đạt `100%` mục tiêu (`1,00`; vượt mục tiêu, chặn trần `100%`); lỗi nguồn T là `4/17` (r1) và `3/8` (r2) |
| Phân bố lỗi ở `L3` | E7: 7, E5: 4, E2: 2, E3: 2, E8: 2 | — | E1: 2, E6: 2, E8: 2, E4: 1, E7: 1 | Hết lỗi E2, E3 và E5 ở `L3` vòng 2 |
| Vai K1 vòng 1 (phần `L2`, tổng `12` lỗi) | Bắt `4/12` · Bỏ lọt `8/12` · Gây thêm `0/12` | — | *(Vòng 2 K1 ở `L1`: bắt `3/3`, bỏ lọt `0/3`, gây thêm `0/3`)* | Vòng 1 bỏ lọt chủ yếu E7 (`5/8`) và E6 (`2/8`); không gây thêm lỗi ở cả 2 vòng |

## 3. Điểm yếu + hành động
- **Điểm yếu (phản hồi nghề nghiệp):** Ở vòng 1, bản tác giả `L3` còn `17/71` hộp lỗi (`2,39`/10 hộp), chủ yếu E7 lệch tâm (`7/17`) và E5 thiếu Pedestrian (`4/17`, cả `4/4` nguồn T); ở vai K1 phần `L2`, bỏ lọt `8/12` lỗi (gồm `5/8` E7 và `2/8` E6), không gây thêm lỗi (`0/12`).
- **Hành động áp dụng ở vòng 2:** Rà ứng viên Pedestrian (`score ≥ 0,40`) để xử lý E5 và tự kiểm tâm hộp ở view trên (`R-LQK-07`) trước khi bàn giao `L3`; khi làm K1 đối chiếu camera theo `R-LQK-02/03/05` và chạy cổng QC. Kết quả: `L3` giảm từ `2,39` (`17/71`) xuống `1,08`/10 hộp (`8/74`, đạt `100%` mục tiêu, chặn trần `100%`), E5 giảm từ `4/17` xuống `0/8`, E7 giảm từ `7/17` xuống `1/8`, E3 giảm từ `2/17` xuống `0/8`; vai K1 ở `L1` bắt `3/3` lỗi, `0/3` bỏ lọt, `0/3` gây thêm. Lưu ý thẳng thắn: vòng 2 bắt đầu từ bộ nhãn `K2` vòng 1 và cổng QC ở lượt tác giả (với `R_EXTENT` v1: `5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`) đã sửa sẵn `22/318` cờ (`15` E3, `4` E6, `2` E1, `1` E7) trước khi người kiểm xem, nên mức giảm lỗi không chỉ đến từ tiến bộ cá nhân.

## 4. Một điều học được & một việc sẽ làm khác
- **Một điều học được:** Ghi nhất quán cột `nguon_loi` giúp tách rõ nguyên nhân gốc: vòng 1 có `52/66` (`78,8%`) lỗi bắt nguồn từ pre-label (`PL`), `10/66` từ tác giả (`T`) và `4/66` do K1 gây thêm (`K1`); sang vòng 2 còn `8/12` (`66,7%`) từ `PL`, `4/12` (`33,3%`) từ `T` và `0/12` từ `K1`, cho thấy cải thiện quy trình phải vừa sửa hướng dẫn vừa đặt cổng QC chứ không chỉ nhắc cá nhân.
- **Một việc sẽ làm khác:** Khi thêm vật thiếu ở lượt tác giả, sẽ kiểm luôn thuộc tính `occluded` (`R-LQK-01`) và đối chiếu camera hướng đầu (`R-LQK-03`) cho toàn bộ hộp `L3` trước khi bàn giao, vì vòng 2 vẫn còn `2/8` lỗi E8 nguồn T trên 2 Pedestrian mới thêm (`#3074`, `#3075`) và `2/8` lỗi E1 nặng (`#3025`, `#3070`).

## 5. Phiếu tự kiểm bài ảnh

| Ca | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Việc cần kiểm thêm hoặc hành động kế tiếp |
| --- | --- | --- | --- |
| Ảnh bãi xe · Hướng đầu | Ngược đầu (E1) | Hướng mũi tên trùng với phía có cụm đèn đỏ ở đuôi xe | Giữ tâm và kích thước, xoay 180° ở view Top, rồi đối chiếu lại ảnh camera |
| Sơ đồ · Đáy hộp | Lơ lửng (E2) | Có khe hở giữa đáy hộp và chỗ bánh xe tiếp đất | Kéo cả hộp xuống ở view Side, không kéo riêng cạnh đáy để tránh làm hộp cao lên |
| Sơ đồ · Kích thước và tâm | Hộp giữa là E3 (cần nới cạnh); hộp phải là E7 (cần dời cả hộp) | Hộp giữa cắt vào thân xe dù tâm đúng; hộp phải đủ to nhưng trượt khỏi thân xe | Phần xe đen bị xe xanh che nên phải xem thêm góc khác và cụm điểm LiDAR |
| Ảnh Hội An | Pedestrian (người dắt xe) | Hai chân trên mặt đường, đứng bên cạnh xe, tay giữ tay lái, không ngồi yên | Thiếu tư thế rõ thì ghi "chờ kiểm thêm", xin góc nhìn ngang thấy chân và yên |
| Lô A | Release | 3/60 = 5 %, đạt ngưỡng; quét đủ frame, không E5, không còn ca chờ | Ký giao lô |
| Lô B | Rework | E5 xác minh: bỏ sót người ở 22 m (≤ 30 m) là lỗi nặng | Thêm hộp còn thiếu, ghi nhật ký frame, kiểm lại lô |
| Lô C | Hold | Nghi có vật bỏ sót nhưng chưa đủ bằng chứng | Ghi frame và vị trí, tìm thêm góc camera hoặc cụm điểm để xác nhận rồi mới ký |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: ở Lô C, lúc đầu tôi chọn Rework vì nghĩ cứ nghi thiếu là phải sửa. Sau khi đối chiếu tôi đổi sang Hold, vì chưa xác minh được vật nên chưa thể ghi là lỗi E5. Khi gom nhật ký, tôi vẫn phân vân ranh giới giữa "nghi thiếu" và "thiếu đã xác minh" nếu vật nằm gần mốc 30 m.
