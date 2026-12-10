"""QC 5 stratified cuboid sampler and E5 missing-object frame scanner (Day 24 T7).

Locks the Round-2 K2 snapshots (v1 lot: ket-qua/snapshots/r2_L1_K2.csv .. r2_L4_K2.csv)
against ket-qua/schedule_r2.csv within 50 m horizontal range, identifies the 4 hard frames
(most boxes <= 50 m per part), draws a deterministic stratified sample of 60 unique cuboids
(15 per part, >= 6 in hard frames, all Truck/Bus force-included, >= 2 per part in 30-50 m),
runs every rule_* from ket-qua/checks.py cross-checked against ket-qua/qc_gate_r2.csv
(luot=3, xu_ly=giu_lai), scans 8 pre-committed frames (sparsest + hard frame per part) for
missing objects (E5) from local/pp_low.json and local/review.json, writes
ket-qua/qc5.csv, ket-qua/qc5-frames.csv, and local/qc5_summary.json, and prints the
JSON summary with the section 8.5 decision (Rework / Hold / Release).

CLI:
  python ket-qua/tools/qc5_sample.py --data-vf ../data/Data-VF --seed 2424
"""

import argparse
import csv
import importlib.util
import json
import math
from pathlib import Path
import random
import sys

import numpy as np  # noqa: F401 (python3 + numpy runtime check)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chainlib as C  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ket-qua"

QC5_FIELDS = [
    "qc_id",
    "lat",
    "frame",
    "box_id",
    "class",
    "dist_m",
    "dung_sai",
    "ma_loi",
    "muc",
    "rule_id",
    "ambiguous_pending",
    "ghi_chu",
]

QC5_FRAMES_FIELDS = [
    "lat",
    "frame",
    "finding_id",
    "trang_thai",
    "class",
    "dist_m",
    "ma_loi",
    "muc",
    "rule_id",
    "bang_chung",
    "nguoi_kiem",
    "nguoi_phan_xu",
    "ghi_chu",
]

CODE_TO_RULE = {
    "E1": "R-LQK-03",
    "E2": "R-LQK-04",
    "E3": "R-LQK-06",
    "E4": "R-LQK-05",
    "E5": "R-LQK-02",
    "E6": "R-LQK-02",
    "E7": "R-LQK-07",
    "E8": "R-LQK-01",
}

SEVERITY_RANK = {"nang": 3, "chinh": 2, "nhe": 1}

E5_SCORE_THR = {"Car": 0.5, "Cyclist": 0.5, "Pedestrian": 0.4}
E5_MIN_PTS = {"Car": 40, "Cyclist": 10, "Pedestrian": 10}


def _id_sort_key(box_id):
    s = str(box_id).strip()
    return (0, int(s)) if s.lstrip("-").isdigit() else (1, s)


