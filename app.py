from base64 import b64encode
from math import isfinite
from pathlib import Path

import joblib
import pandas as pd
import streamlit as st

from ml.preprocessing import FIELDS

ROOT = Path(__file__).resolve().parent
UI = ROOT / "ui"
st.set_page_config(page_title="Customer churn predictor · MLD", layout="wide")

# Dataset field, display label, minimum, maximum, optional category labels.
GROUPS = {
    "Customer profile": [
        ("Age", "Age (years)", 15, 55),
        ("Subscription Length", "Tenure (months)", 3, 47),
        ("Tariff Plan", "Tariff plan", 1, 2, ["Prepaid", "Contract"]),
        ("Status", "Status", 1, 2, ["Active", "Inactive"]),
    ],
    "Service usage": [
        ("Frequency of use", "Calls", 0, 255),
        ("Seconds of Use", "Call time (sec)", 0, 17090),
        ("Frequency of SMS", "SMS sent", 0, 522),
        ("Distinct Called Numbers", "Distinct numbers", 0, 97),
    ],
    "Account details": [
        ("Complains", "Complaint", 0, 1, ["No", "Yes"]),
        ("Call Failure", "Failed calls", 0, 36),
        ("Charge Amount", "Charge (0–10)", 0, 10),
        ("Customer Value", "Customer value", 0, 2165.28),
    ],
}
# Held-out records 121 and 28, without their target labels.
EXAMPLES = [
    dict(zip(FIELDS, row, strict=True)) for row in (
        [5, 0, 35, 0, 6658, 72, 103, 35, 1, 1, 25, 766.35],
        [0, 0, 36, 0, 133, 2, 0, 2, 1, 2, 30, 5.4],
    )
]


@st.cache_resource
def load_model():
    return joblib.load(ROOT / "ml" / "model.joblib")


def predict(values):
    if not isinstance(values, dict):
        return {"error": "Please enter a customer profile."}
    for group in GROUPS.values():
        for name, label, low, high, *_ in group:
            v = values.get(name)
            if (type(v) not in (int, float) or not low <= v <= high
                    or not isfinite(v) or (name != "Customer Value" and int(v) != v)):
                return {"error": f"Check {label}: expected {low} to {high}."}
    if values["Frequency of use"] == 0 and (values["Seconds of Use"] or values["Distinct Called Numbers"]):
        return {"error": "With zero calls, set call time and distinct numbers to zero."}
    frame = pd.DataFrame([values], columns=FIELDS)
    return {"churn": int(load_model().predict(frame)[0])}


def submit():
    values = st.session_state["predictor"]["submit"]
    st.session_state.response = {"values": values, **predict(values)}


font = b64encode((UI / "fonts" / "SpaceGrotesk.ttf").read_bytes()).decode()
st.html(f"""<style>
@font-face {{font-family:SpaceGrotesk;src:url(data:font/ttf;base64,{font});font-weight:600}}
[data-testid="stMainBlockContainer"] {{padding:0 4% 1rem;max-width:1240px}}
[data-testid="stHeader"]:empty {{pointer-events:none;background:transparent}}
body:has([data-testid="stToolbar"]) [data-testid="stMainBlockContainer"] {{padding-top:3.75rem}}
</style>""")
predictor = st.components.v2.component(
    "churn_predictor",
    html=(UI / "view.html").read_text(),
    css=(UI / "style.css").read_text(),
    js=(UI / "view.js").read_text(),
)
if "response" not in st.session_state:
    st.session_state.response = {"values": EXAMPLES[0], **predict(EXAMPLES[0])}
predictor(key="predictor", on_submit_change=submit, data={
    "groups": GROUPS, "examples": EXAMPLES, "response": st.session_state.response,
})
