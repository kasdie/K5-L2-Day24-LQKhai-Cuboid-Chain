# Báo cáo cá nhân · Lê Quang Khải (TA) (Script lead kiêm điều phối)

- **Nhóm:** LQK (K5 · L2) · **Bí danh:** TA · **Họ tên:** Lê Quang Khải · **MSSV:** 2A202603237

## 1. Vai & việc đã làm
- **Vai phụ trách:** Script lead kiêm điều phối lịch chuyền và checklist nộp.
- **Dây chuyền:** Tác giả `L1` (`6` frame: `s03f41, s01f34, s03f30, s01f27, s04f19, s05f07`; `76` hộp `r0` → `74` hộp `v1`). Vòng 1: K1 của `L4` (ghi `8/66` dòng audit), K2 của `L3` (ghi `13/66` dòng). Vòng 2: K1 của `L3` (ghi `6/12` dòng), K2 của `L4` (ghi `1/12` dòng).
- **Sản phẩm trực tiếp phụ trách:** `ket-qua/session.md`, `ket-qua/schedule.csv`, `ket-qua/schedule_r2.csv`, `ket-qua/checks.py`, `ket-qua/script_eval_r1.json`, `ket-qua/script_eval_r2.json`, `ket-qua/script_report.md`, `ket-qua/qc_gate_r2.csv` (`318` dòng cổng QC), `ket-qua/PHAN_CONG.md`, 7 bản snapshot của `L1`.

## 2. Số liệu của tôi

| Hạng mục | Vòng 1 | Mục tiêu | Vòng 2 | Ghi chú / Mức đạt |
| --- | --- | --- | --- | --- |
| Tác giả `L1` (lỗi người kiểm tìm thấy / 10 hộp) | `1,58` (`12/76` hộp) | `1,00` | `0,40` (`3/75` hộp) | Đạt `100%` mục tiêu (`1,00`; vượt mục tiêu, chặn trần `100%`); lỗi nguồn T giảm từ `2/12` xuống `1/3` |
| Phân bố lỗi ở `L1` | E8: 4, E7: 2, E1/E2/E3/E4/E5/E6: mỗi loại 1 | — | E1: 1, E6: 1, E7: 1 | Hết lỗi E2, E3, E4, E5, E8 ở `L1` vòng 2 |
| Vai K1 vòng 1 (phần `L4`, tổng `25` lỗi) | Bắt `8/25` · Bỏ lọt `15/25` · Gây thêm `2/25` | — | *(Vòng 2 K1 ở `L3`: bắt `6/8`, bỏ lọt `2/8`, gây thêm `0/8`)* | Vòng 1 bỏ lọt chủ yếu E6 (`7/15`) và E7 (`4/15`); gây thêm `2/25` lỗi E7 (`#4066`, `#4048`); vòng 2 bỏ lọt `2/8` lỗi E8 |

## 3. Điểm yếu + hành động
- **Điểm yếu (phản hồi nghề nghiệp):** Ở vòng 1, bản tác giả `L1` còn `12/76` hộp lỗi (`1,58`/10 hộp, nhiều nhất E8 `4/12` và E7 `2/12`); ở vai K1 phần `L4`, bỏ lọt `15/25` lỗi (gồm `7/15` hộp ma bụi cây E6) và gây thêm `2/25` lỗi lệch tâm E7 (`s05f05 #4066` lệch `0,41 m`, `s04f52 #4048` lệch `0,32 m`) sau khi chỉnh đáy/kích thước.
- **Hành động áp dụng ở vòng 2:** Cập nhật `R_EXTENT` v1 trong `checks.py` theo ĐX-04 (`5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`), chạy cổng QC trước khi bàn giao; sau mỗi thao tác chỉnh đáy hoặc kích thước phải rà lại tâm hộp trên view trên (`R-LQK-07`) và mở camera kiểm hộp nghi bụi cây (`R-LQK-02`, ĐX-02). Kết quả: lỗi `L1` giảm từ `1,58` (`12/76`) xuống `0,40`/10 hộp (`3/75`, đạt `100%` mục tiêu, chặn trần `100%`), lỗi gây thêm ở vai K1 giảm từ `2/25` xuống `0/8`. Lưu ý thẳng thắn: vòng 2 bắt đầu từ bộ nhãn `K2` vòng 1 và cổng QC ở lượt tác giả đã sửa sẵn `22/318` cờ (`15` E3, `4` E6, `2` E1, `1` E7) trước khi người kiểm xem, nên mức giảm lỗi không chỉ đến từ tiến bộ cá nhân.

