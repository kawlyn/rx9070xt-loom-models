#!/usr/bin/env python3
# =============================================================================
# Teaching File: ppl_probe.py
# Purpose: Check numerical quality (port integrity) between Loom and llama.cpp.
# Plain-English Terms:
#   - Perplexity (PPL): How "surprised" a model is by real text (lower = better).
#   - logprobs: Log probabilities for tokens, needed to calculate exact PPL.
#   - Greedy decoding (temperature=0): Always pick the single highest-score token.
# Graceful fallback:
#   hrx-loom v0.3.0 samples tokens on the GPU and does not send HTTP logprobs.
#   When logprobs are missing, this script cleanly returns status="n/a" instead
#   of crashing, and runs 8 greedy continuation prompts so we can measure how
#   closely Loom matches llama.cpp on the exact same GGUF model file.
# =============================================================================

"""Fixed 24-chunk PPL/logprobs probe with graceful fallback + greedy continuation parity."""
import json
import math
import urllib.error
import urllib.request

# 24 fixed encyclopedia/WikiText-2-style prose chunks (deterministic across runs and backends).
PPL_CHUNKS = [
    "In computer architecture, a cache is a hardware or software component that stores data so that future requests for that data can be served faster. The data stored in a cache might be the result of an earlier computation or a copy of data stored elsewhere.",
    "The history of Linux began in 1991 with the commencement of a personal project by Finnish student Linus Torvalds to create a new free operating system kernel. Since then, the resulting kernel has been marked by constant growth throughout its history.",
    "A graphics processing unit is a specialized electronic circuit designed to manipulate and alter memory to accelerate the creation of images in a frame buffer intended for output to a display device. Modern GPUs are efficient at manipulating computer graphics and parallel data.",
    "In mathematics, the Fourier transform is an integral transform that decomposes a function depending on space or time into functions depending on spatial or temporal frequency. It is widely used in signal processing, physics, and engineering analysis.",
    "The Roman Republic was the era of classical Roman civilization beginning with the overthrow of the Roman Kingdom and ending with the establishment of the Roman Empire. During this period, Rome expanded across the Mediterranean basin through diplomacy and warfare.",
    "Photosynthesis is a biological process used by many cellular organisms to convert light energy into chemical energy, which is stored in organic compounds that can later be metabolized through cellular respiration to fuel the organism's activities.",
    "The printing press is a mechanical device for applying pressure to an inked surface resting upon a print medium, thereby transferring the ink. Introduced to Europe in the mid-fifteenth century, it transformed literacy, science, and public communication.",
    "In networking, the Border Gateway Protocol is a standardized exterior gateway protocol designed to exchange routing and reachability information among autonomous systems on the Internet. It maintains a table of IP networks that designate reachability.",
    "Quantum mechanics is a fundamental theory in physics that provides a description of the physical properties of nature at the scale of atoms and subatomic particles. It serves as the foundation for quantum chemistry, quantum field theory, and solid-state physics.",
    "A suspension bridge is a type of bridge in which the deck is hung below suspension cables on vertical suspenders. The cables carry the weight of the deck to tall towers, which transmit the load down into anchorages seated securely in solid rock or concrete.",
    "The Industrial Revolution was the transition to new manufacturing processes in Great Britain, continental Europe, and the United States between the late eighteenth and early nineteenth centuries, replacing hand production with mechanized factory systems.",
    "In database theory, serializability is a key correctness property for concurrent transactions. A schedule is serializable if its final outcome matches the outcome of executing the same transactions serially in some order without overlapping operations.",
    "Plate tectonics is a scientific theory describing the large-scale motion of the plates making up Earth's lithosphere. Driven by mantle convection, slab pull, and ridge push, these moving plates generate earthquakes, volcanic arcs, and mountain ranges.",
    "The cello is a bowed string instrument of the violin family. Its four strings are usually tuned in perfect fifths from low C to A, giving it a deep, expressive voice frequently featured in chamber music, concertos, and orchestral repertoire.",
    "In cryptography, a hash function maps data of arbitrary size to fixed-size values. Cryptographic hashes are engineered to be one-way and collision-resistant, supporting digital signatures, password verification, and content-addressed storage trees.",
    "Coral reefs are diverse underwater ecosystems held together by calcium carbonate structures secreted by corals. Although they cover a small fraction of the ocean floor, reefs shelter a quarter of all marine species and buffer coastlines against storms.",
    "The Apollo program was the third human spaceflight program carried out by NASA, accomplishing the first crewed landings on the Moon. Its engineering breakthroughs in guidance computing, materials science, and systems testing shaped modern aerospace.",
    "In linguistics, morphology studies the internal structure of words and how morphemes combine to express grammatical features such as tense, number, and case. Agglutinative languages chain distinct affixes together, whereas analytic languages rely on word order.",
    "A steam turbine extracts thermal energy from pressurized steam and converts it into mechanical rotary motion. First patented in the late nineteenth century, steam turbines remain central to utility-scale electrical power generation worldwide.",
    "In ecology, keystone species exert a disproportionately large effect on their environment relative to their abundance. Removing a keystone predator or ecosystem engineer often triggers cascading shifts in population structure across an entire habitat.",
    "The Renaissance was a cultural movement that spanned roughly from the fourteenth to the seventeenth century, beginning in Florence and spreading across Europe. It revived classical scholarship while inspiring breakthroughs in perspective painting and anatomy.",
    "Floating-point arithmetic approximates real numbers with a significand and an exponent in a fixed number of bits. While it supports vast dynamic ranges, rounding errors accumulate across long reductions unless compensated summation techniques are applied.",
    "Hydroelectric dams convert the potential energy of stored water into electricity by channeling flow through penstocks to drive turbines. Beyond baseload generation, pumped-storage reservoirs act as giant mechanical batteries balancing intermittent renewables.",
    "In statistics, Bayes' theorem describes the probability of an event based on prior knowledge of conditions related to the event. It underpins modern inference methods that update beliefs systematically as new observational evidence arrives.",
]

