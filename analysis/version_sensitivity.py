"""Version sensitivity: compare reports made in another analysis environment with results_reports/ (pinned versions).
Lists, per report, how many lines differ, the largest numeric difference, and every p or p_holm that falls on the
other side of 0.05. Usage: python analysis/version_sensitivity.py <dir with alternative reports> [results_reports]"""
import glob
import os
import re
import sys

NUM = re.compile(r"[-+]?\d+(?:\.\d+)?")


def lines(path):
    out = [l.rstrip() for l in open(path, encoding="utf-8")]
    while out and not out[-1]:
        out.pop()
    return out


def main(alt_dir, ref_dir):
    rep = [f"Version sensitivity: {alt_dir} vs {ref_dir} (reference = pinned requirements.txt)", ""]
    total = 0
    for alt in sorted(glob.glob(os.path.join(alt_dir, "*.txt"))):
        name = os.path.basename(alt)
        a, b = lines(os.path.join(ref_dir, name)), lines(alt)
        diff, maxd, cross = 0, 0.0, []
        for i in range(max(len(a), len(b))):
            x = a[i] if i < len(a) else ""
            y = b[i] if i < len(b) else ""
            if x == y:
                continue
            diff += 1
            nx, ny = NUM.findall(x), NUM.findall(y)
            if len(nx) == len(ny):
                maxd = max([maxd] + [abs(float(p) - float(q)) for p, q in zip(nx, ny)])
            for key in ("p_holm", "p"):
                for p, q in zip(re.findall(rf"\b{key}=(\d\.\d+)", x), re.findall(rf"\b{key}=(\d\.\d+)", y)):
                    if (float(p) < 0.05) != (float(q) < 0.05):
                        cross.append((key, p, q, x.split(" p=")[0].strip()))
        total += len(cross)
        rep.append(f"{name:30s} differing lines {diff:3d} | largest numeric difference {maxd:.4f} | crossings of 0.05: {len(cross)}")
        for key, p, q, what in cross:
            rep.append(f"    {key}: pinned {p} -> other {q}   [{what}]")
    rep.append(f"\nTotal p-values on the other side of 0.05: {total}")
    print("\n".join(rep))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results_reports"))
