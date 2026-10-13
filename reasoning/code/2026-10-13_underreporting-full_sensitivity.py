#!/usr/bin/env python3
"""
Sensitivity of the 2026-10-13 underreporting nowcast to the two external likelihoods and to the
discount (temper) applied to the death-side one.

It re-uses the model script's priors and Monte Carlo exactly, varying only which external
likelihoods are applied and with what temper, and prints the 5/50/95th percentiles of rho_C and
rho_D in each configuration.  Run after the model script.
"""
import importlib.util
import math
import os
import random

REPO = "/home/user/Ebola-Forecast-Claude-all-data-Full"
MODEL = os.path.join(REPO, "reasoning", "code", "2026-10-13_underreporting-full_model.py")

# ---- re-create the model's priors and draws (same seed, same parameters) ------------------
spec = importlib.util.spec_from_file_location("m", MODEL)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)          # runs the model (prints its own output, rewrites the CSV)

rho_C, rho_D = m.rho_C, m.rho_D
QS = [0.05, 0.50, 0.95]


def quant(x, w):
    return m.wquantiles(x, w, QS)


CONFIGS = [
    ("none", None, None, 0.0),
    ("case only", (m.EXT_C_MED, m.EXT_C_LO, m.EXT_C_HI), None, 0.0),
    ("case + death, temper 0.15", (m.EXT_C_MED, m.EXT_C_LO, m.EXT_C_HI),
     (m.EXT_D_MED, m.EXT_D_LO, m.EXT_D_HI), 0.15),
    ("case + death, temper 0.30 (USED)", (m.EXT_C_MED, m.EXT_C_LO, m.EXT_C_HI),
     (m.EXT_D_MED, m.EXT_D_LO, m.EXT_D_HI), 0.30),
    ("case + death, temper 0.50", (m.EXT_C_MED, m.EXT_C_LO, m.EXT_C_HI),
     (m.EXT_D_MED, m.EXT_D_LO, m.EXT_D_HI), 0.50),
    ("case + death, temper 1.00 (no discount)", (m.EXT_C_MED, m.EXT_C_LO, m.EXT_C_HI),
     (m.EXT_D_MED, m.EXT_D_LO, m.EXT_D_HI), 1.00),
    ("case likelihood at last week's 2.80 [1.70,4.70]", (2.80, 1.70, 4.70),
     (m.EXT_D_MED, m.EXT_D_LO, m.EXT_D_HI), 0.30),
    ("case likelihood at WHO 3-4x only (3.50 [2.80,4.30])", (3.50, 2.80, 4.30),
     (m.EXT_D_MED, m.EXT_D_LO, m.EXT_D_HI), 0.30),
    ("case likelihood at the model-based ~2.0 (2.00 [1.50,3.10])", (2.00, 1.50, 3.10),
     (m.EXT_D_MED, m.EXT_D_LO, m.EXT_D_HI), 0.30),
]

print("\n=== external-likelihood sensitivity (5 / 50 / 95 percentiles) ===")
print("%-52s %-24s %-24s" % ("configuration", "rho_C", "rho_D"))
for name, ec, ed, temper in CONFIGS:
    lw = [0.0] * m.N
    for i in range(m.N):
        v = 0.0
        if ec is not None:
            v += m.split_lognormal_logpdf(1.0 / rho_C[i], *ec)
        if ed is not None and temper > 0:
            v += temper * m.split_lognormal_logpdf(1.0 / rho_D[i], *ed)
        lw[i] = v
    mx = max(lw)
    w = [math.exp(v - mx) for v in lw]
    qc = quant(rho_C, w)
    qd = quant(rho_D, w)
    print("%-52s %.3f / %.3f / %.3f      %.3f / %.3f / %.3f"
          % (name, qc[0], qc[1], qc[2], qd[0], qd[1], qd[2]))
