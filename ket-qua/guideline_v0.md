# Guideline v0 · Nhóm LQK · Cuboid VF

Phạm vi: hộp có tâm trong 50 m (theo mặt phẳng x–y). 5 lớp cố định: Car, Truck, Bus, Pedestrian, Cyclist. Mỗi cuboid là Shape của một frame, thẳng đứng (rx = ry = 0). Kiểm bằng 4 view CVAT và ảnh camera.

| Rule ID | Chủ đề | Quy tắc đo được | Mã lỗi khi vi phạm |
| --- | --- | --- | --- |
| R-LQK-01 | Che khuất | `occluded = 1` khi ≥ 20 % bề ngang hộp (góc nhìn từ LiDAR) bị vật gần hơn che, theo quy tắc 15–20 % của Day 13. | E8 (nhẹ) |
| R-LQK-02 | Thưa điểm / hộp ma | Hộp phải có ≥ 5 điểm LiDAR bên trong; < 5 điểm và camera không thấy vật → xóa. Vật có ≥ 10 điểm (người) hoặc ≥ 40 điểm (xe) trong 50 m mà chưa có hộp → thêm hộp. | E6 / E5 |
| R-LQK-03 | Hướng đầu xe | Yaw chỉ về đầu xe. Trục dài của hộp lệch trục cụm điểm ≤ 30°. Hộp nghi ngược đầu (lệch > 90°) phải đối chiếu camera: đèn pha/lưới tản nhiệt = đầu, đèn hậu/biển sau = đuôi. Xe đứng yên: theo đầu xe. | E1 (> 90° nặng, 30–90° chính) |
| R-LQK-04 | Đáy chạm đường | \|đáy hộp − mặt đường\| ≤ 0,3 m; mặt đường lấy từ điểm nền quanh hộp (view bên). Tác giả kiểm hộp ≤ 30 m, người kiểm kiểm mọi hộp. | E2 (chính) |
| R-LQK-05 | Ranh giới Car/Truck/Bus | Car: dài ≤ 5,6 m hoặc cao ≤ 2,2 m (gồm bán tải, van, MPV). Truck: dài > 5,6 m và cao > 2,2 m, hoặc thấy cabin + thùng. Bus: dài > 9 m và cao > 2,8 m. Người ngồi trên xe đạp/xe máy = Cyclist (một hộp bao cả người và xe). | E4 |
| R-LQK-06 | Kích thước | L, W, H nằm trong khoảng Bảng 4.3 ± 15 %; hộp ôm cụm điểm, cạnh thấy đủ không hụt quá 15 %. | E3 (chính) |
| R-LQK-07 | Tâm hộp | Trên trục thấy đủ (phần thấy ≥ 80 % kích thước hộp), tâm hộp lệch tâm cụm điểm ≤ 0,3 m. | E7 (chính) |

**Mã lỗi:** dùng E1–E8 của lab (mục 8.1), không thêm mã riêng ở v0.

**Ghi nhật ký:** mỗi lỗi một dòng; `ghi_chu` bắt đầu bằng Rule ID trong ngoặc vuông rồi đến bằng chứng có số, ví dụ `[R-LQK-04] đáy lơ lửng 0,45 m so với mặt đường (view bên)`. `nguon_loi`: T (tác giả), K1 (người kiểm 1 làm hỏng), PL (pre-label chưa ai sửa).

**Phân lượt (15′ mỗi lượt):** Tác giả: R-LQK-02 (< 5 điểm), R-LQK-05, R-LQK-04 trong 30 m. K1: hộp trùng, R-LQK-03 (trục cụm điểm), R-LQK-06, R-LQK-04 mọi khoảng cách, thêm vật thiếu ≤ 30 m. K2: kiểm lại tất cả, đối chiếu camera hộp ≤ 20 m (hướng, hộp ma, lớp), R-LQK-07, R-LQK-01, vật thiếu 30–50 m.

**Ca mơ hồ:** ghi bằng chứng quan sát được và chuyển phân xử; không sửa theo cảm tính.
