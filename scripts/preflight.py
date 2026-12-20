import json, os, platform, shutil, socket, time, urllib.request
from pathlib import Path
import psutil

print("=== BARQ AI / GITHUB RUNNER PREFLIGHT ===")
print("platform:", platform.platform())
print("python:", platform.python_version())
print("runner:", os.getenv("RUNNER_NAME", "unknown"))
print("github_actions:", os.getenv("GITHUB_ACTIONS", "false"))
print("cpu_logical:", psutil.cpu_count(logical=True))
print("cpu_physical:", psutil.cpu_count(logical=False))
vm = psutil.virtual_memory()
print("ram_total_gb:", round(vm.total / 1024**3, 2))
print("ram_available_gb:", round(vm.available / 1024**3, 2))
print("disk_free_gb:", round(shutil.disk_usage(os.getcwd()).free / 1024**3, 2))
try:
    socket.getaddrinfo("huggingface.co", 443)
    dns_ok = True
except Exception as e:
    dns_ok = False
    print("dns_error:", repr(e))
print("huggingface_dns_ok:", dns_ok)
url = "https://huggingface.co/"
try:
    req = urllib.request.Request(url, headers={"User-Agent": "BarqAI-preflight/2.0"})
    start = time.perf_counter()
    with urllib.request.urlopen(req, timeout=20) as r:
        payload = r.read(1024 * 1024)
        elapsed = max(time.perf_counter() - start, 0.001)
        actual = len(payload)
        print("network_probe:", json.dumps({"ok": True, "bytes_received": actual, "elapsed_seconds": round(elapsed, 3), "estimated_mbps": round(actual * 8 / elapsed / 1_000_000, 2), "http_status": r.status}))
except Exception as e:
    print("network_probe:", json.dumps({"ok": False, "error": repr(e)}))
if not dns_ok:
    raise SystemExit("Preflight failed: Hugging Face DNS is unavailable")
