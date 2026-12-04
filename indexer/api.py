from flask import Flask, jsonify, request
from flask_cors import CORS
import traceback

from query_claim import evaluate_claim

app = Flask(__name__)

CORS(
    app,
    resources={r"/*": {"origins": "*"}},
    supports_credentials=False,
)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.post("/check-claim")
def check_claim():
    try:
        data = request.get_json(silent=True) or {}
        claim = str(data.get("claim", "")).strip()

        if not claim:
            return jsonify({"error": "claim is required"}), 400

        result = evaluate_claim(claim)

        return jsonify({
            "claim": claim,
            "status": result.get("status", "no_match"),
            "confidence": result.get("confidence", 0.0),
            "match": result.get("match"),
        }), 200

    except Exception as e:
        traceback.print_exc()
        return jsonify({
            "error": str(e),
            "status": "server_error"
        }), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001, debug=True)