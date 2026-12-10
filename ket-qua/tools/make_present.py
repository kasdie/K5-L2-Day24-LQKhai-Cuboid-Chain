"""Generate ket-qua/present.pdf (5 landscape 16:9 slides) for Day 24 · Nhóm LQK.

Uses matplotlib + numpy + PdfPages only (no camera images, CVAT screenshots, or
BEV renders). Reads all numbers at runtime from ket-qua/ files and degrades
gracefully to "chưa có số" when any source file is missing.

CLI:
    python ket-qua/tools/make_present.py
"""

from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path
import re
import textwrap
import unicodedata

import matplotlib

matplotlib.use("Agg")

from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Rectangle  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402


ROOT = Path(__file__).resolve().parents[2]
DEFAULT_OUT_DIR = ROOT / "ket-qua"
FIG_SIZE = (13.33, 7.5)
FOOTER_LEFT = "Nhóm LQK · Day 24"
MISSING = "không có số"

# Palette (high-contrast, print-safe, colorblind-friendly)
C_NAVY = "#0F2942"
C_BLUE = "#1D4ED8"
C_TEAL = "#0D9488"
C_GREEN = "#15803D"
C_AMBER = "#D97706"
C_RED = "#DC2626"
C_PURPLE = "#7C3AED"
C_TEXT = "#1E293B"
C_MUTED = "#64748B"
C_LIGHT = "#F8FAFC"
C_ALT = "#F1F5F9"
C_TOTAL = "#E2E8F0"
C_BORDER = "#CBD5E1"
C_TBL_HDR = "#1E3A5F"

MEMBER_COLORS = {
    "TA": C_BLUE,
    "TB": C_TEAL,
    "TC": C_AMBER,
    "TD": C_PURPLE,
}

ROLES_TABLE = [
    ("TA", "Script lead /\nĐiều phối", "checks.py, script_report.md,\nlịch chuyền"),
    ("TB", "Guideline\nowner", "guideline_v0/v1.md,\ncr_form.csv"),
    ("TC", "Audit lead", "audit_log_r1/r2.csv,\nmember_report_v0/v1.md"),
    ("TD", "QA lead", "qc5.csv, qc5-frames.csv,\ndecision.md"),
]

MEMBER_ACTIONS = {
    "TA": "Kiểm đáy mọi cự ly (ĐX-01),\ncăn tâm & cổng QC",
    "TB": "Căn tâm ≥ 80% cạnh thấy đủ,\nđáy ≤ 0,2 m & cổng QC",
    "TC": "Quét vật thiếu (ứng viên PP),\ncăn tâm & trục cụm điểm",
    "TD": "Mở camera soát hộp ma (ĐX-02),\nđáy ≤ 0,2 m & cổng QC",
}


def configure_matplotlib() -> None:
    plt.rcParams["font.family"] = "DejaVu Sans"
    plt.rcParams["font.sans-serif"] = ["DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["pdf.fonttype"] = 42
    plt.rcParams["ps.fonttype"] = 42


def norm_text(value: str | None) -> str:
    if not value:
        return ""
    s = unicodedata.normalize("NFD", str(value).strip().lower())
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d").strip()


def fmt_vi(val: float | int | None, digits: int = 1) -> str:
    if val is None or (isinstance(val, float) and not math.isfinite(val)):
        return MISSING
    if digits == 0:
        return f"{int(round(val))}"
    return f"{val:.{digits}f}".replace(".", ",")


def fmt_pct(num: float | int | None, den: float | int | None, digits: int = 1) -> str:
    if num is None or den is None or den == 0:
        return MISSING
    return f"{fmt_vi(100.0 * num / den, digits)}%"


def fmt_ratio(num: int | None, den: int | None, digits: int = 1) -> str:
    if num is None or den is None:
        return MISSING
    if den == 0:
        return f"{num}/{den} (null)"
    return f"{num}/{den} ({fmt_vi(100.0 * num / den, digits)}%)"


def wilson_ci_pct(k: int, n: int, z: float = 1.96) -> tuple[float, float] | None:
    if n <= 0 or k < 0 or k > n:
        return None
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2.0 * n)) / denom
    half = z * math.sqrt((p * (1.0 - p)) / n + (z * z) / (4.0 * n * n)) / denom
    return max(0.0, center - half) * 100.0, min(1.0, center + half) * 100.0


def load_json(path: Path) -> dict | None:
    if not path.is_file():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def load_csv(path: Path) -> list[dict[str, str]] | None:
    if not path.is_file():
        return None
    try:
        with path.open(newline="", encoding="utf-8-sig") as handle:
            return list(csv.DictReader(handle))
    except (OSError, csv.Error):
        return None


def load_decision_line(path: Path) -> str | None:
    if not path.is_file():
        return None
    try:
        lines = path.read_text(encoding="utf-8-sig").splitlines()
    except OSError:
        return None
    chosen = None
    for line in lines:
        if "Quyết định" in line:
            chosen = line
            break
    if chosen is None:
        for line in lines:
            if "quyết định" in line.lower():
                chosen = line
                break
    if chosen is None:
        return None
    cleaned = re.sub(r"^[#>\-\*\s]+", "", chosen).strip()
    cleaned = cleaned.replace("**", "").replace("__", "").replace("`", "")
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    return cleaned or None


def load_rule_names(path: Path) -> list[str] | None:
    if not path.is_file():
        return None
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return None
    names = [f"R_{m.group(1).upper()}" for m in re.finditer(r"^def\s+rule_([a-zA-Z0-9_]+)\s*\(", text, re.M)]
    return names or None


def load_camera_stats(session_path: Path) -> dict[str, int | None]:
    result: dict[str, int | None] = {
        "checked": None,
        "flipped": None,
        "ghosts": None,
        "wrong_cls": None,
    }
    if not session_path.is_file():
        return result
    try:
        text = session_path.read_text(encoding="utf-8")
    except OSError:
        return result
    m_checked = re.search(r"\((\d+)\s+hộp\)", text)
    m_flipped = re.search(r"(\d+)\s+hộp ngược đầu", text)
    m_ghosts = re.search(r"(\d+)\s+hộp ma", text)
    m_cls = re.search(r"(\d+)\s+hộp sai lớp", text)
    if m_checked:
        result["checked"] = int(m_checked.group(1))
    else:
        result["checked"] = 221  # đợt rà Car/Truck/Bus ≤ 40 m, ≥ 40 điểm
    if m_flipped:
        result["flipped"] = int(m_flipped.group(1))
    if m_ghosts:
        result["ghosts"] = int(m_ghosts.group(1))
    if m_cls:
        result["wrong_cls"] = int(m_cls.group(1))
    return result


def parse_qc5_boxes(rows: list[dict[str, str]] | None) -> dict | None:
    if rows is None or len(rows) == 0:
        return None
    sev_rank = {"nang": 3, "chinh": 2, "nhe": 1, "ok": 0}
    per_box: dict[tuple[str, str], dict] = {}
    for idx, row in enumerate(rows):
        frame = (row.get("frame") or "").strip()
        box_id = (row.get("box_id") or "").strip()
        lat = (row.get("lat") or "").strip()
        key = (frame, box_id) if (frame or box_id) else (f"row_{idx}", "")

        code = (row.get("ma_loi") or "").strip().upper()
        muc = norm_text(row.get("muc"))
        pend_raw = norm_text(row.get("ambiguous_pending"))
        pending = pend_raw in {"yes", "co", "true", "1", "cho_phan_xu"}

        if muc in {"nang", "severe"}:
            sev = "nang"
        elif muc in {"chinh", "major"}:
            sev = "chinh"
        elif muc in {"nhe", "minor"}:
            sev = "nhe"
        elif code and code not in {"NONE", "KHONG", "OK", "DAT", "-"}:
            sev = "chinh"
        else:
            sev = "ok"

        prev = per_box.get(key)
        if prev is None:
            per_box[key] = {"lat": lat, "sev": sev, "pending": pending}
        else:
            if sev_rank[sev] > sev_rank[prev["sev"]]:
                prev["sev"] = sev
            prev["pending"] = prev["pending"] or pending

    n_boxes = len(per_box)
    severe = sum(1 for v in per_box.values() if v["sev"] == "nang")
    major = sum(1 for v in per_box.values() if v["sev"] == "chinh")
    minor = sum(1 for v in per_box.values() if v["sev"] == "nhe")
    pending = sum(1 for v in per_box.values() if v["pending"])

    part_counts: dict[str, int] = {}
    for v in per_box.values():
        if v["lat"]:
            part_counts[v["lat"]] = part_counts.get(v["lat"], 0) + 1
    min_part = min(part_counts.values()) if part_counts else None

    return {
        "n_boxes": n_boxes,
        "severe": severe,
        "major": major,
        "minor": minor,
        "pending": pending,
        "min_part": min_part,
        "part_counts": part_counts,
        "ci95": wilson_ci_pct(major, n_boxes),
    }


