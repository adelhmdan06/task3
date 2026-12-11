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
            compile_res = subprocess.run(
                ["javac", file.filename],
                cwd=temp_dir,
                capture_output=True,
                text=True,
                timeout=10
            )
            if compile_res.returncode != 0:
                return jsonify({
                    "output": "",
                    "error": f"Compilation Error:\n{compile_res.stderr}",
                    "exit_code": compile_res.returncode
                }), 200

            class_name = os.path.splitext(file.filename)[0]
            run_res = subprocess.run(
                ["java", class_name],
                cwd=temp_dir,
                capture_output=True,
                text=True,
                timeout=10
            )
            return jsonify({
                "output": run_res.stdout,
                "error": run_res.stderr,
                "exit_code": run_res.returncode
            }), 200
        except subprocess.TimeoutExpired:
            return jsonify({"error": "Execution timed out"}), 408
        except Exception as e:
            return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)