# Ollama Cloud Server

Default model: gpt-oss:20b. No local Docker or model download required.

1. Extract ZIP and upload contents (including hidden .github directory) to a GitHub repository with main branch. If browser upload omits the workflow, use Add file > Create new file and name it `.github/workflows/docker.yml`, then paste its contents.
2. Create Docker Hub access token with write permission and a repository named ollama-cloud-server.
3. GitHub Settings > Secrets and variables > Actions: add DOCKERHUB_USERNAME and DOCKERHUB_TOKEN.
4. Actions > Publish Ollama server > Run workflow. Image: YOUR_USERNAME/ollama-cloud-server:latest.
5. On a GPU container host, deploy that image with HTTP port 8080, persistent volume mounted at /models, and environment variables API_KEY (a long random secret), MODEL (gpt-oss:20b), PORT (8080, or provider-assigned port). Use NVIDIA GPU support on the host. A 24 GB GPU is a reasonable starting point; actual needs depend on context and concurrency. CPU hosting requires substantial RAM and will be slower. Free Render is insufficient for this model.
6. Use the provider HTTPS endpoint; do not expose port 11434. Wait for /health to return ready:true. Initial model download is approximately 14 GB. Allow long startup or readiness delays. A restart reuses the persisted model. The image itself does not contain weights.
7. Set OLLAMA_URL and API_KEY in your local environment and run python test_api.py. No pip packages required. OpenAI-compatible base URL is HTTPS_ENDPOINT/v1. Only supported inference routes are exposed; model management is intentionally blocked.

For PowerShell:
```powershell
$env:OLLAMA_URL = 'https://your-server.example'
$env:API_KEY = 'your-secret'
python test_api.py
```

Use a private endpoint or HTTPS, provider rate limits and spending limits. This is a personal-use prototype, not a production multi-tenant gateway. Docker build and GPU inference have not been tested here. GPU hosting is billed separately.