PARITY_PROMPTS = [
    "Complete this sentence concisely: The main advantage of paged KV caches in GPU inference is",
    "Complete this sentence concisely: In Linux, BTRFS snapshots are fast because",
    "Complete this sentence concisely: The primary difference between TCP and UDP is",
    "Complete this sentence concisely: Speculative decoding accelerates autoregressive generation by",
    "Complete this sentence concisely: A doubly linked list enables O(1) LRU eviction because",
    "Complete this sentence concisely: TLS 1.3 reduces handshake latency compared to TLS 1.2 by",
    "Complete this sentence concisely: Compiler SSA form simplifies optimizations because",
    "Complete this sentence concisely: Flash attention lowers VRAM usage during long prefill by",
]


def _post(port, path, body, timeout=90):
    req = urllib.request.Request(
        f"http://127.0.0.1:{port}{path}",
        data=json.dumps(body).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read())


# Ask for logprobs=true to detect if this server supports HTTP logprobs.
def _probe_logprobs_chat(port, model_name, text):
    body = {
        "model": model_name,
        "messages": [{"role": "user", "content": text}],
        "temperature": 0,
        "max_tokens": 1,
        "logprobs": True,
        "top_logprobs": 1,
    }
    try:
        r = _post(port, "/v1/chat/completions", body, timeout=30)
    except Exception:
        return None
    ch = (r.get("choices") or [{}])[0]
    lp = ch.get("logprobs")
    if isinstance(lp, dict) and lp.get("content"):
        return lp["content"]
    return None


