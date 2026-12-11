import io
import requests
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

ROUTER_URL = "http://localhost:5000"

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Multi-Language Code Execution Client</title>
    <style>
        body { font-family: Arial, sans-serif; max-width: 900px; margin: 30px auto; padding: 0 20px; background: #f4f6f9; }
        h1 { color: #222; }
        .card { background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 6px rgba(0,0,0,0.1); margin-bottom: 20px; }
        label { font-weight: bold; display: block; margin-top: 10px; }
        select, input, textarea { width: 100%; padding: 10px; margin-top: 5px; border: 1px solid #ccc; border-radius: 5px; box-sizing: border-box; font-family: monospace; }
        textarea { height: 180px; font-size: 14px; }
        button { margin-top: 15px; padding: 10px 18px; border: none; border-radius: 5px; cursor: pointer; font-size: 15px; font-weight: bold; }
        .btn-run { background: #0066cc; color: white; }
        .btn-test { background: #198754; color: white; }
        pre { background: #1e1e1e; color: #d4d4d4; padding: 15px; border-radius: 6px; overflow-x: auto; white-space: pre-wrap; }
    </style>
</head>
<body>
    <h1>Flask Client - Multi-Language Code Executor</h1>

    <div class="card">
        <h3>1. Interactive Code Execution</h3>
        <label for="lang">Select Language:</label>
        <select id="lang" onchange="loadTemplate()">
            <option value="python">Python (.py)</option>
            <option value="java">Java (.java)</option>
            <option value="dart">Dart (.dart)</option>
        </select>

        <label for="filename">File Name:</label>
        <input type="text" id="filename" value="main.py">

        <label for="code">Source Code:</label>
        <textarea id="code">print("Hello from Python via Flask Client!")
for i in range(1, 4):
    print(f"Step {i}")</textarea>

        <button class="btn-run" onclick="runSingle()">Upload & Execute Code</button>
    </div>

    <div class="card">
        <h3>2. Automated Test Suite (All Languages & Error Cases)</h3>
        <p>Tests valid execution, compilation errors, and runtime errors across Python, Java, and Dart.</p>
        <button class="btn-test" onclick="runAllTests()">Run All Automated Tests</button>
    </div>

    <div class="card">
        <h3>Execution Result:</h3>
        <pre id="result">Waiting for execution...</pre>
    </div>

    <script>
        const templates = {
            python: {
                filename: "main.py",
                code: 'print("Hello from Python via Flask Client!")\\nfor i in range(1, 4):\\n    print(f"Step {i}")'
            },
            java: {
                filename: "Main.java",
                code: 'public class Main {\\n    public static void main(String[] args) {\\n        System.out.println("Hello from Java via Flask Client!");\\n        System.out.println("Sum: " + (15 + 25));\\n    }\\n}'
            },
            dart: {
                filename: "main.dart",
                code: 'void main() {\\n  var items = ["Docker", "Flask", "Dart"];\\n  print("Hello from Dart via Flask Client: $items");\\n}'
            }
        };

        function loadTemplate() {
            const lang = document.getElementById("lang").value;
            document.getElementById("filename").value = templates[lang].filename;
            document.getElementById("code").value = templates[lang].code;
        }

        async function runSingle() {
            const resultBox = document.getElementById("result");
            resultBox.textContent = "Sending code to Router...";
            const payload = {
                filename: document.getElementById("filename").value,
                code: document.getElementById("code").value
            };
            const res = await fetch("/submit", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await res.json();
            resultBox.textContent = JSON.stringify(data, null, 2);
        }

        async function runAllTests() {
            const resultBox = document.getElementById("result");
            resultBox.textContent = "Running all test cases across Python, Java, and Dart containers...";
            const res = await fetch("/test-all");
            const data = await res.json();
            resultBox.textContent = JSON.stringify(data, null, 2);
        }
    </script>
</body>
</html>
"""

def send_and_execute(filename: str, code: str) -> dict:
    try:
        file_obj = io.BytesIO(code.encode("utf-8"))
        upload_res = requests.post(
            f"{ROUTER_URL}/upload",
            files={"file": (filename, file_obj)},
            timeout=10
        )
        if upload_res.status_code != 200:
            return {"step": "upload", "status": upload_res.status_code, "detail": upload_res.text}

        exec_res = requests.get(
            f"{ROUTER_URL}/execute",
            params={"filename": filename},
            timeout=15
        )
        return exec_res.json().get(filename, exec_res.json())
    except requests.exceptions.RequestException as e:
        return {"error": f"Connection to Router failed: {str(e)}"}

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HTML_PAGE)

@app.route("/submit", methods=["POST"])
def submit_code():
    data = request.get_json()
    filename = data.get("filename", "").strip()
    code = data.get("code", "")
    if not filename or not code:
        return jsonify({"error": "Filename and code are required"}), 400
    result = send_and_execute(filename, code)
    return jsonify({"file": filename, "execution": result}), 200

@app.route("/test-all", methods=["GET"])
def test_all_cases():
    test_cases = [
        {
            "case": "1. Python - Valid Code",
            "filename": "test_valid.py",
            "code": 'print("Python calculation:", 6 * 7)'
        },
        {
            "case": "2. Python - Runtime Error (Division by Zero)",
            "filename": "test_error.py",
            "code": 'print(10 / 0)'
        },
        {
            "case": "3. Java - Valid Code",
            "filename": "TestValid.java",
            "code": 'public class TestValid { public static void main(String[] args) { System.out.println("Java calculation: " + (6 * 7)); } }'
        },
        {
            "case": "4. Java - Compilation Error (Missing Semicolon)",
            "filename": "TestCompileErr.java",
            "code": 'public class TestCompileErr { public static void main(String[] args) { System.out.println("Broken") } }'
        },
        {
            "case": "5. Dart - Valid Code",
            "filename": "test_valid.dart",
            "code": 'void main() { print("Dart calculation: ${6 * 7}"); }'
        },
        {
            "case": "6. Dart - Compile/Type Error",
            "filename": "test_error.dart",
            "code": 'void main() { int number = "not_an_int"; print(number); }'
        }
    ]

    report = {}
    for tc in test_cases:
        report[tc["case"]] = send_and_execute(tc["filename"], tc["code"])

    return jsonify(report), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)