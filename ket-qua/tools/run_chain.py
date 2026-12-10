"""Run one round of the Day 24 cuboid chain (author T -> reviewer K1 -> reviewer K2).

Each pass reads the previous snapshot, applies the edit operations its role owns under the
guideline version of that round, writes the next snapshot (same columns as export_snapshot.py)
and, for passes 2 and 3, one audit row per edit. In round 2 every pass ends with the QC gate:
ket-qua/checks.py runs on the boxes before hand-over; fixable flags are fixed, the rest are
logged with a reason in qc_gate_r2.csv.

  python ket-qua/tools/run_chain.py --round 1 --data-vf ../data/Data-VF
  python ket-qua/tools/run_chain.py --round 2 --data-vf ../data/Data-VF
"""

import argparse
import csv
import importlib.util
import json
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chainlib as C  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "ket-qua"
SNAP = OUT / "snapshots"
FIELDS = "frame,id,class,x,y,z,l,w,h,yaw,occluded".split(",")

RULE_ID = {"ghost": "R-LQK-02", "dup": "R-LQK-02", "add": "R-LQK-02", "occluded": "R-LQK-01",
           "heading": "R-LQK-03", "row_flip": "R-LQK-03", "ground": "R-LQK-04",
           "class": "R-LQK-05", "size": "R-LQK-06", "center": "R-LQK-07", "review": "R-LQK-03"}

REVIEW_FILE = ROOT / "local" / "review.json"  # camera + LiDAR check result, keyed "frame:id"
REVIEW = json.loads(REVIEW_FILE.read_text(encoding="utf-8")) if REVIEW_FILE.exists() else {}
GHOSTS = [dict(v["box"], id=-1, frame=k.split(":")[0]) for k, v in REVIEW.items() if v["type"] == "ghost"]

CODE_RULE = {"E1": "R-LQK-03", "E4": "R-LQK-05", "E6": "R-LQK-02"}

# Guideline v0 (round 1): each role owns the checks it has time for in a 15-minute pass.
ROLES_V0 = {
    "T": [("ghost", {}), ("class", {}), ("ground", {"ground_rmax": 30})],
    "K1": [("dup", {}), ("heading", {}), ("size", {}), ("ground", {}), ("add", {"add_rmax": 30})],
    "K2": [("ghost", {}), ("dup", {}), ("review", {"review": REVIEW, "rmax": 20}), ("center", {}),
           ("ground", {}), ("size", {}), ("heading", {}), ("occluded", {}), ("add", {"add_rmin": 30})],
}
# Guideline v1 (round 2) with the approved change requests (see cr_form.csv / guideline_v1.md):
#   ĐX-01 đáy: ngưỡng 0,3 -> 0,2 m, áp cho mọi khoảng cách, tác giả phải kiểm
#   ĐX-02 hướng: tác giả kiểm trục cụm điểm (PCA) trước khi lưu
#   ĐX-04 đơn A: trong 30 m dung sai kích thước 5 % (Car/Truck/Bus) và 10 % (Ped/Cyc)
V1 = {"ground_thr": 0.2}
SIZE_V1 = {"size_tol_near": 0.05}
ROLES_V1 = {
    "T": [("ghost", {}), ("class", {}), ("ground", V1), ("heading", {})],
    "K1": [("dup", {}), ("review", {"review": REVIEW}), ("size", SIZE_V1), ("center", {}), ("ground", V1),
           ("heading", {}), ("add", {})],
    "K2": [("ghost", {}), ("dup", {}), ("review", {"review": REVIEW}), ("center", {}), ("ground", V1),
           ("size", SIZE_V1), ("heading", {}), ("occluded", {}), ("add", {})],
}
GATE_FIX = {  # what the person at the gate does with each flag: camera/LiDAR check first, then the geometric fix
    "E1": [("review", {"review": REVIEW}), ("heading", {})],
    "E2": [("ground", V1)],
    "E3": [("size", SIZE_V1)],
    "E4": [("class", {}), ("review", {"review": REVIEW})],
    "E6": [("dup", {}), ("review", {"review": REVIEW}), ("ghost", {})],
    "E7": [("center", {})],
}


