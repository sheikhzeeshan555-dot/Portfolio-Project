"""Parsers for Primavera P6 (.xer) and MS Project (.xml). All dates are epoch milliseconds (UTC)."""
import re
import xml.etree.ElementTree as ET
from datetime import datetime, timezone


def to_ms(s):
    if not s:
        return None
    try:
        d = datetime.fromisoformat(str(s).strip().replace("Z", ""))
        return d.replace(tzinfo=timezone.utc).timestamp() * 1000
    except ValueError:
        return None


def _f(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def parse_xer(text, fname):
    tables, cur = {}, None
    for line in text.splitlines():
        a = line.split("\t")
        if a[0] == "%T":
            cur = tables[a[1]] = {"f": [], "r": []}
        elif a[0] == "%F" and cur is not None:
            cur["f"] = a[1:]
        elif a[0] == "%R" and cur is not None:
            cur["r"].append(dict(zip(cur["f"], a[1:])))
    if "TASK" not in tables:
        raise ValueError("No TASK table found")
    proj = (tables.get("PROJECT", {}).get("r") or [{}])[0]
    wbs = {w.get("wbs_id"): w.get("wbs_name") for w in tables.get("PROJWBS", {"r": []})["r"]}
    acts = []
    for r in tables["TASK"]["r"]:
        if r.get("task_type") == "TT_WBS":  # WBS summary rows would double count
            continue
        tot = _f(r.get("target_drtn_hr_cnt"))
        rem = _f(r.get("remain_drtn_hr_cnt"))
        ph, ctype = r.get("phys_complete_pct"), r.get("complete_pct_type", "")
        wq, wr = _f(r.get("target_work_qty")), _f(r.get("remain_work_qty"))
        if r.get("status_code") == "TK_Complete":
            pct, basis = 100.0, "Status"
        elif r.get("status_code") != "TK_Active":
            pct, basis = 0.0, "Status"
        elif ctype == "CP_Phys" and ph not in (None, ""):
            pct, basis = _f(ph), "Physical"
        elif ctype == "CP_Units" and wq > 0:
            pct, basis = max(0.0, (wq - wr) / wq * 100), "Units"
        elif ctype == "" and ph not in (None, ""):
            pct, basis = _f(ph), "Physical"
        else:
            pct, basis = (max(0.0, (tot - rem) / tot * 100) if tot > 0 else 0.0), "Duration"
        pct = min(100.0, pct)
        fl = r.get("total_float_hr_cnt")
        acts.append({
            "id": r.get("task_code"), "name": r.get("task_name"),
            "wbs": wbs.get(r.get("wbs_id")) or "Unassigned",
            "st": {"TK_Complete": "Completed", "TK_Active": "In Progress"}.get(r.get("status_code"), "Not Started"),
            "pct": pct, "basis": basis, "w": tot,
            "bs": to_ms(r.get("target_start_date")), "bf": to_ms(r.get("target_end_date")),
            "as": to_ms(r.get("act_start_date")), "af": to_ms(r.get("act_end_date")),
            "ef": to_ms(r.get("early_end_date") or r.get("target_end_date")),
            "fl": float(fl) / 8 if fl not in (None, "") else None,
        })
    if not acts:
        raise ValueError("The file has no activities (is this a full P6 XER export?)")
    dd = to_ms(proj.get("last_recalc_date")) or to_ms(proj.get("sum_data_date")) or datetime.now(timezone.utc).timestamp() * 1000
    return {"tool": "Primavera P6", "name": proj.get("proj_short_name") or re.sub(r"\.\w+$", "", fname), "dd": dd, "acts": acts}


def _loc(e):
    return e.tag.split("}")[-1]


def _g(e, name):
    for c in e:
        if _loc(c) == name:
            return (c.text or "").strip()
    return ""


def parse_xml(text, fname):
    root = ET.fromstring(text)
    acts = []
    for k in root.iter():
        if _loc(k) != "Task" or _g(k, "Summary") == "1" or not _g(k, "Name") or _g(k, "UID") == "0":
            continue
        bl = next((b for b in k if _loc(b) == "Baseline" and _g(b, "Number") == "0"), None)
        m = re.search(r"PT(\d+)H", _g(k, "Duration"))
        pc = float(_g(k, "PercentComplete") or 0)
        a_s, a_f = to_ms(_g(k, "ActualStart")), to_ms(_g(k, "ActualFinish"))
        slack = _g(k, "TotalSlack")
        acts.append({
            "id": _g(k, "ID"), "name": _g(k, "Name"), "wbs": _g(k, "WBS").split(".")[0] or "Unassigned",
            "st": "Completed" if pc >= 100 else "In Progress" if (pc > 0 or a_s) else "Not Started",
            "pct": pc, "basis": "Duration", "w": float(m.group(1)) if m else 0.0,
            "bs": to_ms(_g(bl, "Start")) if bl is not None else None,
            "bf": to_ms(_g(bl, "Finish")) if bl is not None else None,
            "as": a_s, "af": a_f, "ef": to_ms(_g(k, "Finish")),
            "fl": float(slack) / 4800 if slack else None,
        })
    if not acts:
        raise ValueError("No tasks found. Export from MS Project with File > Save As > XML Format (.xml)")
    dd = to_ms(_g(root, "StatusDate")) or datetime.now(timezone.utc).timestamp() * 1000
    return {"tool": "MS Project", "name": _g(root, "Title") or _g(root, "Name") or re.sub(r"\.\w+$", "", fname), "dd": dd, "acts": acts}