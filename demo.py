"""Illustrative DEMO data only (flagged demo=1 so it can be cleared without touching real data)."""
from . import repository as repo
from .calculations import DAY, fd
from .parsers import to_ms

DEFS = [
    dict(n="DEMO Substation Upgrade 132kV", cat="Power", owner="National Grid Co.", dept="Engineering", pm="A. Khan", budget=12500000, actual=7200000, start="2026-01-05", dd="2026-11-30", f=.9, tool="Primavera P6", stage="Execution", wbs=["Engineering", "Procurement", "Civil Works", "Erection", "Commissioning"]),
    dict(n="DEMO Water Treatment Plant Phase 2", cat="Infrastructure", owner="City Water Authority", dept="Utilities", pm="S. Malik", budget=8400000, actual=3100000, start="2026-02-02", dd="2026-11-30", f=.72, tool="MS Project", stage="Execution", wbs=["Design", "Long-lead Equipment", "Civil Works", "Mechanical", "Handover"]),
    dict(n="DEMO Office Tower Fit-out", cat="Buildings", owner="Metro Developers", dept="Facilities", pm="R. Ahmed", budget=5200000, actual=5050000, start="2025-01-06", dd="2026-11-30", f=1, tool="Primavera P6", stage="Closed", wbs=["Design", "Procurement", "Interiors", "MEP", "Handover"]),
    dict(n="DEMO Solar Park 20MW", cat="Energy", owner="GreenGen Ltd.", dept="Renewables", pm="Z. Iqbal", budget=16000000, actual=0, start="2027-03-01", dd="2026-12-01", f=0, tool="Primavera P6", stage="Initiation", wbs=["Engineering", "Procurement", "Civil Works", "Erection", "Commissioning"]),
]


def make_acts(d, dd):
    t0, acts, i = to_ms(d["start"]), [], 0
    for wi, w in enumerate(d["wbs"]):
        for k in range(5):
            i += 1
            bs = t0 + (wi * 60 + k * 18) * DAY
            bf = bs + (30 + k * 4) * DAY
            pl = 100 if dd >= bf else 0 if dd <= bs else (dd - bs) / (bf - bs) * 100
            pct = round(max(0, min(100, pl * d["f"] - ((wi + k) % 3) * 3)))
            if pl == 100 and d["f"] >= 1:
                pct = 100
            slip = round((pl - pct) / 100 * (bf - bs) / DAY) if pct < pl - 5 else 0
            acts.append({"id": f"A{1000 + i * 10}", "name": f"{w} package {k + 1}", "wbs": w,
                         "st": "Completed" if pct >= 100 else "In Progress" if pct > 0 else "Not Started",
                         "pct": pct, "basis": "Physical", "w": round((bf - bs) / DAY * 8), "bs": bs, "bf": bf,
                         "as": bs + 2 * DAY if pct > 0 else None, "af": bf + slip * DAY if pct >= 100 else None,
                         "ef": bf + slip * DAY, "fl": (-slip) // 3 if slip > 0 else 6 + k})
    return acts


def load():
    repo.clear_demo()
    for d in DEFS:
        pid = repo.create_project(d["n"], tool=d["tool"], demo=1, category=d["cat"], owner=d["owner"], dept=d["dept"], pm=d["pm"], scope="Demo project", stage=d["stage"], budget=d["budget"], actual=d["actual"])
        for off in (-60, -30, 0):
            dd = to_ms(d["dd"]) + off * DAY
            repo.add_snapshot(pid, f"demo_{fd(dd)}", dd, d["tool"], make_acts(d, dd))
    pid = {i: p["id"] for i, p in enumerate(sorted(repo.projects(), key=lambda p: p["id"]), 1) if p["demo"]}
    R = [(1, "Risk", "Transformer delivery may slip beyond contractual date", "Delays energisation", "High", "High", "Procurement Mgr", "Expedite with OEM", "2027-01-15", "Open"),
         (2, "Issue", "Pump skids arrived 6 weeks late", "Mechanical works behind plan", "High", "High", "Package Lead", "Resequence works", "2027-01-31", "Mitigating"),
         (2, "Risk", "Contractor crew shortage in peak season", "Productivity loss", "Medium", "Medium", "Site Manager", "Add second shift", "2027-02-10", "Open"),
         (3, "Issue", "Handover snagging closed late", "Final payment delayed", "Low", "Low", "PM", "Joint punch-list walkthroughs", "2026-12-20", "Closed")]
    for n, t, de, im, pr, sv, ow, mi, du, stt in R:
        repo.add_risk(demo=1, project_id=pid[n], type=t, description=de, impact=im, probability=pr, severity=sv, owner=ow, mitigation=mi, due=du, status=stt)
    L = [(3, "Procurement & long-lead", "Switchgear ordered after design freeze", "Late procurement start", "6 weeks delay", "Expedited shipment", "Release long-lead orders before design freeze"),
         (2, "Procurement & long-lead", "Pump skids late from supplier", "No supplier milestones", "Mechanical works delayed", "Resequenced works", "Add supplier milestones to contract"),
         (1, "Planning & scheduling", "Commissioning duration underestimated", "No benchmark from past projects", "Float erosion", "Added resources", "Use historical durations in planning"),
         (3, "Construction, commissioning & handover", "Snagging started too late", "", "Late handover", "Joint walkthroughs", "Start punch-listing at 80% completion")]
    for n, c, i, r, im, a, rec in L:
        repo.add_lesson(demo=1, project_id=pid[n], category=c, issue=i, root_cause=r, impact=im, action=a, recommendation=rec)
