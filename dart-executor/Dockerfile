FROM dart:stable AS dart-sdk
FROM alpine:3.20

RUN apk add --no-cache python3 py3-pip gcompat libc6-compat libstdc++ libgcc

COPY --from=dart-sdk /usr/lib/dart /usr/lib/dart
ENV PATH="/usr/lib/dart/bin:${PATH}"

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir --break-system-packages -r requirements.txt

COPY app.py .

EXPOSE 5000

CMD ["python3", "app.py"]