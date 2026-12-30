#!/usr/bin/env python3
"""Zero-dependency cross-ISA power & peak RAM telemetry sampler.

Supports:
  - x86_64 Linux amdgpu sysfs (VRAM + GTT + hwmon power1_average)
  - aarch64 Raspberry Pi CM5 / uConsole (vcgencmd pmic_read_adc or hwmon)
  - aarch64 Android Termux (battery current_now * voltage_now if readable)
  - riscv64 Linux (hwmon/power_supply or manual --watts-override)
  - Universal Linux /proc/<pid>/status VmHWM (peak RSS)
"""
import glob
import os
import re
import subprocess
import threading
import time


def _read_int(path):
    if not path:
        return None
    try:
        with open(path, "r") as f:
            return int(f.read().strip())
    except Exception:
        return None


def find_amdgpu_card(card=None, card_match="largest_vram", power_path=None):
    """Locate an amdgpu DRM card and its sysfs power/VRAM/GTT sensor paths."""
    candidates = []
    for dev in sorted(glob.glob("/sys/class/drm/card*/device")):
        cname = os.path.basename(os.path.dirname(dev))
        if card and cname != card:
            continue
        vtot_path = os.path.join(dev, "mem_info_vram_total")
        if not os.path.isfile(vtot_path):
            continue
        vtot = _read_int(vtot_path)
        if vtot is None:
            continue
        ppath = power_path if (power_path and os.path.isfile(power_path)) else None
        if not ppath:
            for hw in sorted(glob.glob(os.path.join(dev, "hwmon", "hwmon*"))):
                for pf in ("power1_average", "power1_input"):
                    cand = os.path.join(hw, pf)
                    if os.path.isfile(cand):
                        ppath = cand
                        break
                if ppath:
                    break
        vused = os.path.join(dev, "mem_info_vram_used")
        gused = os.path.join(dev, "mem_info_gtt_used")
        candidates.append({
            "card": cname,
            "vram_total_bytes": vtot,
            "power_path": ppath,
            "vram_used_path": vused if os.path.isfile(vused) else None,
            "gtt_used_path": gused if os.path.isfile(gused) else None,
        })
    if not candidates:
        return None
    if card_match == "smallest_vram":
        return min(candidates, key=lambda c: c["vram_total_bytes"])
    return max(candidates, key=lambda c: c["vram_total_bytes"])


def read_proc_rss_mb(pid):
    """Return (current_rss_mb, peak_hwm_mb) from /proc/<pid>/status."""
    if not pid:
        return None, None
    rss_kb = None
    hwm_kb = None
    try:
        with open(f"/proc/{pid}/status", "r") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    rss_kb = int(line.split()[1])
                elif line.startswith("VmHWM:"):
                    hwm_kb = int(line.split()[1])
    except Exception:
        return None, None
    return (
        round(rss_kb / 1024.0, 1) if rss_kb is not None else None,
        round(hwm_kb / 1024.0, 1) if hwm_kb is not None else None,
    )


def _read_rpi_pmic_watts():
    """Sum rail powers from `vcgencmd pmic_read_adc` on Raspberry Pi 5 / CM5."""
    try:
        out = subprocess.check_output(["vcgencmd", "pmic_read_adc"], text=True, timeout=2)
    except Exception:
        return None
    currents = {}
    voltages = {}
    for line in out.splitlines():
        m_a = re.search(r"(\S+)_A\s+current\(\d+\)=([\d.]+)A", line)
        if m_a:
            currents[m_a.group(1)] = float(m_a.group(2))
        m_v = re.search(r"(\S+)_V\s+volt\(\d+\)=([\d.]+)V", line)
        if m_v:
            voltages[m_v.group(1)] = float(m_v.group(2))
    total_w = 0.0
    matched = 0
    for rail, amp in currents.items():
        if rail in voltages:
            total_w += amp * voltages[rail]
            matched += 1
    return round(total_w, 2) if matched > 0 else None


def _read_android_battery_watts():
    """Estimate draw from /sys/class/power_supply/battery if accessible in Termux."""
    base = "/sys/class/power_supply/battery"
    ua = _read_int(os.path.join(base, "current_now"))
    uv = _read_int(os.path.join(base, "voltage_now"))
    if ua is None or uv is None:
        return None
    return round(abs(ua) * abs(uv) / 1e12, 2)


