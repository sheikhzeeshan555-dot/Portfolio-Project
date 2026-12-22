import pandas as pd
import streamlit as st

from backend import repository as repo
from backend import services
from backend.calculations import fd
from frontend import charts, ui

st.title("Compare")
st.caption("Compare projects side by side, or two schedule versions of one project")
tab1, tab2 = st.tabs(["Projects", "Schedule versions"])

with tab1:
    df = services.portfolio_df()
    if len(df) < 2:
        st.info("Add at least two projects to compare.")
    else:
        names = st.multiselect("Projects", df["Project"].tolist(), default=df["Project"].tolist()[:2])
        d = df[df["Project"].isin(names)]
        if len(d) < 2:
            st.info("Select at least two projects.")
        else:
            st.plotly_chart(charts.compare_bar(d), width="stretch")
            show = d.drop(columns=["ID"]).set_index("Project").T
            st.dataframe(show.map(lambda v: "n/a" if pd.isna(v) else f"{v:,.1f}" if isinstance(v, float) else str(v)), width="stretch")

with tab2:
    p = ui.current()
    S = repo.snapshots(p["id"]) if p else []
    if len(S) < 2:
        st.info("The active project needs at least two uploaded schedule versions. Upload an updated file for the same project.")
    else:
        names = {s["id"]: f"{fd(s['data_date'])} · {s['file']}" for s in S}
        c = st.columns(2)
        a = c[0].selectbox("Older version", list(names), format_func=names.get, index=0)
        b = c[1].selectbox("Newer version", list(names), format_func=names.get, index=len(names) - 1)
        A, B = (next(s for s in S if s["id"] == i) for i in (a, b))
        rows = [("Weighted actual %", A["actual"], B["actual"]), ("Weighted planned %", A["planned"], B["planned"]), ("Late activities", A["late"], B["late"]), ("Critical activities", A["crit"], B["crit"])]
        st.dataframe(pd.DataFrame([{"Metric": m, "Older": x, "Newer": y, "Change": None if x is None or y is None else y - x} for m, x, y in rows]), hide_index=True, width="stretch")
        ui.tag("SOURCE", f"Forecast finish: {fd(A['forecast_finish'])} → {fd(B['forecast_finish'])} · Baseline finish: {fd(A['baseline_finish'])} → {fd(B['baseline_finish'])}")
        old = {x["id"]: x for x in repo.activities(a)}
        ch = []
        for x in repo.activities(b):
            o = old.get(x["id"])
            if o is None:
                ch.append({"ID": x["id"], "Activity": x["name"], "Change": "New activity", "% older": None, "% newer": x["pct"], "Finish older": "n/a", "Finish newer": fd(x["ef"])})
            elif abs(x["pct"] - o["pct"]) > 0.01 or x["ef"] != o["ef"]:
                ch.append({"ID": x["id"], "Activity": x["name"], "Change": "Changed", "% older": o["pct"], "% newer": x["pct"], "Finish older": fd(o["ef"]), "Finish newer": fd(x["ef"])})
        st.subheader(f"Activities that changed ({len(ch)})")
        st.dataframe(pd.DataFrame(ch), hide_index=True, width="stretch")
