"""Progress and schedule calculations.
Weighted progress = sum(progress x original duration) / sum(original duration); zero-duration milestones excluded.
Planned progress = linear between baseline start and finish at the data date.
Forecast finish is taken from the source file; no independent forecast is generated."""
from datetime import datetime, timezone

DAY = 86_400_000


def fd(ms):
    return "n/a" if not ms else datetime.fromtimestamp(ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")


def planned(a, dd):
    if not a.get("bs") or not a.get("bf"):
        return None
    if dd >= a["bf"]:
        return 100.0
    if dd <= a["bs"]:
        return 0.0
    return (dd - a["bs"]) / (a["bf"] - a["bs"]) * 100


def wavg(acts, f):
    s = w = 0.0
    for a in acts:
        v = f(a)
        if v is not None and a["w"] > 0:
            s += v * a["w"]
            w += a["w"]
    return s / w if w else None


def stats(acts, dd):
    act = wavg(acts, lambda a: a["pct"])
    pl = wavg(acts, lambda a: planned(a, dd))
    late = [a for a in acts if a["st"] != "Completed" and a.get("bf") and a["bf"] < dd]
    crit = [a for a in acts if a["st"] != "Completed" and a.get("fl") is not None and a["fl"] <= 0]
    bf = max([a["bf"] for a in acts if a.get("bf")], default=None)
    ef = max([a["ef"] for a in acts if a.get("ef")], default=None)
    return {"act": act, "pl": pl, "var": (act - pl) if act is not None and pl is not None else None,
            "late": late, "crit": crit, "bf": bf, "ef": ef,
            "slip": round((ef - bf) / DAY) if bf and ef else None}


def scurve(acts, n=40):
    A = [a for a in acts if a.get("bs") and a.get("bf")]
    if not A:
        return []
    t0, t1 = min(a["bs"] for a in A), max(a["bf"] for a in A)
    return [(t0 + (t1 - t0) * i / n, wavg(A, lambda a, t=t0 + (t1 - t0) * i / n: planned(a, t)) or 0) for i in range(n + 1)]
