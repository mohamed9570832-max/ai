import os
from pathlib import Path
from huggingface_hub import hf_hub_download

repo = "Qwen/Qwen2.5-0.5B-Instruct-GGUF"
filename = "qwen2.5-0.5b-instruct-q4_k_m.gguf"
out = Path(os.getenv("MODEL_DIR", "models"))
out.mkdir(parents=True, exist_ok=True)
print(f"Downloading {repo}/{filename} to GitHub runner: {out}")
path = hf_hub_download(repo_id=repo, filename=filename, local_dir=str(out))
size = Path(path).stat().st_size
print(f"Model ready: {path} ({size:,} bytes)")
