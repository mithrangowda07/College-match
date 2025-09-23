from __future__ import annotations

from pathlib import Path
from typing import Dict

from flask import Flask, jsonify, render_template, request

import pandas as pd

from recommendation import (
    DEFAULT_FALLBACK_ORDER,
    build_recommendations,
    load_data,
    recommendations_to_dicts,
)


def create_app() -> Flask:
    app = Flask(__name__)

    data_path = Path(__file__).parent / "cutoff_data.csv"
    # Lazy load data; keep in app config for reuse
    app.config["CUTOFF_DF"] = load_data(data_path)

    @app.route("/", methods=["GET", "POST"])
    def index():
        results = None
        error = None
        form_rank = ""
        form_category = ""

        if request.method == "POST":
            form_rank = request.form.get("rank", "").strip()
            form_category = request.form.get("category", "").strip().upper()
            try:
                rank_val = float(form_rank)
                if rank_val <= 0:
                    raise ValueError("Rank must be positive")
                recs = build_recommendations(
                    app.config["CUTOFF_DF"],
                    user_rank=rank_val,
                    user_category=form_category,
                    fallback_order=DEFAULT_FALLBACK_ORDER,
                )
                results = recommendations_to_dicts(recs)
            except Exception as exc:
                error = str(exc)

        # Provide list of distinct categories found in data
        categories = (
            app.config["CUTOFF_DF"]["category"].dropna().astype(str).str.upper().sort_values().unique().tolist()
        )
        return render_template(
            "index.html",
            results=results,
            error=error,
            categories=categories,
            form_rank=form_rank,
            form_category=form_category,
        )

    @app.post("/recommend")
    def recommend_api():
        try:
            payload: Dict = request.get_json(force=True)
            rank = float(payload.get("rank"))
            category = str(payload.get("category", "")).upper()
            if not category:
                return jsonify({"error": "category is required"}), 400
            if rank <= 0:
                return jsonify({"error": "rank must be positive"}), 400

            recs = build_recommendations(
                app.config["CUTOFF_DF"],
                user_rank=rank,
                user_category=category,
                fallback_order=DEFAULT_FALLBACK_ORDER,
            )
            return jsonify({"recommendations": recommendations_to_dicts(recs)})
        except Exception as exc:
            return jsonify({"error": str(exc)}), 400

    return app


app = create_app()

if __name__ == "__main__":
    # Allow running via: python app.py
    app.run(host="127.0.0.1", port=5000, debug=True)