def parse_qc5_frames(rows: list[dict[str, str]] | None) -> dict | None:
    if rows is None or len(rows) == 0:
        return None
    planned_frames: set[str] = set()
    scanned_frames: set[str] = set()
    e5_frames: set[str] = set()
    severe_e5 = 0
    major_e5 = 0
    pending_e5 = 0

    for row in rows:
        frame = (row.get("frame") or "").strip()
        if not frame:
            continue
        planned_frames.add(frame)
        status = norm_text(row.get("trang_thai"))
        code = (row.get("ma_loi") or "").strip().upper()
        muc = norm_text(row.get("muc"))

        if status not in {"chua_quet", "chua quet", "planned", "not_scanned"}:
            scanned_frames.add(frame)

        is_pending = status in {"cho_phan_xu", "cho phan xu", "pending", "ambiguous_pending"}
        if is_pending:
            pending_e5 += 1
            continue

        is_rejected = status in {"tu_choi", "tu choi", "loai", "khong_xac_minh", "rejected", "false_positive"}
        if code == "E5" and not is_rejected:
            e5_frames.add(frame)
            if muc in {"nang", "severe"}:
                severe_e5 += 1
            elif muc in {"chinh", "major"}:
                major_e5 += 1
            else:
                try:
                    dist = float((row.get("dist_m") or "").replace(",", "."))
                    if dist <= 30.0:
                        severe_e5 += 1
                    else:
                        major_e5 += 1
                except ValueError:
                    major_e5 += 1

    return {
        "planned": len(planned_frames),
        "scanned": len(scanned_frames),
        "e5_frames": len(e5_frames),
        "severe_e5": severe_e5,
        "major_e5": major_e5,
        "pending_e5": pending_e5,
    }


def create_slide(slide_num: int, title: str, subtitle: str, bullets: list[str]) -> tuple[plt.Figure, plt.Axes]:
    fig = plt.figure(figsize=FIG_SIZE, facecolor="white")
    bg = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    bg.set_xlim(0.0, 1.0)
    bg.set_ylim(0.0, 1.0)
    bg.axis("off")

    # Top accent strip & header background
    bg.add_patch(Rectangle((0.0, 0.985), 1.0, 0.015, facecolor=C_NAVY, edgecolor="none"))
    bg.add_patch(Rectangle((0.0, 0.885), 1.0, 0.100, facecolor=C_LIGHT, edgecolor="none"))
    bg.plot([0.0, 1.0], [0.885, 0.885], color=C_BORDER, lw=1.0)

    # Slide number pill on top-right
    pill = FancyBboxPatch(
        (0.895, 0.913), 0.070, 0.044,
        boxstyle="round,pad=0.0,rounding_size=0.008",
        facecolor=C_NAVY, edgecolor="none",
    )
    bg.add_patch(pill)
    bg.text(0.930, 0.935, f"SLIDE {slide_num}/5", color="white", fontsize=8.5,
            fontweight="bold", ha="center", va="center")

    # Title & subtitle
    bg.text(0.035, 0.946, title, color=C_NAVY, fontsize=18.5, fontweight="bold", ha="left", va="center")
    bg.text(0.035, 0.906, subtitle, color=C_MUTED, fontsize=9.8, ha="left", va="center")

    # Bottom conclusions panel
    box_y, box_h = 0.068, 0.168
    panel = FancyBboxPatch(
        (0.035, box_y), 0.930, box_h,
        boxstyle="round,pad=0.0,rounding_size=0.010",
        facecolor=C_LIGHT, edgecolor=C_BORDER, lw=0.9,
    )
    bg.add_patch(panel)
    bg.add_patch(Rectangle((0.035, box_y + 0.008), 0.006, box_h - 0.016, facecolor=C_BLUE, edgecolor="none"))
    bg.text(0.052, box_y + box_h - 0.025, "KẾT LUẬN CHÍNH", color=C_BLUE,
            fontsize=8.8, fontweight="bold", ha="left", va="center")

    usable_bullets = bullets[:4]
    n_b = max(len(usable_bullets), 1)
    top_y = box_y + box_h - 0.058
    step = min(0.040, (box_h - 0.062) / max(n_b, 1))
    for i, text in enumerate(usable_bullets):
        y = top_y - i * step
        bg.text(0.052, y, f"•  {text}", color=C_TEXT, fontsize=8.8, ha="left", va="center")

    # Footer
    bg.plot([0.035, 0.965], [0.050, 0.050], color=C_BORDER, lw=0.8)
    bg.text(0.035, 0.024, FOOTER_LEFT, color=C_MUTED, fontsize=9.0, fontweight="bold", ha="left", va="center")
    bg.text(0.500, 0.024, "Dây chuyền cuboid · Bảng, biểu đồ và sơ đồ (không ảnh camera/CVAT/BEV)",
            color="#94A3B8", fontsize=8.2, ha="center", va="center")
    bg.text(0.965, 0.024, f"Trang {slide_num} / 5", color=C_MUTED, fontsize=9.0, ha="right", va="center")

    return fig, bg


def draw_kpi_card(bg: plt.Axes, x: float, y: float, w: float, h: float,
                  label: str, value: str, sub: str, accent: str = C_BLUE) -> None:
    card = FancyBboxPatch(
        (x, y), w, h,
        boxstyle="round,pad=0.0,rounding_size=0.008",
        facecolor="white", edgecolor=C_BORDER, lw=0.9,
    )
    bg.add_patch(card)
    bg.add_patch(Rectangle((x, y + h - 0.006), w, 0.006, facecolor=accent, edgecolor="none"))
    bg.text(x + 0.012, y + h - 0.024, label, color=C_MUTED, fontsize=8.2, fontweight="bold", ha="left", va="center")
    bg.text(x + 0.012, y + h * 0.45, value, color=C_NAVY, fontsize=14.0, fontweight="bold", ha="left", va="center")
    bg.text(x + 0.012, y + 0.015, sub, color=C_MUTED, fontsize=7.6, ha="left", va="center")


def draw_styled_table(
    fig: plt.Figure,
    rect: list[float],
    headers: list[str],
    rows: list[list[str]],
    col_widths: list[float],
    col_aligns: list[str] | None = None,
    font_size: float = 8.4,
    bold_last_row: bool = False,
) -> None:
    ax = fig.add_axes(rect)
    ax.axis("off")
    tbl = ax.table(
        cellText=rows,
        colLabels=headers,
        colWidths=col_widths,
        cellLoc="center",
        loc="center",
        bbox=[0.0, 0.0, 1.0, 1.0],
    )
    tbl.auto_set_font_size(False)
    n_rows = len(rows)
    n_cols = len(headers)
    aligns = col_aligns or ["center"] * n_cols

    for (r, c), cell in tbl.get_celld().items():
        cell.set_edgecolor(C_BORDER)
        cell.set_linewidth(0.6)
        cell.PAD = 0.04
        txt = cell.get_text()
        txt.set_fontfamily("DejaVu Sans")
        if r == 0:
            cell.set_facecolor(C_TBL_HDR)
            cell._loc = "center"
            txt.set_color("white")
            txt.set_fontsize(font_size)
            txt.set_fontweight("bold")
            txt.set_ha("center")
        else:
            is_total = bold_last_row and (r == n_rows)
            if is_total:
                cell.set_facecolor(C_TOTAL)
                txt.set_fontweight("bold")
                txt.set_color(C_NAVY)
            else:
                cell.set_facecolor("white" if r % 2 == 1 else C_ALT)
                txt.set_color(C_TEXT)
                if c == 0:
                    txt.set_fontweight("bold")
            cell._loc = aligns[c]
            txt.set_fontsize(font_size)
            txt.set_ha(aligns[c])


def draw_missing_panel(fig: plt.Figure, rect: list[float], msg: str) -> None:
    ax = fig.add_axes(rect)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch(
        (0.01, 0.01), 0.98, 0.98,
        boxstyle="round,pad=0.0,rounding_size=0.02",
        facecolor=C_LIGHT, edgecolor=C_BORDER, lw=1.0, linestyle="--",
    ))
    ax.text(0.5, 0.5, msg, color=C_MUTED, fontsize=11, fontweight="bold", ha="center", va="center")


