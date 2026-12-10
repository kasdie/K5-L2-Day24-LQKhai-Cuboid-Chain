# Báo cáo cá nhân · Đặng Trung Hiếu (TD) (QA lead)

- **Nhóm:** LQK (K5 · L2) · **Bí danh:** TD · **Họ tên:** Đặng Trung Hiếu · **MSSV:** 2A202603248

## 1. Vai & việc đã làm
- **Vai phụ trách:** QA lead (khóa bộ snapshot `v1` sau K2 vòng 2, rút mẫu QC 5, quét E5 theo frame và lập memo quyết định).
- **Dây chuyền:** Tác giả `L4` (`6` frame: `s03f54, s02f07, s05f05, s03f56, s04f52, s05f06`; `85` hộp `r0` → `78` hộp `v1`). Vòng 1: K1 của `L3` (ghi `4/66` dòng audit), K2 của `L2` (ghi `8/66` dòng). Vòng 2: K1 của `L2` (ghi `0/12` dòng), K2 của `L3` (ghi `2/12` dòng).
- **Sản phẩm trực tiếp phụ trách:** `ket-qua/qc5.csv` (mẫu ≥ `60` cuboid), `ket-qua/qc5-frames.csv` (nhật ký quét E5 theo frame), `ket-qua/decision.md` (quyết định lô `v1`), 7 bản snapshot của `L4`.

## 2. Số liệu của tôi

| Hạng mục | Vòng 1 | Mục tiêu | Vòng 2 | Ghi chú / Mức đạt |
| --- | --- | --- | --- | --- |
| Tác giả `L4` (lỗi người kiểm tìm thấy / 10 hộp) | `2,94` (`25/85` hộp) | `1,50` | `0,13` (`1/78` hộp) | Đạt `100%` mục tiêu (`1,00`; vượt mục tiêu, chặn trần `100%`); lỗi nguồn T giảm từ `2/25` xuống `0/1` |
| Phân bố lỗi ở `L4` | E6: 7, E7: 6, E2: 4, E3: 4, E8: 2, E1: 1, E5: 1 | — | E8: 1 | Hết lỗi E1, E2, E3, E5, E6, E7 ở `L4` vòng 2 |
| Vai K1 vòng 1 (phần `L3`, tổng `17` lỗi) | Bắt `4/17` · Bỏ lọt `11/17` · Gây thêm `2/17` | — | *(Vòng 2 K1 ở `L2`: `0` lỗi phát sinh trên `85` hộp, bỏ lọt `0/0`, gây thêm `0/0`)* | Vòng 1 bỏ lọt chủ yếu E7 (`6/11`) và E5 (`3/11`); gây thêm `2/17` (`1 E7` `#3072`, `1 E3` `#3049`) |

## 3. Điểm yếu + hành động
- **Điểm yếu (phản hồi nghề nghiệp):** Ở vòng 1, bản tác giả `L4` còn `25/85` hộp lỗi (`2,94`/10 hộp), tập trung ở hộp ma bụi cây E6 (`7/25`), lệch tâm E7 (`6/25`), sai đáy E2 (`4/25`) và sai kích thước E3 (`4/25`); ở vai K1 phần `L3`, bỏ lọt `11/17` lỗi (`6/11` E7, `3/11` E5, `2/11` E8) và gây thêm `2/17` lỗi (`s02f12 #3072` lệch tâm `0,34 m`, `s02f31 #3049` chiều rộng `1,83 > 1,59 m`).
- **Hành động áp dụng ở vòng 2:** Mở camera lọc hộp ma bụi cây (`R-LQK-02`, ĐX-02) và chỉnh đáy ở mọi khoảng cách theo dải nền `2 m` (`R-LQK-04`, ĐX-01) ngay ở lượt tác giả; khi làm K1 kiểm lại tâm và kích thước trên view trên sau mỗi lần chỉnh để tránh gây thêm lỗi. Kết quả: `L4` giảm từ `2,94` (`25/85`) xuống `0,13`/10 hộp (`1/78`, đạt `100%` mục tiêu, chặn trần `100%`), E6, E2, E3, E7 cùng về `0/1`; vai K1 ở `L2` không phát sinh bỏ lọt (`0/0`) hay gây thêm lỗi (`0/0` trên `85` hộp). Lưu ý thẳng thắn: vòng 2 bắt đầu từ bộ nhãn `K2` vòng 1 và cổng QC ở lượt tác giả (với `R_EXTENT` v1: `5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`) đã sửa sẵn `22/318` cờ (`15` E3, `4` E6, `2` E1, `1` E7) trước khi người kiểm xem, nên mức giảm lỗi không chỉ đến từ tiến bộ cá nhân.