# Compute perplexity exp(average negative log-likelihood) if echo works.
def _llama_eval_ppl(port, model_name, chunks):
    """Score exact prompt NLL using llama-server /v1/completions echo+logprobs via Lemonade."""
    total_nll = 0.0
    total_toks = 0
    for chunk in chunks:
        # Try OpenAI /v1/completions with echo+logprobs (includes "model" so Lemonade can route it).
        try:
            r = _post(port, "/v1/completions", {
                "model": model_name,
                "prompt": chunk,
                "max_tokens": 1,
                "temperature": 0,
                "echo": True,
                "logprobs": 1,
            }, timeout=60)
            ch = (r.get("choices") or [{}])[0]
            lp = ch.get("logprobs") or {}
            tlp = lp.get("token_logprobs") or []
            for v in tlp[1:]:
                if isinstance(v, (int, float)) and math.isfinite(v):
                    total_nll += -v
                    total_toks += 1
        except Exception:
            break
    if total_toks == 0:
        return None, 0
    return round(math.exp(total_nll / total_toks), 4), total_toks


def _run_greedy_continuations(port, model_name, thinking=False, reasoning_effort=None):
    outs = []
    for p in PARITY_PROMPTS:
        body = {
            "model": model_name,
            "messages": [{"role": "user", "content": p}],
            "temperature": 0,
            "max_tokens": 32,
        }
        if thinking is not None:
            body["chat_template_kwargs"] = {"enable_thinking": thinking}
        if reasoning_effort is not None:
            body["reasoning_effort"] = reasoning_effort
        try:
            r = _post(port, "/v1/chat/completions", body, timeout=60)
            outs.append((r["choices"][0]["message"].get("content") or "").strip())
        except Exception:
            outs.append("")
    return outs


def run_ppl_probe(port, backend, model_name, thinking=False, reasoning_effort=None):
    """Attempt PPL/logprobs measurement; gracefully fall back to greedy continuation parity."""
    continuations = _run_greedy_continuations(port, model_name, thinking=thinking, reasoning_effort=reasoning_effort)
    if backend == "llama":
        ppl, toks = _llama_eval_ppl(port, model_name, PPL_CHUNKS)
        if ppl is not None:
            return {
                "status": "ok",
                "chunks": len(PPL_CHUNKS),
                "tokens_scored": toks,
                "ppl": ppl,
                "delta_ppl": None,
                "reason": None,
                "continuations": continuations,
            }
        return {
            "status": "n/a",
            "chunks": len(PPL_CHUNKS),
            "tokens_scored": 0,
            "ppl": None,
            "delta_ppl": None,
            "reason": "llama-server did not return echo token_logprobs",
            "continuations": continuations,
        }

    # Loom: auto-detect HTTP logprobs support (future-proof for newer loom-serve releases).
    lp = _probe_logprobs_chat(port, model_name, PPL_CHUNKS[0])
    if lp is None:
        return {
            "status": "n/a",
            "chunks": len(PPL_CHUNKS),
            "tokens_scored": 0,
            "ppl": None,
            "delta_ppl": None,
            "reason": "loom-serve omits HTTP logprobs (device-side sampling; logits readback requires libloom_text_embed)",
            "continuations": continuations,
        }
    return {
        "status": "partial",
        "chunks": len(PPL_CHUNKS),
        "tokens_scored": len(lp),
        "ppl": None,
        "delta_ppl": None,
        "reason": "chat completions returned completion logprobs only (no prompt echo logprobs)",
        "continuations": continuations,
    }


# Measure how closely Loom and llama.cpp agree word-for-word at temp=0.
def compute_greedy_match(loom_conts, llama_conts):
    """Compute prefix-word & exact-string agreement between Loom and llama.cpp continuations."""
    if not loom_conts or not llama_conts or len(loom_conts) != len(llama_conts):
        return None, None
    exact = 0
    prefix_ratios = []
    for a, b in zip(loom_conts, llama_conts):
        aw = a.split()
        bw = b.split()
        if a == b and a:
            exact += 1
        m = min(len(aw), len(bw))
        if m == 0:
            prefix_ratios.append(0.0)
            continue
        match = 0
        for x, y in zip(aw, bw):
            if x == y:
                match += 1
            else:
                break
        prefix_ratios.append(match / m)
    avg_prefix_pct = round(100.0 * sum(prefix_ratios) / len(prefix_ratios), 1)
    return avg_prefix_pct, f"{exact}/{len(loom_conts)}"