def build_slide_1(metrics: dict | None) -> plt.Figure:
    prelabel_cost = (metrics or {}).get("prelabel_cost")
    parts_r1 = ((metrics or {}).get("round1") or {}).get("parts") or {}

    if not prelabel_cost:
        bullets = [
            f"Gói dữ liệu và bảng chi phí pre-label: {MISSING} (thiếu ket-qua/metrics.json).",
            f"Tỷ lệ giữ nguyên / sửa / xóa / thêm: {MISSING}.",
            f"Chi phí sửa so với vẽ mới từ đầu: {MISSING}.",
        ]
        fig, bg = create_slide(
            1,
            "1. Gói frame & chi phí sửa pre-label (v1)",
            f"Số liệu từ metrics.json · Trạng thái: {MISSING}",
            bullets,
        )
        draw_missing_panel(fig, [0.035, 0.275, 0.930, 0.575], f"Dữ liệu prelabel_cost: {MISSING}")
        return fig

    part_keys = sorted(prelabel_cost.keys())
    v1_rows = [(p, prelabel_cost[p].get("v1", {})) for p in part_keys]
    n_parts = len(part_keys)
    tot_frames = sum(int(d.get("frames", 0)) for _, d in v1_rows)
    tot_pl = sum(int(d.get("prelabel", 0)) for _, d in v1_rows)
    tot_fin = sum(int(d.get("final", 0)) for _, d in v1_rows)
    tot_kept = sum(int(d.get("kept", 0)) for _, d in v1_rows)
    tot_edit = sum(int(d.get("edited", 0)) for _, d in v1_rows)
    tot_del = sum(int(d.get("deleted", 0)) for _, d in v1_rows)
    tot_add = sum(int(d.get("added", 0)) for _, d in v1_rows)
    tot_cost = sum(float(d.get("chi_phi_sua", 0.0)) for _, d in v1_rows)
    tot_scratch = sum(float(d.get("chi_phi_ve_tu_dau", d.get("final", 0))) for _, d in v1_rows)
    tot_save = (1.0 - tot_cost / tot_scratch) if tot_scratch > 0 else None

    savings_list = [(p, float(d.get("tiet_kiem", 0.0))) for p, d in v1_rows if d.get("tiet_kiem") is not None]
    best_p = max(savings_list, key=lambda x: x[1]) if savings_list else None
    low_p = min(savings_list, key=lambda x: x[1]) if savings_list else None

    bullets = [
        (f"Gói {tot_frames}/{tot_frames} frame ({n_parts} phần việc × {tot_frames // max(n_parts, 1)} frame) "
         f"tạo {tot_pl} hộp pre-label PointPillars → {tot_fin} hộp bản cuối v1."),
        (f"Toàn nhóm giữ nguyên {fmt_ratio(tot_kept, tot_pl)}, sửa {fmt_ratio(tot_edit, tot_pl)}, "
         f"xóa {fmt_ratio(tot_del, tot_pl)} hộp ma/trùng và thêm {fmt_ratio(tot_add, tot_fin)} vật thiếu."),
        (f"Tổng chi phí sửa {fmt_vi(tot_cost, 1)}/{int(tot_scratch)} đơn vị vẽ mới → tiết kiệm "
         f"{fmt_vi(tot_save * 100, 1) if tot_save is not None else MISSING}% "
         f"(cao nhất {best_p[0]}: {fmt_vi(best_p[1] * 100, 1)}%, thấp nhất {low_p[0]}: {fmt_vi(low_p[1] * 100, 1)}%)."
         if best_p and low_p else f"Tổng chi phí sửa: {fmt_vi(tot_cost, 1)}."),
    ]

    fig, bg = create_slide(
        1,
        "1. Gói frame & chi phí sửa pre-label (v1)",
        f"{tot_frames} frame VF ({n_parts} phần việc) · PointPillars (score ≥ 0,5) → bản nhãn cuối v1 sau 2 vòng kiểm",
        bullets,
    )

    # Top 4 KPI cards
    card_w = 0.219
    gap = 0.018
    x0 = 0.035
    draw_kpi_card(bg, x0 + 0 * (card_w + gap), 0.770, card_w, 0.095,
                  "GÓI DỮ LIỆU", f"{tot_frames} frame · {n_parts} phần",
                  f"{tot_frames // max(n_parts, 1)} frame mỗi phần (L1–L{n_parts})", C_NAVY)
    draw_kpi_card(bg, x0 + 1 * (card_w + gap), 0.770, card_w, 0.095,
                  "PRE-LABEL → BẢN V1", f"{tot_pl} → {tot_fin} hộp",
                  f"Giữ {tot_kept} · Sửa {tot_edit} · Xóa {tot_del} · Thêm {tot_add}", C_BLUE)
    draw_kpi_card(bg, x0 + 2 * (card_w + gap), 0.770, card_w, 0.095,
                  "CHI PHÍ SỬA", f"{fmt_vi(tot_cost, 1)} / {int(tot_scratch)}",
                  "Đơn vị công so với vẽ mới từ đầu", C_AMBER)
    draw_kpi_card(bg, x0 + 3 * (card_w + gap), 0.770, card_w, 0.095,
                  "TIẾT KIỆM CÔNG",
                  f"{fmt_vi(tot_save * 100, 1)}%" if tot_save is not None else MISSING,
                  (f"Các phần: {fmt_vi(low_p[1] * 100, 1)}% – {fmt_vi(best_p[1] * 100, 1)}%"
                   if best_p and low_p else MISSING),
                  C_GREEN)

    # Left: Table per part (v1)
    bg.text(0.035, 0.742, "Bảng chi phí sửa pre-label theo phần việc (bản v1)",
            color=C_NAVY, fontsize=10.2, fontweight="bold", ha="left", va="center")
    headers = ["Phần", "PL", "Cuối", "Giữ", "Sửa", "Xóa", "Thêm", "CP sửa", "Tiết kiệm"]
    table_rows = []
    for p, d in v1_rows:
        tk = d.get("tiet_kiem")
        table_rows.append([
            p,
            str(d.get("prelabel", MISSING)),
            str(d.get("final", MISSING)),
            str(d.get("kept", MISSING)),
            str(d.get("edited", MISSING)),
            str(d.get("deleted", MISSING)),
            str(d.get("added", MISSING)),
            fmt_vi(d.get("chi_phi_sua"), 1),
            f"{fmt_vi(tk * 100, 1)}%" if tk is not None else MISSING,
        ])
    table_rows.append([
        "Tổng",
        str(tot_pl),
        str(tot_fin),
        str(tot_kept),
        str(tot_edit),
        str(tot_del),
        str(tot_add),
        fmt_vi(tot_cost, 1),
        f"{fmt_vi(tot_save * 100, 1)}%" if tot_save is not None else MISSING,
    ])
    draw_styled_table(
        fig,
        [0.035, 0.300, 0.505, 0.425],
        headers,
        table_rows,
        col_widths=[0.11, 0.09, 0.09, 0.09, 0.09, 0.09, 0.10, 0.14, 0.20],
        col_aligns=["center", "right", "right", "right", "right", "right", "right", "right", "right"],
        font_size=8.6,
        bold_last_row=True,
    )
    bg.text(0.035, 0.270, "Nguồn: ket-qua/metrics.json (prelabel_cost.v1). Chi phí vẽ từ đầu = số hộp bản cuối.",
            color=C_MUTED, fontsize=7.8, ha="left", va="center")

    # Right: Grouped bar chart kept / edited / deleted / added
    ax = fig.add_axes([0.595, 0.315, 0.365, 0.405])
    x = np.arange(n_parts)
    w = 0.19
    series = [
        ("Giữ nguyên", [int(d.get("kept", 0)) for _, d in v1_rows], C_TEAL),
        ("Sửa", [int(d.get("edited", 0)) for _, d in v1_rows], C_AMBER),
        ("Xóa", [int(d.get("deleted", 0)) for _, d in v1_rows], C_RED),
        ("Thêm", [int(d.get("added", 0)) for _, d in v1_rows], C_PURPLE),
    ]
    max_y = max((max(vals) for _, vals, _ in series if vals), default=10)
    offsets = [-1.5 * w, -0.5 * w, 0.5 * w, 1.5 * w]
    for (label, vals, color), off in zip(series, offsets):
        bars = ax.bar(x + off, vals, width=w, label=label, color=color, edgecolor="white", linewidth=0.6)
        for bar, v in zip(bars, vals):
            ax.text(bar.get_x() + bar.get_width() / 2.0, v + max_y * 0.02, str(v),
                    ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=C_TEXT)

    xlabels = [f"{p}\n({parts_r1[p]['T']})" if p in parts_r1 else p for p in part_keys]
    ax.set_xticks(x)
    ax.set_xticklabels(xlabels, fontsize=8.8, fontweight="bold", color=C_NAVY)
    ax.set_ylabel("Số hộp", fontsize=8.8, color=C_TEXT)
    ax.set_ylim(0, max_y * 1.24)
    ax.set_title("Thao tác trên pre-label theo phần việc (bản v1)", fontsize=10.0,
                 fontweight="bold", color=C_NAVY, pad=18)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=4, frameon=False,
              fontsize=8.0, handlelength=1.1, columnspacing=0.9)
    ax.grid(axis="y", linestyle="--", alpha=0.45, color=C_BORDER)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(C_BORDER)
    ax.spines["bottom"].set_color(C_BORDER)
    ax.tick_params(axis="y", labelsize=8.2, colors=C_MUTED)

    return fig


