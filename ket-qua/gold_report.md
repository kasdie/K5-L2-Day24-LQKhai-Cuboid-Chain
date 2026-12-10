# Báo cáo đối chiếu Gold ẩn (T8) · Nhóm LQK

> **Coach không chiếu Gold ở T8.** Nhóm không có số đối chiếu Gold và không tự lấy gold từ nguồn nào khác. Các ô Gold ghi `không có (coach không chiếu T8)`; điểm mục Gold chưa xác định. Các số nội bộ của nhóm vẫn giữ nhãn **(trước khi mở gold)** và ghi nguồn.

---

## 1. Bộ nhãn đem so

- **Phiên bản nhãn đem so (`v1`):** `ket-qua/snapshots/r2_L1_K2.csv`, `ket-qua/snapshots/r2_L2_K2.csv`, `ket-qua/snapshots/r2_L3_K2.csv`, `ket-qua/snapshots/r2_L4_K2.csv` (bộ snapshot K2 vòng 2 đã khóa ở T7 cho Phiếu QC 5).
- **Tổng số hộp `v1` (`metrics.json` → `v1_boxes`):** **309** hộp trên **24** frame (phạm vi kiểm bán kính ngang ≤ 50 m; 5 lớp: `Car`, `Truck`, `Bus`, `Pedestrian`, `Cyclist`).
- **Phân bổ theo phần việc (so với pre-label `r0` = 319 hộp và `v0` = 316 hộp):**
  - `L1` (6 frame): `74` hộp (`r0`: 76, `v0`: 76)
  - `L2` (6 frame): `85` hộp (`r0`: 87, `v0`: 86)
  - `L3` (6 frame): `72` hộp (`r0`: 71, `v0`: 75)
  - `L4` (6 frame): `78` hộp (`r0`: 85, `v0`: 79)

---

## 2. Bảng F1 theo lớp và điểm quy đổi

Tiêu chí ghép cặp theo `RUBRIC.md`: đúng lớp và `BEV-IoU ≥ 0,50`. Các cặp có `BEV-IoU` trong `[0,50; 0,70)` vẫn tính là `TP` trong bảng F1 và tách riêng thành lỗi `E7` ở mục 4.

| Lớp | Số hộp Gold | TP | FP | FN | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Car | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) |
| Truck | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) |
| Bus | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) |
| Pedestrian | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) |
| Cyclist | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) |
| **Tổng / TB theo số hộp Gold** | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) |

- **F1 trung bình có trọng số theo số hộp Gold:** `không có (coach không chiếu T8)`
- **Công thức quy đổi điểm (`RUBRIC.md`, tối đa 15 điểm):**
  - `F1 ≤ 0,50` → `0` điểm
  - `F1 ≥ 0,85` → `15` điểm
  - Với `0,50 < F1 < 0,85`, tính tuyến tính: `Điểm = 15 × (F1 − 0,50) / (0,85 − 0,50) = 15 × (F1 − 0,50) / 0,35`
- **Điểm F1 đạt được:** `không có (coach không chiếu T8)` / `15`

---

## 3. Hướng đầu (tối đa 4 điểm)

Định nghĩa theo `RUBRIC.md`: một ca ngược đầu khi góc lệch yaw so với gold `> 90°` trên cặp đúng lớp đã ghép.

- **Số ca ngược đầu:** `không có (coach không chiếu T8)` / `không có (coach không chiếu T8)` cặp ghép được
- **Thang quy đổi (`RUBRIC.md`):** `0` ca → `4` điểm; `1` ca → `3` điểm; `2` ca → `1` điểm; `≥ 3` ca → `0` điểm (nếu không ghép được cặp đúng lớp nào thì `0` điểm)
- **Điểm hướng đầu đạt được:** `không có (coach không chiếu T8)` / `4`

---

## 4. Đáy & kích thước (tối đa 4 điểm)

Theo `RUBRIC.md`: sai số kích thước lấy sai số tương đối lớn nhất trong ba chiều `(l, w, h)` cho mỗi cặp ghép được rồi tính trung bình các cặp. Đạt tối đa `4` điểm khi sai số đáy trung bình `≤ 0,20 m` và sai số kích thước trung bình `≤ 15%` (nếu không ghép được cặp đúng lớp nào thì `0` điểm).

| Chỉ số hình học | Giá trị đối chiếu Gold | Ngưỡng chuẩn (`RUBRIC.md`) |
| --- | ---: | --- |
| Sai số đáy trung bình (m) | không có (coach không chiếu T8) | ≤ 0,20 m |
| Sai số kích thước trung bình (%) | không có (coach không chiếu T8) | ≤ 15% |
| Số ca lệch tâm E7 (`BEV-IoU ∈ [0,50; 0,70)`) | không có (coach không chiếu T8) | — |
| **Điểm đáy & kích thước** | không có (coach không chiếu T8) / 4 | tối đa 4 điểm |

---

