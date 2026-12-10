"""Geometry helpers and edit operations used by run_chain.py.

Every operation looks at the LiDAR points of one VF frame and returns a list of edits.
An edit is a dict: {op, code, muc, box_id, before, after, note}; after=None deletes the box,
before=None adds a new box. The pass runner applies the edits and turns them into audit rows.
"""

import math
import re
from pathlib import Path

import numpy as np

SIZES = {  # Bảng 4.3 (same ranges as checks_starter.py)
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
TAU = math.tau


# ---------------------------------------------------------------- points

_CACHE = {}


def load_points(data_vf, frame):
    key = (str(data_vf), frame)
    if key not in _CACHE:
        seq, idx = re.fullmatch(r"s(\d{2})f(\d{2})", frame).groups()
        files = sorted((Path(data_vf) / f"sequence_{seq}" / "lidar").glob("*.bin"))
        pts = np.fromfile(files[int(idx)], dtype="<f4").reshape(-1, 4)
        r = np.hypot(pts[:, 0], pts[:, 1])
        _CACHE[key] = pts[(r < 60) & (r > 1.0)]
    return _CACHE[key]


def local_uv(P, b):
    dx, dy = P[:, 0] - b["x"], P[:, 1] - b["y"]
    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
    return c * dx + s * dy, -s * dx + c * dy


def in_box(P, b, mu=0.0, mv=0.0, zlo=None, zhi=None):
    u, v = local_uv(P, b)
    zlo = b["z"] - b["h"] / 2 if zlo is None else zlo
    zhi = b["z"] + b["h"] / 2 if zhi is None else zhi
    return (np.abs(u) <= b["l"] / 2 + mu) & (np.abs(v) <= b["w"] / 2 + mv) & (P[:, 2] >= zlo) & (P[:, 2] <= zhi)


def n_points(P, b):
    return int(np.count_nonzero(in_box(P, b)))


def ground_z(P, b):
    """Same estimator as checks_starter.rule_day: 5th percentile of a 4 m ring around the box."""
    u, v = local_uv(P, b)
    l, w = b["l"] / 2, b["w"] / 2
    z = P[(np.abs(u) <= l + 4) & (np.abs(v) <= w + 4) & ((np.abs(u) > l) | (np.abs(v) > w)), 2]
    if len(z) < 12:
        return None
    g = float(np.percentile(z, 5))
    if np.count_nonzero((z >= g - 0.1) & (z <= g + 0.15)) < 12:
        return None
    return g


def ground_level(P, b):
    """Road height for snapping: median of the low band (p5 .. p5+0.25 m) in a 2 m ring.
    Calibrated on our r0: PP bottoms sit +0.04..0.07 m above it, while the p5 estimator alone
    lies ~0.12 m under the road surface and would sink every box."""
    u, v = local_uv(P, b)
    l, w = b["l"] / 2, b["w"] / 2
    z = P[(np.abs(u) <= l + 2) & (np.abs(v) <= w + 2) & ((np.abs(u) > l) | (np.abs(v) > w)), 2]
    if len(z) < 20:
        return None
    p5 = float(np.percentile(z, 5))
    band = z[(z >= p5 - 0.05) & (z <= p5 + 0.25)]
    return float(np.median(band)) if len(band) >= 12 else None


def object_points(P, b, margin=0.3):
    """Points of the object itself: inside the box grown by margin, 0.2 m above its bottom."""
    bottom = b["z"] - b["h"] / 2
    g = ground_z(P, b)
    lo = max(bottom, g if g is not None else bottom) + 0.2
    return P[in_box(P, b, margin, margin, lo, b["z"] + b["h"] / 2 + 0.2)]


def principal_axis(pts):
    xy = pts[:, :2] - pts[:, :2].mean(axis=0)
    vals, vecs = np.linalg.eigh(np.cov(xy.T))
    ratio = math.sqrt(vals[1] / max(vals[0], 1e-6))
    return math.atan2(vecs[1, 1], vecs[0, 1]), ratio


def axis_diff(a, b):
    """Angle between two undirected axes, 0..90 deg (in radians)."""
    d = abs(a - b) % math.pi
    return min(d, math.pi - d)


def yaw_diff(a, b):
    d = abs(a - b) % TAU
    return min(d, TAU - d)


def dist(b):
    return math.hypot(b["x"], b["y"])


# ---------------------------------------------------------------- BEV IoU

def corners(b):
    c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
    return [(b["x"] + c * u - s * v, b["y"] + s * u + c * v)
            for u, v in ((b["l"] / 2, b["w"] / 2), (-b["l"] / 2, b["w"] / 2),
                         (-b["l"] / 2, -b["w"] / 2), (b["l"] / 2, -b["w"] / 2))]


def _area(poly):
    return abs(sum(x1 * y2 - x2 * y1 for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]))) / 2