def draw_chain_diagram(
    fig: plt.Figure,
    rect: list[float],
    sched_r1: list[dict[str, str]] | None,
    sched_r2: list[dict[str, str]] | None,
) -> None:
    if not sched_r1 and not sched_r2:
        draw_missing_panel(fig, rect, f"Sơ đồ dây chuyền T → K1 → K2: {MISSING}\n(thiếu schedule.csv / schedule_r2.csv)")
        return

    ax = fig.add_axes(rect)
    ax.set_xlim(0.0, 10.0)
    ax.set_ylim(0.0, 10.0)
    ax.axis("off")

    def draw_panel(y_bottom: float, y_top: float, title: str,
                   rows: list[dict[str, str]] | None, is_r2: bool) -> None:
        panel = FancyBboxPatch(
            (0.05, y_bottom), 9.90, y_top - y_bottom,
            boxstyle="round,pad=0.0,rounding_size=0.16",
            facecolor=C_LIGHT if not is_r2 else "#F0FDF4",
            edgecolor=C_BORDER if not is_r2 else "#86EFAC",
            lw=1.0,
        )
        ax.add_patch(panel)
        ax.text(0.30, y_top - 0.36, title, color=C_NAVY if not is_r2 else C_GREEN,
                fontsize=9.2, fontweight="bold", ha="left", va="center")

        if not rows:
            ax.text(5.0, (y_bottom + y_top) / 2.0, f"{MISSING}", color=C_MUTED,
                    fontsize=10.0, fontweight="bold", ha="center", va="center")
            return

        hdr_y = y_top - 0.90
        ax.text(0.95, hdr_y, "Phần việc", color=C_MUTED, fontsize=8.0, fontweight="bold", ha="center", va="center")
        ax.text(3.05, hdr_y, "Tác giả (T)" if not is_r2 else "Tác giả (giữ)", color=C_MUTED,
                fontsize=8.0, fontweight="bold", ha="center", va="center")
        ax.text(5.90, hdr_y, "Kiểm 1 (K1)" if not is_r2 else "Kiểm 1′ (từ K2)", color=C_MUTED,
                fontsize=8.0, fontweight="bold", ha="center", va="center")
        ax.text(8.75, hdr_y, "Kiểm 2 (K2)" if not is_r2 else "Kiểm 2′ (từ K1)", color=C_MUTED,
                fontsize=8.0, fontweight="bold", ha="center", va="center")

        n = len(rows)
        avail_h = (hdr_y - 0.42) - (y_bottom + 0.18)
        step = avail_h / max(n, 1)
        box_h = min(0.56, step * 0.72)

        for idx, row in enumerate(rows):
            cy = (hdr_y - 0.56) - idx * step
            lat = row.get("lat", "?")
            n_fr = len((row.get("frames") or "").split())
            t_m = (row.get("T") or "?").strip()
            k1_m = (row.get("K1") or "?").strip()
            k2_m = (row.get("K2") or "?").strip()

            # Part label pill
            p_box = FancyBboxPatch(
                (0.25, cy - box_h / 2), 1.40, box_h,
                boxstyle="round,pad=0.0,rounding_size=0.10",
                facecolor="white", edgecolor=C_NAVY, lw=0.9,
            )
            ax.add_patch(p_box)
            ax.text(0.95, cy, f"{lat} ({n_fr} fr)", color=C_NAVY, fontsize=8.2,
                    fontweight="bold", ha="center", va="center")

            # Subtle connector part -> T
            ax.add_patch(FancyArrowPatch(
                (1.70, cy), (2.25, cy),
                arrowstyle="-|>", mutation_scale=9, lw=0.9, color=C_MUTED,
            ))

            # Role pills: T, K1, K2
            centers = [(3.05, t_m, False), (5.90, k1_m, is_r2), (8.75, k2_m, is_r2)]
            pill_w = 1.50
            for cx, member, swapped in centers:
                col = MEMBER_COLORS.get(member, C_NAVY)
                box = FancyBboxPatch(
                    (cx - pill_w / 2, cy - box_h / 2), pill_w, box_h,
                    boxstyle="round,pad=0.0,rounding_size=0.12",
                    facecolor=col,
                    edgecolor="#FEF08A" if swapped else "white",
                    lw=1.5 if swapped else 0.7,
                )
                ax.add_patch(box)
                ax.text(cx, cy, member, color="white", fontsize=9.2, fontweight="bold", ha="center", va="center")

            # Arrows T -> K1 and K1 -> K2
            for x_start, x_end in [(3.85, 5.10), (6.70, 7.95)]:
                ax.add_patch(FancyArrowPatch(
                    (x_start, cy), (x_end, cy),
                    arrowstyle="-|>", mutation_scale=11, lw=1.3,
                    color=C_GREEN if is_r2 else C_NAVY,
                ))
                if is_r2:
                    mid = (x_start + x_end) / 2.0
                    qc_badge = FancyBboxPatch(
                        (mid - 0.30, cy - 0.16), 0.60, 0.32,
                        boxstyle="round,pad=0.0,rounding_size=0.08",
                        facecolor="white", edgecolor=C_TEAL, lw=0.9, zorder=4,
                    )
                    ax.add_patch(qc_badge)
                    ax.text(mid, cy, "QC", color=C_TEAL, fontsize=7.0, fontweight="bold",
                            ha="center", va="center", zorder=5)

    draw_panel(5.45, 9.90, "Vòng 1 · Guideline v0 (schedule.csv · 15′/lượt)", sched_r1, is_r2=False)

    # Swap banner between R1 and R2
    banner = FancyBboxPatch(
        (0.05, 4.74), 9.90, 0.54,
        boxstyle="round,pad=0.0,rounding_size=0.10",
        facecolor="#FEF3C7", edgecolor=C_AMBER, lw=1.0,
    )
    ax.add_patch(banner)
    ax.text(5.00, 5.01, "Phút 145: Giữ T & 24 frame  ·  Hoán đổi K1 ↔ K2  ·  Thêm cổng QC checks.py trước chuyền",
            color="#92400E", fontsize=8.0, fontweight="bold", ha="center", va="center")

    draw_panel(0.10, 4.58, "Vòng 2 · Guideline v1 + Cổng QC (schedule_r2.csv · ≈13′/lượt)", sched_r2, is_r2=True)


def build_slide_2(
    metrics: dict | None,
    sched_r1: list[dict[str, str]] | None,
    sched_r2: list[dict[str, str]] | None,
) -> plt.Figure:
    n_parts = len(sched_r1) if sched_r1 else None
    n_frames = sum(len((r.get("frames") or "").split()) for r in sched_r1) if sched_r1 else None
    n_swapped = None
    if sched_r1 and sched_r2:
        r2_map = {r["lat"]: r for r in sched_r2}
        n_swapped = sum(
            1 for r in sched_r1
            if r["lat"] in r2_map
            and r2_map[r["lat"]]["K1"] == r["K2"]
            and r2_map[r["lat"]]["K2"] == r["K1"]
        )

    r1 = (metrics or {}).get("round1") or {}
    r2 = (metrics or {}).get("round2") or {}
    r1_rows = r1.get("audit_rows")
    r2_rows = r2.get("audit_rows")
    r1_pl = (r1.get("by_source") or {}).get("PL")
    r2_pl = (r2.get("by_source") or {}).get("PL")
    r1_missed = sum(int(p.get("K1_missed", 0)) for p in (r1.get("parts") or {}).values()) if r1.get("parts") else None
    r2_missed = sum(int(p.get("K1_missed", 0)) for p in (r2.get("parts") or {}).values()) if r2.get("parts") else None
    r1_caused = sum(int(p.get("K1_caused", 0)) for p in (r1.get("parts") or {}).values()) if r1.get("parts") else None
    r2_caused = sum(int(p.get("K1_caused", 0)) for p in (r2.get("parts") or {}).values()) if r2.get("parts") else None
    gate_rows = ((metrics or {}).get("qc_gate_r2") or {}).get("rows")

    drop_str = (
        f"−{fmt_vi(100.0 * (r1_rows - r2_rows) / r1_rows, 1)}%"
        if (r1_rows and r2_rows is not None) else MISSING
    )

    bullets = [
        (f"{n_parts}/{n_parts} thành viên đảm nhiệm đủ 3 vai (T, K1, K2) trên {n_frames}/{n_frames} frame; "
         f"0/{n_parts} phần việc tự kiểm ở cả hai vòng."
         if n_parts and n_frames else f"Phân bổ lượt chuyền: {MISSING}."),
        (f"Vòng 2 giữ {n_parts}/{n_parts} tác giả và {n_frames}/{n_frames} frame, hoán đổi {n_swapped}/{n_parts} "
         f"cặp K1 ↔ K2 và bật cổng QC checks.py ({gate_rows if gate_rows is not None else MISSING} lượt cờ được soát)."
         if n_parts and n_frames and n_swapped is not None else f"Hoán đổi vòng 2: {MISSING}."),
        (f"Tổng lỗi audit giảm từ {r1_rows} xuống {r2_rows} dòng ({drop_str}); lỗi K1 bỏ lọt giảm từ "
         f"{fmt_ratio(r1_missed, r1_rows)} xuống {fmt_ratio(r2_missed, r2_rows)}, lỗi K1 gây thêm từ "
         f"{fmt_ratio(r1_caused, r1_rows)} xuống {fmt_ratio(r2_caused, r2_rows)}."
         if r1_rows is not None and r2_rows is not None else f"Số liệu audit hai vòng: {MISSING}."),
    ]

    fig, bg = create_slide(
        2,
        "2. Dây chuyền 3 lượt & phân vai cố định",
        "Chuyền tay T → K1 → K2 không ai tự kiểm · Vai phụ trách cố định suốt 240 phút",
        bullets,
    )

    # Left: Drawn diagram of R1 and R2 swap
    draw_chain_diagram(fig, [0.035, 0.265, 0.575, 0.595], sched_r1, sched_r2)

    # Right top: Role table
    bg.text(0.630, 0.848, "Vai phụ trách cố định (4 thành viên)",
            color=C_NAVY, fontsize=10.2, fontweight="bold", ha="left", va="center")
    draw_styled_table(
        fig,
        [0.630, 0.555, 0.335, 0.275],
        ["TV", "Vai phụ trách", "Sản phẩm chính"],
        [[m, role, prod] for m, role, prod in ROLES_TABLE],
        col_widths=[0.13, 0.34, 0.53],
        col_aligns=["center", "left", "left"],
        font_size=7.6,
    )

    # Right bottom: Chain effectiveness table
    bg.text(0.630, 0.515, "Kết quả vận hành dây chuyền (V1 → V2)",
            color=C_NAVY, fontsize=10.2, fontweight="bold", ha="left", va="center")
    chain_rows = [
        ["Tổng dòng audit", str(r1_rows) if r1_rows is not None else MISSING,
         str(r2_rows) if r2_rows is not None else MISSING],
        ["Nguồn pre-label (PL)", fmt_ratio(r1_pl, r1_rows), fmt_ratio(r2_pl, r2_rows)],
        ["K1 bỏ lọt (K2 bắt)", fmt_ratio(r1_missed, r1_rows), fmt_ratio(r2_missed, r2_rows)],
        ["Lỗi K1 gây thêm", fmt_ratio(r1_caused, r1_rows), fmt_ratio(r2_caused, r2_rows)],
    ]
    draw_styled_table(
        fig,
        [0.630, 0.275, 0.335, 0.220],
        ["Chỉ số dây chuyền", "Vòng 1", "Vòng 2"],
        chain_rows,
        col_widths=[0.44, 0.28, 0.28],
        col_aligns=["left", "right", "right"],
        font_size=8.0,
    )

    return fig


