# Multi-Language Code Execution System (Docker & Flask)

A containerized multi-language code execution system built with **Docker**, **Docker Compose**, and **Flask**. The system isolates and executes **Python**, **Java**, and **Dart** source files across dedicated **Alpine Linux** containers, coordinated by a central Router container and tested via a Flask web client.

---

## System Architecture

The system consists of **four Docker containers** connected via a private Docker bridge network (`executor-net`), plus a **Flask Client** for interactive and automated testing:

1. **Flask Client (`client/app.py` – Port `5001`)**: Provides a web UI and an automated test suite that sends source code to the Router and displays execution results.
2. **Router Container (`router` – Port `5000`)**:
   * Receives uploaded source files via `POST /upload` and stores them in a temporary directory (`/tmp/code_files`).
   * Reads saved files on `GET /execute`, inspects each file extension (`.py`, `.java`, `.dart`), and forwards the file to the matching executor container over the internal Docker network.
3. **Python Executor (`python-executor` – Internal Port `5000`)**: Runs `.py` files using the Alpine-installed `python3` interpreter.
4. **Java Executor (`java-executor` – Internal Port `5000`)**: Compiles `.java` files with `javac` and runs the resulting bytecode with `java` using **OpenJDK 17**.
5. **Dart Executor (`dart-executor` – Internal Port `5000`)**: Executes `.dart` files using the **Dart SDK** (`dart run`) configured with compatibility libraries (`gcompat`, `libc6-compat`) on Alpine Linux.

> **Isolation & Safety:** Each executor runs code inside a fresh temporary directory with a 10-second execution timeout and returns structured JSON containing `output`, `error`, and `exit_code`.

---

## Project Structure

```text
code-executor/
├── docker-compose.yml          # Orchestrates the 4 containers and shared bridge network
├── run.sh                      # Builds containers, starts services, and runs curl tests
├── README.md                   # Project documentation
├── client/
│   └── app.py                  # Flask web client & automated test suite (port 5001)
├── router/
│   ├── app.py                  # Flask router (/upload and /execute endpoints)
│   ├── Dockerfile              # Alpine 3.20 + Python 3 + Flask & Requests
│   └── requirements.txt
├── python-executor/
│   ├── app.py                  # Executes Python code via subprocess
│   ├── Dockerfile              # Alpine 3.20 + Python 3 + Flask
│   └── requirements.txt
├── java-executor/
│   ├── app.py                  # Compiles & runs Java code via javac/java
│   ├── Dockerfile              # Alpine 3.20 + OpenJDK 17 + Python 3 + Flask
│   └── requirements.txt
└── dart-executor/
    ├── app.py                  # Runs Dart code via dart run
    ├── Dockerfile              # Multi-stage: Dart SDK on Alpine 3.20 + Flask
    └── requirements.txt
```

---

## Prerequisites

* **Docker** and **Docker Compose** (Docker Desktop running on Windows/macOS, or Docker Engine on Linux)
* **Python 3** with `flask` and `requests` installed locally (to run the Flask Client)
* **Bash** (e.g., Git Bash on Windows) to execute `run.sh`

---

## Quick Start (Docker Containers)

### Option 1: Automated Build, Run, and `curl` Test
From the project root directory (`code-executor/`), run:

```bash
chmod +x run.sh
./run.sh
```

This script builds all four Alpine images, starts the containers in detached mode, uploads sample Python, Java, and Dart files, executes them through the Router, and prints the JSON results.

### Option 2: Manual Docker Compose Commands
```bash
# Build and start containers
docker compose up --build -d

# Verify all 4 containers are running
docker ps
```

---

## API Reference

### Router Service (`http://localhost:5000`)

| Endpoint | Method | Parameters / Body | Description |
| :--- | :--- | :--- | :--- |
| `/upload` | `POST` | `multipart/form-data` (`file`) | Saves an uploaded `.py`, `.java`, or `.dart` file to `/tmp/code_files`. |
| `/execute` | `GET` | Optional query param: `?filename=<name>` | Forwards a specific file (or all saved files if omitted) to the matching language executor and returns the JSON output. |

#### Example `curl` Usage
```bash
# Upload a Python file
curl -X POST -F "file=@test.py" http://localhost:5000/upload

# Execute a specific file
curl -X GET "http://localhost:5000/execute?filename=test.py"

# Execute all uploaded files
curl -X GET http://localhost:5000/execute
```

#### Example JSON Response
```json
{
  "test.py": {
    "output": "Hello from Python container!\n",
    "error": "",
    "exit_code": 0
  }
}
```

### Language Executors (`http://<service-name>:5000`)
Each executor exposes `POST /execute` (accessible only inside `executor-net`), accepting a `multipart/form-data` file upload and returning `{ "output", "error", "exit_code" }`.

---

## Running the Flask Client & Test Suite

1. Ensure the four Docker containers are running (`docker compose up -d`).
2. Install local client dependencies if needed:
   ```bash
   pip install flask requests
   ```
3. Start the Flask client:
   ```bash
   python client/app.py
   ```
4. Open **`http://localhost:5001`** in your browser.

### Covered Test Scenarios (`/test-all`)

| Language | Test Case | Expected Behavior |
| :--- | :--- | :--- |
| **Python** | Valid script (`test_valid.py`) | Returns stdout result with `exit_code: 0`. |
| **Python** | Division by zero (`test_error.py`) | Captures `ZeroDivisionError` in `error` with non-zero `exit_code`. |
| **Java** | Valid class (`TestValid.java`) | Compiles with `javac`, runs with `java`, returns output (`exit_code: 0`). |
| **Java** | Syntax error (`TestCompileErr.java`) | Stops at compile step and returns `Compilation Error` details. |
| **Dart** | Valid program (`test_valid.dart`) | Executes with `dart run` and returns stdout (`exit_code: 0`). |
| **Dart** | Type error (`test_error.dart`) | Captures Dart compile/type error in `error` with non-zero `exit_code`. |

---

## Stopping & Cleanup

To stop and remove the running containers and network:

```bash
docker compose down
```