def read_snapshot(path):
    rows = []
    with path.open(newline="", encoding="utf-8-sig") as h:
        for r in csv.DictReader(h):
            b = {k: float(r[k]) for k in ("x", "y", "z", "l", "w", "h", "yaw")}
            b.update(frame=r["frame"], id=int(r["id"]), cls=r["class"], occ=int(r["occluded"]))
            rows.append(b)
    return rows


def write_snapshot(path, boxes):
    rows = sorted((b["frame"], b["id"], b["cls"], *(round(b[k], 4) for k in ("x", "y", "z", "l", "w", "h")),
                   round(b["yaw"] % math.tau, 4), int(b["occ"])) for b in boxes)
    with path.open("w", newline="", encoding="utf-8") as h:
        w = csv.writer(h)
        w.writerow(FIELDS)
        w.writerows(rows)


def load_schedule(path):
    with path.open(newline="", encoding="utf-8-sig") as h:
        return list(csv.DictReader(h))


def load_cands(path):
    doc = json.loads(path.read_text(encoding="utf-8"))
    out = {}
    for f, boxes in doc["frames"].items():
        out[f] = [dict(x=b["x"], y=b["y"], z=b["z"], l=b["length"], w=b["width"], h=b["height"],
                       yaw=float(b["yaw"]) % math.tau, cls=b["label"], score=b["score"], occ=0, frame=f)
                  for b in boxes]
    return out