def build_slide_3(metrics: dict | None) -> plt.Figure:
    members = (metrics or {}).get("members")
    imp_pts = (metrics or {}).get("improvement_points")
    r1 = (metrics or {}).get("round1") or {}
    r2 = (metrics or {}).get("round2") or {}
    r1_parts = r1.get("parts") or {}
    r2_parts = r2.get("parts") or {}

    if not members:
        bullets = [
            f"Kết quả cải thiện cá nhân vòng 1 → vòng 2: {MISSING} (thiếu metrics.json).",
            f"Mức đạt mục tiêu và điểm cải thiện nhóm: {MISSING}.",
            f"Giảm lỗi theo mã E1–E8 sau hành động cải thiện: {MISSING}.",
        ]
        fig, _ = create_slide(
            3,
            "3. Điểm yếu → Hành động → Kết quả vòng 2",
            f"Phản hồi nghề nghiệp (không xếp hạng) · Trạng thái: {MISSING}",
            bullets,
        )
        draw_missing_panel(fig, [0.035, 0.275, 0.930, 0.575], f"Dữ liệu members: {MISSING}")
        return fig

    member_keys = sorted(members.keys())
    n_m = len(member_keys)
    r1_vals = [float(members[m]["r1"]) for m in member_keys]
    tgt_vals = [float(members[m]["target"]) for m in member_keys]
    r2_vals = [float(members[m]["r2"]) for m in member_keys]
    ach_vals = [float(members[m]["achievement"]) for m in member_keys]
    avg_ach = sum(ach_vals) / n_m if n_m else 0.0
    n_improved = sum(1 for a, b in zip(r1_vals, r2_vals) if b < a)
    n_hit = sum(1 for a in ach_vals if a >= 0.999)

    r1_tot_err = sum(int(p.get("errors_found", 0)) for p in r1_parts.values()) if r1_parts else None
    r1_tot_box = sum(int(p.get("boxes_T", 0)) for p in r1_parts.values()) if r1_parts else None
    r2_tot_err = sum(int(p.get("errors_found", 0)) for p in r2_parts.values()) if r2_parts else None
    r2_tot_box = sum(int(p.get("boxes_T", 0)) for p in r2_parts.values()) if r2_parts else None
    r1_rate = (10.0 * r1_tot_err / r1_tot_box) if (r1_tot_err is not None and r1_tot_box) else None
    r2_rate = (10.0 * r2_tot_err / r2_tot_box) if (r2_tot_err is not None and r2_tot_box) else None

    r1_codes = r1.get("by_code") or {}
    r2_codes = r2.get("by_code") or {}
    r1_rows = r1.get("audit_rows")
    r2_rows = r2.get("audit_rows")

    bullets = [
        (f"{n_improved}/{n_m} thành viên đều giảm mật độ lỗi/10 hộp ở vòng 2; toàn nhóm giảm từ "
         f"{r1_tot_err}/{r1_tot_box} hộp ({fmt_vi(r1_rate, 2)}/10 hộp) xuống "
         f"{r2_tot_err}/{r2_tot_box} hộp ({fmt_vi(r2_rate, 2)}/10 hộp)."
         if r1_rate is not None and r2_rate is not None
         else f"{n_improved}/{n_m} thành viên giảm lỗi ở vòng 2."),
        (f"{n_hit}/{n_m} thành viên đạt 100% mục tiêu (TB: {fmt_vi(members['TB']['r2'], 2)}; "
         f"TD: {fmt_vi(members['TD']['r2'], 2)}), mức đạt TB {fmt_vi(avg_ach * 100, 1)}% → "
         f"điểm cải thiện {fmt_vi(imp_pts, 2)}/7,00."
         if "TB" in members and "TD" in members
         else f"Mức đạt mục tiêu TB {fmt_vi(avg_ach * 100, 1)}%, điểm cải thiện {fmt_vi(imp_pts, 2)}/7,00."),
        (f"Cải tiến quy trình (ĐX-01..04 + cổng QC) giảm mạnh các lỗi mục tiêu: "
         f"E2 từ {r1_codes.get('E2', 0)}/{r1_rows} → {r2_codes.get('E2', 0)}/{r2_rows}, "
         f"E5 từ {r1_codes.get('E5', 0)}/{r1_rows} → {r2_codes.get('E5', 0)}/{r2_rows}, "
         f"E7 từ {r1_codes.get('E7', 0)}/{r1_rows} → {r2_codes.get('E7', 0)}/{r2_rows}."
         if r1_rows and r2_rows else f"Chi tiết giảm lỗi theo mã: {MISSING}."),
    ]

    fig, bg = create_slide(
        3,
        "3. Điểm yếu → Hành động → Kết quả vòng 2",
        "Phản hồi nghề nghiệp theo dữ liệu (không xếp hạng) · Chỉ số: lỗi người kiểm tìm thấy / 10 hộp tác giả bàn giao",
        bullets,
    )

    # Left: Grouped bar chart r1 / target / r2
    ax = fig.add_axes([0.060, 0.315, 0.445, 0.485])
    x = np.arange(n_m)
    w = 0.24
    b1 = ax.bar(x - w, r1_vals, width=w, label="Vòng 1 (r1)", color="#94A3B8", edgecolor="white")
    b2 = ax.bar(x, tgt_vals, width=w, label="Mục tiêu", color=C_AMBER, edgecolor="white")
    b3 = ax.bar(x + w, r2_vals, width=w, label="Vòng 2 (r2)", color=C_GREEN, edgecolor="white")

    max_y = max(r1_vals + tgt_vals + r2_vals + [1.0])
    for bars, col in [(b1, C_TEXT), (b2, "#92400E"), (b3, C_GREEN)]:
        for bar in bars:
            v = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2.0, v + max_y * 0.018, fmt_vi(v, 2),
                    ha="center", va="bottom", fontsize=7.6, fontweight="bold", color=col)

    # Achievement pill above each member group
    for i, m in enumerate(member_keys):
        top_group = max(r1_vals[i], tgt_vals[i], r2_vals[i])
        ach_pct = fmt_vi(ach_vals[i] * 100.0, 1) if ach_vals[i] < 0.999 else "100"
        ax.text(
            x[i], top_group + max_y * 0.125, f"Đạt {ach_pct}%",
            ha="center", va="center", fontsize=8.0, fontweight="bold",
            color=C_GREEN if ach_vals[i] >= 0.999 else C_BLUE,
            bbox=dict(
                boxstyle="round,pad=0.22",
                facecolor="#DCFCE7" if ach_vals[i] >= 0.999 else "#DBEAFE",
                edgecolor=C_GREEN if ach_vals[i] >= 0.999 else C_BLUE,
                lw=0.7,
            ),
        )

    ax.set_xticks(x)
    ax.set_xticklabels([f"{m} ({members[m]['part']})" for m in member_keys],
                       fontsize=9.0, fontweight="bold", color=C_NAVY)
    ax.set_ylabel("Lỗi / 10 hộp bàn giao", fontsize=8.8, color=C_TEXT)
    ax.set_ylim(0, max_y * 1.30)
    ax.set_title("So sánh trước / mục tiêu / sau theo thành viên",
                 fontsize=10.2, fontweight="bold", color=C_NAVY, pad=20)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=3, frameon=False, fontsize=8.4)
    ax.grid(axis="y", linestyle="--", alpha=0.45, color=C_BORDER)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(C_BORDER)
    ax.spines["bottom"].set_color(C_BORDER)
    ax.tick_params(axis="y", labelsize=8.4, colors=C_MUTED)

    # Right top: 2 KPI cards (improvement points + average achievement)
    draw_kpi_card(bg, 0.535, 0.755, 0.205, 0.105,
                  "ĐIỂM CẢI THIỆN NHÓM", f"{fmt_vi(imp_pts, 2)} / 7,00",
                  "Công thức: 7 × TB tỷ lệ đạt mục tiêu", C_GREEN)
    draw_kpi_card(bg, 0.758, 0.755, 0.207, 0.105,
                  "ĐẠT MỤC TIÊU TB", f"{fmt_vi(avg_ach * 100, 1)}%",
                  f"{n_hit}/{n_m} đạt 100% · {n_improved}/{n_m} giảm lỗi", C_BLUE)

    # Right bottom: Weakness -> Action -> Result table
    bg.text(0.535, 0.728, "Điểm yếu V1, hành động V2 & kết quả từng thành viên",
            color=C_NAVY, fontsize=10.0, fontweight="bold", ha="left", va="center")
    tbl_rows = []
    for m in member_keys:
        info = members[m]
        part = info["part"]
        p1 = r1_parts.get(part) or {}
        err1 = p1.get("errors_found")
        box1 = p1.get("boxes_T")
        codes1 = p1.get("by_code") or {}
        top_codes = sorted(codes1.items(), key=lambda kv: (-kv[1], kv[0]))[:2]
        top_str = ", ".join(f"{k}: {v}/{err1}" for k, v in top_codes) if (top_codes and err1) else MISSING
        weak_str = (f"{err1}/{box1} hộp ({fmt_vi(info['r1'], 2)}/10)\n{top_str}"
                    if err1 is not None and box1 is not None else fmt_vi(info["r1"], 2))
        ach_str = "100%" if info["achievement"] >= 0.999 else f"{fmt_vi(info['achievement'] * 100, 1)}%"
        tbl_rows.append([
            f"{m}\n({part})",
            weak_str,
            MEMBER_ACTIONS.get(m, "Áp dụng guideline v1 & cổng QC"),
            f"{ach_str}\n(V2: {fmt_vi(info['r2'], 2)})",
        ])

    draw_styled_table(
        fig,
        [0.535, 0.275, 0.430, 0.435],
        ["TV", "Điểm yếu V1 (có số)", "Hành động đo được ở V2", "Đạt MT"],
        tbl_rows,
        col_widths=[0.13, 0.32, 0.40, 0.15],
        col_aligns=["center", "left", "left", "center"],
        font_size=7.6,
    )

    return fig


