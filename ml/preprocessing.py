"""Week 4 feature engineering. Inputs use the original dataset codes."""
FIELDS = [
    "Call Failure", "Complains", "Subscription Length", "Charge Amount",
    "Seconds of Use", "Frequency of use", "Frequency of SMS",
    "Distinct Called Numbers", "Tariff Plan", "Status", "Age", "Customer Value",
]
BINARY = ["Complains", "Tariff Plan", "Status", "No Usage"]


def features(raw):
    x = raw[FIELDS].copy()
    for name in ("Tariff Plan", "Status"):
        x[name] = x[name].map({1: 0, 2: 1})
    x["No Usage"] = (x["Seconds of Use"] == 0).astype(int)
    calls = x["Frequency of use"]
    x["Avg Call Duration"] = x["Seconds of Use"].div(calls.where(calls > 0)).fillna(0)
    return x


def scale(frame, scaler):
    """Keep binary columns and the original feature order unchanged."""
    result = frame.copy()
    cols = list(scaler.feature_names_in_)
    result[cols] = scaler.transform(frame[cols])
    return result