def load_checks():
    spec = importlib.util.spec_from_file_location("checks_gate", OUT / "checks.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    rules = [(f"R_{n[5:].upper()}", f) for n, f in vars(mod).items() if n.startswith("rule_") and callable(f)]
    return mod, rules


def run_checks(checks, rules, data_vf, frame, boxes):
    """Flags {(box_id, code): [rule labels]} for one frame, same 50 m scope as checks.py."""
    sel = [dict(x=b["x"], y=b["y"], z=b["z"], l=b["l"], w=b["w"], h=b["h"], yaw=b["yaw"], frame=frame,
                id=str(b["id"]), cls=b["cls"], occluded=bool(b["occ"])) for b in boxes if C.dist(b) <= 50]
    ctx = checks.Context(checks.load_points(data_vf, frame), sel)
    flags = {}
    for b in sel:
        for label, rule in rules:
            for code in rule(b, ctx):
                flags.setdefault((int(b["id"]), code), []).append(label)
    return flags


def apply(boxes, edit, next_id):
    if edit["before"] is None:  # add
        nb = dict(edit["after"], id=next_id)
        edit["box_id"] = next_id
        boxes.append(nb)
        return nb
    idx = next(i for i, b in enumerate(boxes) if b["id"] == edit["box_id"])
    if edit["after"] is None:
        boxes.pop(idx)
        return None
    boxes[idx] = dict(edit["after"], id=edit["box_id"], frame=boxes[idx]["frame"])
    return boxes[idx]


GEOMETRY = {"E1", "E2", "E3", "E7", "E8"}


def origin(e, start_src, creator):
    """nguon_loi: geometry errors belong to whoever last shaped the box before this pass,
    ghost/class errors to whoever created the box, a missing object to the author (T)."""
    if e["before"] is None:
        return "T"
    if e["code"] in GEOMETRY:
        return start_src.get(e["box_id"], "PL")
    return creator.get(e["box_id"], "PL")


def run_pass(role, ops, boxes_by_frame, src, creator, data_vf, cands, next_id, gate=None):
    """Apply one role's operations to every frame; returns edits (with frame) and gate log.
    Edits on a box this same pass created are folded into the creation (nolog)."""
    edits, gate_log = [], []
    start_src, born = dict(src), set()
    for frame, boxes in boxes_by_frame.items():
        P = C.load_points(data_vf, frame)
        for name, cfg in ops:
            if name == "add":
                cfg = dict(cfg, exclude=[g for g in GHOSTS if g["frame"] == frame])
                found = C.op_add(P, boxes, cfg, cands.get(frame, []))
            else:
                found = C.OPS[name](P, boxes, cfg)
            for e in found:
                e["frame"] = frame
                e["rule"] = CODE_RULE[e["code"]] if name == "review" else RULE_ID[name]
                e["src"] = origin(e, start_src, creator)
                e["nolog"] = e["box_id"] in born
                nb = apply(boxes, e, next_id[0])
                if e["before"] is None:
                    next_id[0] += 1
                    born.add(nb["id"])
                    creator[nb["id"]] = role
                if nb is not None:
                    src[nb["id"]] = role
                edits.append(e)
        if gate is not None:  # QC gate before hand-over
            checks, rules = gate
            flags = run_checks(checks, rules, data_vf, frame, boxes)
            for (bid, code), labels in sorted(flags.items()):
                b = next((x for x in boxes if x["id"] == bid), None)
                fixed = False
                for name, cfg in (GATE_FIX.get(code, []) if b is not None else []):
                    if fixed:
                        break
                    found = [e for e in C.OPS[name](P, [b] if name != "dup" else boxes, cfg) if e["box_id"] == bid]
                    for e in found[:1]:
                        e.update(frame=frame, rule=CODE_RULE[e["code"]] if name == "review" else RULE_ID[name],
                                 src=origin(e, start_src, creator), gate=True, nolog=bid in born)
                        nb = apply(boxes, e, next_id[0])
                        if nb is not None:
                            src[nb["id"]] = role
                        edits.append(e)
                        fixed = True
                gate_log.append(dict(frame=frame, box_id=bid, ma_loi=code, luat="+".join(sorted(set(labels))),
                                     xu_ly="da_sua" if fixed else "giu_lai",
                                     ly_do="" if fixed else reason(code, b, P, labels)))
    return edits, gate_log


def reason(code, b, P, labels=()):
    if b is None:
        return "hộp đã xóa ở bước khác"
    n = C.n_points(P, b)
    r = C.dist(b)
    if code == "E6":
        return f"đã mở camera/LiDAR: vật thật ({n} điểm, {r:.0f} m, nóc xe sau bụi cây hoặc xe dưới tán cây), giữ hộp"
    if code == "E3":
        return f"kích thước trong khoảng Bảng 4.3 ±15%, cụm điểm che một phần ({n} điểm)"
    if code == "E2":
        if set(labels) == {"R_DAY"}:
            return "chỉ R_DAY cờ (mặt đường p5 thấp hơn mặt đường thật ~0,1 m); R_GROUND_BAND đạt ≤ 0,3 m, giữ"
        return f"view bên: nâng/hạ làm > 10 % điểm vật ra khỏi hộp hoặc lệch > 1 m (gờ, dốc, {r:.0f} m), giữ đáy theo cụm điểm"
    if code == "E1":
        return "đã đối chiếu camera: mặt xe thấy được khớp hướng hộp; cờ do cụm điểm chữ L / xe cùng hàng ngược chiều"
    if code == "E7":
        return "lệch do chỉ thấy một mặt xe, giữ tâm theo kích thước chuẩn"
    if code == "E8":
        return "R-LQK-01 v0 giữ nguyên (ĐX-05 bị từ chối); camera vẫn thấy ≥ 80 % thân vật"
    return "đã xem, không phải lỗi"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--round", type=int, choices=(1, 2), required=True)
    ap.add_argument("--data-vf", type=Path, required=True)
    ap.add_argument("--cands", type=Path, default=ROOT / "local" / "pp_low.json")
    args = ap.parse_args()
    rnd = args.round
    schedule = load_schedule(OUT / ("schedule.csv" if rnd == 1 else "schedule_r2.csv"))
    roles = ROLES_V0 if rnd == 1 else ROLES_V1
    cands = load_cands(args.cands)
    gate = load_checks() if rnd == 2 else None
    audit, gate_rows, stats = [], [], {}
    for row in schedule:
        lat = row["lat"]
        start = SNAP / (f"r0_{lat}.csv" if rnd == 1 else f"r1_{lat}_K2.csv")
        boxes = read_snapshot(start)
        r0 = {b["id"]: b for b in read_snapshot(SNAP / f"r0_{lat}.csv")}
        # nguồn lỗi: hộp còn y nguyên pre-label là PL, hộp đã qua tay ở vòng trước tính như của tác giả
        src = {b["id"]: ("PL" if b["id"] in r0 and all(abs(b[k] - r0[b["id"]][k]) < 1e-3 for k in
                                                       ("x", "y", "z", "l", "w", "h", "yaw"))
                         and b["cls"] == r0[b["id"]]["cls"] else "T") for b in boxes}
        creator = {b["id"]: ("PL" if b["id"] in r0 else "T") for b in boxes}
        next_id = [max([b["id"] for b in boxes] + [0]) + 1]
        by_frame = {f: [b for b in boxes if b["frame"] == f] for f in row["frames"].split()}
        stats[lat] = {"start": len(boxes)}
        for luot, role in ((1, "T"), (2, "K1"), (3, "K2")):
            seen = None
            if gate is not None and luot > 1:  # flags the reviewer sees on the snapshot handed over
                seen = {(f, bid, code) for f, bxs in by_frame.items()
                        for (bid, code) in run_checks(*gate, args.data_vf, f, bxs)}
            edits, glog = run_pass(role, roles[role], by_frame, src, creator, args.data_vf, cands, next_id, gate)
            snap = SNAP / f"r{rnd}_{lat}_{role}.csv"
            write_snapshot(snap, [b for bxs in by_frame.values() for b in bxs])
            stats[lat][role] = {"edits": len(edits), "boxes": sum(map(len, by_frame.values()))}
            for g in glog:
                gate_rows.append(dict(round=rnd, lat=lat, luot=luot, nguoi=row[role], **g))
            if luot == 1:
                continue
            for e in edits:
                if e["nolog"]:
                    continue
                cls = (e["after"] or e["before"])["cls"] if e["before"] is None or e["after"] is None \
                    else e["before"]["cls"]
                rec = {"round": rnd, "lat": lat, "frame": e["frame"], "box_id": e["box_id"], "class": cls,
                       "tac_gia": row["T"], "nguoi_kiem": row[role], "luot": luot, "ma_loi": e["code"],
                       "muc": e["muc"], "da_sua": "co", "nguon_loi": e["src"],
                       "ghi_chu": f"[{e['rule']}] {e['note']}" + (" (cổng QC)" if e.get("gate") else "")}
                if rnd == 2:
                    rec["co_bi_script_co"] = "co" if (e["frame"], e["box_id"], e["code"]) in seen else "khong"
                audit.append(rec)
    cols = "round,lat,frame,box_id,class,tac_gia,nguoi_kiem,luot,ma_loi,muc,da_sua,nguon_loi,ghi_chu".split(",")
    if rnd == 2:
        cols.append("co_bi_script_co")
    with (OUT / f"audit_log_r{rnd}.csv").open("w", newline="", encoding="utf-8") as h:
        w = csv.DictWriter(h, cols)
        w.writeheader()
        w.writerows(audit)
    if rnd == 2:
        with (OUT / "qc_gate_r2.csv").open("w", newline="", encoding="utf-8") as h:
            w = csv.DictWriter(h, "round,lat,luot,nguoi,frame,box_id,ma_loi,luat,xu_ly,ly_do".split(","))
            w.writeheader()
            w.writerows(gate_rows)
    print(json.dumps({"audit_rows": len(audit), "gate_rows": len(gate_rows), "parts": stats}, ensure_ascii=False))


if __name__ == "__main__":
    main()
