FROM ollama/ollama:latest
RUN apt-get update && apt-get install -y --no-install-recommends python3 && rm -rf /var/lib/apt/lists/*
COPY server.py /app/server.py
ENV OLLAMA_HOST=127.0.0.1:11434 MODEL=gpt-oss:20b PORT=8080 OLLAMA_MODELS=/models
EXPOSE 8080
ENTRYPOINT ["python3", "-u", "/app/server.py"]