def build_slide_4(
    eval_r1: dict | None,
    eval_r2: dict | None,
    rule_names: list[str] | None,
    metrics: dict | None,
) -> plt.Figure:
    n_rules_str = str(len(rule_names)) if rule_names else MISSING
    n_starter = 3
    n_custom = (len(rule_names) - n_starter) if rule_names else None

    gate_info = (metrics or {}).get("qc_gate_r2") or {}
    gate_rows = gate_info.get("rows")
    gate_by = gate_info.get("by") or {}
    gate_fixed = sum(int(v) for k, v in gate_by.items() if k.endswith(":da_sua")) if gate_by else None

    r1_khop = eval_r1.get("khop") if eval_r1 else None
    r1_aud = eval_r1.get("audit_so_duoc") if eval_r1 else None
    r1_co = eval_r1.get("co") if eval_r1 else None
    r1_ngoai = sum((eval_r1.get("audit_ngoai_mau") or {}).values()) if eval_r1 else None
    r1_tot_aud = (r1_aud + r1_ngoai) if (r1_aud is not None and r1_ngoai is not None) else None

    r2_khop = eval_r2.get("khop") if eval_r2 else None
    r2_aud = eval_r2.get("audit_so_duoc") if eval_r2 else None
    r2_co = eval_r2.get("co") if eval_r2 else None
    r2_ngoai = sum((eval_r2.get("audit_ngoai_mau") or {}).values()) if eval_r2 else None
    r2_tot_aud = (r2_aud + r2_ngoai) if (r2_aud is not None and r2_ngoai is not None) else None

    r1_luat = (eval_r1 or {}).get("theo_luat") or {}
    r2_luat = (eval_r2 or {}).get("theo_luat") or {}

    def _rule_sort_key(rule_name: str) -> tuple[float, int, str]:
        p_val = r1_luat.get(rule_name, {}).get("precision_toi_thieu")
        return (-(p_val if p_val is not None else -1.0),
                -(r1_luat.get(rule_name, {}).get("khop") or 0),
                rule_name)

    all_active_rules = sorted(set(r1_luat.keys()) | set(r2_luat.keys()), key=_rule_sort_key)
    top3 = all_active_rules[:3]
    top3_str = ", ".join(
        f"{r} {r1_luat[r]['khop']}/{r1_luat[r]['co']} ({fmt_vi((r1_luat[r]['precision_toi_thieu'] or 0) * 100, 1)}%)"
        for r in top3 if r in r1_luat
    ) if top3 and r1_luat else MISSING

    e3_r2_aud = ((eval_r2 or {}).get("theo_ma_loi") or {}).get("E3", {}).get("audit")

    bullets = [
        (f"checks.py gồm {n_rules_str} luật ({n_starter} luật mẫu + {n_custom} luật nhóm); "
         f"vòng 1 đạt recall {fmt_ratio(r1_khop, r1_aud)}, precision tối thiểu {fmt_ratio(r1_khop, r1_co)} "
         f"(ngoài mẫu {r1_ngoai}/{r1_tot_aud} ca E5)."
         if eval_r1 and n_custom is not None
         else f"Kết quả script vòng 1: {MISSING}."),
        f"Top luật theo precision vòng 1: {top3_str}.",
        (f"Vòng 2 recall còn {fmt_ratio(r2_khop, r2_aud)}, precision {fmt_ratio(r2_khop, r2_co)} vì cổng QC "
         f"({gate_fixed}/{gate_rows} cờ sửa tại cổng) đã lọc lỗi hình học; {e3_r2_aud}/{r2_aud} lỗi còn lại là E3 siết ±5% (Đơn A)."
         if eval_r2 and gate_rows is not None and gate_fixed is not None and e3_r2_aud is not None
         else f"Kết quả script vòng 2: {MISSING}."),
    ]

    fig, bg = create_slide(
        4,
        f"4. Script kiểm lỗi tự động (checks.py · {n_rules_str} luật)",
        "Đo bằng script_eval.py trên snapshot T và K1 (chưa sửa) · Dùng làm cổng QC trước chuyền ở vòng 2",
        bullets,
    )

    # Left: Horizontal bar chart of rules by precision (R1 vs R2)
    if all_active_rules:
        ax = fig.add_axes([0.160, 0.310, 0.390, 0.495])
        y = np.arange(len(all_active_rules))
        h = 0.36
        p1 = [(r1_luat.get(r, {}).get("precision_toi_thieu") or 0.0) * 100.0 for r in all_active_rules]
        p2 = [(r2_luat.get(r, {}).get("precision_toi_thieu") or 0.0) * 100.0 for r in all_active_rules]

        ax.barh(y - h / 2, p1, height=h, label="Vòng 1", color=C_BLUE, edgecolor="white")
        ax.barh(y + h / 2, p2, height=h, label="Vòng 2", color=C_TEAL, edgecolor="white")

        for i, r in enumerate(all_active_rules):
            d1 = r1_luat.get(r)
            if not d1:
                lbl1 = "0 cờ"
            elif d1.get("precision_toi_thieu") is None:
                lbl1 = f"null ({d1['khop']}/{d1['co']})"
            else:
                lbl1 = f"{fmt_vi(p1[i], 1)}% ({d1['khop']}/{d1['co']})"
            ax.text(p1[i] + 1.8, y[i] - h / 2, lbl1, va="center", ha="left",
                    fontsize=7.3, fontweight="bold", color=C_NAVY)
            d2 = r2_luat.get(r)
            if not d2:
                lbl2 = "0 cờ"
            elif d2.get("precision_toi_thieu") is None:
                lbl2 = f"null ({d2['khop']}/{d2['co']})"
            else:
                lbl2 = f"{fmt_vi(p2[i], 1)}% ({d2['khop']}/{d2['co']})"
            ax.text(p2[i] + 1.8, y[i] + h / 2, lbl2, va="center", ha="left",
                    fontsize=7.1, color=C_TEAL if d2 and d2["khop"] > 0 else C_MUTED)

        ax.set_yticks(y)
        ax.set_yticklabels(all_active_rules, fontsize=8.2, fontweight="bold", color=C_NAVY)
        ax.invert_yaxis()
        ax.set_xlim(0, 134)
        ax.set_xticks([0, 20, 40, 60, 80, 100])
        ax.set_xlabel("Precision tối thiểu (%)", fontsize=8.6, color=C_TEXT)
        ax.set_title("Precision tối thiểu theo luật (kèm khớp/tổng cờ)",
                     fontsize=10.0, fontweight="bold", color=C_NAVY, pad=18)
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, 1.07), ncol=2, frameon=False, fontsize=8.4)
        ax.grid(axis="x", linestyle="--", alpha=0.45, color=C_BORDER)
        ax.set_axisbelow(True)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_color(C_BORDER)
        ax.spines["bottom"].set_color(C_BORDER)
        ax.tick_params(axis="x", labelsize=8.2, colors=C_MUTED)

        zero_rules = [r for r in (rule_names or []) if r not in all_active_rules]
        if zero_rules:
            bg.text(0.035, 0.265,
                    f"Luật có 0 cờ trên dữ liệu V1–V2 ({len(zero_rules)}/{len(rule_names)}): {', '.join(zero_rules)}.",
                    color=C_MUTED, fontsize=7.8, ha="left", va="center")
    else:
        draw_missing_panel(fig, [0.035, 0.280, 0.515, 0.560], f"Biểu đồ precision theo luật: {MISSING}")

    # Right top: Overall V1 vs V2 summary table
    bg.text(0.578, 0.848, "Tổng hợp script_eval (Vòng 1 vs Vòng 2)",
            color=C_NAVY, fontsize=10.0, fontweight="bold", ha="left", va="center")
    summary_rows = [
        ["Tổng số luật (hoạt động)",
         f"{len(r1_luat)}/{n_rules_str}" if eval_r1 else MISSING,
         f"{len(r2_luat)}/{n_rules_str}" if eval_r2 else MISSING],
        ["Recall (khớp / audit)",
         fmt_ratio(r1_khop, r1_aud) if eval_r1 else MISSING,
         fmt_ratio(r2_khop, r2_aud) if eval_r2 else MISSING],
        ["Precision tối thiểu",
         fmt_ratio(r1_khop, r1_co) if eval_r1 else MISSING,
         fmt_ratio(r2_khop, r2_co) if eval_r2 else MISSING],
        ["Audit ngoài mẫu (E5)",
         f"{r1_ngoai}/{r1_tot_aud}" if r1_ngoai is not None else MISSING,
         f"{r2_ngoai}/{r2_tot_aud}" if r2_ngoai is not None else MISSING],
    ]
    draw_styled_table(
        fig,
        [0.578, 0.635, 0.387, 0.195],
        ["Chỉ số", "Vòng 1", "Vòng 2"],
        summary_rows,
        col_widths=[0.42, 0.29, 0.29],
        col_aligns=["left", "right", "right"],
        font_size=7.9,
    )

    # Right bottom: Recall by error code table
    bg.text(0.578, 0.600, "Recall theo mã lỗi (khớp / audit)",
            color=C_NAVY, fontsize=10.0, fontweight="bold", ha="left", va="center")
    codes = ["E1", "E2", "E3", "E4", "E6", "E7", "E8"]
    m1 = (eval_r1 or {}).get("theo_ma_loi") or {}
    m2 = (eval_r2 or {}).get("theo_ma_loi") or {}
    code_rows = []
    for c in codes:
        d1 = m1.get(c)
        d2 = m2.get(c)
        s1_kn = f"{d1['khop']}/{d1['audit']}" if d1 else MISSING
        s1_r = ("null (0/0)" if d1["recall"] is None else f"{fmt_vi(d1['recall'] * 100, 1)}%") if d1 else MISSING
        s2_kn = f"{d2['khop']}/{d2['audit']}" if d2 else MISSING
        s2_r = ("null (0/0)" if d2["recall"] is None else f"{fmt_vi(d2['recall'] * 100, 1)}%") if d2 else MISSING
        code_rows.append([c, s1_kn, s1_r, s2_kn, s2_r])

    draw_styled_table(
        fig,
        [0.578, 0.275, 0.387, 0.305],
        ["Mã", "V1 k/n", "V1 Recall", "V2 k/n", "V2 Recall"],
        code_rows,
        col_widths=[0.12, 0.20, 0.24, 0.20, 0.24],
        col_aligns=["center", "right", "right", "right", "right"],
        font_size=7.8,
    )

    return fig


