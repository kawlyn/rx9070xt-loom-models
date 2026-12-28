#!/usr/bin/env python3
"""Drive bench_v2.py's full v2 section suite (core/ITL/concurrency/prefix/NIAH/power/PPL/usability)
against directly-spawned servers (loom-serve / llama-server ROCm b12973 / llama-server Vulkan b12973)
instead of routing through Lemonade Server. Monkey-patches only lemonade_load/unload/version; every
measurement call is reused verbatim from bench_v2.

usage: bench_v2_direct.py BACKEND OUT LOG   (BACKEND: loom | llama | vulkan)
env:   DIRECT_GGUF (llama/vulkan legs), DIRECT_MODEL_JSON (loom leg), DIRECT_PORT (default 8199)
"""
import json
import os
import subprocess
import sys
import time
import urllib.request

SCRIPTS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS)
import bench_v2  # noqa: E402

PROJ = os.environ.get("LOOM_PROJ", os.path.abspath(os.path.join(SCRIPTS, "..", "..", "..")))
LOOM_ROOT = f"{PROJ}/.local/gemma4-12b-mtp-loom/loom-root-0.3.0"
LOOM_SERVE = f"{LOOM_ROOT}/.venv/bin/loom-serve"
ROCM_LLAMA = "/var/cache/lemonade/bin/llamacpp/rocm-stable/llama-b12973/llama-server"
VK_LLAMA = "/var/cache/lemonade/bin/llamacpp/vulkan/llama-server"
WHEELS = "/var/cache/lemonade/bin/therock-wheels/gfx1201-10.2.0/runtime_paths.txt"
PORT = int(os.environ.get("DIRECT_PORT", "8199"))
MODEL_JSON = os.environ["DIRECT_MODEL_JSON"]
GGUF = os.environ["DIRECT_GGUF"]

_proc = {"p": None}


def _port_free():
    import socket
    s = socket.socket()
    try:
        s.bind(("127.0.0.1", PORT))
        return True
    except OSError:
        return False
    finally:
        s.close()


def _stop():
    p = _proc["p"]
    if p is not None:
        p.terminate()
        try:
            p.wait(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.wait()
        _proc["p"] = None
    for _ in range(30):
        if _port_free():
            return
        time.sleep(1)


def _wait_ready(kind, timeout=600):
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < timeout:
        p = _proc["p"]
        if p is not None and p.poll() is not None:
            raise RuntimeError(f"server exited rc={p.returncode}")
        try:
            if kind == "loom":
                st = json.loads(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/v1/status", timeout=3).read())
                reg = st.get("data", [{}])[0].get("loom", {}).get("registration")
                if reg == "ready":
                    return True
                if reg == "failed":
                    raise RuntimeError("loom registration failed")
            else:
                with urllib.request.urlopen(f"http://127.0.0.1:{PORT}/health", timeout=3) as r:
                    if r.status == 200 and json.loads(r.read()).get("status") == "ok":
                        return True
        except RuntimeError:
            raise
        except Exception:
            pass
        time.sleep(0.5)
    raise RuntimeError("server not ready in time")


def _spawn(backend, ctx, np_slots, rows, prefill, max_tokens, model_name):
    _stop()
    t0 = time.perf_counter()
    if backend == "loom":
        dep = {"name": model_name, "model": {"path": MODEL_JSON, "preset": "chat"}}
        dep["definition"] = {
            "kind": "text",
            "rows": rows,
            "context_capacity": ctx,
            "prefill_capacity": prefill,
            "max_tokens": max_tokens,
        }
        import tempfile
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
            json.dump(dep, f)
            dep_path = f.name
        env = dict(os.environ)
        env.pop("LD_LIBRARY_PATH", None)
        env["HAL_AMD_GPU_ASSIGNMENT"] = "linux_device:226:128"
        cmd = [
            LOOM_SERVE, f"--model={dep_path}",
            "--device=amdgpu://?completion_spin_ns=4294967295",
            "--memory_bytes=15000000000",
            "--state_slab_bytes=4mib", "--weight_slab_bytes=64mib",
            f"--listen=127.0.0.1:{PORT}", "--workers=8",
        ]
        kind = "loom"
    elif backend in ("llama", "vulkan"):
        if backend == "llama":
            env = dict(os.environ)
            env["LD_LIBRARY_PATH"] = ":".join(open(WHEELS).read().split())
            LL = ROCM_LLAMA
        else:
            env = dict(os.environ)
            env.pop("LD_LIBRARY_PATH", None)
            env["MANGOHUD"] = "0"
            LL = VK_LLAMA
        cmd = [
            LL, "-m", GGUF, "--host", "127.0.0.1", "--port", str(PORT),
            "-c", str(ctx), "-ngl", "999", "-fa", "auto", "--no-webui",
        ]
        if np_slots and np_slots > 1:
            cmd += ["-np", str(np_slots)]
        kind = "llama"
    else:
        raise ValueError(backend)
    log = open(os.environ.get("DIRECT_SERVE_LOG", "/tmp/bench_direct_serve.log"), "w")
    _proc["p"] = subprocess.Popen(cmd, env=env, stdout=log, stderr=subprocess.STDOUT)
    _wait_ready(kind)
    return round(time.perf_counter() - t0, 2)


def lemonade_load(args, np_slots=1, override_ctx=None):
    ctx = override_ctx or args.ctx
    return _spawn(args.backend, ctx, np_slots, args.rows, args.prefill, args.max_tokens, args.model_name)


def lemonade_unload(port=None):
    _stop()


def get_lemonade_version(port=None):
    return "direct-b12973/loom-0.3.0"


def main():
    backend = sys.argv[1]
    out_path, log_path = sys.argv[2], sys.argv[3]
    bench_v2.get_lemonade_version = get_lemonade_version
    bench_v2.lemonade_load = lemonade_load
    bench_v2.lemonade_unload = lemonade_unload
    sys.argv = [
        "bench_v2.py",
        "--backend", backend,
        "--model-name", "Qwen/Qwen3.5-9B",
        "--ctx", os.environ.get("DIRECT_CTX", "16384"), "--rows", "4", "--prefill", "1024",
        "--thinking", "false",
        "--port", str(PORT),
        "--out", out_path, "--log", log_path,
    ]
    bench_v2.main()


if __name__ == "__main__":
    main()
