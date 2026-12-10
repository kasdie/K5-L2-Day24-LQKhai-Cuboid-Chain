# Báo cáo cá nhân · Nguyễn Đức Anh (TB) (Guideline owner)

- **Nhóm:** LQK (K5 · L2) · **Bí danh:** TB · **Họ tên:** Nguyễn Đức Anh · **MSSV:** 2A202604049

## 1. Vai & việc đã làm
- **Vai phụ trách:** Guideline owner (giữ guideline v0/v1, bảng mã lỗi, form đề xuất đổi quy tắc và changelog).
- **Dây chuyền:** Tác giả `L2` (`6` frame: `s02f55, s01f02, s04f27, s04f32, s02f03, s05f09`; `87` hộp `r0` → `85` hộp `v1`). Vòng 1: K1 của `L1` (ghi `2/66` dòng audit), K2 của `L4` (ghi `17/66` dòng). Vòng 2: K1 của `L4` (ghi `0/12` dòng), K2 của `L1` (ghi `0/12` dòng).
- **Sản phẩm trực tiếp phụ trách:** `ket-qua/guideline_v0.md` (`7` Rule ID `R-LQK-01`..`R-LQK-07`), `ket-qua/cr_form.csv` (`5` đề xuất ĐX-01..ĐX-05: `4/5` `da_duyet`, `1/5` `tu_choi`), `ket-qua/guideline_v1.md` (kèm changelog), 7 bản snapshot của `L2`.

## 2. Số liệu của tôi

| Hạng mục | Vòng 1 | Mục tiêu | Vòng 2 | Ghi chú / Mức đạt |
| --- | --- | --- | --- | --- |
| Tác giả `L2` (lỗi người kiểm tìm thấy / 10 hộp) | `1,38` (`12/87` hộp) | `0,80` | `0,00` (`0/85` hộp) | Đạt `100%` mục tiêu (`1,00`; vượt mục tiêu, chặn trần `100%`); lỗi nguồn T giảm từ `2/12` xuống `0/85` hộp (`0` lỗi) |
| Phân bố lỗi ở `L2` | E7: 5, E3: 2, E6: 2, E2: 1, E4: 1, E5: 1 | — | Không có (`0/85` hộp) | Hết toàn bộ lỗi E2–E7 ở `L2` vòng 2 |
| Vai K1 vòng 1 (phần `L1`, tổng `12` lỗi) | Bắt `2/12` · Bỏ lọt `10/12` · Gây thêm `0/12` | — | *(Vòng 2 K1 ở `L4`: bắt `0/1`, bỏ lọt `1/1`, gây thêm `0/1`)* | Vòng 1 bỏ lọt chủ yếu E8 (`4/10`) và E7 (`2/10`); vòng 2 bỏ lọt `1/1` lỗi E8 (`#4065`); không gây thêm lỗi ở cả 2 vòng |

## 3. Điểm yếu + hành động
- **Điểm yếu (phản hồi nghề nghiệp):** Ở vòng 1, bản tác giả `L2` còn `12/87` hộp lỗi (`1,38`/10 hộp), tập trung ở E7 lệch tâm (`5/12`), E3 (`2/12`) và E6 hộp ma (`2/12`); ở vai K1 phần `L1`, chỉ bắt `2/12` lỗi và bỏ lọt `10/12` lỗi (gồm `4/10` E8, `2/10` E7, `1/10` E1 ngược đầu `#1038`).
- **Hành động áp dụng ở vòng 2:** Áp chặt `guideline_v1.md` (ĐX-01..ĐX-04), tự rà tâm hộp trên view trên (`R-LQK-07`) và đối chiếu camera lọc hộp ma (`R-LQK-02`) ngay ở lượt tác giả; khi làm K1 đối chiếu camera đủ các lỗi `R-LQK-02/03/05` trong `50 m`. Kết quả: `L2` giảm từ `1,38` (`12/87`) xuống `0,00`/10 hộp (`0/85` hộp, đạt `100%` mục tiêu, chặn trần `100%`), vai K1 ở `L4` còn bỏ lọt `1/1` lỗi E8 (`#4065`) và `0/1` gây thêm. Lưu ý thẳng thắn: vòng 2 khởi đầu từ nhãn `K2` vòng 1 và cổng QC ở lượt tác giả (có `R_EXTENT` v1: `5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`) đã sửa sẵn `22/318` cờ (`15` E3, `4` E6, `2` E1, `1` E7) trước khi người kiểm xem, nên mức giảm xuống `0/85` hộp không chỉ là tiến bộ cá nhân.

