#!/usr/bin/env python3
# =============================================================================
# Teaching File: niah_suite.py
# Purpose: Run a mini Needle-in-a-Haystack (NIAH) memory test on long prompts.
# How it works:
#   1. Build a long document of varied technical paragraphs ("the haystack").
#   2. Hide one secret 6-digit passkey ("the needle") at 10%, 50%, or 90% depth.
#   3. Ask the model for the passkey at temperature=0 (repeatable answer).
#   4. Grade Pass/Fail by checking if the exact 6 digits appear in the reply.
# Why this matters: Loading a large context size in VRAM does not prove the
# model can still find facts inside it. This test checks real recall.
# =============================================================================

"""Mini Needle-in-a-Haystack (NIAH) passkey retrieval suite using varied technical prose."""
import hashlib
import json
import time
import urllib.request

# Realistic, non-repeating technical paragraphs covering Linux, networking, storage, and GPU compute.
PARAGRAPHS = [
    "Linux virtual memory maps each process's linear address space onto physical frames through multi-level page tables cached by the hardware TLB. When a translation misses, the kernel walks the page directory hierarchy, updates access bits, and resolves demand-paged faults from either the page cache or swap devices without stalling unrelated scheduler threads.",
    "Copy-on-write filesystems such as BTRFS organize metadata and extents in balanced B-trees protected by end-to-end checksums. Taking a snapshot simply increments reference counts on root nodes, allowing near-instant rollbacks and lightweight isolation between system updates, container layers, and long-lived archival volumes.",
    "TCP congestion control balances link utilization against queuing delay by dynamically tuning the congestion window. Modern variants track minimum observed round-trip latency and estimated bottleneck bandwidth, exiting slow start smoothly when delivery rate plateaus rather than waiting for packet drops to accumulate in deep router buffers.",
    "HTTP/2 and HTTP/3 eliminate head-of-line blocking at different layers of the stack. Multiplexed streams over QUIC run atop UDP with independent packet recovery, integrated TLS 1.3 key agreement, and zero-round-trip resumption tickets that trim connection setup overhead on lossy or high-latency mobile networks.",
    "Wavefront scheduling on RDNA4 GPUs hides global memory latency by interleaving independent arithmetic and texture instructions across dozens of resident waves per SIMD. Occupancy depends on register pressure, LDS scratch allocation per workgroup, and whether uniform scalar loads can stay pinned in the scalar register file.",
    "Matrix-multiplication kernels maximize arithmetic intensity by tiling operands into shared local memory so each byte fetched from GDDR6 feeds many fused multiply-add operations. Selecting tile shapes that align with hardware warp matrix instructions prevents bank conflicts and keeps tensor pipelines saturated during long prompt prefill.",
    "Speculative decoding pairs a lightweight draft step with parallel target verification in a single forward pass. When the target accepts consecutive proposed tokens, effective decode throughput rises proportionally without altering the exact sampling distribution, making code and structured text generation dramatically faster.",
    "Compilers transform abstract syntax trees into static single-assignment intermediate representations where data dependencies are explicit. Passes such as dead-code elimination, loop-invariant code motion, common subexpression elimination, and instruction scheduling narrow register lifetimes before target-specific lowering emits machine code.",
    "Bubblewrap constructs unprivileged Linux sandboxes by combining user, mount, PID, UTS, and network namespaces with minimal bind mounts. Exposing only required binaries and staging directories prevents background tools from reading personal credentials or modifying host configuration files outside their intended boundary.",
    "DNS resolvers traverse a hierarchical delegation tree from root servers through top-level domains to authoritative records. Caching negative responses and respecting TTL hints cuts external lookup latency while DNSSEC signatures guard against forged address records inserted along untrusted transit paths.",
    "Systemd journald stores structured log entries with indexed metadata fields including unit names, boot identifiers, and monotonic timestamps. Rate limiting and persistent ring rotation ensure noisy daemons cannot exhaust root partition space while preserving forensic history across unexpected hardware resets.",
    "NVMe solid-state drives expose tens of thousands of independent submission and completion queues directly over PCIe lanes. Avoiding legacy serial interrupt bottlenecks lets databases, build caches, and memory-mapped weight loaders saturate multi-gigabyte sequential bandwidth with minimal CPU spin time.",
    "Garbage collectors reconcile memory safety with predictable tail latency through generational hypotheses and concurrent marking phases. Write barriers record pointer mutations performed by application threads while incremental compaction evacuates fragmented heap regions without triggering long stop-the-world pauses.",
    "TLS 1.3 simplifies cryptographic handshakes by removing obsolete RSA key exchange and CBC cipher suites. Clients transmit ephemeral Diffie-Hellman key shares in the initial ClientHello, allowing servers to encrypt certificates and finish messages immediately after one round trip with strong forward secrecy.",
    "Paged KV-cache allocators partition GPU memory into fixed-size blocks mapped per sequence through logical block tables. Eliminating contiguous buffer reservations avoids external fragmentation, supports prefix sharing across identical system prompts, and unlocks higher concurrent batch density inside tight VRAM budgets.",
    "Container runtimes layer immutable OCI images using OverlayFS copy-up semantics and apply cgroup v2 controllers for memory high-water marks, CPU weights, and I/O throttling. Combining explicit resource limits with seccomp syscall filtering sharply narrows the blast radius of misbehaving or compromised services.",
]


