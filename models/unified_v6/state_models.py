"""Faithful, isolated ports of V3 Branch A/B and V4.1 state-gate equations."""
from __future__ import annotations
import math
import random

LEGACY_V3_Q_DD_J = 3.65e6 * 1.602176634e-19
P_FULL_REF_W_M3 = 5.19996e16
UE_REF_KEV = 1.7


def sigmoid(z: float) -> float:
    z = max(-60.0, min(60.0, z))
    return 1.0 / (1.0 + math.exp(-z))


def legacy_full_lattice_power(ue_keV: float) -> float:
    """Legacy phenomenological normalization, not independently validated."""
    u = max(float(ue_keV), 1e-8)
    c = math.log10(P_FULL_REF_W_M3) + 31.397 / (math.sqrt(UE_REF_KEV) * math.log(10.0))
    return 10.0 ** max(-300.0, min(100.0, c - 31.397 / (math.sqrt(u) * math.log(10.0))))


def evaluate_v3_branch_a(eta: float, ue_keV: float = 1.7) -> dict:
    """V3 Branch A: active-fraction scaling of the legacy full-lattice power."""
    if not math.isfinite(eta) or eta < 0:
        raise ValueError("eta must be finite and non-negative")
    if not math.isfinite(ue_keV) or ue_keV < 0:
        raise ValueError("Ue must be finite and non-negative")
    p = eta * legacy_full_lattice_power(ue_keV)
    return {"engine": "V3_branch_A", "eta": eta, "Ue_keV": ue_keV,
            "power_W_m3": p, "power_W_cm3": p / 1e6,
            "warning": "Legacy full-lattice normalization and assumed active fraction; not measured."}


def pulse_train(t: float, start: float = 30.0, stop: float = 80.0,
                period: float = 0.50, width: float = 0.08) -> float:
    if t < start or t >= stop:
        return 0.0
    return 1.0 if ((t - start) % period) < width else 0.0


def simulate_v3(pulsed: bool = True, dt: float = 0.01, t_end: float = 120.0) -> dict:
    """Euler reproduction of archived V3 Branch B state equations."""
    if dt <= 0 or t_end <= 0 or not math.isfinite(dt + t_end):
        raise ValueError("dt and t_end must be positive")
    n = int(round(t_end / dt)) + 1
    x, d, a = 0.20, 0.05, 0.0
    rows = []
    for i in range(n):
        t = i * dt
        drive = pulse_train(t) if pulsed else (0.08 / 0.50 if 30.0 <= t < 80.0 else 0.0)
        gx = sigmoid((x - 0.78) / 0.035)
        gd = sigmoid((d - 0.28) / 0.045)
        ga = sigmoid((a - 2.0) / 0.25)
        overlap = gx * gd * ga
        ue = 0.03 + (1.70 - 0.03) * overlap
        eta = 3e-11 * overlap
        power = eta * legacy_full_lattice_power(ue)
        rows.append((t, drive, x, d, a, ue, eta, power,
                     power / LEGACY_V3_Q_DD_J, 0.5 * power / LEGACY_V3_Q_DD_J))
        if i == n - 1:
            break
        load = 1.0 if t < 80.0 else 0.0
        dx = 0.090 * load * (1.0 - x) - 0.004 * (1.0 - load) * x - 0.012 * drive * x
        dd = 0.70 * abs(dx) * (1.0 - d) + 0.055 * drive * (1.0 - d) - d / 55.0
        da = (5.0 * drive - a) / 0.12
        x = max(0.0, min(1.0, x + dt * dx))
        d = max(0.0, min(1.0, d + dt * dd))
        a = max(0.0, a + dt * da)
    peak = max(rows, key=lambda r: r[7])
    energy = sum((rows[i - 1][7] + rows[i][7]) * 0.5 * dt for i in range(1, len(rows)))
    return {
        "engine": "V3_transient_phenomenological",
        "drive": "pulsed" if pulsed else "equal_energy_continuous",
        "peak_time_s": peak[0], "peak_power_W_m3": peak[7],
        "peak_power_W_cm3": peak[7] / 1e6, "peak_Ue_keV": peak[5],
        "peak_eta": peak[6], "peak_D_loading": peak[2],
        "peak_defect_state": peak[3], "integrated_energy_J_m3": energy,
        "peak_standard_DD_neutron_rate_m3_s": peak[9],
        "series_columns": ["t_s", "drive", "D_loading_x", "defect_state_d",
                           "mode_envelope_a", "Ue_keV", "active_fraction_eta",
                           "power_W_m3", "reaction_rate_m3_s", "neutron_rate_m3_s"],
        "series": rows,
        "warning": "Legacy phenomenological normalization; not a measured prediction."
    }