## 4. Một điều học được & một việc sẽ làm khác
- **Một điều học được:** Quy tắc có tiêu chí đo được đi qua `cr_form.csv` kết hợp cổng QC tác động trực tiếp đến chất lượng dây chuyền: sau khi duyệt `4/5` đề xuất (ĐX-01..ĐX-04) và cập nhật `R_EXTENT` v1 (`5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`), tổng dòng lỗi toàn nhóm giảm từ `66` dòng (vòng 1) xuống `12` dòng (vòng 2) (cùng với tác động của nền nhãn `K2` vòng 1 và `22/318` cờ sửa sớm ở lượt tác giả), đồng thời từ chối ĐX-05 (`tu_choi`) tránh áp luật góc che chưa đáng tin (`2/12` khớp trên tập Day 14).
- **Một việc sẽ làm khác:** Ngay từ `guideline_v0.md` sẽ quy định kiểm đáy (`R-LQK-04`) ở mọi khoảng cách `50 m` và đối chiếu camera cho hộp nghi bụi cây (`R-LQK-02`) từ lượt tác giả/K1 thay vì dồn sang K2 (ở vòng 1, `10/10` lỗi E6 toàn nhóm bị lọt tới tận lượt 3).

## 5. Phiếu tự kiểm bài ảnh

| Ca | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Việc cần kiểm thêm hoặc hành động kế tiếp |
| --- | --- | --- | --- |
| Ảnh bãi xe · Hướng đầu | E1, hộp bị ngược đầu | Mũi tên của hộp chỉ về phía có đèn hậu đỏ, nghĩa là đang chỉ vào đuôi xe | Xoay hộp 180° ở view Top, không đổi tâm và kích thước; mở camera xem lại mũi tên đã chỉ về đầu xe chưa |
| Sơ đồ · Đáy hộp | E2, hộp lơ lửng | Đáy hộp cách mặt đường một khoảng, bánh xe không chạm cạnh đáy | Hạ nguyên hộp ở view Side; nếu kéo riêng cạnh đáy thì hộp bị cao thêm |
| Sơ đồ · Kích thước và tâm | Hộp giữa: E3, nới cạnh vì tâm đúng mà mép cắt vào thân xe. Hộp phải: E7, dời cả hộp vì kích thước đủ nhưng lệch tâm | Mép hộp giữa nằm trong thân xe; hộp phải lệch ra ngoài thân xe | Xe đen bị xe xanh che một phần, cần thêm góc nhìn khác và cụm điểm LiDAR cho phần bị che |
| Ảnh Hội An | Pedestrian | Người đi bộ cạnh xe đạp, chân chạm đất, tay cầm tay lái, không ngồi trên yên | Nếu không thấy rõ chân hoặc yên thì ghi "chờ kiểm thêm" và tìm góc nhìn ngang |
| Lô A | Release | 3/60 = 5 %, nằm trong ngưỡng; đủ frame đã quét, không có E5, không còn ca chờ | Ký giao lô |
| Lô B | Rework | E5 đã xác minh: thiếu một người ở 22 m, trong 30 m nên tính là lỗi nặng | Thêm hộp, ghi vào nhật ký frame rồi kiểm lại cả lô |
| Lô C | Hold | Có dấu hiệu bỏ sót vật nhưng chưa đủ bằng chứng | Ghi frame và vị trí nghi thiếu, xem thêm camera hoặc cụm điểm để chắc vật thuộc phạm vi gán rồi mới ký |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: ở ca kích thước và tâm, lúc đầu tôi định nới cạnh cho cả hai hộp. Sau khi đối chiếu tôi mới tách được: hộp nào tâm đúng mà cạnh cắt xe thì nới cạnh (E3), hộp nào đủ kích thước mà lệch thì dời cả hộp (E7). Tôi còn phân vân cách viết luật này trong guideline cho xe bị che một phần, vì khi đó khó biết cạnh nào là cạnh thật.
