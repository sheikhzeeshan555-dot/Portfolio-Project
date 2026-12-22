"""Business logic that combines repository data into what the screens need."""
import pandas as pd

from . import repository as repo
from .calculations import DAY


def status_of(p, snap):
    if p.get("status"):
        return p["status"]
    if not snap:
        return "Not Started"
    a = snap["actual"] or 0
    return "Completed" if a >= 99.9 else "Ongoing" if a > 0 else "Not Started"


def portfolio_df():
    open_cnt = {}
    for r in repo.risks():
        if r["status"] != "Closed":
            open_cnt[r["project_id"]] = open_cnt.get(r["project_id"], 0) + 1
    rows = []
    for p in repo.projects():
        s = repo.latest_snapshot(p["id"])
        act, pl = (s["actual"], s["planned"]) if s else (None, None)
        slip = round((s["forecast_finish"] - s["baseline_finish"]) / DAY) if s and s["forecast_finish"] and s["baseline_finish"] else None
        rows.append({"ID": p["id"], "Project": p["name"], "Status": status_of(p, s), "Progress %": act, "Planned %": pl,
                     "Variance (pts)": act - pl if act is not None and pl is not None else None, "Forecast slip (d)": slip,
                     "Open risks": open_cnt.get(p["id"], 0), "Budget": p["budget"], "Actual cost": p["actual"]})
    df = pd.DataFrame(rows)
    for c in ("Progress %", "Planned %", "Variance (pts)", "Forecast slip (d)", "Budget", "Actual cost"):
        if c in df:
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def recurring_categories(lessons):
    """A category is recurring only when lessons come from 2+ different projects (evidence rule)."""
    g = {}
    for l in lessons:
        g.setdefault(l["category"], set()).add(l["project_id"])
    return {k: len(v) for k, v in g.items() if len(v) > 1}