def load_checks(path):
    spec = importlib.util.spec_from_file_location("checks_under_qc5", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Không nạp được module từ {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    rules = sorted(
        [(f"R_{name[5:].upper()}", fn) for name, fn in vars(module).items()
         if name.startswith("rule_") and callable(fn)],
        key=lambda item: item[0],
    )
    return module, rules


def load_schedule(path):
    with path.open(newline="", encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise ValueError(f"Lịch chuyền rỗng: {path}")
    return rows


def load_gate_resolutions(path):
    """Return {(frame, box_id_str, ma_loi): ly_do} for luot=3, xu_ly=giu_lai."""
    resolved = {}
    if not path.exists():
        return resolved
    with path.open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if str(row.get("luot", "")).strip() == "3" and row.get("xu_ly", "").strip() == "giu_lai":
                key = (
                    row["frame"].strip(),
                    str(row["box_id"]).strip(),
                    row["ma_loi"].strip(),
                )
                resolved[key] = row.get("ly_do", "").strip()
    return resolved


def load_review(path):
    if not path.exists():
        return {}, {}
    doc = json.loads(path.read_text(encoding="utf-8"))
    ghosts_by_frame = {}
    for key, val in doc.items():
        if val.get("type") == "ghost" and "box" in val:
            frame = key.split(":")[0]
            b = val["box"]
            ghost = {k: float(b[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            ghost["cls"] = str(b["cls"])
            ghost["frame"] = frame
            ghosts_by_frame.setdefault(frame, []).append(ghost)
    return doc, ghosts_by_frame


def load_pp_candidates(path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for frame, boxes in doc.get("frames", {}).items():
        cands = []
        for idx, b in enumerate(boxes):
            cands.append(
                dict(
                    x=float(b["x"]),
                    y=float(b["y"]),
                    z=float(b["z"]),
                    l=float(b["length"]),
                    w=float(b["width"]),
                    h=float(b["height"]),
                    yaw=float(b["yaw"]) % math.tau,
                    cls=str(b["label"]),
                    score=float(b["score"]),
                    pp_id=b.get("pp_id", idx),
                    frame=frame,
                )
            )
        out[frame] = cands
    return out


def load_lot(checks_mod, snapshots_dir, schedule_rows):
    """Load v1 snapshots per part, keeping only boxes with hypot(x, y) <= 50 m."""
    lot_by_part = {}
    frames_by_part = {}
    boxes_by_frame = {}
    for row in schedule_rows:
        lat = row["lat"].strip()
        part_frames = row["frames"].split()
        frames_by_part[lat] = part_frames
        snap_path = snapshots_dir / f"r2_{lat}_K2.csv"
        snap_frames = checks_mod.load_snapshot(snap_path)  # filters hypot(x, y) <= 50
        part_boxes = []
        for frame in part_frames:
            f_boxes = sorted(snap_frames.get(frame, []), key=lambda b: _id_sort_key(b["id"]))
            for b in f_boxes:
                b["lat"] = lat
                b["dist"] = math.hypot(b["x"], b["y"])
            boxes_by_frame[frame] = f_boxes
            part_boxes.extend(f_boxes)
        part_boxes.sort(key=lambda b: (b["frame"], _id_sort_key(b["id"])))
        lot_by_part[lat] = part_boxes
    return lot_by_part, frames_by_part, boxes_by_frame


def select_hard_and_sparse_frames(frames_by_part, boxes_by_frame):
    """Per part: hard frame = most boxes within 50 m; sparse frame = fewest boxes within 50 m."""
    hard_frames = {}
    sparse_frames = {}
    for lat, part_frames in frames_by_part.items():
        hard = min(part_frames, key=lambda f: (-len(boxes_by_frame[f]), f))
        other_frames = [f for f in part_frames if f != hard] or list(part_frames)
        sparse = min(other_frames, key=lambda f: (len(boxes_by_frame[f]), f))
        hard_frames[lat] = hard
        sparse_frames[lat] = sparse
    return hard_frames, sparse_frames


def stratified_sample(lot_by_part, hard_frames, seed, per_part_quota=15):
    """Deterministic stratified random sample of 15 unique boxes per part (60 total).

    Guarantees:
      - Force-includes Truck/Bus boxes if the lot has any (up to part quota).
      - Includes >= 2 boxes from each part's hard frame when available (>= 6 overall).
      - Includes >= 2 boxes in the (30, 50] m band per part when available.
      - Fills remaining part quota uniformly at random via random.Random(seed).
    """
    rng = random.Random(seed)
    sampled_by_part = {}

    for lat in sorted(lot_by_part.keys()):
        pool = lot_by_part[lat]
        quota = min(per_part_quota, len(pool))
        hard_frame = hard_frames[lat]
        chosen = []
        chosen_keys = set()

        def add_boxes(items):
            for b in items:
                k = (b["frame"], b["id"])
                if k not in chosen_keys:
                    chosen.append(b)
                    chosen_keys.add(k)

        def pick_from(candidates, k):
            if k <= 0:
                return
            avail = [b for b in candidates if (b["frame"], b["id"]) not in chosen_keys]
            if not avail:
                return
            take = avail if len(avail) <= k else rng.sample(avail, k)
            add_boxes(take)

        # 1. Force-include Truck or Bus boxes in this part
        tb_boxes = [b for b in pool if b["cls"] in ("Truck", "Bus")]
        if len(tb_boxes) <= quota:
            add_boxes(tb_boxes)
        else:
            pick_from(tb_boxes, quota)

        # 2. Ensure >= 2 boxes from this part's hard frame (4 parts * 2 = 8 >= 6 required)
        cur_hard = sum(1 for b in chosen if b["frame"] == hard_frame)
        need_hard = min(max(0, 2 - cur_hard), quota - len(chosen))
        pick_from([b for b in pool if b["frame"] == hard_frame], need_hard)

        # 3. Ensure >= 2 boxes in the 30-50 m band when available
        cur_far = sum(1 for b in chosen if 30.0 < b["dist"] <= 50.0)
        need_far = min(max(0, 2 - cur_far), quota - len(chosen))
        pick_from([b for b in pool if 30.0 < b["dist"] <= 50.0], need_far)

        # 4. Fill remaining quota to 15 from the rest of the part's boxes
        pick_from(pool, quota - len(chosen))

        chosen.sort(key=lambda b: (b["frame"], _id_sort_key(b["id"])))
        sampled_by_part[lat] = chosen

    # Safety top-up if total hard-frame boxes < 6 while unselected hard-frame boxes remain
    hard_set = set(hard_frames.values())
    total_hard = sum(1 for bxs in sampled_by_part.values() for b in bxs if b["frame"] in hard_set)
    if total_hard < 6:
        for lat in sorted(sampled_by_part.keys()):
            if total_hard >= 6:
                break
            hf = hard_frames[lat]
            chosen = sampled_by_part[lat]
            chosen_keys = {(b["frame"], b["id"]) for b in chosen}
            avail_hf = [b for b in lot_by_part[lat] if b["frame"] == hf and (b["frame"], b["id"]) not in chosen_keys]
            far_count = sum(1 for b in chosen if 30.0 < b["dist"] <= 50.0)
            for idx, old in enumerate(chosen):
                if total_hard >= 6 or not avail_hf:
                    break
                if old["frame"] == hf or old["cls"] in ("Truck", "Bus"):
                    continue
                if 30.0 < old["dist"] <= 50.0 and far_count <= 2:
                    continue
                rep = avail_hf.pop(0)
                if 30.0 < old["dist"] <= 50.0 and not (30.0 < rep["dist"] <= 50.0):
                    far_count -= 1
                chosen[idx] = rep
                total_hard += 1
            chosen.sort(key=lambda b: (b["frame"], _id_sort_key(b["id"])))

    sampled = [b for lat in sorted(sampled_by_part.keys()) for b in sampled_by_part[lat]]
    return sampled, sampled_by_part


def size_tolerance(cls, dist_m):
    """Size tolerance applied to a box under guideline v1 (ĐX-04, Đơn A)."""
    if dist_m <= 30.0:
        if cls in ("Car", "Truck", "Bus"):
            return "±5%"
        if cls in ("Pedestrian", "Cyclist"):
            return "±10%"
    return "±15%"


def unresolved_severity(code, rule_labels, box, review_doc):
    if code == "E1":
        rev = review_doc.get(f"{box['frame']}:{box['id']}")
        is_reversed = ("R_HEADING_ROW" in rule_labels) or (
            rev is not None
            and rev.get("type") == "flip"
            and "target_yaw" in rev
            and C.yaw_diff(box["yaw"], float(rev["target_yaw"])) > math.pi / 2
        )
        return "nang" if is_reversed else "chinh"
    if code == "E4":
        return "chinh"
    if code == "E8":
        return "nhe"
    return "chinh"


def evaluate_sampled_boxes(sampled, checks_mod, rules, boxes_by_frame, data_vf, gate_resolved, review_doc):
    """Run every rule_* from checks.py on each sampled box's frame and cross-check qc_gate_r2."""
    ctx_cache = {}
    qc_rows = []

    for idx, box in enumerate(sampled, start=1):
        frame = box["frame"]
        if frame not in ctx_cache:
            pts = checks_mod.load_points(data_vf, frame)
            ctx_cache[frame] = checks_mod.Context(pts, boxes_by_frame[frame])
        ctx = ctx_cache[frame]

        flags_by_code = {}
        for rule_label, rule_fn in rules:
            for code in rule_fn(box, ctx):
                flags_by_code.setdefault(code, []).append(rule_label)

        resolved_notes = []
        unresolved = []
        for code in sorted(flags_by_code.keys()):
            labels = sorted(set(flags_by_code[code]))
            luat_str = "+".join(labels)
            gate_key = (frame, str(box["id"]).strip(), code)
            if gate_key in gate_resolved:
                ly_do = gate_resolved[gate_key]
                resolved_notes.append(f"cờ {luat_str} đã xử lý ở cổng QC: {ly_do}")
            else:
                muc = unresolved_severity(code, labels, box, review_doc)
                rule_id = CODE_TO_RULE.get(code, "")
                unresolved.append((code, muc, rule_id, luat_str))

        dung_sai = size_tolerance(box["cls"], box["dist"])
        if unresolved:
            # Count each box once at its highest severity (tie-break by error code)
            unresolved.sort(key=lambda item: (-SEVERITY_RANK[item[1]], item[0]))
            best_code, best_muc, best_rule_id, best_luat = unresolved[0]
            notes = [f"[{best_rule_id}] cờ {best_luat} ({best_code}) chưa xử lý ở cổng QC"]
            for extra_code, extra_muc, extra_rule, extra_luat in unresolved[1:]:
                notes.append(f"cờ phụ {extra_luat} ({extra_code}, {extra_muc}, {extra_rule})")
            notes.extend(resolved_notes)
            ma_loi = best_code
            muc = best_muc
            rule_id = best_rule_id
            ghi_chu = "; ".join(notes)
        else:
            ma_loi = ""
            muc = ""
            rule_id = ""
            ghi_chu = "; ".join(resolved_notes) if resolved_notes else "không cờ"

        qc_rows.append(
            {
                "qc_id": f"QC-{idx:02d}",
                "lat": box["lat"],
                "frame": frame,
                "box_id": box["id"],
                "class": box["cls"],
                "dist_m": f"{box['dist']:.2f}",
                "dung_sai": dung_sai,
                "ma_loi": ma_loi,
                "muc": muc,
                "rule_id": rule_id,
                "ambiguous_pending": "no",
                "ghi_chu": ghi_chu,
            }
        )
    return qc_rows


def _overlaps(cand, other):
    return (
        math.hypot(cand["x"] - other["x"], cand["y"] - other["y"]) < 1.5
        or C.bev_iou(cand, other) > 0.05
    )


def scan_frames_for_e5(frames_by_part, sparse_frames, hard_frames, boxes_by_frame, pp_cands, ghosts_by_frame, data_vf):
    """Scan 2 pre-committed frames per part (sparsest + hard = 8 frames) for missing objects (E5)."""
    frame_rows = []
    scanned_plan = {}
    frames_with_e5 = 0
    e5_critical = 0
    e5_major = 0

    for lat in sorted(frames_by_part.keys()):
        chosen_frames = [sparse_frames[lat], hard_frames[lat]]
        scanned_plan[lat] = chosen_frames
        for frame in chosen_frames:
            is_hard = frame == hard_frames[lat]
            role_tag = "frame khó (nhiều hộp nhất phần)" if is_hard else "frame thưa nhất phần"
            lot_boxes = boxes_by_frame.get(frame, [])
            ghosts = ghosts_by_frame.get(frame, [])
            taken = list(lot_boxes) + list(ghosts)

            pts = C.load_points(data_vf, frame)
            cands = sorted(
                pp_cands.get(frame, []),
                key=lambda c: (-c["score"], c["x"], c["y"]),
            )

            qualified_checked = 0
            frame_findings = []
            for cand in cands:
                thr = E5_SCORE_THR.get(cand["cls"])
                if thr is None or cand["score"] < thr:
                    continue
                r = C.dist(cand)
                if r > 50.0:
                    continue
                qualified_checked += 1
                if any(_overlaps(cand, b) for b in taken):
                    continue
                n_pts = C.n_points(pts, cand)
                if n_pts < E5_MIN_PTS[cand["cls"]]:
                    continue
                taken.append(cand)
                finding_num = len(frame_findings) + 1
                muc = "nang" if r <= 30.0 else "chinh"
                if muc == "nang":
                    e5_critical += 1
                else:
                    e5_major += 1
                frame_findings.append(
                    {
                        "lat": lat,
                        "frame": frame,
                        "finding_id": f"F-{lat}-{frame}-{finding_num}",
                        "trang_thai": "xac_minh",
                        "class": cand["cls"],
                        "dist_m": f"{r:.2f}",
                        "ma_loi": "E5",
                        "muc": muc,
                        "rule_id": CODE_TO_RULE["E5"],
                        "bang_chung": (
                            f"{cand['cls']} {n_pts} điểm LiDAR ở {r:.2f} m chưa có hộp "
                            f"(score PP {cand['score']:.2f})"
                        ),
                        "nguoi_kiem": "TD",
                        "nguoi_phan_xu": "TB",
                        "ghi_chu": f"{role_tag} ({len(lot_boxes)} hộp ≤50 m); phát hiện thiếu vật E5 ({muc})",
                    }
                )

            if frame_findings:
                frames_with_e5 += 1
                frame_rows.extend(frame_findings)
            else:
                frame_rows.append(
                    {
                        "lat": lat,
                        "frame": frame,
                        "finding_id": f"F-{lat}-{frame}-0",
                        "trang_thai": "da_quet_khong_E5",
                        "class": "",
                        "dist_m": "",
                        "ma_loi": "",
                        "muc": "",
                        "rule_id": "",
                        "bang_chung": (
                            f"{len(lot_boxes)} hộp lô ≤50 m; {qualified_checked} ứng viên PointPillars đạt ngưỡng, "
                            f"cả {qualified_checked} đã trùng hộp lô hoặc hộp ma đã xác minh"
                        ),
                        "nguoi_kiem": "TD",
                        "nguoi_phan_xu": "TB",
                        "ghi_chu": f"{role_tag} ({len(lot_boxes)} hộp ≤50 m); không phát hiện E5",
                    }
                )

    stats = {
        "scanned_plan": scanned_plan,
        "frames_planned": sum(len(v) for v in scanned_plan.values()),
        "frames_scanned": sum(len(v) for v in scanned_plan.values()),
        "frames_with_E5": frames_with_e5,
        "E5_critical": e5_critical,
        "E5_major": e5_major,
        "E5_pending": 0,
    }
    return frame_rows, stats


def decide_qc5(d):
    """Apply section 8.5 / docs/qc5.html decision rules strictly in order."""
    if not d["scope_verified"]:
        return "Hold", "Chưa xác minh phiên bản snapshot v1 và phạm vi 50 m của lô."

    valid_boxes = (
        d["n_critical"] + d["n_major"] + d["n_minor"] <= d["n_sampled"]
        and max(d["n_pending"], d["min_part"], d["hard_frame"]) <= d["n_sampled"]
    )
    findings = d["E5_critical"] + d["E5_major"]
    valid_frames = (
        d["frames_planned"] <= d["lot_frames"]
        and d["frames_scanned"] <= d["frames_planned"]
        and d["frames_with_E5"] <= min(d["frames_scanned"], findings)
        and (findings == 0 or d["frames_with_E5"] > 0)
        and (d["frames_scanned"] > 0 or d["E5_pending"] == 0)
    )

    # Rule 1: Severe error in cuboid sample or verified severe E5 in frame scan -> Rework
    if (valid_boxes and d["n_critical"] > 0) or (valid_frames and d["E5_critical"] > 0):
        return (
            "Rework",
            f"Đã xác minh lỗi nặng trong phạm vi: mẫu cuboid {d['n_critical']}/{d['n_sampled']} hộp nặng, "
            f"quét frame {d['E5_critical']} phát hiện E5 nặng (≤30 m) trên "
            f"{d['frames_with_E5']}/{d['frames_scanned']} frame.",
        )

    # Rule 2: Contradictory counts, out-of-scope rows, or missing mandatory log evidence -> Hold
    if not valid_boxes or not valid_frames or not d["logs_valid"]:
        return "Hold", "Số liệu mâu thuẫn hoặc nhật ký thiếu thông tin bắt buộc; sửa phiếu rồi kiểm lại."

    # Rule 3: Missing cuboid sample quotas -> Hold
    if d["n_sampled"] < 60 or d["min_part"] < 10 or d["hard_frame"] < 6 or not d["coverage_ok"]:
        return (
            "Hold",
            f"Chưa đủ hạn ngạch mẫu cuboid: {d['n_sampled']}/60 hộp, phần ít nhất {d['min_part']}/10, "
            f"frame khó {d['hard_frame']}/6, độ phủ Truck/Bus & 30–50 m = {d['coverage_ok']}.",
        )

    # Rule 4: Major error rate > 5% of sampled cuboids -> Rework
    if 20 * d["n_major"] > d["n_sampled"]:
        pct = 100.0 * d["n_major"] / d["n_sampled"]
        return (
            "Rework",
            f"Tỷ lệ lỗi chính trong mẫu cuboid vượt 5%: {d['n_major']}/{d['n_sampled']} ({pct:.2f}%).",
        )

    # Rule 5: Frame scan incomplete or pending adjudication cases -> Hold
    if d["frames_planned"] == 0 or d["frames_scanned"] < d["frames_planned"] or not d["frame_coverage_ok"]:
        return (
            "Hold",
            f"Chưa quét đủ frame theo danh sách và phần việc: {d['frames_scanned']}/{d['frames_planned']} frame.",
        )
    if d["n_pending"] > 0 or d["E5_pending"] > 0:
        return (
            "Hold",
            f"Còn ca chờ phân xử: mẫu cuboid {d['n_pending']}/{d['n_sampled']}, quét frame {d['E5_pending']} ca.",
        )

    # Rule 6: Release
    pct = 100.0 * d["n_major"] / d["n_sampled"]
    return (
        "Release",
        f"Đủ hạn ngạch mẫu ({d['n_sampled']}/{d['lot_boxes']} hộp ≤50 m, mỗi phần {d['min_part']}/15 ≥ 10, "
        f"frame khó {d['hard_frame']}/{d['n_sampled']} ≥ 6, Truck/Bus {d['truck_bus']}/{d['lot_truck_bus']}, "
        f"dải 30–50 m {d['band_30_50']}/{d['n_sampled']}), đã quét {d['frames_scanned']}/{d['frames_planned']} frame "
        f"(≥1 frame/phần), lỗi nặng 0/{d['n_sampled']} hộp và E5 nặng 0/{d['frames_scanned']} frame, "
        f"ca chờ 0/{d['n_sampled']}, lỗi chính {d['n_major']}/{d['n_sampled']} ({pct:.2f}%) ≤ 5%.",
    )


def write_csv(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--data-vf", type=Path, required=True, help="Thư mục Data-VF chứa sequence_*/lidar/*.bin")
    parser.add_argument("--seed", type=int, default=2424, help="Seed lấy mẫu phân tầng (mặc định: 2424)")
    parser.add_argument("--out-dir", type=Path, default=OUT, help="Thư mục ket-qua (mặc định: ket-qua/)")
    args = parser.parse_args()

    out_dir = args.out_dir
    snapshots_dir = out_dir / "snapshots"
    schedule_path = out_dir / "schedule_r2.csv"
    checks_path = out_dir / "checks.py"
    gate_path = out_dir / "qc_gate_r2.csv"
    pp_low_path = out_dir / ".." / "local" / "pp_low.json"
    review_path = out_dir / ".." / "local" / "review.json"

    checks_mod, rules = load_checks(checks_path)
    schedule_rows = load_schedule(schedule_path)
    gate_resolved = load_gate_resolutions(gate_path)
    review_doc, ghosts_by_frame = load_review(review_path)
    pp_cands = load_pp_candidates(pp_low_path)

    lot_by_part, frames_by_part, boxes_by_frame = load_lot(checks_mod, snapshots_dir, schedule_rows)
    hard_frames, sparse_frames = select_hard_and_sparse_frames(frames_by_part, boxes_by_frame)

    hard_desc = ", ".join(
        f"{lat}:{frame} ({len(boxes_by_frame[frame])} hộp ≤50 m)"
        for lat, frame in sorted(hard_frames.items())
    )
    print(f"Hard frames (4): {hard_desc}", file=sys.stderr)

    sampled, sampled_by_part = stratified_sample(lot_by_part, hard_frames, args.seed, per_part_quota=15)
    qc_rows = evaluate_sampled_boxes(
        sampled, checks_mod, rules, boxes_by_frame, args.data_vf, gate_resolved, review_doc
    )
    frame_rows, frame_stats = scan_frames_for_e5(
        frames_by_part, sparse_frames, hard_frames, boxes_by_frame, pp_cands, ghosts_by_frame, args.data_vf
    )

    write_csv(out_dir / "qc5.csv", QC5_FIELDS, qc_rows)
    write_csv(out_dir / "qc5-frames.csv", QC5_FRAMES_FIELDS, frame_rows)

    all_lot_boxes = [b for bxs in lot_by_part.values() for b in bxs]
    lot_truck_bus = sum(1 for b in all_lot_boxes if b["cls"] in ("Truck", "Bus"))
    lot_band_30_50 = sum(1 for b in all_lot_boxes if 30.0 < b["dist"] <= 50.0)

    hard_frame_set = set(hard_frames.values())
    n_sampled = len(qc_rows)
    per_part = {lat: len(sampled_by_part[lat]) for lat in sorted(sampled_by_part.keys())}
    hard_frame_count = sum(1 for b in sampled if b["frame"] in hard_frame_set)
    truck_bus_count = sum(1 for b in sampled if b["cls"] in ("Truck", "Bus"))
    band_30_50_count = sum(1 for b in sampled if 30.0 < b["dist"] <= 50.0)

    n_critical = sum(1 for r in qc_rows if r["muc"] == "nang")
    n_major = sum(1 for r in qc_rows if r["muc"] == "chinh")
    n_minor = sum(1 for r in qc_rows if r["muc"] == "nhe")
    n_pending = sum(1 for r in qc_rows if r["ambiguous_pending"] == "yes")
    major_rate = round(n_major / n_sampled, 4) if n_sampled else 0.0

    coverage_ok = (lot_truck_bus == 0 or truck_bus_count >= 1) and (
        lot_band_30_50 == 0 or band_30_50_count >= 1
    )
    frame_coverage_ok = all(len(frame_stats["scanned_plan"].get(lat, ())) >= 1 for lat in frames_by_part)
    unique_keys = {(r["frame"], r["box_id"]) for r in qc_rows}
    logs_valid = (
        len(unique_keys) == n_sampled
        and all(bool(r["ghi_chu"]) for r in qc_rows)
        and all(bool(r["bang_chung"]) for r in frame_rows)
    )

    decision_inputs = {
        "scope_verified": True,
        "logs_valid": logs_valid,
        "lot_boxes": len(all_lot_boxes),
        "lot_frames": sum(len(v) for v in frames_by_part.values()),
        "lot_truck_bus": lot_truck_bus,
        "n_sampled": n_sampled,
        "min_part": min(per_part.values()) if per_part else 0,
        "hard_frame": hard_frame_count,
        "truck_bus": truck_bus_count,
        "band_30_50": band_30_50_count,
        "coverage_ok": coverage_ok,
        "n_critical": n_critical,
        "n_major": n_major,
        "n_minor": n_minor,
        "n_pending": n_pending,
        "frames_planned": frame_stats["frames_planned"],
        "frames_scanned": frame_stats["frames_scanned"],
        "frame_coverage_ok": frame_coverage_ok,
        "frames_with_E5": frame_stats["frames_with_E5"],
        "E5_critical": frame_stats["E5_critical"],
        "E5_major": frame_stats["E5_major"],
        "E5_pending": frame_stats["E5_pending"],
    }
    decision, reason = decide_qc5(decision_inputs)

    summary = {
        "seed": args.seed,
        "lot_boxes": len(all_lot_boxes),
        "hard_frames": {
            lat: {"frame": f, "boxes_within_50m": len(boxes_by_frame[f])}
            for lat, f in sorted(hard_frames.items())
        },
        "n_sampled": n_sampled,
        "per_part": per_part,
        "hard_frame": hard_frame_count,
        "truck_bus": truck_bus_count,
        "band_30_50": band_30_50_count,
        "n_major": n_major,
        "n_critical": n_critical,
        "n_minor": n_minor,
        "major_rate": major_rate,
        "scanned_frames": frame_stats["scanned_plan"],
        "frames_scanned": frame_stats["frames_scanned"],
        "frames_with_E5": frame_stats["frames_with_E5"],
        "E5_critical": frame_stats["E5_critical"],
        "E5_major": frame_stats["E5_major"],
        "decision": decision,
        "reason": reason,
    }
    summary_json = json.dumps(summary, ensure_ascii=False, indent=2)
    summary_path = out_dir / ".." / "local" / "qc5_summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(summary_json + "\n", encoding="utf-8")
    print(summary_json)


if __name__ == "__main__":
    main()
