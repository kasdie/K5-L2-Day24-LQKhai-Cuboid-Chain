"""Flag cuboids for review using a local VF point cloud and a snapshot CSV."""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys

import numpy as np

FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}


class Context:
    def __init__(self, points, boxes):
        self.points = points
        self.boxes = boxes
        self._uv_key = None
        self._uv_val = None

    def _local_uv(self, box):
        key = (box["x"], box["y"], box["yaw"])
        if self._uv_key != key:
            dx = self.points[:, 0] - box["x"]
            dy = self.points[:, 1] - box["y"]
            c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
            u = c * dx + s * dy
            v = -s * dx + c * dy
            self._uv_key = key
            self._uv_val = (u, v, abs(u), abs(v))
        return self._uv_val

    def footprint(self, box):
        _, _, au, av = self._local_uv(box)
        return au, av

    def points_in_box(self, box):
        u, v = self.footprint(box)
        z = self.points[:, 2]
        return self.points[(u <= box["l"] / 2) & (v <= box["w"] / 2)
                           & (abs(z - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = self.points[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def size_range(self, cls):
        return tuple((low * 0.85, high * 1.15) for low, high in SIZES[cls])

    def neighbors(self, box, radius):
        return [other for other in self.boxes if other["id"] != box["id"]
                and math.hypot(other["x"] - box["x"], other["y"] - box["y"]) <= radius]


def rule_day(box, ctx):
    ground = ctx.ground_z(box)
    bottom = box["z"] - box["h"] / 2
    return ["E2"] if ground is not None and abs(bottom - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = ctx.size_range(box["cls"])
    return ["E3"] if any(not low <= box[axis] <= high
                          for axis, (low, high) in zip(("l", "w", "h"), bounds)) else []


def rule_pts(box, ctx):
    # Few points are a reason to inspect E6, including when a real object is occluded.
    return ["E6"] if len(ctx.points_in_box(box)) < 5 else []


def _yaw_diff(a, b):
    d = abs(a - b) % math.tau
    return min(d, math.tau - d)


def _corners(box):
    c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
    hl, hw = box["l"] / 2.0, box["w"] / 2.0
    return [
        (box["x"] + c * hl - s * hw, box["y"] + s * hl + c * hw),
        (box["x"] - c * hl - s * hw, box["y"] - s * hl + c * hw),
        (box["x"] - c * hl + s * hw, box["y"] - s * hl - c * hw),
        (box["x"] + c * hl + s * hw, box["y"] + s * hl - c * hw),
    ]


def _poly_area(poly):
    return abs(sum(x1 * y2 - x2 * y1
                   for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))) / 2.0


def _line_cross(p, q, a, b):
    dx, dy = q[0] - p[0], q[1] - p[1]
    ex, ey = b[0] - a[0], b[1] - a[1]
    denom = dx * ey - dy * ex
    if abs(denom) < 1e-12:
        return q
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / denom
    return p[0] + t * dx, p[1] + t * dy


def _clip_poly(subject, clipper):
    out = subject
    for (ax, ay), (bx, by) in zip(clipper, clipper[1:] + clipper[:1]):
        ex, ey = bx - ax, by - ay
        src, out = out, []
        for p, q in zip(src, src[1:] + src[:1]):
            p_in = ex * (p[1] - ay) - ey * (p[0] - ax) >= 0.0
            q_in = ex * (q[1] - ay) - ey * (q[0] - ax) >= 0.0
            if q_in:
                if not p_in:
                    out.append(_line_cross(p, q, (ax, ay), (bx, by)))
                out.append(q)
            elif p_in:
                out.append(_line_cross(p, q, (ax, ay), (bx, by)))
        if not out:
            return []
    return out


def _bev_iou(a, b):
    if (math.hypot(a["x"] - b["x"], a["y"] - b["y"])
            > (math.hypot(a["l"], a["w"]) + math.hypot(b["l"], b["w"])) / 2.0):
        return 0.0
    inter_poly = _clip_poly(_corners(a), _corners(b))
    inter = _poly_area(inter_poly) if len(inter_poly) >= 3 else 0.0
    union = a["l"] * a["w"] + b["l"] * b["w"] - inter
    return inter / union if union > 0.0 else 0.0


def rule_heading(box, ctx):
    """Flag E1 if the XY principal axis of points in the expanded box (+0.3 m, z in [bottom+0.2, top],
    >= 30 pts, Car/Truck/Bus) has axis-ratio >= 1.6 and differs from box yaw by > 30 deg mod 180."""
    if box["cls"] not in {"Car", "Truck", "Bus"}:
        return []
    _, _, au, av = ctx._local_uv(box)
    z = ctx.points[:, 2]
    bottom = box["z"] - box["h"] / 2.0
    top = box["z"] + box["h"] / 2.0
    mask = ((au <= box["l"] / 2.0 + 0.3) & (av <= box["w"] / 2.0 + 0.3)
            & (z >= bottom + 0.2) & (z <= top))
    if int(np.count_nonzero(mask)) < 30:
        return []
    xy = ctx.points[mask, :2].astype(np.float64)
    cov = np.cov(xy, rowvar=False)
    vals, vecs = np.linalg.eigh(cov)
    lam2, lam1 = float(vals[0]), float(vals[1])
    if lam1 <= 1e-12:
        return []
    if lam2 > 0.0 and math.sqrt(lam1 / lam2) < 1.6:
        return []
    axis_angle = math.atan2(float(vecs[1, 1]), float(vecs[0, 1]))
    diff = abs(axis_angle - box["yaw"]) % math.pi
    if math.degrees(min(diff, math.pi - diff)) > 30.0:
        return ["E1"]
    return []


def rule_dup(box, ctx):
    """Flag E6 when another box in the same frame overlaps this box with BEV IoU > 0.3."""
    for other in ctx.boxes:
        if other["id"] != box["id"] and _bev_iou(box, other) > 0.3:
            return ["E6"]
    return []


def rule_center(box, ctx):
    """Flag E7 if the point-cluster midpoint in the expanded box (+0.5 m, z in [bottom+0.2, top],
    >= 20 pts) is offset > 0.3 m on any axis with observed extent >= 0.8 * box size."""
    u, v, au, av = ctx._local_uv(box)
    z = ctx.points[:, 2]
    bottom = box["z"] - box["h"] / 2.0
    top = box["z"] + box["h"] / 2.0
    mask = ((au <= box["l"] / 2.0 + 0.5) & (av <= box["w"] / 2.0 + 0.5)
            & (z >= bottom + 0.2) & (z <= top))
    if int(np.count_nonzero(mask)) < 20:
        return []
    u_sel = u[mask]
    v_sel = v[mask]
    u_min, u_max = float(u_sel.min()), float(u_sel.max())
    v_min, v_max = float(v_sel.min()), float(v_sel.max())
    if (u_max - u_min) >= 0.8 * box["l"] and abs((u_max + u_min) / 2.0) > 0.3:
        return ["E7"]
    if (v_max - v_min) >= 0.8 * box["w"] and abs((v_max + v_min) / 2.0) > 0.3:
        return ["E7"]
    return []


def rule_class(box, ctx):
    """Flag E4 on size-based class sanity mismatches (Car l>5.6 & h>2.2; Truck l<4.0 & h<1.8;
    Cyclist l<1.0 & w<1.0; Pedestrian l>1.3; Bus l<9.0)."""
    cls, l, w, h = box["cls"], box["l"], box["w"], box["h"]
    if ((cls == "Car" and l > 5.6 and h > 2.2)
            or (cls == "Truck" and l < 4.0 and h < 1.8)
            or (cls == "Cyclist" and l < 1.0 and w < 1.0)
            or (cls == "Pedestrian" and l > 1.3)
            or (cls == "Bus" and l < 9.0)):
        return ["E4"]
    return []


def rule_heading_row(box, ctx):
    """Flag E1 for a Car whose yaw is opposite (> 150 deg) to all >= 3 parallel (< 20 deg mod 180)
    Car neighbours within 12 m."""
    if box["cls"] != "Car":
        return []
    tol_parallel = math.radians(20)
    min_opposite = math.radians(150)
    parallel_diffs = []
    for other in ctx.neighbors(box, 12.0):
        if other["cls"] != "Car":
            continue
        diff = _yaw_diff(box["yaw"], other["yaw"])
        if min(diff, math.pi - diff) < tol_parallel:
            parallel_diffs.append(diff)
    if len(parallel_diffs) >= 3 and all(d > min_opposite for d in parallel_diffs):
        return ["E1"]
    return []


def _ground_band(box, ctx):
    _, _, au, av = ctx._local_uv(box)
    hl, hw = box["l"] / 2.0, box["w"] / 2.0
    mask = (au <= hl + 2.0) & (av <= hw + 2.0) & ((au > hl) | (av > hw))
    z = ctx.points[mask, 2]
    if len(z) < 20:
        return None
    p5 = float(np.percentile(z, 5))
    band = z[(z >= p5 - 0.05) & (z <= p5 + 0.25)]
    return float(np.median(band)) if len(band) >= 12 else None


def rule_ground_band(box, ctx):
    """Flag E2 if box bottom differs from the ring-ground median band by > 0.3 m."""
    g = _ground_band(box, ctx)
    bottom = box["z"] - box["h"] / 2.0
    return ["E2"] if g is not None and abs(bottom - g) > 0.3 else []


def rule_veg(box, ctx):
    """Flag E6 on Car/Truck/Bus vegetation (>=20 pts: hedge max<1.30 & median<1.0, or tree: >10 % of points above h+0.8).
    The "flat top" criterion was dropped after tuning on 17 camera-verified ghosts vs 204 cars (1 hit, 1 false alarm)."""
    if box["cls"] not in {"Car", "Truck", "Bus"}:
        return []
    bottom = box["z"] - box["h"] / 2.0
    g = _ground_band(box, ctx)
    if g is None:
        g = bottom
    _, _, au, av = ctx._local_uv(box)
    z = ctx.points[:, 2]
    mask = ((au <= box["l"] / 2.0 + 0.3) & (av <= box["w"] / 2.0 + 0.3)
            & (z >= g + 0.15) & (z <= g + 4.0))
    z_sel = z[mask]
    if len(z_sel) < 20:
        return []
    hz = z_sel - g
    med = float(np.median(hz))
    if ((float(hz.max()) < 1.30 and med < 1.0)
            or float(np.mean(hz > box["h"] + 0.8)) > 0.10):
        return ["E6"]
    return []


def rule_extent(box, ctx):
    """v1 / ĐX-04: Flag E3 on Car/Truck/Bus if point extent in +0.4 m box (>=30 pts) on a fully-seen axis
    (>=0.8*size) exceeds 5% and >=0.2 m within 30 m (or 15% beyond 30 m) within class max."""
    cls = box["cls"]
    if cls not in {"Car", "Truck", "Bus"}:
        return []
    bottom = box["z"] - box["h"] / 2.0
    top = box["z"] + box["h"] / 2.0
    g = _ground_band(box, ctx)
    z_lo = max(bottom, bottom if g is None else g) + 0.2
    u, v, au, av = ctx._local_uv(box)
    z = ctx.points[:, 2]
    mask = ((au <= box["l"] / 2.0 + 0.4) & (av <= box["w"] / 2.0 + 0.4)
            & (z >= z_lo) & (z <= top + 0.2))
    if int(np.count_nonzero(mask)) < 30:
        return []
    u_sel = u[mask]
    v_sel = v[mask]
    ext_u = float(u_sel.max() - u_sel.min())
    ext_v = float(v_sel.max() - v_sel.min())
    near = math.hypot(box["x"], box["y"]) <= 30.0
    for ext, size, max_size in (
        (ext_u, box["l"], SIZES[cls][0][1]),
        (ext_v, box["w"], SIZES[cls][1][1]),
    ):
        if ext < 0.8 * size or ext + 0.1 > max_size:
            continue
        if near:
            if ext > 1.05 * size and ext - size >= 0.2:
                return ["E3"]
        elif ext > 1.15 * size:
            return ["E3"]
    return []


def _ang_interval(box):
    angles = [math.atan2(y, x) for x, y in _corners(box)]
    a0, a1 = min(angles), max(angles)
    if a1 - a0 > math.pi:
        angles = [a % math.tau for a in angles]
        a0, a1 = min(angles), max(angles)
    return a0, a1


def rule_occl(box, ctx):
    """Flag E8 if occluded is False, >=95% of BEV angular span is covered by closer (>1.0 m) boxes, and <30 pts inside."""
    if box["occluded"]:
        return []
    a0, a1 = _ang_interval(box)
    span = a1 - a0
    if span <= 0.0:
        return []
    dist = math.hypot(box["x"], box["y"])
    overlaps = []
    for other in ctx.boxes:
        if other["id"] == box["id"]:
            continue
        if dist - math.hypot(other["x"], other["y"]) <= 1.0:
            continue
        b0, b1 = _ang_interval(other)
        for shift in (-math.tau, 0.0, math.tau):
            lo = max(a0, b0 + shift)
            hi = min(a1, b1 + shift)
            if hi > lo:
                overlaps.append((lo, hi))
    if not overlaps:
        return []
    overlaps.sort()
    merged_lo, merged_hi = overlaps[0]
    covered = 0.0
    for lo, hi in overlaps[1:]:
        if lo <= merged_hi:
            if hi > merged_hi:
                merged_hi = hi
        else:
            covered += merged_hi - merged_lo
            merged_lo, merged_hi = lo, hi
    covered += merged_hi - merged_lo
    if covered / span >= 0.95 and len(ctx.points_in_box(box)) < 30:
        return ["E8"]
    return []


def load_snapshot(path):
    boxes = {}
    seen = set()
    with path.open(newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        if not set(FIELDS) <= set(reader.fieldnames or ()):
            raise ValueError(f"{path}: thiếu cột snapshot")
        for row in reader:
            f, ident = row["frame"], row["id"]
            key = f, ident
            box = {k: float(row[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            if (key in seen or not ident or row["class"] not in SIZES
                    or not all(map(math.isfinite, box.values()))
                    or min(box["l"], box["w"], box["h"]) <= 0
                    or row["occluded"] not in {"0", "1"}):
                raise ValueError(f"{path}:{reader.line_num}: hộp không hợp lệ hoặc trùng ID")
            seen.add(key)
            if math.hypot(box["x"], box["y"]) <= 50:
                boxes.setdefault(f, []).append(dict(box, frame=f, id=ident, cls=row["class"],
                                                    occluded=row["occluded"] == "1"))
    return boxes


def load_points(data_dir, frame):
    match = re.fullmatch(r"s(\d{2})f(\d{2})", frame)
    if match is None:
        raise ValueError(f"Frame không hợp lệ: {frame}")
    seq, idx = match.groups()
    files = sorted((data_dir / f"sequence_{seq}" / "lidar").glob("*.bin"))
    if int(idx) >= len(files):
        raise ValueError(f"Không tìm thấy BIN VF cho {frame}")
    path = files[int(idx)]
    if not path.stat().st_size or path.stat().st_size % 16:
        raise ValueError(f"{path}: kích thước BIN không hợp lệ")
    return np.fromfile(path, dtype="<f4").reshape(-1, 4)


def compare_flags(flags, boxes, audit):
    """Quick check on one snapshot. Only meaningful when the audit errors still exist in it;
    on a K2 snapshot they were already fixed, so recall would be near zero by construction."""
    comparable = {(box["frame"], box["id"]) for frame in boxes.values() for box in frame}
    with audit.open(newline="", encoding="utf-8-sig") as handle:
        rows = csv.DictReader(handle)
        if not {"frame", "box_id", "ma_loi"} <= set(rows.fieldnames or ()):
            raise ValueError("Nhật ký thiếu frame, box_id hoặc ma_loi")
        keys = {(r["frame"], r["box_id"], r["ma_loi"]) for r in rows if r["ma_loi"]}
    observed = {key for key in keys if key[:2] in comparable}
    raised = {(f, ident, code) for f, ident, code, _ in flags}
    hits = len(observed & raised)
    return {"khop": hits, "audit_so_duoc": len(observed), "audit_ngoai_mau": len(keys - observed),
            "co_duy_nhat": len(raised), "recall": hits / len(observed) if observed else None,
            "precision": hits / len(raised) if raised else None}


def write_flags(handle, flags):
    writer = csv.writer(handle, lineterminator="\n")
    writer.writerow(("frame", "box_id", "ma_loi", "luat"))
    writer.writerows(flags)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("snapshot", type=Path)
    parser.add_argument("--data-vf", type=Path, required=True)
    parser.add_argument("--audit", type=Path,
                        help="Chỉ để thử nhanh trên MỘT snapshot chưa sửa. Recall/precision cho báo cáo: "
                             "dùng scripts/script_eval.py (chạy trên snapshot T và K1, không phải K2)")
    parser.add_argument("--out", type=Path, help="Ghi cờ CSV UTF-8 trực tiếp vào tệp")
    args = parser.parse_args()
    rules = [(f"R_{name[5:].upper()}", rule) for name, rule in globals().items()
             if name.startswith("rule_") and callable(rule)]
    try:
        boxes = load_snapshot(args.snapshot)
        flags = []
        for frame, rows in boxes.items():
            ctx = Context(load_points(args.data_vf, frame), rows)
            for box in rows:
                for label, rule in rules:
                    flags.extend((frame, box["id"], code, label) for code in rule(box, ctx))
        summary = {"cuboid": sum(map(len, boxes.values())), "co": len(flags)}
        if args.audit:
            summary.update(compare_flags(flags, boxes, args.audit))
    except (OSError, ValueError) as exc:
        parser.exit(2, f"{exc}\n")
    if args.out:
        with args.out.open("w", encoding="utf-8", newline="") as handle:
            write_flags(handle, flags)
    else:
        write_flags(sys.stdout, flags)
    print(json.dumps(summary, ensure_ascii=False), file=sys.stderr)


if __name__ == "__main__":
    main()