## 4. Một điều học được & một việc sẽ làm khác
- **Một điều học được:** Luật heuristic có recall cao chưa chắc dùng tốt nếu precision thấp: sau khi cập nhật `R_EXTENT` v1 (`5%` và `≥ 0,2 m` trong `30 m`, `15%` ngoài `30 m`), vòng 1 `checks.py` đạt recall `48/59` (`81,4%`) nhưng precision cận dưới chỉ `48/323` (`14,9%`), sang vòng 2 recall là `5/12` (`41,7%`) và precision cận dưới `5/200` (`2,5%`); riêng `R_HEADING_ROW` cờ `8` lần vòng 1 và `4` lần vòng 2 nhưng khớp `0/8` và `0/4`.
- **Một việc sẽ làm khác:** Siết precision của luật `R_DAY` (`4/97` vòng 1, `0/85` vòng 2) và `R_VEG` (`4/86` vòng 1, `0/72` vòng 2) trước khi đưa vào cổng QC, đồng thời tự soát camera cho hộp nghi vật cố định/ngược đầu (`R-LQK-02/03`) và rà tâm hộp (`R-LQK-07`) ngay ở lượt tác giả để xử lý nốt `3/75` lỗi còn lại ở `L1` vòng 2 (`1` E1 `#1050`, `1` E6 `#1026`, `1` E7 `#1014`).

## 5. Phiếu tự kiểm bài ảnh

| Ca | Kết luận của tôi | Dấu hiệu tôi nhìn thấy | Việc cần kiểm thêm hoặc hành động kế tiếp |
| --- | --- | --- | --- |
| Ảnh bãi xe · Hướng đầu | E1 ngược đầu | Mũi tên hướng của hộp chỉ về phía cụm đèn đỏ, tức là đuôi xe | Giữ nguyên tâm và kích thước, xoay hộp 180° ở view Top rồi mở lại camera để chắc mũi tên đã chỉ về đầu xe |
| Sơ đồ · Đáy hộp | E2 hộp lơ lửng | Còn khe hở giữa đáy hộp và chỗ bánh xe chạm mặt đường | Hạ cả hộp xuống ở view Side; không kéo riêng cạnh đáy vì như vậy hộp sẽ cao thêm |
| Sơ đồ · Kích thước và tâm | Hộp giữa là E3: tâm đúng nhưng cạnh cắt vào thân xe, phải nới cạnh. Hộp phải là E7: đủ kích thước nhưng lệch tâm, phải dời cả hộp | Hộp giữa có mép cắt vào thân xe; hộp phải trượt ra khỏi thân xe | Xe đen bị xe xanh che một phần, nên xem thêm góc nhìn khác và cụm điểm LiDAR cho phần bị che trước khi chốt |
| Ảnh Hội An | Pedestrian (người dắt xe đạp) | Chân chạm mặt đường, người đi cạnh xe, tay giữ tay lái, không ngồi trên yên | Nếu chân hoặc tư thế bị che thì ghi "chờ kiểm thêm" và tìm góc nhìn ngang thấy rõ chân và yên xe |
| Lô A | Release | 3/60 = 5 %, đúng ngưỡng; đã quét đủ frame, không có E5, không còn ca chờ phân xử | Ký giao lô |
| Lô B | Rework | Có E5 đã xác minh: bỏ sót người ở 22 m (trong 30 m) nên là lỗi nặng | Thêm hộp còn thiếu, ghi vào nhật ký theo frame, kiểm lại cả lô |
| Lô C | Hold | Có vật nghi bị bỏ sót nhưng chưa đủ bằng chứng | Ghi frame và vị trí nghi thiếu, tìm thêm góc camera hoặc cụm điểm để xác nhận vật có thuộc phạm vi gán không, rồi mới ký |

Một điều tôi đổi hoặc vẫn còn phân vân sau khi tự đối chiếu: ở ca Hội An, lúc đầu tôi nghiêng về Cyclist vì người đứng sát xe đạp. Tôi đổi sang Pedestrian khi để ý chân chạm đất và người không ngồi trên yên. Tôi vẫn còn phân vân với ca người dắt xe máy bị che nửa người: nếu không thấy chân và yên thì phải ghi "chờ kiểm thêm" chứ không tự đoán lớp.
