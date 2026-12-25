#!/usr/bin/env python3
# =============================================================================
# Teaching File: telemetry.py
# Purpose: Read live GPU power (watts), VRAM (video memory), busy %, and
#          temperature on Linux while benchmarks run.
# Plain-English Terms:
#   - sysfs (/sys/...): Special Linux files that report live hardware numbers.
#   - hwmon: The Linux "hardware monitoring" folder (power, temperature).
#   - microwatts (uW): One millionth of a watt. Divide by 1,000,000 to get W.
#   - GiB: Gibibyte (1024 x 1024 x 1024 bytes), the standard unit for VRAM.
#   - Daemon thread: A background worker that stops automatically when main ends.
#   - tok/s/W: Tokens per second per watt (higher = better energy efficiency).
#   - J/tok: Joules (watt-seconds) per token (lower = less energy per token).
# =============================================================================

"""Lightweight Linux amdgpu sysfs telemetry sampler (power, VRAM, GPU busy, temp)."""
import glob
import os
import threading
import time


# Scan /sys/class/drm to pick the AMD GPU with the most VRAM (skips small iGPU).
def find_primary_amdgpu_card():
    """Return dict describing the amdgpu DRM card with the largest VRAM, or None."""
    best = None
    for dev in sorted(glob.glob("/sys/class/drm/card*/device")):
        vtot_path = os.path.join(dev, "mem_info_vram_total")
        if not os.path.isfile(vtot_path):
            continue
        try:
            vtot = int(open(vtot_path).read().strip())
        except Exception:
            continue
        card_name = os.path.basename(os.path.dirname(dev))
        hwmon_dirs = sorted(glob.glob(os.path.join(dev, "hwmon", "hwmon*")))
        power_path = None
        temp_path = None
        for hw in hwmon_dirs:
            for pf in ("power1_average", "power1_input"):
                cand = os.path.join(hw, pf)
                if os.path.isfile(cand):
                    power_path = cand
                    break
            if power_path:
                break
        for hw in hwmon_dirs:
            cand = os.path.join(hw, "temp1_input")
            if os.path.isfile(cand):
                temp_path = cand
                break
        busy_path = os.path.join(dev, "gpu_busy_percent")
        vused_path = os.path.join(dev, "mem_info_vram_used")
        info = {
            "card": card_name,
            "device_dir": dev,
            "vram_total_bytes": vtot,
            "vram_total_gib": round(vtot / (1024 ** 3), 2),
            "vram_used_path": vused_path if os.path.isfile(vused_path) else None,
            "power_path": power_path,
            "temp_path": temp_path,
            "busy_path": busy_path if os.path.isfile(busy_path) else None,
        }
        if best is None or vtot > best["vram_total_bytes"]:
            best = info
    return best


def _read_int(path):
    if not path:
        return None
    try:
        return int(open(path).read().strip())
    except Exception:
        return None


# Read one instant snapshot of power (W), VRAM (GiB), busy %, and temp (C).
def sample_once(card_info):
    if not card_info:
        return None
    p_uw = _read_int(card_info["power_path"])
    v_b = _read_int(card_info["vram_used_path"])
    busy = _read_int(card_info["busy_path"])
    t_mc = _read_int(card_info["temp_path"])
    return {
        "power_w": (p_uw / 1_000_000.0) if p_uw is not None else None,
        "vram_gib": (v_b / (1024 ** 3)) if v_b is not None else None,
        "busy_pct": busy,
        "temp_c": (t_mc / 1000.0) if t_mc is not None else None,
    }


# Background poller that samples GPU sensors while a benchmark runs.
class PowerSampler:
    """Background thread polling amdgpu sysfs at interval_s."""

    def __init__(self, card_info=None, interval_s=0.1):
        self.card_info = card_info if card_info is not None else find_primary_amdgpu_card()
        self.interval_s = interval_s
        self.samples = []
        self._stop = threading.Event()
        self._thread = None

    def start(self):
        self.samples = []
        self._stop.clear()
        if not self.card_info:
            return self
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def _loop(self):
        while not self._stop.is_set():
            s = sample_once(self.card_info)
            if s is not None:
                self.samples.append(s)
            self._stop.wait(self.interval_s)

    def stop(self):
        self._stop.set()
        if self._thread is not None:
            self._thread.join(timeout=2.0)
        return self.summary()

    def summary(self):
        if not self.card_info:
            return {
                "card": None,
                "samples": 0,
                "avg_w": None,
                "peak_w": None,
                "peak_vram_gib": None,
                "total_vram_gib": None,
                "avg_busy_pct": None,
                "peak_temp_c": None,
            }
        powers = [s["power_w"] for s in self.samples if s["power_w"] is not None]
        vrams = [s["vram_gib"] for s in self.samples if s["vram_gib"] is not None]
        busys = [s["busy_pct"] for s in self.samples if s["busy_pct"] is not None]
        temps = [s["temp_c"] for s in self.samples if s["temp_c"] is not None]
        return {
            "card": self.card_info["card"],
            "samples": len(self.samples),
            "avg_w": round(sum(powers) / len(powers), 1) if powers else None,
            "peak_w": round(max(powers), 1) if powers else None,
            "peak_vram_gib": round(max(vrams), 2) if vrams else None,
            "total_vram_gib": self.card_info["vram_total_gib"],
            "avg_busy_pct": round(sum(busys) / len(busys), 1) if busys else None,
            "peak_temp_c": round(max(temps), 1) if temps else None,
        }

    def __enter__(self):
        return self.start()

    def __exit__(self, exc_type, exc, tb):
        self.stop()
        return False


# Convert speed (tok/s) and average watts (W) into tok/s/W and J/tok.
def efficiency_metrics(tok_s, avg_w):
    if not tok_s or not avg_w or avg_w <= 0 or tok_s <= 0:
        return None, None
    return round(tok_s / avg_w, 3), round(avg_w / tok_s, 3)


if __name__ == "__main__":
    import json
    info = find_primary_amdgpu_card()
    print(json.dumps({"card": info, "now": sample_once(info)}, indent=2))