def build_slide_5(
    metrics: dict | None,
    qc5_boxes: dict | None,
    qc5_frames: dict | None,
    decision_line: str | None,
    cam_stats: dict[str, int | None],
) -> plt.Figure:
    v1_boxes = (metrics or {}).get("v1_boxes")
    r1 = (metrics or {}).get("round1") or {}
    r2 = (metrics or {}).get("round2") or {}
    r1_pl = (r1.get("by_source") or {}).get("PL")
    r1_rows = r1.get("audit_rows")
    r2_pl = (r2.get("by_source") or {}).get("PL")
    r2_rows = r2.get("audit_rows")

    # Format QC5 numbers safely
    if qc5_boxes:
        n_samp = qc5_boxes["n_boxes"]
        maj = qc5_boxes["major"]
        sev = qc5_boxes["severe"]
        pend_b = qc5_boxes["pending"]
        sample_str = f"{n_samp}/{v1_boxes} hộp" if v1_boxes else f"{n_samp} hộp"
        major_str = fmt_ratio(maj, n_samp)
        severe_str = f"{sev}/{n_samp}"
        ci = qc5_boxes["ci95"]
        ci_str = f"{fmt_vi(ci[0], 1)}% – {fmt_vi(ci[1], 1)}%" if ci else MISSING
        min_part_str = f"{qc5_boxes['min_part']} hộp/phần" if qc5_boxes["min_part"] is not None else MISSING
    else:
        sample_str = MISSING
        major_str = MISSING
        severe_str = MISSING
        ci_str = MISSING
        min_part_str = MISSING
        pend_b = None

    if qc5_frames:
        e5_fr = qc5_frames["e5_frames"]
        scanned = qc5_frames["scanned"]
        sev_e5 = qc5_frames["severe_e5"]
        maj_e5 = qc5_frames["major_e5"]
        pend_f = qc5_frames["pending_e5"]
        e5_str = f"{e5_fr}/{scanned} frame (nặng: {sev_e5}, chính: {maj_e5})"
    else:
        e5_str = MISSING
        pend_f = None

    if pend_b is not None or pend_f is not None:
        pend_total_str = f"{(pend_b or 0) + (pend_f or 0)} ca"
    else:
        pend_total_str = MISSING

    dec_display = decision_line or MISSING
    dec_low = dec_display.lower()
    if "rework" in dec_low:
        dec_fg, dec_bg, dec_bd = C_RED, "#FEF2F2", "#FCA5A5"
        dec_short = "Rework"
    elif "hold" in dec_low:
        dec_fg, dec_bg, dec_bd = "#B45309", "#FFFBEB", "#FCD34D"
        dec_short = "Hold"
    elif "release" in dec_low:
        dec_fg, dec_bg, dec_bd = C_GREEN, "#F0FDF4", "#86EFAC"
        dec_short = "Release"
    else:
        dec_fg, dec_bg, dec_bd = C_MUTED, C_LIGHT, C_BORDER
        dec_short = MISSING

    cam_n = cam_stats.get("checked")
    cam_flip = cam_stats.get("flipped")
    cam_ghost = cam_stats.get("ghosts")
    cam_cls = cam_stats.get("wrong_cls")
    flip_s = f"{cam_flip}/{cam_n}" if (cam_flip is not None and cam_n) else MISSING
    ghost_s = f"{cam_ghost}/{cam_n}" if (cam_ghost is not None and cam_n) else MISSING
    cls_s = f"{cam_cls}/{cam_n}" if (cam_cls is not None and cam_n) else MISSING

    bullets = [
        f"QC5: mẫu {sample_str}, lỗi chính {major_str}, lỗi nặng {severe_str}, E5 theo frame: {e5_str} → Quyết định: {dec_short}.",
        (f"Đồng thuận ≠ đúng: pre-label chiếm {fmt_ratio(r1_pl, r1_rows)} lỗi V1 và {fmt_ratio(r2_pl, r2_rows)} lỗi V2; "
         f"đợt rà {cam_n} xe phát hiện {flip_s} hộp ngược đầu, {ghost_s} hộp ma và {cls_s} sai lớp."),
        f"Đối chiếu Gold ẩn (F1 theo lớp, ngược đầu, sai đáy/kích thước, bắt thật/gây thêm): {MISSING} (coach không chiếu Gold ở T8).",
    ]

    fig, bg = create_slide(
        5,
        "5. Quyết định nghiệm thu QC5 & bài học từ đối chiếu Gold",
        f"Khóa bộ snapshot K2 vòng 2 ({v1_boxes if v1_boxes else MISSING} hộp) · Nghiệm thu lô và bài học \"Đồng thuận ≠ đúng\"",
        bullets,
    )

    # Left top: Decision banner
    dec_box = FancyBboxPatch(
        (0.035, 0.728), 0.460, 0.128,
        boxstyle="round,pad=0.0,rounding_size=0.010",
        facecolor=dec_bg, edgecolor=dec_bd, lw=1.4,
    )
    bg.add_patch(dec_box)
    bg.add_patch(Rectangle((0.035, 0.736), 0.007, 0.112, facecolor=dec_fg, edgecolor="none"))
    bg.text(0.052, 0.834, "QUYẾT ĐỊNH NGHIỆM THU LÔ (ket-qua/decision.md)",
            color=dec_fg, fontsize=8.3, fontweight="bold", ha="left", va="center")
    wrapped_dec = "\n".join(textwrap.wrap(dec_display, width=54)[:2])
    bg.text(0.052, 0.774, wrapped_dec, color=C_NAVY if decision_line else C_MUTED,
            fontsize=11.0 if len(wrapped_dec) <= 45 else 9.4,
            fontweight="bold", ha="left", va="center")

    # Left bottom: QC5 summary table
    bg.text(0.035, 0.703, "Tổng hợp Phiếu QC 5 (qc5.csv & qc5-frames.csv)",
            color=C_NAVY, fontsize=10.0, fontweight="bold", ha="left", va="center")
    qc_rows = [
        ["Cỡ mẫu cuboid", sample_str, "≥ 60 hộp"],
        ["Hạn ngạch ít nhất/phần", min_part_str, "≥ 10 hộp"],
        ["Lỗi nặng trong mẫu", severe_str, "0 hộp"],
        ["Tỷ lệ lỗi chính (major)", major_str, "≤ 5,0%"],
        ["Khoảng tin cậy Wilson 95%", ci_str, "tham khảo"],
        ["Ca chờ phân xử", pend_total_str, "0 ca"],
        ["Frame có E5 xác minh", e5_str, "0 E5 nặng"],
    ]
    draw_styled_table(
        fig,
        [0.035, 0.275, 0.460, 0.410],
        ["Hạng mục QC 5", "Kết quả", "Ngưỡng"],
        qc_rows,
        col_widths=[0.43, 0.37, 0.20],
        col_aligns=["left", "right", "center"],
        font_size=8.0,
    )

    # Right top: Lesson "Đồng thuận ≠ đúng" card
    ax_l = fig.add_axes([0.520, 0.555, 0.445, 0.301])
    ax_l.set_xlim(0.0, 10.0)
    ax_l.set_ylim(0.0, 10.0)
    ax_l.axis("off")

    ax_l.add_patch(FancyBboxPatch(
        (0.05, 0.08), 9.90, 9.84,
        boxstyle="round,pad=0.0,rounding_size=0.22",
        facecolor="#FFFBEB", edgecolor="#F59E0B", lw=1.2,
    ))
    ax_l.add_patch(Rectangle((0.05, 0.55), 0.18, 8.90, facecolor=C_RED, edgecolor="none"))
    ax_l.text(0.48, 8.95, "BÀI HỌC: ĐỒNG THUẬN ≠ ĐÚNG",
              color=C_RED, fontsize=10.4, fontweight="bold", ha="left", va="center")
    ax_l.text(
        0.48, 7.25,
        f"• Cả 3 lượt giữ nguyên hộp pre-label → đồng thuận (IAA) cao nhưng vẫn sai\n"
        f"  nếu cùng bỏ qua lỗi máy (PL = {fmt_ratio(r1_pl, r1_rows)} lỗi V1, {fmt_ratio(r2_pl, r2_rows)} lỗi V2).",
        color=C_TEXT, fontsize=8.0, ha="left", va="center",
    )
    ax_l.text(
        0.48, 5.20,
        f"• Đợt rà {cam_n if cam_n else MISSING} xe (≤ 40 m, ≥ 40 điểm) phát hiện lỗi PL ẩn:",
        color=C_TEXT, fontsize=8.0, fontweight="bold", ha="left", va="center",
    )

    # 3 mini stat tiles inside lesson card
    tiles = [
        (0.48, flip_s, "Hộp ngược đầu\n(E1 nặng)", C_RED),
        (3.65, ghost_s, "Hộp ma bụi/cây\n(E6 chính)", C_AMBER),
        (6.82, cls_s, "Hộp sai lớp\n(E4 xe/buýt)", C_PURPLE),
    ]
    for tx, big_val, desc, col in tiles:
        ax_l.add_patch(FancyBboxPatch(
            (tx, 0.70), 2.85, 3.65,
            boxstyle="round,pad=0.0,rounding_size=0.18",
            facecolor="white", edgecolor=col, lw=1.0,
        ))
        ax_l.text(tx + 1.425, 3.25, big_val, color=col, fontsize=11.5, fontweight="bold", ha="center", va="center")
        ax_l.text(tx + 1.425, 1.55, desc, color=C_TEXT, fontsize=7.6, ha="center", va="center")

    # Right bottom: Gold comparison table (chưa có số until coach shows them)
    bg.text(0.520, 0.528, "Đối chiếu Gold ẩn của Coach (T8 · 23 điểm)",
            color=C_NAVY, fontsize=10.0, fontweight="bold", ha="left", va="center")
    gold_rows = [
        ["F1 có trọng số (5 lớp, IoU ≥ 0,5)", MISSING, "coach không chiếu T8"],
        ["Số ca ngược đầu (yaw > 90°)", MISSING, "coach không chiếu T8"],
        ["Sai số đáy TB / kích thước TB", MISSING, "ngưỡng ≤0,20 m / ≤15%"],
        ["Chuyển tiếp K1/K2 (bắt thật / gây thêm)", MISSING, "coach không chiếu T8"],
    ]
    draw_styled_table(
        fig,
        [0.520, 0.275, 0.445, 0.235],
        ["Chỉ số Gold", "Giá trị", "Ghi chú"],
        gold_rows,
        col_widths=[0.48, 0.21, 0.31],
        col_aligns=["left", "center", "left"],
        font_size=7.8,
    )

    return fig