def _cross(p, q, a, b):
    dx, dy, ex, ey = q[0] - p[0], q[1] - p[1], b[0] - a[0], b[1] - a[1]
    den = dx * ey - dy * ex
    if abs(den) < 1e-12:
        return q
    t = ((a[0] - p[0]) * ey - (a[1] - p[1]) * ex) / den
    return p[0] + t * dx, p[1] + t * dy


def _clip(subject, clipper):
    out = subject
    for (ax, ay), (bx, by) in zip(clipper, clipper[1:] + clipper[:1]):
        inside = lambda p: (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax) >= 0
        src, out = out, []
        for p, q in zip(src, src[1:] + src[:1]):
            if inside(q):
                if not inside(p):
                    out.append(_cross(p, q, (ax, ay), (bx, by)))
                out.append(q)
            elif inside(p):
                out.append(_cross(p, q, (ax, ay), (bx, by)))
        if not out:
            return []
    return out


def bev_iou(a, b):
    if math.hypot(a["x"] - b["x"], a["y"] - b["y"]) > (a["l"] + b["l"]) / 2 + 1:
        return 0.0
    inter = _clip(corners(a), corners(b))
    inter = _area(inter) if len(inter) >= 3 else 0.0
    return inter / (a["l"] * a["w"] + b["l"] * b["w"] - inter)


# ---------------------------------------------------------------- operations

def keeps_points(P, old, new, frac=0.9):
    """A geometric fix must not push the object out of its own box."""
    g = ground_level(P, old)
    if g is not None:  # count only object points, not road returns a sunk box swallowed
        P = P[P[:, 2] > g + 0.2]
    n_old = n_points(P, old)
    return n_old == 0 or n_points(P, new) >= frac * n_old


def _edit(op, code, muc, b, after, note):
    return dict(op=op, code=code, muc=muc, box_id=b["id"], before=dict(b), after=after, note=note)


def op_ghost(P, boxes, cfg):
    out = []
    for b in boxes:
        n = n_points(P, b)
        if n < cfg.get("ghost_min_pts", 5):
            out.append(_edit("ghost", "E6", "chinh", b, None, f"chỉ {n} điểm LiDAR trong hộp, không thấy vật"))
    return out


def op_dup(P, boxes, cfg):
    out, gone = [], set()
    for i, a in enumerate(boxes):
        for b in boxes[i + 1:]:
            if a["id"] in gone or b["id"] in gone:
                continue
            iou = bev_iou(a, b)
            if iou > 0.3:
                weak = a if n_points(P, a) < n_points(P, b) else b
                gone.add(weak["id"])
                out.append(_edit("dup", "E6", "chinh", weak, None, f"hộp trùng, BEV-IoU {iou:.2f} với hộp khác"))
    return out


def op_class(P, boxes, cfg):
    out = []
    for b in boxes:
        new = None
        if b["cls"] == "Car" and b["l"] > 9.0 and b["h"] > 2.8:
            new = "Bus"
        elif b["cls"] == "Car" and b["l"] > 5.6 and b["h"] > 2.2:
            new = "Truck"
        elif b["cls"] == "Cyclist" and b["l"] < 1.0 and b["w"] < 1.0:
            new = "Pedestrian"
        elif b["cls"] == "Pedestrian" and b["l"] > 1.3:
            new = "Cyclist"
        if new:
            muc = "nang" if {b["cls"], new} == {"Cyclist", "Pedestrian"} else "chinh"
            out.append(_edit("class", "E4", muc, b, dict(b, cls=new),
                             f"{b['cls']}→{new}: l={b['l']:.2f} m, h={b['h']:.2f} m"))
    return out


def op_ground(P, boxes, cfg):
    out = []
    thr, rmax = cfg.get("ground_thr", 0.3), cfg.get("ground_rmax", 50)
    for b in boxes:
        if dist(b) > rmax:
            continue
        g = ground_level(P, b)
        if g is None:
            continue
        gap = (b["z"] - b["h"] / 2) - g
        new = dict(b, z=g + b["h"] / 2)
        if abs(gap) > thr and abs(gap) <= cfg.get("ground_max", 1.0) and keeps_points(P, b, new):
            word = "lơ lửng" if gap > 0 else "chìm"
            out.append(_edit("ground", "E2", "chinh", b, new,
                             f"đáy {word} {abs(gap):.2f} m so với mặt đường (view bên)"))
    return out


