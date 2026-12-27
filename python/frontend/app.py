"""Streamlit client. Only the API needs the model and its Python dependencies."""
from pathlib import Path
import json
import os

import requests
import streamlit as st

st.set_page_config(page_title="ExtraaLearn | Lead review", layout="wide")
schema = json.loads(Path(__file__).with_name("schema.json").read_text())
api = os.getenv("API_URL", "http://127.0.0.1:5055").rstrip("/")
example = schema["example"]
lead = {}


def choice(column, field, title):
    values = schema["categories"][field]
    lead[field] = column.selectbox(title, values, index=values.index(example[field]))


st.caption("EXTRAALEARN    /    ADMISSIONS")
st.title("Lead review")
st.write("Enter the activity recorded before the next follow-up.")
with st.form("score_lead"):
    a, b, c, d = st.columns(4)
    lead["age"] = a.number_input("Age in years", 1, 120, example["age"])
    choice(b, "current_occupation", "Occupation")
    choice(c, "first_interaction", "First interaction")
    choice(d, "profile_completed", "Profile completion")
    lead["website_visits"] = a.number_input("Website visits", 0, value=example["website_visits"])
    lead["time_spent_on_website"] = b.number_input(
        "Website time in seconds", 0, value=example["time_spent_on_website"]
    )
    lead["page_views_per_visit"] = c.number_input(
        "Pages per visit", 0.0, value=example["page_views_per_visit"], format="%.3f"
    )
    choice(d, "last_activity", "Latest activity")
    for col, (key, label) in zip(st.columns(5), schema["flags"].items()):
        choice(col, key, label)
    send = st.form_submit_button("Score lead", type="primary")

if send:
    try:
        reply = requests.post(api + "/predict", json=lead, timeout=10)
        if reply.status_code == 400:
            st.error(reply.json()["error"])
        else:
            reply.raise_for_status()
            result = reply.json()
            action = "Priority follow-up" if result["status"] else "Standard follow-up"
            if result["outside_training_range"]:
                st.warning("Review input ranges before acting on this score.")
            st.success(f"{action}  ·  Model score {result['score']:.3f}")
            st.caption("Use this score to order calls. It does not measure the effect of a call.")
    except (requests.RequestException, ValueError, KeyError):
        st.error("Prediction unavailable. Check the service and try again.")
