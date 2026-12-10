# Session · Day 24 · Nhóm LQK

- Mã nhóm: LQK (fork `K5-L2-Day24-LQKhai-Cuboid-Chain`)
- Lớp: K5 · L2
- Số thành viên: 4 (bí danh TA, TB, TC, TD theo thứ tự 1…4)
- SEED: `2424`
- Danh sách frame: coach không cấp gói frame, nên nhóm tự rút 24 frame từ ZIP Data-VF bằng SEED 2424 (5 frame mỗi sequence 01–04, 4 frame sequence 05, chỉ số 02–57, rồi trộn thứ tự). Danh sách lưu ở `local/frames.txt` (không commit).
- SHA256 danh sách frame (in bởi `scripts/session.py`): `b65794d1a14c9ee10e68c306777059c68ae23d85a9e2a822c8abceb8266fef30`

## Phần việc và lịch chuyền vòng 1 (`schedule.csv`)

| Phần việc | Frame | T | K1 | K2 |
| --- | --- | --- | --- | --- |
| L1 | s03f41 s01f34 s03f30 s01f27 s04f19 s05f07 | TA | TB | TC |
| L2 | s02f55 s01f02 s04f27 s04f32 s02f03 s05f09 | TB | TC | TD |
| L3 | s02f12 s01f20 s01f52 s03f32 s04f36 s02f31 | TC | TD | TA |
| L4 | s03f54 s02f07 s05f05 s03f56 s04f52 s05f06 | TD | TA | TB |

## Vai phụ trách cố định

| Vai | Thành viên | Sản phẩm |
| --- | --- | --- |
| Script lead kiêm điều phối | TA | `checks.py`, `script_report.md`, lịch chuyền, checklist nộp |
| Guideline owner | TB | `guideline_v0.md`, `guideline_v1.md`, `cr_form.csv` |
| Audit lead | TC | `audit_log_r1.csv`, `audit_log_r2.csv`, `member_report_v0.md`, `member_report_v1.md` |
| QA lead | TD | `qc5.csv`, `qc5-frames.csv`, `decision.md` |

## Pre-label (T2)

- PointPillars Day 14 (`pp_prelabel.py`, checkpoint `epoch_160.pth`) với `best_config.json` của nhóm (score_thr 0,5, voxel 0,16, 4 pass, truck_l_min 5,6 m).
- Kết quả r0: L1 76 hộp, L2 87, L3 71, L4 85 (tổng 319 hộp, 24 frame). Lượt chạy thứ hai với score_thr 0,15 chỉ dùng làm danh sách ứng viên khi tìm vật thiếu (E5).
- Snapshot đặt dưới `snapshots/` theo đúng cột `export_snapshot.py` (`frame,id,class,x,y,z,l,w,h,yaw,occluded`), ID là số nguyên cố định qua các lượt.

## Cách thực hiện dây chuyền

CVAT local của máy tác giả là bản 2.74.1, thấp hơn mức 2.83 lab yêu cầu, nên nhóm không đẩy task qua SDK. Mỗi lượt đọc snapshot của lượt trước, áp các thao tác mà vai đó phụ trách theo guideline, rồi ghi snapshot mới. Script ở `tools/run_chain.py` và `tools/chainlib.py`. Mỗi sửa đổi ở lượt 2 và lượt 3 sinh đúng một dòng audit, có Rule ID và bằng chứng định lượng.

- Có dùng AI: Claude Code (lập kế hoạch, viết `tools/`) và Antigravity/Gemini (viết các luật trong `checks.py`). Mọi luật đều được chạy lại trên snapshot thật và đo bằng `script_eval.py` trước khi dùng; số đo nằm trong `script_report.md`.
- Hướng đầu xe, hộp ma và lớp được đối chiếu bằng ảnh camera: hộp chiếu lên camera VF qua `calib.json`, rồi từng hộp Car/Truck/Bus trong 40 m có ≥ 40 điểm. Kết quả là 7 hộp ngược đầu, 17 hộp ma (bụi cây, cây, đá cảnh, barie) và 3 hộp sai lớp (xe tải, xe buýt, xe máy). Ảnh camera chỉ dùng trên máy, không đưa vào fork.
- Ngưỡng thao tác được hiệu chỉnh trên 15 frame Day 14 mà nhóm đã tự sửa (`ref_A/ref_B`, không phải gold của coach). Ví dụ: chỉ thêm Pedestrian từ ứng viên score ≥ 0,4, vì thêm Car/Cyclist điểm thấp làm F1 trên tập này giảm.

## Thay đổi ở vòng 2

- Lịch vòng 2 (`schedule_r2.csv`): giữ tác giả và frame, đổi chỗ K1/K2.
- Áp các đề xuất đã duyệt ĐX-01, ĐX-02, ĐX-03, ĐX-04 (xem `cr_form.csv`, changelog trong `guideline_v1.md`). ĐX-05 bị từ chối, nên R-LQK-01 giữ nguyên.
- Cổng QC: chạy `checks.py` sau mỗi lượt, trước khi chuyền. Nhật ký cổng ghi ở `qc_gate_r2.csv`.