def op_heading(P, boxes, cfg):
    out = []
    for b in boxes:
        if b["cls"] not in ("Car", "Truck", "Bus"):
            continue
        pts = object_points(P, b)
        if len(pts) < cfg.get("heading_min_pts", 60):
            continue
        axis, ratio = principal_axis(pts)
        if ratio < cfg.get("heading_ratio", 2.5):
            continue
        d = axis_diff(axis, b["yaw"])
        if d > math.radians(cfg.get("heading_deg", 30)):
            # keep the travel direction: choose the axis direction nearest the old yaw
            cand = [axis, axis + math.pi]
            new = min(cand, key=lambda a: yaw_diff(a, b["yaw"])) % TAU
            if not keeps_points(P, b, dict(b, yaw=new)):
                continue
            out.append(_edit("heading", "E1", "chinh", b, dict(b, yaw=new),
                             f"trục cụm điểm lệch {math.degrees(d):.0f}° so với yaw (view trên)"))
    return out


def op_row_flip(P, boxes, cfg):
    out = []
    cars = [b for b in boxes if b["cls"] == "Car"]
    for b in cars:
        par = [o for o in cars if o["id"] != b["id"]
               and math.hypot(o["x"] - b["x"], o["y"] - b["y"]) <= 12
               and axis_diff(o["yaw"], b["yaw"]) < math.radians(20)]
        if len(par) >= 3 and all(yaw_diff(o["yaw"], b["yaw"]) > math.radians(150) for o in par):
            out.append(_edit("row_flip", "E1", "nang", b, dict(b, yaw=(b["yaw"] + math.pi) % TAU),
                             f"ngược đầu so với {len(par)} xe cùng hàng; đối chiếu camera đèn hậu"))
    return out


def op_size(P, boxes, cfg):
    out = []
    tol = cfg.get("size_tol", 0.15)
    for b in boxes:
        lo_hi = SIZES[b["cls"]]
        new = dict(b)
        why = []
        for k, (lo, hi) in zip(("l", "w", "h"), lo_hi):
            if b[k] < lo * (1 - tol):
                new[k] = lo
                why.append(f"{k}={b[k]:.2f}<{lo}")
            elif b[k] > hi * (1 + tol):
                new[k] = hi
                why.append(f"{k}={b[k]:.2f}>{hi}")
        # visible extent larger than the box on a fully seen axis -> grow to the points
        pts = object_points(P, b, margin=0.4)
        if len(pts) >= 30 and b["cls"] in ("Car", "Truck", "Bus"):
            u, v = local_uv(pts, b)
            near = dist(b) <= 30 and "size_tol_near" in cfg  # ĐX-04 (đơn A): ±5 % trong 30 m
            t = cfg["size_tol_near"] if near else tol
            for k, arr in (("l", u), ("w", v)):
                ext = float(arr.max() - arr.min())
                full = ext >= 0.8 * new[k]
                if (full and ext > new[k] * (1 + t) and ext - new[k] >= (0.2 if near else 0)
                        and ext + 0.1 <= SIZES[b["cls"]][0 if k == "l" else 1][1]):
                    why.append(f"{k} điểm {ext:.2f}>{new[k]:.2f}")
                    new[k] = round(ext + 0.1, 3)
        if why:
            new["z"] = (b["z"] - b["h"] / 2) + new["h"] / 2  # keep the bottom where it was
            if not keeps_points(P, b, new):
                continue
            out.append(_edit("size", "E3", "chinh", b, new, "kích thước: " + ", ".join(why)))
    return out


def op_center(P, boxes, cfg):
    out = []
    for b in boxes:
        pts = object_points(P, b, margin=0.5)
        if len(pts) < 20:
            continue
        u, v = local_uv(pts, b)
        du = dv = 0.0
        if u.max() - u.min() >= 0.8 * b["l"]:
            du = (u.max() + u.min()) / 2
        if v.max() - v.min() >= 0.8 * b["w"]:
            dv = (v.max() + v.min()) / 2
        if max(abs(du), abs(dv)) > cfg.get("center_thr", 0.3):
            c, s = math.cos(b["yaw"]), math.sin(b["yaw"])
            new = dict(b, x=b["x"] + c * du - s * dv, y=b["y"] + s * du + c * dv)
            if not keeps_points(P, b, new):
                continue
            out.append(_edit("center", "E7", "chinh", b, new,
                             f"tâm lệch {math.hypot(du, dv):.2f} m so với cụm điểm (view trên)"))
    return out


def _span(b):
    angs = sorted(math.atan2(y, x) for x, y in corners(b))
    if angs[-1] - angs[0] > math.pi:  # wraps around ±pi
        angs = sorted(a % TAU for a in angs)
    return angs[0], angs[-1]