## 5. Chuyển tiếp T → K1 và K1 → K2 (vòng 2)

Đối chiếu trên chuỗi snapshot vòng 2 `r2_L1..L4_T.csv → r2_L1..L4_K1.csv → r2_L1..L4_K2.csv` để tách lỗi được người kiểm bắt thật, lỗi do thao tác kiểm gây thêm, và lỗi bị bỏ lọt qua lượt kiểm.

| Chuyển tiếp | Bắt thật (`sai → đúng`) | Gây thêm (`đúng → sai`) | Bỏ lọt (`sai → sai`) | Ghi chú đối chiếu với nhật ký nội bộ (`audit_log_r2.csv`) |
| --- | ---: | ---: | ---: | --- |
| `T → K1` | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | Trước khi mở gold: K1 ghi `9/12` dòng lỗi (`0/12` ca `K1_caused` trong audit nội bộ) |
| `K1 → K2` | không có (coach không chiếu T8) | không có (coach không chiếu T8) | không có (coach không chiếu T8) | Trước khi mở gold: K2 ghi `3/12` dòng lỗi (đều là `E8`) |

---

## 6. Ba nhận xét có số (dự thảo trước khi mở gold, kèm ô xác nhận khi chiếu gold)

1. **Lỗi thuộc nhóm "chỉ nhìn camera mới thấy" do pre-label sinh ra mà luật số điểm không bắt được *(trước khi mở gold)*:**
   - Trong đợt rà `221` hộp `Car/Truck/Bus` trong `40 m` có `≥ 40` điểm, nhóm phát hiện `7/221` (`3,17%`) hộp ngược đầu, `17/221` (`7,69%`) hộp ma (bụi cây, cây, đá cảnh, barie) và `3/221` (`1,36%`) hộp sai lớp.
   - Luật `R_PTS` (`< 5` điểm) không bắt được các lỗi này vì hộp ngược đầu đều có `≥ 40` điểm, còn các hộp ma bụi cây có `85–953` điểm nên ở vòng 1 `R_PTS` chỉ bắt `2/10` ca `E6` (`ket-qua/cr_form.csv`, ĐX-02). Tương tự, các luật hướng `R_HEADING` và `R_HEADING_ROW` khớp `0/24` cờ ở vòng 1 (`0/2` ca `E1` trong audit) và `0/19` cờ ở vòng 2 (`0/3` ca `E1` trong audit). Sau khi bổ sung ĐX-02 và ĐX-03, lượt K1 vòng 2 vẫn phải dùng camera để bắt thêm `3/12` ca `E1` nặng và `3/12` ca `E6` từ `PL`.
   - **Xác nhận sau khi mở gold:** số ca `E1` ngược đầu / `FP` hộp ma còn sót trong `v1` là `không có (coach không chiếu T8)`.

2. **Chi phí sửa pre-label qua `v0` và `v1` tăng lên khi siết quy tắc *(trước khi mở gold, `metrics.json` → `prelabel_cost`)*:**
   - Từ `319` hộp `r0`, bản `v0` còn `316` hộp (giữ nguyên `279/316` = `88,3%`, sửa `27`, xóa `13`, thêm `10`), tổng chi phí sửa `27,4 / 316` (tiết kiệm `91,3%` so với vẽ từ đầu). Sang `v1`, tổng hộp còn `309` (giữ nguyên `255/309` = `82,5%`, sửa `43`, xóa `21`, thêm `11`), chi phí sửa tăng lên `38,8 / 309` (tiết kiệm `87,4%`). Phần việc tăng chi phí sửa nhiều nhất là `L1` (`6,6/76` ở `v0` → `11,2/74` ở `v1`, tiết kiệm `91,3%` → `84,9%`) và `L3` (`7,0/75` → `11,7/72`, tiết kiệm `90,7%` → `83,8%`); `L2` (`6,7/86` → `8,0/85`, tiết kiệm `92,2%` → `90,6%`) và `L4` (`7,1/79` → `7,9/78`, tiết kiệm `91,0%` → `89,9%`) tăng nhẹ hơn.
   - Vòng 2 xuất phát từ bộ nhãn K2 vòng 1 (`v0`), đồng thời cổng QC ở lượt tác giả đã sửa trước `22/318` cờ (`6,9%`, gồm `15` `E3` từ `R_EXTENT` v1: sai số `5 %` và `≥ 0,2 m` trong `30 m`, `15 %` ngoài `30 m`; `4` `E6`, `2` `E1`, `1` `E7`) trước khi các lượt kiểm nhìn thấy, nên số dòng audit giảm từ `66` xuống `12` (mức giảm này không chỉ phản ánh tiến bộ cá nhân). Dù vậy, nguồn `PL` vẫn chiếm `52/66` (`78,8%`) dòng lỗi ở vòng 1 và `8/12` (`66,7%`) dòng lỗi ở vòng 2, cho thấy chất lượng pre-label quyết định phần lớn khối lượng sửa của cả 3 lượt.
   - **Xác nhận sau khi mở gold:** mức độ hiệu quả thực tế của `38,8 / 309` chi phí sửa lên F1 và sai số hình học của `v1` là `không có (coach không chiếu T8)`.

