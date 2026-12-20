# Architecture and runtime flow

```text
GitHub Actions runner (temporary Ubuntu VM)
  ├─ preflight.py: CPU / RAM / disk / DNS / short HTTPS throughput probe
  ├─ pip: FastAPI + llama-cpp-python
  ├─ Hugging Face: Qwen2.5-0.5B-Instruct Q4_K_M (~491 MB)
  ├─ npm ci && npm run build: React/Vite
  ├─ FastAPI loads GGUF into RAM
  └─ cloudflared Quick Tunnel
       └─ public HTTPS URL -> FastAPI -> React static assets + /api/chat
```

The access token is generated per run. The UI reads it from the URL fragment (`#token=...`) and sends it as a bearer token to API endpoints. The fragment is not included in HTTP requests.

The `/health` endpoint is intentionally unauthenticated for workflow health checks and reveals only whether the model loaded and its filename. Chat and status endpoints require the bearer token.
