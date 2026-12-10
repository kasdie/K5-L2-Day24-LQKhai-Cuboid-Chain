# Guideline v1 · Nhóm LQK · Cuboid VF

Phạm vi: hộp có tâm trong 50 m (theo mặt phẳng x–y). 5 lớp cố định: Car, Truck, Bus, Pedestrian, Cyclist. Mỗi cuboid là Shape của một frame, thẳng đứng (rx = ry = 0). Kiểm bằng 4 view CVAT và ảnh camera.

| Rule ID | Chủ đề | Quy tắc đo được | Mã lỗi khi vi phạm |
| --- | --- | --- | --- |
| R-LQK-01 | Che khuất | `occluded = 1` khi ≥ 20 % bề ngang hộp (góc nhìn từ LiDAR) bị vật gần hơn che, theo quy tắc 15–20 % của Day 13. | E8 (nhẹ) |
| R-LQK-02 | Thưa điểm / hộp ma | Hộp phải có ≥ 5 điểm LiDAR bên trong; < 5 điểm và camera không thấy vật → xóa. **v1 (ĐX-02):** hộp Car/Truck/Bus có đỉnh cụm điểm < 1,30 m và trung vị < 1,0 m (bụi cây) hoặc > 10 % điểm cao hơn nóc 0,8 m (tán cây) → mở camera; không thấy thân/nóc xe → xóa. Vật có ≥ 10 điểm (người) hoặc ≥ 40 điểm (xe) trong 50 m mà chưa có hộp → thêm hộp. | E6 / E5 |
| R-LQK-03 | Hướng đầu xe | Yaw chỉ về đầu xe. Trục dài của hộp lệch trục cụm điểm ≤ 30°. **v1 (ĐX-03):** K1 so mặt xe thấy trên camera với hướng hộp cho mọi Car/Truck/Bus trong 50 m mà camera thấy rõ (thấy đèn hậu ⇔ yaw chỉ ra xa LiDAR; thấy đèn pha ⇔ yaw chỉ về LiDAR); không lật hộp chỉ vì ngược hướng xe cùng hàng. Xe đứng yên: theo đầu xe. | E1 (> 90° nặng, 30–90° chính) |
| R-LQK-04 | Đáy chạm đường | **v1 (ĐX-01):** \|đáy hộp − mặt đường\| ≤ 0,2 m với mặt đường = trung vị dải điểm nền trong vòng 2 m quanh hộp (view bên); tác giả kiểm mọi khoảng cách; nâng/hạ > 1,0 m phải xem lại view bên vì thường là lỗi ước lượng mặt đường. | E2 (chính) |
| R-LQK-05 | Ranh giới Car/Truck/Bus | Car: dài ≤ 5,6 m hoặc cao ≤ 2,2 m (gồm bán tải, van, MPV). Truck: dài > 5,6 m và cao > 2,2 m, hoặc thấy cabin + thùng. Bus: dài > 9 m và cao > 2,8 m. Người ngồi trên xe đạp/xe máy = Cyclist (một hộp bao cả người và xe). | E4 |
| R-LQK-06 | Kích thước | L, W, H nằm trong khoảng Bảng 4.3 ± 15 %. **v1 (ĐX-04, đơn A):** trong 30 m, cạnh thấy đủ (≥ 80 %) phải ôm cụm điểm sai số ≤ 5 % (Car/Truck/Bus) hoặc ≤ 10 % (Pedestrian/Cyclist), tối thiểu 0,2 m; ngoài 30 m giữ ± 15 %, không xóa hộp 30–50 m. | E3 (chính) |
| R-LQK-07 | Tâm hộp | Trên trục thấy đủ (phần thấy ≥ 80 % kích thước hộp), tâm hộp lệch tâm cụm điểm ≤ 0,3 m. | E7 (chính) |

**Mã lỗi:** dùng E1–E8 của lab (mục 8.1), không thêm mã riêng ở v0.

**Ghi nhật ký:** mỗi lỗi một dòng; `ghi_chu` bắt đầu bằng Rule ID trong ngoặc vuông rồi đến bằng chứng có số, ví dụ `[R-LQK-04] đáy lơ lửng 0,45 m so với mặt đường (view bên)`. `nguon_loi`: T (tác giả), K1 (người kiểm 1 làm hỏng), PL (pre-label chưa ai sửa).

**Phân lượt v1 (≈ 13′ mỗi lượt):** Tác giả: R-LQK-02, R-LQK-05, R-LQK-04 mọi khoảng cách, R-LQK-03 trục cụm điểm. K1: hộp trùng, đối chiếu camera R-LQK-03/02/05 trong 50 m, R-LQK-06, R-LQK-07, R-LQK-04, vật thiếu. K2: kiểm lại tất cả như K1 cộng R-LQK-01.

**Cổng QC (v1):** trước khi chuyền, chạy `checks.py` trên phần việc vừa lưu. Mỗi cờ phải được sửa, hoặc ghi lý do giữ lại vào `qc_gate_r2.csv` (ví dụ "camera thấy nóc xe sau bụi cây"). Phần việc còn cờ chưa có lý do thì chưa được chuyền.

**Ca mơ hồ:** ghi bằng chứng quan sát được và chuyển phân xử; không sửa theo cảm tính.

## Changelog v0 → v1

| Rule ID | Thay đổi | Đề xuất | Trạng thái |
| --- | --- | --- | --- |
| R-LQK-04 | Ngưỡng đáy 0,3 → 0,2 m, mặt đường theo trung vị dải nền, tác giả kiểm mọi khoảng cách | ĐX-01 | da_duyet |
| R-LQK-02 | Thêm tiêu chí hộp ma bụi cây/tán cây, bắt buộc mở camera | ĐX-02 | da_duyet |
| R-LQK-03 | K1 đối chiếu camera hướng mọi xe ≤ 50 m; cấm lật theo xe cùng hàng | ĐX-03 | da_duyet |
| R-LQK-06 | Đơn A: ±5 % / ±10 % trong 30 m, ngoài 30 m giữ ±15 % | ĐX-04 | da_duyet |
| R-LQK-01 | Không đổi (đề xuất tự bật occluded theo góc che bị từ chối) | ĐX-05 | tu_choi |
| — | Thêm cổng QC bằng `checks.py` (12 luật) trước mỗi lần chuyền | — | theo lịch lab T6 |
