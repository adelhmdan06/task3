import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TEMP_DIR = "/tmp/code_files"
os.makedirs(TEMP_DIR, exist_ok=True)

EXECUTORS = {
    ".py": "http://python-executor:5000/execute",
    ".java": "http://java-executor:5000/execute",
    ".dart": "http://dart-executor:5000/execute",
}

@app.route("/upload", methods=["POST"])
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "No file part in the request"}), 400

    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "No file selected"}), 400

    filepath = os.path.join(TEMP_DIR, file.filename)
    file.save(filepath)
    return jsonify({"message": f"File '{file.filename}' saved successfully"}), 200

@app.route("/execute", methods=["GET"])
def execute_code():
    files = os.listdir(TEMP_DIR)
    if not files:
        return jsonify({"error": "No code files found in temporary directory"}), 404

    target_file = request.args.get("filename")
    files_to_run = [target_file] if target_file else files

    results = {}
    for filename in files_to_run:
        filepath = os.path.join(TEMP_DIR, filename)
        if not os.path.exists(filepath):
            results[filename] = {"error": "File not found"}
            continue

        _, ext = os.path.splitext(filename)
        executor_url = EXECUTORS.get(ext)

        if not executor_url:
            results[filename] = {"error": f"Unsupported file extension: {ext}"}
            continue

        try:
            with open(filepath, "rb") as f:
                response = requests.post(executor_url, files={"file": (filename, f)})
            results[filename] = response.json()
        except Exception as e:
            results[filename] = {"error": str(e)}

    return jsonify(results), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)