def _read_generic_hwmon_watts():
    for path in sorted(glob.glob("/sys/class/hwmon/hwmon*/power1_average") + glob.glob("/sys/class/hwmon/hwmon*/power1_input")):
        uw = _read_int(path)
        if uw is not None and uw > 0:
            return round(uw / 1e6, 2)
    return None


class CrossISASampler:
    """Background poller tracking watts, GPU VRAM/GTT, and process peak RSS."""

    def __init__(self, telemetry_cfg=None, pid=None, watts_override=None, interval_s=0.4):
        self.cfg = telemetry_cfg or {}
        self.pid = pid
        self.watts_override = watts_override
        self.interval_s = interval_s
        self.kind = self.cfg.get("type", "hwmon_or_manual")
        self.amdgpu = None
        if self.kind == "amdgpu":
            self.amdgpu = find_amdgpu_card(
                card=self.cfg.get("card"),
                card_match=self.cfg.get("card_match", "largest_vram"),
                power_path=self.cfg.get("power_path"),
            )
        self.samples = []
        self._stop = threading.Event()
        self._thread = None

    def _sample_once(self):
        watts = self.watts_override
        vram_mb = None
        gtt_mb = None
        if self.kind == "amdgpu" and self.amdgpu:
            if watts is None:
                uw = _read_int(self.amdgpu["power_path"])
                if uw is not None:
                    watts = uw / 1e6
            vb = _read_int(self.amdgpu["vram_used_path"])
            gb = _read_int(self.amdgpu["gtt_used_path"])
            if vb is not None:
                vram_mb = vb / (1024.0 ** 2)
            if gb is not None:
                gtt_mb = gb / (1024.0 ** 2)
        elif watts is None and self.kind == "rpi_pmic":
            watts = _read_rpi_pmic_watts() or _read_generic_hwmon_watts()
        elif watts is None and self.kind == "android_battery":
            watts = _read_android_battery_watts()
        elif watts is None:
            watts = _read_generic_hwmon_watts()

        rss_mb, hwm_mb = read_proc_rss_mb(self.pid)
        return {
            "watts": watts,
            "vram_mb": vram_mb,
            "gtt_mb": gtt_mb,
            "rss_mb": rss_mb,
            "hwm_mb": hwm_mb,
        }

    def start(self):
        self.samples = []
        self._stop.clear()
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def _loop(self):
        while not self._stop.is_set():
            self.samples.append(self._sample_once())
            self._stop.wait(self.interval_s)

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=3)
        # Take one final sample before process exits
        self.samples.append(self._sample_once())
        return self.summarize()

    def summarize(self):
        watts_vals = [s["watts"] for s in self.samples if s["watts"] is not None]
        vram_vals = [s["vram_mb"] for s in self.samples if s["vram_mb"] is not None]
        gtt_vals = [s["gtt_mb"] for s in self.samples if s["gtt_mb"] is not None]
        hwm_vals = [s["hwm_mb"] for s in self.samples if s["hwm_mb"] is not None]
        rss_vals = [s["rss_mb"] for s in self.samples if s["rss_mb"] is not None]

        avg_w = round(sum(watts_vals) / len(watts_vals), 2) if watts_vals else None
        max_vram_mb = round(max(vram_vals), 1) if vram_vals else None
        max_gtt_mb = round(max(gtt_vals), 1) if gtt_vals else None
        peak_rss_mb = round(max(hwm_vals or rss_vals), 1) if (hwm_vals or rss_vals) else None

        # Peak RAM metric: for discrete VRAM cards, VRAM + GTT if higher than RSS;
        # for unified/CPU nodes, max(peak_rss_mb, vram + gtt).
        gpu_total = None
        if max_vram_mb is not None:
            gpu_total = round(max_vram_mb + (max_gtt_mb or 0.0), 1)
        candidates = [x for x in (peak_rss_mb, gpu_total) if x is not None]
        peak_ram_mb = round(max(candidates), 1) if candidates else None

        return {
            "watts": avg_w,
            "peak_ram_mb": peak_ram_mb,
            "max_vram_mb": max_vram_mb,
            "max_gtt_mb": max_gtt_mb,
            "peak_rss_mb": peak_rss_mb,
            "samples": len(self.samples),
        }
