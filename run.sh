#!/bin/bash

echo "1. Building and starting Docker containers..."
docker compose up --build -d

echo "Waiting 3 seconds for Flask servers to start..."
sleep 3

echo "2. Creating sample code files for Python, Java, and Dart..."
cat << 'EOF' > test.py
print("Hello from Python container!")
EOF

cat << 'EOF' > Hello.java
public class Hello {
    public static void main(String[] args) {
        System.out.println("Hello from Java container!");
    }
}
EOF

cat << 'EOF' > test.dart
void main() {
  print("Hello from Dart container!");
}
EOF

echo "3. Uploading files to the Router (POST /upload)..."
curl -s -X POST -F "file=@test.py" http://localhost:5000/upload
echo ""
curl -s -X POST -F "file=@Hello.java" http://localhost:5000/upload
echo ""
curl -s -X POST -F "file=@test.dart" http://localhost:5000/upload
echo ""

echo "4. Executing code via the Router (GET /execute)..."
curl -s -X GET http://localhost:5000/execute
echo ""

rm -f test.py Hello.java test.dart