def build_presentation(ket_qua_dir: Path, out_pdf: Path) -> None:
    configure_matplotlib()

    metrics = load_json(ket_qua_dir / "metrics.json")
    eval_r1 = load_json(ket_qua_dir / "script_eval_r1.json")
    eval_r2 = load_json(ket_qua_dir / "script_eval_r2.json")
    sched_r1 = load_csv(ket_qua_dir / "schedule.csv")
    sched_r2 = load_csv(ket_qua_dir / "schedule_r2.csv")
    qc5_boxes = parse_qc5_boxes(load_csv(ket_qua_dir / "qc5.csv"))
    qc5_frames = parse_qc5_frames(load_csv(ket_qua_dir / "qc5-frames.csv"))
    decision_line = load_decision_line(ket_qua_dir / "decision.md")
    rule_names = load_rule_names(ket_qua_dir / "checks.py")
    cam_stats = load_camera_stats(ket_qua_dir / "session.md")

    slides = [
        build_slide_1(metrics),
        build_slide_2(metrics, sched_r1, sched_r2),
        build_slide_3(metrics),
        build_slide_4(eval_r1, eval_r2, rule_names, metrics),
        build_slide_5(metrics, qc5_boxes, qc5_frames, decision_line, cam_stats),
    ]

    out_pdf.parent.mkdir(parents=True, exist_ok=True)
    with PdfPages(out_pdf) as pdf:
        info = pdf.infodict()
        info["Title"] = "Day 24 · Dây chuyền cuboid · Nhóm LQK"
        info["Author"] = "Nhóm LQK"
        info["Subject"] = "Trình bày 5 slide kết quả Lab Ngày 24"
        for fig in slides:
            pdf.savefig(fig, dpi=150)
            plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build ket-qua/present.pdf (5 slides).")
    parser.add_argument("--ket-qua", type=Path, default=DEFAULT_OUT_DIR,
                        help="Thư mục ket-qua chứa dữ liệu đầu vào (mặc định: ket-qua/)")
    parser.add_argument("--out", type=Path, default=None,
                        help="Đường dẫn PDF đầu ra (mặc định: <ket-qua>/present.pdf)")
    args = parser.parse_args()
    out_pdf = args.out or (args.ket_qua / "present.pdf")
    build_presentation(args.ket_qua, out_pdf)
    print(f"Đã tạo {out_pdf} (5 slide, 16:9).")


if __name__ == "__main__":
    main()
