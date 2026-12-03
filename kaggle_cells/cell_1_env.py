# Cell 1 - Environment report (records hardware and software for the paper)

import os
os.environ["PYTORCH_CUDA_ALLOC_CONF"] = "expandable_segments:True"   # less GPU memory fragmentation; must be set before torch starts
import json, platform, subprocess, sys, shutil, datetime

def run(cmd):
    try:
        return subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=60).stdout.strip()
    except Exception as e:
        return f"unavailable ({e})"

report = {
    "timestamp_utc": datetime.datetime.utcnow().isoformat() + "Z",
    "python": sys.version.split()[0],
    "os": platform.platform(),
    "cpu_model": run("lscpu | grep 'Model name' | sed 's/Model name:\\s*//'"),
    "cpu_cores": os.cpu_count(),
    "ram_total": run("free -h | awk '/Mem:/ {print $2}'"),
    "disk_working_free": f"{shutil.disk_usage('/kaggle/working').free / 1e9:.1f} GB",
    "gpu": run("nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader"),
    "cuda_runtime_nvcc": run("nvcc --version | tail -n 1"),
    # Only selected, non-secret settings are recorded:
    "kaggle_run_type": os.environ.get("KAGGLE_KERNEL_RUN_TYPE", "not set"),
    "kaggle_docker_image": os.environ.get("KAGGLE_DOCKER_IMAGE", "not set"),
}

try:
    import torch
    report["torch"] = torch.__version__
    report["torch_cuda"] = torch.version.cuda
    report["cuda_available"] = torch.cuda.is_available()
    report["gpu_count"] = torch.cuda.device_count()
except ImportError:
    report["torch"] = "not installed"

for pkg in ["transformers", "numpy", "pandas", "scipy"]:
    try:
        report[pkg] = __import__(pkg).__version__
    except ImportError:
        report[pkg] = "not installed"

os.makedirs("/kaggle/working/results", exist_ok=True)
with open("/kaggle/working/results/env_report.json", "w") as f:
    json.dump(report, f, indent=2)

for k, v in report.items():
    print(f"{k:22s}: {v}")
print("\nSaved to /kaggle/working/results/env_report.json")