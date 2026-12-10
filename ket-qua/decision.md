Quyết định: Release

# Phiếu quyết định QC 5 · Nhóm LQK (Day 24)

> Kết quả khớp công cụ Phiếu QC 5 (`docs/qc5.html`): **Release** · Đủ mẫu và độ phủ, không có lỗi nặng hoặc ca chờ, tỷ lệ lỗi chính trong mẫu ≤ 5%. Lỗi chính trong mẫu: 0/60 (0%) (khoảng tin cậy Wilson 95%: 0–6,0%). Frame có E5 xác minh: 0/8 frame đã quét.

## 1. Phiên bản và phạm vi lô đã khóa

| Hạng mục | Giá trị đã đối chiếu |
| --- | --- |
| Mã lô & nhóm | Lô v1 · Nhóm LQK (K5 · L2, 4 thành viên: TA, TB, TC, TD) |
| Bộ snapshot khóa | `snapshots/r2_L1_K2.csv` (74 hộp), `r2_L2_K2.csv` (85 hộp), `r2_L3_K2.csv` (72 hộp), `r2_L4_K2.csv` (78 hộp) — tổng **309 hộp** trong bán kính ≤ 50 m trên **24 frame** |
| Phiên bản guideline | `ket-qua/guideline_v1.md` (v1: áp ĐX-01..ĐX-04; giữ `R-LQK-01` v0 do ĐX-05 `tu_choi`) |
| Lịch chuyền & danh sách frame | `ket-qua/schedule_r2.csv` (24 frame, 4 phần việc L1–L4); SHA256 danh sách frame: `b65794d1a14c9ee10e68c306777059c68ae23d85a9e2a822c8abceb8266fef30` |
| Seed rút mẫu | `2424` |
| Mốc commit | điền hash commit khi khóa |
| Đối chiếu phiên bản & phạm vi | Đã đối chiếu (`scope = yes`) |

## 2. Hạn ngạch mẫu so với yêu cầu (mục 8.5)

| Tiêu chí | Yêu cầu | Thực đạt | Trạng thái | Ghi chú |
| --- | --- | --- | --- | --- |
| Tổng cuboid duy nhất (≤ 50 m) | ≥ 60 hộp | **60/309** hộp (19,4%) | Đạt | Bốc ngẫu nhiên theo tầng với seed `2424` |
| Tối thiểu mỗi phần việc | ≥ 10 hộp/phần | **15/15** hộp/phần (L1: 15/74, L2: 15/85, L3: 15/72, L4: 15/78) | Đạt | Phần ít mẫu nhất = 15/15 ≥ 10 |
| Cuboid ở frame khó (frame bẫy) | ≥ 6 hộp | **21/60** hộp (L1: 3, L2: 4, L3: 6, L4: 8) | Đạt | Coach không chỉ định frame khó nên nhóm chọn frame đông hộp ≤ 50 m nhất mỗi phần: `s04f19` (21 hộp), `s05f09` (21 hộp), `s01f52` (15 hộp), `s05f05` (19 hộp) |
| Lớp Truck hoặc Bus | ≥ 1 hộp (nếu có) | **2/2** hộp trong lô | Đạt | `QC-15` (`L1/s05f07 #1075`, Truck) và `QC-32` (`L3/s01f20 #3013`, Bus) |
| Dải khoảng cách > 30–50 m | Có lấy mẫu (nếu có) | **17/60** hộp (L1: 3, L2: 3, L3: 5, L4: 6) | Đạt | Phủ đều cả 4/4 phần việc |
| Quét frame tìm E5 | ≥ 1 frame/phần việc | **8/24** frame (2/2 frame mỗi phần) | Đạt | Mỗi phần gồm 1 frame thưa nhất và 1 frame khó (đông nhất) |

## 3. Kết quả kiểm mẫu cuboid (`ket-qua/qc5.csv`)

- **Lỗi nặng:** **0/60** hộp (0,00%).
- **Lỗi chính:** **0/60** hộp (0,00%) ≤ ngưỡng 5% (tối đa 3/60). Khoảng tin cậy Wilson 95% cho 0/60 là **0–6,0%** (`docs/qc5.html` làm tròn 1 chữ số thập phân hiển thị `0–6%`).
- **Lỗi nhẹ:** **0/60** hộp (0,00%).
- **Cuboid chờ phân xử (`ambiguous_pending`):** **0/60** hộp (`no` ở 60/60 dòng).
- **Phân bổ cờ kiểm tra:** 42/60 hộp không có cờ `checks.py`; 18/60 hộp có cờ (`R_DAY`, `R_GROUND_BAND`, `R_VEG`, `R_HEADING`) đều đã được xác minh và ghi lý do giữ lại hợp lệ ở cổng QC vòng 2 (`ket-qua/qc_gate_r2.csv`).

## 4. Kết quả quét frame tìm vật thiếu E5 (`ket-qua/qc5-frames.csv`)

Đã quét đủ **8/8** frame trong danh sách chốt trước (chiếm 8/24 frame toàn lô, 2 frame/phần việc; người kiểm: TD, người phân xử: TB):

| Phần việc | Frame đã quét | Loại frame | Số hộp lô (≤ 50 m) | Ứng viên PP đối chiếu | Kết quả E5 |
| --- | --- | --- | ---: | ---: | --- |
| L1 | `s03f30` | Thưa nhất phần | 5 | 5/5 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |
| L1 | `s04f19` | Khó (đông nhất phần) | 21 | 21/21 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |
| L2 | `s04f32` | Thưa nhất phần | 9 | 9/9 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |
| L2 | `s05f09` | Khó (đông nhất phần) | 21 | 21/21 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |
| L3 | `s03f32` | Thưa nhất phần | 5 | 7/7 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |
| L3 | `s01f52` | Khó (đông nhất phần) | 15 | 16/16 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |
| L4 | `s03f56` | Thưa nhất phần | 9 | 10/10 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |
| L4 | `s05f05` | Khó (đông nhất phần) | 19 | 21/21 khớp hộp lô hoặc hộp ma đã xác minh | `da_quet_khong_E5` |