3. **Nhắc lại nguyên tắc "đồng thuận ≠ đúng" *(trước khi mở gold)*:**
   - Ở `v1`, có `255/309` (`82,5%`) hộp được giữ nguyên từ `r0` qua cả 3 lượt `T → K1 → K2`; trong cổng QC vòng 2 (`ket-qua/qc_gate_r2.csv`), `296/318` (`93,1%`) dòng cờ được các lượt thống nhất giữ lại (`22/318` dòng `da_sua`, đều ở lượt tác giả); và ở vòng 2, K2 chỉ tìm thêm `3/12` lỗi (`25,0%`, toàn bộ là `E8` nhẹ), đồng thời ghi nhận `0/12` lỗi `K1_caused` trong audit nội bộ.
   - Sự đồng thuận cao giữa T, K1 và K2 chỉ phản ánh **nhóm áp dụng nhất quán cùng một bộ guideline v1**, không chứng minh hộp đó khớp Gold: bất kỳ lỗi `PL` nào ngoài phạm vi đợt rà `221` xe (`≤ 40 m`, `≥ 40` điểm) hoặc nằm ở phần đáy/kích thước ngoài vùng kiểm soát đều có thể bị cả 3 lượt cùng giữ nguyên với `0` dòng audit.
   - **Xác nhận sau khi mở gold:** số hộp cả 3 lượt cùng giữ nguyên nhưng sai so với Gold là `không có (coach không chiếu T8)`.

---

## 7. Ba câu hỏi phải trả lời ở T8

1. **Lỗi nào còn sót sau `v1`?**
   - *Theo đối chiếu Gold:* `không có (coach không chiếu T8)` (ghi rõ lớp, mã lỗi `E1–E8`, dải khoảng cách `≤ 30 m` hay `30–50 m`).
   - *Ghi nhận rủi ro trước khi mở gold:* các hộp `30–50 m` hoặc có `< 40` điểm không nằm trong đợt `221` xe (`≤ 40 m`), và `296/318` dòng giữ lại ở cổng QC vòng 2 (`qc_gate_r2.csv`) chủ yếu phụ thuộc đánh giá trực quan/cụm điểm thay vì ground truth mặt đường.

2. **Thao tác kiểm nào có thể gây thêm lỗi và cách phòng tránh?**
   - *Số ca gây thêm theo Gold (`đúng → sai` ở `T → K1` và `K1 → K2`):* `không có (coach không chiếu T8)`.
   - *Ghi nhận thực tế trong quá trình chạy dây chuyền (trước khi mở gold):*
     - Trong audit nội bộ vòng 1 (`metrics.json`), có `4/66` (`6,1%`) lỗi do thao tác K1 gây thêm (`K1_caused`: `2` ca ở `L3` gồm `#3072` `E7` lệch tâm `0,34 m` và `#3049` `E3` hụt bề rộng; `2` ca ở `L4` gồm `#4066` `E7` lệch tâm `0,41 m` và `#4048` `E7` lệch tâm `0,32 m`). Sang vòng 2, `K1_caused = 0/12` trong audit nội bộ.
     - Ở thao tác căn đáy tự động (bottom-snap) của K1, nhóm quan sát một lần công cụ đã **nâng nhầm một hộp lên `1,88 m`** do ước lượng mặt đường sai.
     - **Cách phòng tránh đã áp vào `guideline_v1.md` (`R-LQK-04` / ĐX-01) và cổng QC:** bổ sung chốt chặn chỉ cho phép hạ/nâng đáy khi **giữ lại `≥ 90 %` số điểm của vật** trong hộp và **độ dịch chuyển tối đa `≤ 1,0 m`**; mọi ca đòi hỏi nâng/hạ `> 1,0 m` bắt buộc mở view bên kiểm tra lại mặt đường trước khi lưu.

3. **Pre-label sai ở đâu mà cả nhóm không sửa?**
   - *Theo đối chiếu Gold:* `không có (coach không chiếu T8)` (liệt kê cụ thể `frame`, `box_id`, lớp, dạng lỗi `E1–E8` có nguồn `PL` không xuất hiện trong `audit_log_r1.csv` / `audit_log_r2.csv` nhưng sai trên Gold).
   - *Đầu mối rà soát (trước khi mở gold):* kiểm tra nhóm các hộp giữ nguyên từ `r0` sang `v1` (`255/309` hộp) ở khoảng cách `40–50 m`, hộp `< 40` điểm (chưa qua đợt rà `221` xe), và các vật bị bỏ sót ngoài `Pedestrian` `score ≥ 0,4` từ lượt chạy ứng viên `score_thr = 0,15`.