def occlusion_fraction(b, boxes):
    lo, hi = _span(b)
    if hi - lo < 1e-6:
        return 0.0
    cover = []
    for o in boxes:
        if o["id"] == b["id"] or dist(o) >= dist(b) - 1.0:
            continue
        olo, ohi = _span(o)
        for shift in (0, TAU, -TAU):
            a, c = max(lo, olo + shift), min(hi, ohi + shift)
            if c > a:
                cover.append((a, c))
    cover.sort()
    total, cur = 0.0, None
    for a, c in cover:
        if cur is None or a > cur[1]:
            if cur:
                total += cur[1] - cur[0]
            cur = [a, c]
        else:
            cur[1] = max(cur[1], c)
    if cur:
        total += cur[1] - cur[0]
    return total / (hi - lo)


def op_occluded(P, boxes, cfg):
    out = []
    thr = cfg.get("occ_thr", 0.95)
    for b in boxes:
        frac = occlusion_fraction(b, boxes)
        n = n_points(P, b)
        # only switch ON, and only for a box hidden behind nearer boxes with few returns
        want = int(frac >= thr and n < cfg.get("occ_max_pts", 30))
        if want and not int(b["occ"]):
            out.append(_edit("occluded", "E8", "nhe", b, dict(b, occ=want),
                             f"bị che {frac:.0%} góc nhìn, chỉ {n} điểm; occluded 0→1"))
    return out


def op_add(P, boxes, cfg, cands):
    """Add missing objects from low-score PointPillars candidates that real points support."""
    out = []
    rmin, rmax = cfg.get("add_rmin", 0), cfg.get("add_rmax", 50)
    taken = list(boxes) + list(cfg.get("exclude", []))  # verified ghosts must not come back as "missing"
    for c in sorted(cands, key=lambda c: -c["score"]):
        r = dist(c)
        small = c["cls"] in ("Pedestrian", "Cyclist")
        # calibrated on our Day-14 frames: only Pedestrian >= 0.4 raised F1; low-score Car/Cyclist lowered it
        thr = cfg.get("add_thr", {"Pedestrian": 0.4, "Cyclist": 0.5, "Car": 0.5}).get(c["cls"], 1.1)
        if not (rmin < r <= rmax) or c["score"] < thr:
            continue
        if any(bev_iou(c, b) > 0.05 or math.hypot(c["x"] - b["x"], c["y"] - b["y"]) < 1.5 for b in taken):
            continue
        n = n_points(P, c)
        need = 10 if small else 40
        if n < need:
            continue
        pts = object_points(P, c)
        if len(pts) < need // 2 or pts[:, 2].max() - (c["z"] - c["h"] / 2) < 0.8:
            continue
        g = ground_level(P, c)
        new = dict(c)
        if g is not None:
            new["z"] = g + c["h"] / 2
        new["id"] = None
        taken.append(new)
        muc = "nang" if r <= 30 else "chinh"
        out.append(dict(op="add", code="E5", muc=muc, box_id=None, before=None, after=new,
                        note=f"{c['cls']} {n} điểm ở {r:.1f} m chưa có hộp (score PP {c['score']:.2f})"))
    return out


def op_review(P, boxes, cfg):
    """Apply decisions a reviewer verified on the camera image and the LiDAR profile
    (cfg["review"]: {"frame:id": {type: flip|ghost|replace, note, box}}), within cfg["rmax"] m."""
    out = []
    review = cfg.get("review", {})
    for b in boxes:
        d = review.get(f"{b['frame']}:{b['id']}")
        if not d or not (cfg.get("rmin", 0) < dist(b) <= cfg.get("rmax", 50)):
            continue
        if d["type"] == "flip":  # target heading is absolute, so applying the decision twice changes nothing
            if yaw_diff(b["yaw"], d["target_yaw"]) > math.pi / 2:
                out.append(_edit("review", "E1", "nang", b, dict(b, yaw=d["target_yaw"]), f"ngược đầu: {d['note']}"))
        elif d["type"] == "ghost":
            out.append(_edit("review", "E6", "chinh", b, None, f"hộp ma: {d['note']}"))
        elif d["type"] == "replace":
            if b["cls"] == d["box"]["cls"]:
                continue  # already replaced
            new = dict(b, **{k: d["box"][k] for k in ("x", "y", "z", "l", "w", "h", "yaw")}, cls=d["box"]["cls"])
            muc = "nang" if {b["cls"], new["cls"]} == {"Cyclist", "Pedestrian"} else "chinh"
            out.append(_edit("review", d.get("code", "E4"), muc, b, new, f"{b['cls']}→{new['cls']}: {d['note']}"))
    return out


OPS = {"review": op_review, "ghost": op_ghost, "dup": op_dup, "class": op_class, "ground": op_ground,
       "heading": op_heading, "row_flip": op_row_flip, "size": op_size,
       "center": op_center, "occluded": op_occluded}