- **Frame có E5 xác minh:** **0/8** frame.
- **E5 nặng (≤ 30 m):** **0/8** frame (0 phát hiện).
- **E5 chính (> 30–50 m):** **0/8** frame (0 phát hiện).
- **Phát hiện E5 chờ phân xử:** **0/8** frame.

## 5. Đối chiếu hai nhật ký QC 5, CR và nhật ký kiểm

- **Tính nhất quán của hai CSV QC 5:** 60/60 dòng `qc5.csv` và 8/8 dòng `qc5-frames.csv` khớp đúng bộ snapshot `r2_L1..L4_K2.csv` (309 hộp, 24 frame), không trùng lặp, đủ cột và bằng chứng theo luật (`logs = yes`).
- **Ca chờ phân xử:** **0/60** ca ở `qc5.csv` và **0/8** ca ở `qc5-frames.csv`.
- **Đề xuất đổi quy tắc (`ket-qua/cr_form.csv`):** **0/5** đề xuất còn ở trạng thái `cho_duyet`. Cụ thể: 4/5 đề xuất đã duyệt (`ĐX-01`, `ĐX-02`, `ĐX-03`, `ĐX-04`) đã áp dụng vào `guideline_v1.md`; 1/5 đề xuất bị từ chối (`ĐX-05`) nên `R-LQK-01` giữ nguyên bản v0 (vẫn kiểm `occluded` bằng camera). Do đó không phát sinh hộp `ambiguous_pending = yes`.
- **Nhật ký kiểm hai vòng:** `ket-qua/audit_log_r1.csv` có **66/66** dòng đã sửa (`da_sua = co`); `ket-qua/audit_log_r2.csv` có **12/12** dòng đã sửa (`da_sua = co`), trong đó 3/3 lỗi nặng E1 ở vòng 2 (`L1/s04f19 #1050`, `L3/s01f52 #3025`, `L3/s04f36 #3070`) đều đã được K1 phát hiện và sửa trước khi xuất snapshot K2.

## 6. Áp dụng 6 bước luật quyết định (mục 8.5) theo thứ tự

Tiền điều kiện — đối chiếu phiên bản và phạm vi lô: **Đạt** (khớp 309 hộp `r2_L1..L4_K2.csv`, `guideline_v1.md`, `schedule_r2.csv`).

| Bước | Điều kiện mục 8.5 | Kết quả đối chiếu (số liệu) | Hành động |
| ---: | --- | --- | --- |
| 1 | Lỗi nặng trong mẫu cuboid hoặc E5 nặng xác minh ở lượt quét → `Rework` | Lỗi nặng cuboid: **0/60**; E5 nặng: **0/8** frame | Không kích hoạt → bước 2 |
| 2 | Số liệu mâu thuẫn, dòng ngoài phạm vi hoặc thiếu thông tin bắt buộc → `Hold` | **60/60** hộp và **8/8** frame khớp phạm vi, tổng khớp, đủ cột & bằng chứng | Không kích hoạt → bước 3 |
| 3 | Còn thiếu hạn ngạch mẫu cuboid → `Hold` | **60/60** ≥ 60 hộp; **15/15** ≥ 10/phần; **21/60** ≥ 6 frame khó; **2/2** ≥ 1 Truck/Bus; **17/60** hộp 30–50 m | Không kích hoạt → bước 4 |
| 4 | Lỗi chính > 5% số cuboid đã kiểm → `Rework` | **0/60** (0,00%) ≤ 5% | Không kích hoạt → bước 5 |
| 5 | Quét chưa đủ danh sách hoặc còn ca chờ phân xử ở một trong hai nhật ký → `Hold` | Quét **8/8** frame (2 frame/phần ≥ 1); ca chờ: **0/60** cuboid, **0/8** frame, **0/5** CR `cho_duyet` | Không kích hoạt → bước 6 |
| 6 | Còn lại → `Release` | Thỏa mãn toàn bộ điều kiện 1–5 | **Kết luận: Release** |

## 7. Giới hạn và lưu ý trung thực

1. **Giới hạn thống kê của mẫu 0/60:** Với cỡ mẫu `n = 60`, kết quả 0/60 có khoảng tin cậy Wilson 95% là **0–6,0%**, nên **không chứng minh chắc chắn** tỷ lệ lỗi thật của toàn lô 309 hộp ≤ 5%. Quyết định `Release` dựa theo quy ước ngưỡng của Phiếu QC 5; muốn kiểm soát rủi ro chặt hơn cần cỡ mẫu lớn hơn hoặc kế hoạch lấy mẫu theo ISO 2859-1 (AQL).
2. **Chưa đối chiếu gold ẩn:** Gold của coach chưa mở ở thời điểm ký QC 5 (chỉ mở ở T8, phút 200). Các lỗi pre-label mà cả 3 lượt T → K1 → K2 cùng giữ nguyên (đồng thuận nhưng sai) chỉ có thể phát hiện khi mở gold.
3. **Cách chọn frame khó:** Do coach không chỉ định frame khó riêng, nhóm dùng frame đông hộp ≤ 50 m nhất mỗi phần để đáp ứng hạn ngạch 21/60 hộp; tiêu chí này có thể không trùng hoàn toàn với frame bẫy của coach.

---

Người ký: TD (QA lead) · Người phân xử: TB · Ngày: 2026-12-10.
