"""Power for R73 (OLMo-2 size series), computed BEFORE any OLMo data exists.

Scenarios use the per-replicate pinned-T4 team and agent manipulation of the finished Qwen size blocks
(3B, 7B, 14B, 32B), mapped by rank onto the OLMo sizes (1B, 7B, 13B, 32B). Each size's mean is multiplied by a
scale factor (1.0 = a trend as strong as Qwen's, 0.5 = half, 0.25 = a quarter, 0.1, 0 = no trend), while the
replicate-to-replicate spread of that size is kept (centred Qwen values added back).
Each simulation draws 10 replicates per size with replacement, computes Spearman rho
between log(size) and the 40 values, and its permutation p (1,000 shuffles). Power = share of simulations with
rho > 0 and p below alpha. Alpha 0.025 is the worst case under Holm over 2 levels; 0.05 applies when the
other level is significant first.
Usage: python analysis/power_R73.py <G_qwen3b> <D_qwen_answer> <G_qwen14b> <G_qwen32b>  > docs/prespec/R73_power.txt
"""
import os
import sys

import numpy as np
from scipy.stats import rankdata

sys.path.insert(0, os.path.dirname(__file__))
from analyze_size import per_rep  # noqa: E402

OLMO = np.array([1.0, 7.0, 13.0, 32.0])
N_SIM, N_PERM, SEED = 1000, 1000, 2026


def rho_and_p(x_rank, y, rng):
    yr = rankdata(y)
    zx = (x_rank - x_rank.mean()) / x_rank.std()
    zy = (yr - yr.mean()) / yr.std()
    if not np.isfinite(zy).all():
        return 0.0, 1.0
    rho = float(zx @ zy / len(zx))
    perms = np.array([zx @ rng.permutation(zy) / len(zx) for _ in range(N_PERM)])
    return rho, (np.sum(np.abs(perms) >= abs(rho)) + 1) / (N_PERM + 1)


def main(dirs):
    rng = np.random.default_rng(SEED)
    x_rank = rankdata(np.repeat(np.log(OLMO), 10))
    print(__doc__.split("Usage")[0].strip())
    print()
    for level in ("system", "agent"):
        base = [per_rep(d, level) for d in dirs]
        print(f"Qwen per-replicate T4 {level} manipulation (means): " + ", ".join(f"{b.mean():+.3f}" for b in base))
        for scale in (1.0, 0.5, 0.25, 0.1, 0.0):
            hits = {0.025: 0, 0.05: 0}
            for _ in range(N_SIM):
                # the size means are scaled; the replicate-to-replicate spread of each size is kept unchanged
                y = np.concatenate([scale * b.mean() + rng.choice(b - b.mean(), 10, replace=True) for b in base])
                rho, p = rho_and_p(x_rank, y, rng)
                for a in hits:
                    hits[a] += (rho > 0) and (p < a)
            print(f"  {level:6s} scale {scale:4.2f}: power at alpha 0.025 = {hits[0.025] / N_SIM:.2f}, "
                  f"at 0.05 = {hits[0.05] / N_SIM:.2f}")
        print()


if __name__ == "__main__":
    main(sys.argv[1:5])
