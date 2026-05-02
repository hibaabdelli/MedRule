"""
MedRule — Flask Web App
Routes: / (UI), /api/diagnose (POST), /api/metadata (GET)
"""

from flask import Flask, render_template, request, jsonify
from engine import run_inference, SYMPTOMS, DISEASES, DISEASE_LABELS, RULES

app = Flask(__name__)


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/metadata")
def metadata():
    """Return symptoms, diseases, rules for the frontend."""
    return jsonify({
        "symptoms": SYMPTOMS,
        "diseases": DISEASES,
        "disease_labels": DISEASE_LABELS,
        "rules": RULES,
    })


@app.route("/api/diagnose", methods=["POST"])
def diagnose():
    """
    POST body:
    {
        "symptoms": ["fever", "cough", ...],
        "method": "fwd_dfs" | "fwd_bfs" | "bwd_dfs" | "bwd_bfs",
        "goal": "covid"   (required for backward chaining)
    }
    """
    data = request.get_json(force=True)

    symptoms = data.get("symptoms", [])
    method   = data.get("method", "fwd_dfs")
    goal     = data.get("goal", "")

    if not symptoms:
        return jsonify({"error": "No symptoms provided"}), 400

    if method in ("bwd_dfs", "bwd_bfs") and not goal:
        return jsonify({"error": "Goal required for backward chaining"}), 400

    try:
        result = run_inference(method, symptoms, goal)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)