"""Serve one lead per request with the fitted preprocessing pipeline."""
from pathlib import Path
import json

from flask import Flask, request, jsonify
import joblib
import pandas as pd

root = Path(__file__).resolve().parent
model = joblib.load(root / "lead.joblib")
schema = json.loads((root / "schema.json").read_text())
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 16_384


@app.get("/health")
def health():
    return jsonify(ready=True, model=schema["model"])


def validate(row):
    if not isinstance(row, dict) or set(row) != set(schema["columns"]):
        return "Supply exactly the 13 predictor fields."
    for key, choices in schema["categories"].items():
        if row[key] not in choices:
            return f"Invalid category for {key}."
    for key in schema["bounds"]:
        value = row[key]
        if type(value) not in (int, float) or not 0 <= value <= 1e9:
            return f"Invalid number for {key}."
        if key != "page_views_per_visit" and int(value) != value:
            return f"Use a whole number for {key}."
    if not 1 <= row["age"] <= 120:
        return "Age is outside the accepted range."
    if row["website_visits"] == 0 and (
        row["time_spent_on_website"] or row["page_views_per_visit"]
    ):
        return "Zero visits require zero time and zero page views."


@app.post("/predict")
def predict():
    row = request.get_json(silent=True)
    error = validate(row)
    if error:
        return jsonify(error=error), 400
    x = pd.DataFrame([row], columns=schema["columns"])
    review = [k for k, (lo, hi) in schema["bounds"].items() if not lo <= row[k] <= hi]
    return jsonify(
        status=int(model.predict(x)[0]),
        score=round(float(model.predict_proba(x)[0, 1]), 6),
        outside_training_range=review,
    )