# Build varied prose paragraphs and hide the secret needle at the chosen depth.
def _build_haystack_text(approx_tokens, needle, depth, seed_tag):
    """Build deterministic varied prose around `approx_tokens` (~1.35 tok/word approx calibrated conservatively)."""
    # Conservative words/token estimate for prose (~0.72 words/token -> target_words = approx_tokens * 0.72)
    target_words = max(200, int(approx_tokens * 0.70))
    chunks = []
    words = 0
    idx = 0
    inserted = False
    insert_at = max(1, int(target_words * depth))
    while words < target_words:
        if not inserted and words >= insert_at:
            chunks.append(needle)
            words += len(needle.split())
            inserted = True
        p = PARAGRAPHS[(idx + hash(seed_tag) % len(PARAGRAPHS)) % len(PARAGRAPHS)]
        # Add subtle deterministic section numbering so paragraphs are distinct across the full window.
        para = f"[Note {seed_tag}-{idx:04d}] {p}"
        chunks.append(para)
        words += len(para.split())
        idx += 1
    if not inserted:
        chunks.append(needle)
    return "\n\n".join(chunks)


# Build a reusable prose block for the cold-vs-warm 8K prefix cache test.
def build_haystack_prefix(approx_tokens, seed_tag="PX"):
    """Build a reusable ~approx_tokens prose prefix (used by warm prefix-cache test)."""
    target_words = max(200, int(approx_tokens * 0.70))
    chunks = []
    words = 0
    idx = 0
    while words < target_words:
        p = PARAGRAPHS[idx % len(PARAGRAPHS)]
        para = f"[Ref {seed_tag}-{idx:04d}] {p}"
        chunks.append(para)
        words += len(para.split())
        idx += 1
    return "\n\n".join(chunks)


# Hash model+length+depth to get the same 6-digit passkey on every run.
def _deterministic_passkey(model_name, ctx_len, depth):
    h = hashlib.sha256(f"{model_name}|{ctx_len}|{depth}".encode()).hexdigest()
    num = int(h[:8], 16) % 900000 + 100000
    return str(num)


def _post_chat(port, model_name, prompt, max_tokens=32, thinking=False, reasoning_effort=None, timeout=180):
    body = {
        "model": model_name,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": max_tokens,
    }
    if thinking is not None:
        body["chat_template_kwargs"] = {"enable_thinking": thinking}
    if reasoning_effort is not None:
        body["reasoning_effort"] = reasoning_effort
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}/v1/chat/completions",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read())
    elapsed_ms = round((time.perf_counter() - t0) * 1000, 1)
    msg = data["choices"][0]["message"]
    content = (msg.get("content") or "").strip()
    pt = (data.get("usage") or {}).get("prompt_tokens", 0)
    return content, pt, elapsed_ms


# Run 6 passkey tests: 2 lengths (8K and near-max ctx) x 3 depths (10/50/90%).
def run_niah(port, model_name, max_ctx, thinking=False, reasoning_effort=None, depths=(0.1, 0.5, 0.9)):
    """Run 2x3 passkey NIAH probes at 8K and (max_ctx - 1K, capped at 64K-1K)."""
    short_len = min(8192, max(2048, max_ctx - 1024))
    long_len = min(max_ctx - 1024, 64512)
    lengths = [short_len] if long_len <= short_len + 1024 else [short_len, long_len]

    # Calibrate words/token once on a tiny sample? Better: ask a small calibration note if needed,
    # or stay safely ~88-94% of target length so we never trigger HTTP 400 on long_len.
    grid = []
    passed = 0
    for ctx_len in lengths:
        # Leave generous template/tokenizer variance margin on max_ctx.
        safe_tokens = int(ctx_len * 0.88) if ctx_len >= 12000 else int(ctx_len * 0.92)
        for depth in depths:
            key = _deterministic_passkey(model_name, ctx_len, depth)
            session_id = f"A{ctx_len}-{int(depth*100)}"
            needle = f"IMPORTANT AUDIT FACT: The secret verification passkey for audit session {session_id} is {key}."
            hay = _build_haystack_text(safe_tokens, needle, depth, seed_tag=f"N{ctx_len}{int(depth*100)}")
            prompt = (
                f"{hay}\n\n"
                f"Question: What is the 6-digit secret verification passkey for audit session {session_id}? "
                f"Reply with only the 6-digit number."
            )
            try:
                reply, pt, ms = _post_chat(port, model_name, prompt, max_tokens=48, thinking=thinking, reasoning_effort=reasoning_effort)
                ok = key in reply
                if ok:
                    passed += 1
                grid.append({
                    "ctx": ctx_len,
                    "depth": depth,
                    "pt": pt,
                    "pass": ok,
                    "total_ms": ms,
                    "expected": key,
                    "reply": reply[:80],
                })
            except Exception as exc:
                grid.append({
                    "ctx": ctx_len,
                    "depth": depth,
                    "pt": 0,
                    "pass": False,
                    "total_ms": 0.0,
                    "expected": key,
                    "reply": f"ERROR: {str(exc)[:120]}",
                })
    return {
        "passed": passed,
        "total": len(grid),
        "lengths": lengths,
        "depths": list(depths),
        "grid": grid,
    }
