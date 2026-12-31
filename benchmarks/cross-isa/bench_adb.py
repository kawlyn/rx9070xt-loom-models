#!/usr/bin/env python3
"""Drive an Android llama-server over USB ADB (adb forward) and log standardized JSONL."""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import time

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPT_DIR)
import bench_cross_isa as bci


def adb(serial, *args, timeout=30):
    return subprocess.run(
        ["adb", "-s", serial, *args],
        capture_output=True, text=True, timeout=timeout,
    )


def get_remote_rss_mb(serial):
    r = adb(serial, "shell", "pid=$(pidof llama-server); [ -n \"$pid\" ] && grep -E 'VmHWM|VmRSS' /proc/$pid/status")
    hwm, rss = None, None
    for line in (r.stdout or "").splitlines():
        if line.startswith("VmHWM:"):
            hwm = round(int(line.split()[1]) / 1024.0, 1)
        elif line.startswith("VmRSS:"):
            rss = round(int(line.split()[1]) / 1024.0, 1)
    return hwm or rss


def run_one(args, draft_path, drafter_name, n_max):
    adb(args.serial, "shell", "pkill -f llama-server || true")
    adb(args.serial, "forward", f"tcp:{args.port}", f"tcp:{args.port}")

    cmd_parts = [
        f"LD_LIBRARY_PATH={args.bin_dir}:/vendor/lib64:/system/lib64",
        f"{args.bin_dir}/llama-server",
        "-m", args.model_path,
        "--host", "127.0.0.1",
        "--port", str(args.port),
        "-c", str(args.ctx),
        "--jinja",
        "-t", str(args.threads),
        "-ngl", str(args.ngl),
        "-fa", "auto",
        *([] if args.repack else ["--no-repack"]),
        "--no-warmup",
        "-ctk", "q8_0", "-ctv", "q8_0",
        *(["--min-p", "0"] if args.model == "minicpm5-15b-a2.5b" else []),
    ]
    if draft_path:
        cmd_parts.extend([
            "--spec-type", args.spec_type,
            "--spec-draft-model", draft_path,
            "--spec-draft-n-max", str(n_max),
            "--spec-draft-ngl", str(args.ngl),
        ])
    remote_cmd = " ".join(cmd_parts) + " >/data/local/tmp/llama_srv.log 2>&1"
    print(f"[adb] {remote_cmd}", flush=True)
    proc = subprocess.Popen(["adb", "-s", args.serial, "shell", remote_cmd])
    try:
        ok, load_s = bci.wait_server_ready(args.port, proc, timeout=180)
        if not ok:
            tail = adb(args.serial, "shell", "tail -n 30 /data/local/tmp/llama_srv.log").stdout
            raise RuntimeError(f"Android llama-server failed ({load_s}s): {tail}")
        print(f"  ready in {load_s}s", flush=True)

        # Warmup
        bci.stream_chat(args.port, "Say hi.", max_tokens=16, thinking=False)

        cases = {}
        for cname, prompt, mt in [
            ("essay", bci.ESSAY_PROMPT, args.max_tokens),
            ("code", bci.CODE_PROMPT, args.max_tokens),
            ("1k_pp", bci.make_prompt(args.pp_tokens) + "\n\nReply with one sentence describing what the word bridge means.", 24),
        ]:
            m = bci.stream_chat(args.port, prompt, max_tokens=mt, thinking=False)
            cases[cname] = m
            acc_s = f" acc={m['draft_acceptance_rate']:.3f}" if m["draft_acceptance_rate"] is not None else ""
            print(
                f"    [{cname:5s}] pt={m['pt']:4d} ct={m['ct']:3d} "
                f"pp={m['prompt_tps']:6.1f} gen={m['gen_tps']:5.1f} ttft={m['ttft_ms']:6.1f}ms{acc_s}",
                flush=True,
            )
        peak_ram_mb = get_remote_rss_mb(args.serial)
    finally:
        adb(args.serial, "shell", "pkill -f llama-server || true")
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()

    total_draft_n = sum(c["draft_n"] for c in cases.values() if c.get("draft_n"))
    total_draft_acc = sum(c["draft_n_accepted"] for c in cases.values() if c.get("draft_n_accepted") is not None)
    overall_acc = round(total_draft_acc / total_draft_n, 4) if total_draft_n > 0 else None

    rec = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "model": args.model,
        "quant": args.quant,
        "drafter": drafter_name if draft_path else "none",
        "node": args.node,
        "isa": "aarch64-armv9",
        "backend": args.backend,
        "prompt_tps": cases["1k_pp"]["prompt_tps"],
        "gen_tps": round((cases["essay"]["gen_tps"] + cases["code"]["gen_tps"]) / 2.0, 2),
        "draft_acceptance_rate": overall_acc,
        "peak_ram_mb": peak_ram_mb,
        "watts": None,
        "meta": {
            "mode": "llama-server",
            "transport": "adb-usb",
            "ctx": args.ctx,
            "threads": args.threads,
            "spec_type": args.spec_type if draft_path else "none",
            "spec_draft_n_max": n_max if draft_path else 0,
            "load_s": load_s,
            "essay_tps": cases["essay"]["gen_tps"],
            "code_tps": cases["code"]["gen_tps"],
            "1k_pp_tps": cases["1k_pp"]["prompt_tps"],
            "draft_n": total_draft_n or None,
            "draft_n_accepted": total_draft_acc if total_draft_n else None,
        },
    }
    bci.append_jsonl(args.output, rec)
    print(f"[saved] {args.output} -> {json.dumps({k: rec[k] for k in ('node','drafter','prompt_tps','gen_tps','draft_acceptance_rate','peak_ram_mb')})}", flush=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--serial", required=True)
    p.add_argument("--node", default="dragoon-y700")
    p.add_argument("--backend", default="cpu-armv9")
    p.add_argument("--model", default="nemotron-3.5-bolt-e4b-4gb")
    p.add_argument("--quant", default="Q4_K_M")
    p.add_argument("--model-path", required=True)
    p.add_argument("--draft-path", default=None)
    p.add_argument("--drafter-name", default="Bolt-E4B-4GB-DFlash-Q8_0")
    p.add_argument("--spec-type", default="draft-dflash")
    p.add_argument("--n-max-list", default="0,2,3", help="Comma-separated n-max values (0 = base no drafter)")
    p.add_argument("--repack", action="store_true", help="Enable KleidiAI weight repacking (omit --no-repack)")
    p.add_argument("--bin-dir", default="/data/local/tmp/llama", help="Remote directory containing llama-server")
    p.add_argument("--ngl", type=int, default=0, help="GPU layers to offload (-ngl)")
    p.add_argument("--ctx", type=int, default=4096)
    p.add_argument("--threads", type=int, default=6)
    p.add_argument("--max-tokens", type=int, default=128)
    p.add_argument("--pp-tokens", type=int, default=1000)
    p.add_argument("--port", type=int, default=18092)
    p.add_argument("--output", default=os.path.join(SCRIPT_DIR, "results.jsonl"))
    args = p.parse_args()

    for n in [int(x) for x in args.n_max_list.split(",") if x.strip()]:
        if n == 0:
            run_one(args, None, "none", 0)
        else:
            run_one(args, args.draft_path, args.drafter_name, n)


if __name__ == "__main__":
    main()