## 4. Một điều học được & một việc sẽ làm khác
- **Một điều học được:** Người kiểm vẫn có thể tạo lỗi mới nếu sửa một thuộc tính mà quên kiểm chéo hình học (`2/17` lỗi ở `L3` vòng 1 phát sinh khi thêm hộp `#3072` và chỉnh đáy `#3049`); ngoài ra, mẫu QC 5 (`60` hộp) có khoảng tin cậy Wilson 95% khá rộng (`3/60` ≈ `1,7–13,7%`), nên luôn phải kết hợp quét E5 theo frame.
- **Một việc sẽ làm khác:** Dù cổng QC với `R_EXTENT` v1 (`5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`) đã chặn được E3 ngay ở lượt tác giả, ở lượt tác giả và K1 vẫn cần rà chủ động cờ `R_OCCL` (`3/6` khớp vòng 2) và đối chiếu camera cho hộp bị che khuất nặng (`R-LQK-01`), vì lỗi duy nhất còn lại của `L4` ở vòng 2 là `1/1` lỗi E8 (`s05f05 #4065`, bị che `96%` góc nhìn, `25` điểm).

## 5. Phiếu tự kiểm bài ảnh

| Ca | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Việc cần kiểm thêm hoặc hành động kế tiếp |
| --- | --- | --- | --- |
| Ảnh bãi xe · Hướng đầu | E1 ngược đầu | Mũi tên hướng chỉ vào cụm đèn đỏ, tức là phía đuôi xe | Xoay hộp 180° ở view Top, giữ nguyên tâm và kích thước, đối chiếu lại camera |
| Sơ đồ · Đáy hộp | E2 hộp lơ lửng | Thấy khe hở giữa đáy hộp và mặt đường dưới bánh xe | Hạ cả hộp ở view Side chứ không kéo cạnh đáy, vì kéo cạnh làm hộp cao thêm |
| Sơ đồ · Kích thước và tâm | Hộp giữa: E3, nới cạnh. Hộp phải: E7, dời cả hộp | Hộp giữa có mép cắt thân xe; hộp phải đúng cỡ nhưng lệch khỏi thân xe | Xe đen bị xe xanh che một phần, cần thêm góc nhìn và cụm điểm LiDAR |
| Ảnh Hội An | Pedestrian | Người đứng cạnh xe đạp, chân chạm đất, tay giữ tay lái, không ngồi trên yên | Nếu chân hoặc tư thế bị che thì ghi "chờ kiểm thêm" và tìm góc nhìn ngang |
| Lô A | Release | 3/60 = 5 %, đạt ngưỡng; quét đủ frame, không có E5, không còn ca chờ | Ký giao lô |
| Lô B | Rework | Có E5 đã xác minh: người ở 22 m, trong 30 m nên là lỗi nặng | Thêm hộp, ghi vào nhật ký frame, kiểm lại lô |
| Lô C | Hold | Có vật nghi bỏ sót nhưng chưa đủ bằng chứng | Ghi frame và vị trí nghi thiếu, tìm thêm camera hoặc cụm điểm rồi mới ký |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: ở Lô A, tôi từng định chọn Hold vì 3/60 vừa chạm đúng 5 %. Sau khi đối chiếu tôi hiểu ngưỡng là ≤ 5 % nên vẫn Release được, khi đã quét đủ frame và không còn E5. Tôi còn phân vân với mẫu nhỏ: 0/60 hay 3/60 vẫn có khoảng tin cậy rộng, nên khi làm QA lead tôi muốn ghi rõ giới hạn này trong quyết định lô.
