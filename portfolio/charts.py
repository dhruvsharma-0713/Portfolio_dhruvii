"""Geometry for the small SVG charts on the demo pages.

The maths lives here so the templates only draw. Charts are drawn on the
server, so they show up without JavaScript; site.js only redraws the ones
that react to input.
"""


def pct(v, digits=1):
    return f"{v * 100:.{digits}f}%"


def bar_path(x0, y, w, h, r=4):
    """A bar from the baseline x0, square at the base and rounded at the data end."""
    if w <= 0:
        return ""
    r = min(r, w, h / 2)
    return (f"M{x0:.1f},{y:.1f} h{w - r:.1f} a{r},{r} 0 0 1 {r},{r} "
            f"v{h - 2 * r:.1f} a{r},{r} 0 0 1 {-r},{r} h{-(w - r):.1f} z")


def hbars(rows, fmt=pct, vmax=None, ref=None, label_w=150, width=640, row_h=34, bar_h=18):
    """rows: [(label, value, tooltip)]. ref: (value, name) for a dashed reference line."""
    vmax = vmax or max(v for _, v, _ in rows) or 1
    if ref:
        vmax = max(vmax, ref[0])
    plot_w = width - label_w - 70  # room for the value at the bar tip
    top = 26 if ref else 6
    bars = []
    for i, (label, value, tip) in enumerate(rows):
        y = top + i * row_h + (row_h - bar_h) / 2
        w = plot_w * value / vmax
        bars.append({
            "label": label, "value": fmt(value), "tip": tip,
            "path": bar_path(label_w, y, w, bar_h),
            "text_y": y + bar_h / 2 + 4, "value_x": label_w + w + 8,
            "row_y": top + i * row_h, "row_h": row_h,
        })
    height = top + len(rows) * row_h + 6
    out = {"width": width, "height": height, "x0": label_w, "bars": bars, "plot_w": plot_w}
    if ref:
        out["ref"] = {"x": label_w + plot_w * ref[0] / vmax, "name": ref[1], "y1": top - 4, "y2": height - 4}
    return out


def roc(points, size=300, pad=46):
    """ROC curve in a square plot. points: [[fpr, tpr], ...] sorted by fpr."""
    inner = size - 2 * pad

    def xy(fpr, tpr):
        return pad + fpr * inner, size - pad - tpr * inner

    line = " ".join(f"{'M' if i == 0 else 'L'}{x:.1f},{y:.1f}"
                    for i, (x, y) in enumerate(xy(f, t) for f, t in points))
    x_end, y_base = xy(1, 0)
    area = f"{line} L{x_end:.1f},{y_base:.1f} L{pad:.1f},{y_base:.1f} z"
    ticks = [{"v": v, "label": f"{v:g}", "x": xy(v, 0)[0], "y": xy(0, v)[1]}
             for v in (0, 0.25, 0.5, 0.75, 1)]
    # Below the diagonal on the right, where a better-than-random curve never goes.
    diag_label = xy(0.97, 0.55)
    return {"size": size, "pad": pad, "inner": inner, "line": line, "area": area,
            "diag": (xy(0, 0), xy(1, 1)), "diag_label": diag_label, "ticks": ticks}


def classify(row):
    """Scores for one threshold row of ba_lab.json."""
    tp, fp, fn, tn = row["tp"], row["fp"], row["fn"], row["tn"]
    total = tp + fp + fn + tn
    precision = tp / (tp + fp) if tp + fp else 0.0
    recall = tp / (tp + fn) if tp + fn else 0.0
    f1 = 2 * precision * recall / (precision + recall) if precision + recall else 0.0
    return {
        "t": row["t"], "tp": tp, "fp": fp, "fn": fn, "tn": tn,
        "precision": precision, "recall": recall, "f1": f1,
        "accuracy": (tp + tn) / total, "flagged": tp + fp,
        "fpr": fp / (fp + tn) if fp + tn else 0.0, "tpr": recall,
    }


def preview_curves(thresholds, width=440, height=150, pad=10, floor=26):
    """Recall and precision against the cut-off, as two small paths."""
    x0, x1, y0 = pad, width - pad, height - floor
    top = 28
    recall, precision = [], []
    for row in thresholds:
        x = x0 + row["t"] * (x1 - x0)
        positives, flagged = row["tp"] + row["fn"], row["tp"] + row["fp"]
        recall.append((x, row["tp"] / positives))
        if flagged:
            precision.append((x, row["tp"] / flagged))

    def path(points):
        return "M" + "L".join(f"{x:.1f} {y0 - v * (y0 - top):.1f}" for x, v in points)

    return {"width": width, "height": height, "x0": x0, "x1": x1, "y0": y0,
            "mid": (x0 + x1) / 2, "recall": path(recall), "precision": path(precision)}


def preview_bars(rows, ref, width=440, height=150, pad=10, floor=26, bar_w=24):
    """Small vertical bars with a reference line."""
    x0, x1, y0 = pad, width - pad, height - floor
    top, r = 34, 4
    vmax = max(row["rate"] for row in rows)
    step = (x1 - x0) / len(rows)
    bars = []
    for i, row in enumerate(rows):
        cx = x0 + step * (i + 0.5)
        left, right = cx - bar_w / 2, cx + bar_w / 2
        y = y0 - row["rate"] / vmax * (y0 - top)
        bars.append({
            "cx": round(cx, 1), "label": row["group"],
            "d": f"M{left:.1f} {y0}V{y + r:.1f}Q{left:.1f} {y:.1f} {left + r:.1f} {y:.1f}"
                 f"H{right - r:.1f}Q{right:.1f} {y:.1f} {right:.1f} {y + r:.1f}V{y0}Z",
        })
    return {"width": width, "height": height, "x0": x0, "x1": x1, "y0": y0,
            "ref": round(y0 - ref / vmax * (y0 - top), 1), "bars": bars}
