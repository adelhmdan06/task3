import os
import subprocess
import tempfile
from flask import Flask, request, jsonify

app = Flask(__name__)

@app.route("/execute", methods=["POST"])
def execute():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]
    with tempfile.TemporaryDirectory() as temp_dir:
        filepath = os.path.join(temp_dir, file.filename)
        file.save(filepath)

        try:
            result = subprocess.run(
                ["dart", "run", filepath],
                capture_output=True,
                text=True,
                timeout=10
            )
            return jsonify({
                "output": result.stdout,
                "error": result.stderr,
                "exit_code": result.returncode
            }), 200
        except subprocess.TimeoutExpired:
            return jsonify({"error": "Execution timed out"}), 408
        except Exception as e:
            return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)