def v4_state_gate(x_load: float, defect: float, detune: float, q_mode: float = 10.0):
    gx = sigmoid((x_load - 0.78) / 0.035)
    gd = sigmoid((defect - 0.28) / 0.045)
    resonance = 1.0 / math.sqrt(1.0 + (2.0 * q_mode * detune) ** 2)
    gr = sigmoid((resonance - 0.42) / 0.08)
    return gx * gd * gr, resonance


def evaluate_v4_point(x_load: float, defect: float, detune: float, ue_max: float,
                      f_volume: float, f_time: float) -> dict:
    vals = (x_load, defect, detune, ue_max, f_volume, f_time)
    if not all(math.isfinite(v) for v in vals):
        raise ValueError("V4 inputs must be finite")
    if not 0 <= x_load <= 1 or not 0 <= defect <= 1 or detune < 0 or ue_max < 0 or not 0 <= f_volume <= 1 or not 0 <= f_time <= 1:
        raise ValueError("V4 input outside domain")
    gate, resonance = v4_state_gate(x_load, defect, detune)
    ue = 0.03 + (ue_max - 0.03) * gate
    power = f_volume * f_time * gate * legacy_full_lattice_power(ue)
    return {"engine": "V4.1_parameter_point", "gate_G": gate,
            "resonance_response": resonance, "Ue_effective_keV": ue,
            "effective_active_fraction": f_volume * f_time * gate,
            "power_W_m3": power, "power_W_cm3": power / 1e6,
            "standard_DD_neutron_rate_m3_s": 0.5 * power / LEGACY_V3_Q_DD_J,
            "warning": "Conditional V4.1 phenomenology, not observation or probability."}


def scan_v4(n: int = 300000, seed: int = 20260808) -> dict:
    """Reproducible Python-RNG reimplementation, not bit-identical to archived NumPy scan."""
    if not isinstance(n, int) or n < 1:
        raise ValueError("n must be positive integer")
    rng = random.Random(seed)
    count, pmin, pmax = 0, float("inf"), 0.0
    sums = [0.0] * 5
    for _ in range(n):
        x = rng.uniform(0.55, 0.995)
        d = rng.uniform(0.02, 0.80)
        det = rng.uniform(0.0, 0.15)
        umax = rng.uniform(0.5, 1.9)
        fv = 10 ** rng.uniform(-14.0, -2.0)
        ft = 10 ** rng.uniform(-12.0, -1.0)
        result = evaluate_v4_point(x, d, det, umax, fv, ft)
        power = result["power_W_cm3"]
        if 1e-3 <= power <= 10.0:
            count += 1
        pmin, pmax = min(pmin, power), max(pmax, power)
        for j, value in enumerate((x, d, umax, result["gate_G"], power)):
            sums[j] += value
    return {
        "engine": "V4.1_prior_scan_reimplementation", "points": n, "seed": seed,
        "candidate_count_1mW_to_10W_cm3": count, "candidate_fraction": count / n,
        "means": {"x_D": sums[0] / n, "defect": sums[1] / n,
                  "Ue_max_keV": sums[2] / n, "gate_G": sums[3] / n,
                  "power_W_cm3": sums[4] / n},
        "min_power_W_cm3": pmin, "max_power_W_cm3": pmax,
        "rng_note": "Python random.Random; not exact reproduction of archived NumPy Generator scan."
    }
