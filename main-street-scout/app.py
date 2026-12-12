"""Food Scout by Deviate: a one-page brief for food businesses in Cook County, Illinois.

Run:  .venv/bin/streamlit run app.py
"""

import os
import re

import streamlit as st

# On the hosted site the keys live in the host's private secrets settings, not in code.
try:
    for _key in ("ANTHROPIC_API_KEY", "TAVILY_API_KEY"):
        if _key in st.secrets and not os.getenv(_key):
            os.environ[_key] = str(st.secrets[_key])
except Exception:  # noqa: BLE001 - no secrets file when running locally with .env
    pass

import scout  # noqa: E402 - must load after the keys are in place

st.set_page_config(page_title="Food Scout | Deviate", page_icon="🍳", layout="centered")

st.markdown("**Deviate: Do Something Different**")
st.title("Food Scout")
st.caption(
    "From food business idea to opening day in Cook County. One page on your local market, "
    "how to find customers, where to cook, money you may qualify for, and the licenses and "
    "health inspection you need. Every claim links to its public source."
)

missing = scout.check_keys()
if missing:
    st.error(f"Setup needed: add {', '.join(missing)} to the app's private settings, then refresh this page.")
    st.stop()

with st.form("inputs"):
    name = st.text_input("Business name", placeholder="La Esquina Tacos")
    kind = st.selectbox("Type of food business", list(scout.FOOD_TYPES))
    col1, col2 = st.columns(2)
    where = col1.radio("Where", [scout.CHICAGO, scout.SUBURB])
    area = col2.text_input("Neighborhood or town", placeholder="Pilsen, or Evanston")
    stage = st.radio("Stage", ["Planning to open", "Already open"], horizontal=True)
    submitted = st.form_submit_button("Build my brief", type="primary")

if submitted:
    if not (name.strip() and area.strip()):
        st.warning("Please fill in the business name and the neighborhood or town.")
        st.stop()
    args = (name.strip(), kind, where, area.strip(), stage)
    with st.status("Scouting the food scene...", expanded=True) as status:
        st.write("Searching the web for competitors, events, kitchens, programs and rules")
        try:
            brief = scout.build_brief(*args, on_progress=st.write)
        except Exception as exc:  # noqa: BLE001
            status.update(label="Something went wrong", state="error")
            st.error(f"The brief could not be built: {exc}. Please try again in a moment.")
            st.stop()
        status.update(label="Brief ready", state="complete", expanded=False)
    st.session_state["brief"] = (args, brief)

if "brief" in st.session_state:
    args, brief = st.session_state["brief"]
    name, kind, where, area, stage = args
    st.divider()
    st.header(f"{name}")
    st.caption(f"{kind} in {scout.place_for(where, area)}. {stage}.")

    st.subheader("Three actions for this week")
    st.markdown(brief["actions"])

    for i, s in enumerate(brief["sections"], 1):
        st.subheader(f"{i}. {s['title']}")
        st.markdown(s["text"])
        if s["sources"]:
            with st.expander(f"Sources searched ({len(s['sources'])})"):
                for r in s["sources"]:
                    st.markdown(f"- [{r['title'] or r['url']}]({r['url']})")

    md = scout.to_markdown(name, kind, where, area, stage, brief)
    slug = re.sub(r"[^A-Za-z0-9]+", "-", name).strip("-") or "brief"
    st.download_button("Download brief", md, file_name=f"Food-Scout-{slug}.md", mime="text/markdown")
    st.caption("Built from public web sources found by live search. Verify before acting; not legal or financial advice.")
