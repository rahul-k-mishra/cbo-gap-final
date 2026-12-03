"""
dtref_c3pool.py  --  CBO-GAP: the null rate of DTREF-1's POOLED c3 lines under
their correct (paired) shape (ledger N46, PAIRED SHAPE CORRECTION; Rahul's
instruction 2026-12-03: "measure the pooled c3 line's rate -- one small fixture
block, n 12, groups of 3, normal and t3 -- rather than leaving it as
description").

LAPTOP. WRITES NOTHING. Every number it prints is a rate from its own
synthetic fixture, or a line copied from a committed log.

WHY
  DTREF-1 (dtref_analysis.py; logs/dtref-analysis-real-20261202-2.log) read
  ONSET's pooled c3 (anisotropic - isotropic) lines against family pooled's
  rate, set by D2 pooled shapes: means of k independent TWO-cell
  differences. rerun_analysis resamples both arms of a cell with one index
  matrix (Ctx.S: the cell's boot key), so each unit c3 gap is the mean of n
  per-realization differences, one sample of n; the pooled figure is the
  mean of k such units, one per objective, each with its own index matrix
  (different cells, different boot keys). That shape, POOL3 below, was
  never in DTREF-1's fixture, so the one pooled c3 verdict (log line 1875,
  L1 d=80 r=2.0, SHIFTED) has no measured rate. This script measures it.
  It changes no criterion, no RULE threshold and no other rate.

SHAPE (rebuilt from rerunlib.GRID["ONSET"] and checked; exit 2 if it differs)
  POOL3: k = 3 units (ONSET's objectives), each a single cell of n = 12
  (ONSET's M) on the law of the per-realization differences: x = m + s z,
  z from dtref_analysis.noise (imported; unit variance), resampled with its
  own B 10000 index matrix; the pooled vector is the mean of the k unit
  vectors, the pooled point the mean of the k unit means. Every unit
  carries the same true value m, so the pooled true value is m. Law mode
  "all" only (single-cell units: modes "all" and "one" are the same draw).
  This is dtref_analysis2.null_rep's arithmetic for a weight vector (1,)
  and k = 3, retyped here so that DTREF-2's committed file is not edited.

ROWS (DTREF-1's null-row definitions, unchanged: dtref_analysis.fixture_jobs)
  BOUNDARY   m = delta 0.01, s 0.005, laws normal and t3. The null of STABLE
             and of SHIFTED.
  NO EFFECT  m = 0, s 0.005 and 0.02, normal. SHIFTED's null; STABLE's
             power (reported).
  PLANTED    m = 2 delta, s 0.005 and 0.02, normal. STABLE's null;
             SHIFTED's power (reported).
  Lognormal is not run: DTREF-1's shape outcome was SYMMETRIC
  (logs/dtref-shape-20261202-2.log line 151), so its verdicts read the
  normal and t3 rows only.
  Seeds SeedSequence((20261203, 106, block, law index, s index, m index,
  rep)); kind 106 is used by no other script (grep 2026-12-03: 101 to 105
  are dtref.py's bridge, dtref_analysis's two, dtref_shape's and
  dtref_analysis2's).

CRITERION AND RULE (dtref_analysis's, imported, unchanged)
  STABLE: -0.01 < lo and hi < 0.01; SHIFTED: lo > 0.01 or hi < -0.01;
  else UNRESOLVED; (lo, hi) the 2.5th and 97.5th percentiles of B 10000.
  r(SHIFTED) = the largest SHIFTED rate over BOUNDARY and NO EFFECT rows;
  r(STABLE) = the largest STABLE rate over BOUNDARY and PLANTED rows.
  r <= 0.025 used; 0.025 < r <= 0.05 used, "null rate r" printed beside the
  verdict; r > 0.05 NOT USED.
  Worked example (illustrative, not from any run): BOUNDARY SHIFTED rates
  0.031 (normal), 0.036 (t3), NO EFFECT 0.000 and 0.000: r 0.036, flagged;
  line 1875 reads "SHIFTED (null rate 0.0360)". A t3 rate of 0.057 instead
  gives r 0.057 and the line reads "not used (null rate 0.0570; criterion
  SHIFTED)".
  NULL RATE (of this reading): the rate is a Monte Carlo estimate at NF
  12000 per row; dtref_analysis2's docstring gives its standard error as
  about 0.0014 at a rate of 0.025. A rate within 0.00005 of 0.025 or 0.05
  cannot be read from 4 decimals: exit 2 (dtref_analysis's R5 rule).

THE READING (printed only at NF 12000, the verdict NF of DTREF-1)
  The committed DTREF-1 log is checked committed and unmodified (exit 2
  otherwise). Every line in it that is an ONSET "c3 aniso-iso" POOLED line
  carrying a STABLE or SHIFTED verdict is printed as it stands, followed by
  its reading under POOL3's r for that criterion. (2026-12-03 count by
  Claude from the log, for orientation only; the script recounts: one such
  line, 1875, SHIFTED; no pooled c3 STABLE line.) The unit c3 lines are not
  reread here: their shape is C1, whose rate DTREF-1 measured (PAIRED SHAPE
  CORRECTION).

--selftest  (synthetic; exit 0 if all agree, 1 otherwise)
  (a) s = 0: the point and every resample equal m up to rounding (within
      1e-12), so the criterion must give STABLE at m = 0 and m = delta / 2
      and SHIFTED at m = 2 delta and m = -2 delta. (m = delta exactly is
      not tested: the mean of n copies of 0.01 rounds to either side of
      the margin.)
  (b) the shape check and the log parser run (the parser's count is
      printed; it decides nothing in the selftest).
  (c) the fixture at NF 12 runs end to end (rates are noise; no reading).

EXIT CODES  0 done; 1 selftest disagrees; 2 an input or reading problem.

HOW TO RUN (repository root; Python 3.8 to 3.13, NumPy only)
    python -B scripts/dtref_c3pool.py --selftest --workers 4
    python -B scripts/dtref_c3pool.py --workers 4
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse                                                 # noqa: E402
import multiprocessing                                          # noqa: E402
import platform                                                 # noqa: E402
import sys                                                      # noqa: E402
import time                                                     # noqa: E402

import numpy as np                                              # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dtref_analysis as DA                                     # noqa: E402

D, RA, rl, C5A = DA.D, DA.RA, DA.rl, DA.C5A
Stop, say, hdr = DA.Stop, DA.say, DA.hdr

ROW = "ONSET"
EXPECT_N, EXPECT_K = 12, 3
B = DA.B
DELTA = DA.DELTA
VERDICT_NF = 12000
SEED = (20261203, 106)
LAWS = ("normal", "t3")
REAL_LOG = "logs/dtref-analysis-real-20261202-2.log"
RATE_HALF_ULP = 0.00005
BLOCKS = {0: "BOUNDARY", 1: "NO EFFECT", 2: "PLANTED"}


def sizes():
    g = rl.GRID[ROW]
    n, k = int(g["M"]), len(g["objs"])
    if (n, k) != (EXPECT_N, EXPECT_K):
        raise Stop(2, "shape: GRID gives n {} k {} for {}, the instruction fixed n {} k {}".format(
            n, k, ROW, EXPECT_N, EXPECT_K))
    return n, k


def pool_rep(rng, n, k, law, s, m):
    """POOL3: mean of k independent single-cell units, each with its own index matrix."""
    vecs, pts = [], []
    for _u in range(k):
        x = m + s * DA.noise(rng, law, n)
        idx = rng.integers(0, n, size=(B, n))
        vecs.append(x[idx].mean(axis=1))
        pts.append(float(x.mean()))
    return float(np.mean(pts)), np.mean(np.vstack(vecs), axis=0)


def jobs_of(nf, n, k):
    out = [(0, li, 0, 0.005, 0, DELTA, n, k, nf) for li in range(len(LAWS))]
    for blk, mi, m in ((1, 1, 0.0), (2, 2, 2 * DELTA)):
        for si, s in ((0, 0.005), (1, 0.02)):
            out.append((blk, 0, si, s, mi, m, n, k, nf))
    return out


def task(a):
    blk, li, si, s, mi, m, n, k, nf = a
    cnt = {"STABLE": 0, "SHIFTED": 0, "UNRESOLVED": 0, None: 0}
    for rep in range(nf):
        rng = np.random.default_rng(np.random.SeedSequence(list(SEED) + [blk, li, si, mi, rep]))
        _p, vec = pool_rep(rng, n, k, LAWS[li], s, m)
        v, _why = DA.criterion(RA.pct(vec))
        cnt[v] += 1
    return a, cnt


def prefix(a):
    blk, li, _si, s, _mi, m, n, k, _nf = a
    return "  {:<10} POOL3 k{} n {:>3} {:<7} s {:>6} m {:>6}   ".format(BLOCKS[blk], k, n, LAWS[li], s, m)


def fixture(nf, workers, n, k):
    hdr("NULL FIXTURE  POOL3 (k {} paired single cells, n {})  B {}  NF {} per row  delta {}".format(
        k, n, B, nf, DELTA))
    jobs = jobs_of(nf, n, k)
    t0 = time.time()
    pool = multiprocessing.Pool(processes=workers)
    try:
        res = dict(pool.map(task, jobs, chunksize=1))
    finally:
        pool.close()
        pool.join()
    say("  {:<46} {:>8} {:>8} {:>10} {:>9}".format("row", "STABLE", "SHIFTED", "UNRESOLVED", "no verdict"))
    rows = []
    for a in jobs:
        rs, rh, ru, rn = DA.rates_of(res[a], nf)
        rows.append((a, rs, rh))
        say(prefix(a) + DA.rate_text(rs, rh, ru, rn))
    out = {}
    say("\n  RULE: r = largest rate over the rows that are a null for the criterion;")
    say("  r <= {} used; {} < r <= {} used with 'null rate r'; r > {} NOT USED".format(
        DA.NOMINAL, DA.NOMINAL, DA.FLAG_RATE, DA.FLAG_RATE))
    for crit, blks, col in (("STABLE", (0, 2), 1), ("SHIFTED", (0, 1), 2)):
        rr = [x[col] for x in rows if x[0][0] in blks]
        r = max(rr)
        st = DA.status_of(r)
        out[crit] = (st, r)
        say("  NULL RATE {:<8} POOL3 k{} n {}  r {:.4f} over {} null rows: {}".format(
            crit, k, n, r, len(rr), {"used": "used", "flagged": "used, with 'null rate {:.4f}'".format(r),
                                     "not used": "NOT USED as a verdict"}[st]))
    say("  fixture wall time {:.0f} s, {} workers".format(time.time() - t0, workers))
    return out


def pooled_c3_lines(path):
    """Every ONSET c3 aniso-iso POOLED line of the DTREF-1 log carrying STABLE or SHIFTED: (line no, text)."""
    hits = []
    with open(path, "r") as fh:
        for i, ln in enumerate(fh, 1):
            ln = ln.rstrip("\r\n")
            if (" ONSET " in ln and "c3 aniso-iso" in ln and " pooled " in ln
                    and (" STABLE" in ln or " SHIFTED" in ln)):
                hits.append((i, ln))
    return hits


def verdict_of(ln):
    for v in ("SHIFTED", "STABLE"):
        if "] " + v in ln:
            return v
    return None


def reading(status):
    rel = REAL_LOG
    why = C5A._committed_unmodified(rel)
    if why:
        raise Stop(2, "the DTREF-1 log: " + why)
    path = os.path.join(DA.ROOT, rel)
    hits = pooled_c3_lines(path)
    hdr("READING  DTREF-1 pooled c3 verdict lines under POOL3  ({}, sha256 {})".format(rel, D.sha256_of(path)))
    say("  {} line(s) found".format(len(hits)))
    for crit in ("STABLE", "SHIFTED"):
        st, r = status[crit]
        if DA.status_of(r - RATE_HALF_ULP) != DA.status_of(r + RATE_HALF_ULP):
            raise Stop(2, "{} r {:.4f} is within {} of a RULE threshold; not readable".format(
                crit, r, RATE_HALF_ULP))
    for i, ln in hits:
        v = verdict_of(ln)
        if v is None:
            raise Stop(2, "line {}: verdict not parsed: {!r}".format(i, ln))
        st, r = status[v]
        new = {"used": v, "flagged": "{} (null rate {:.4f})".format(v, r),
               "not used": "not used (null rate {:.4f}; criterion {})".format(r, v)}[st]
        say("\n  line {:>5} as logged: {}".format(i, ln.strip()))
        say("  line {:>5} under POOL3: {}".format(i, new))
    return hits


def selftest(workers, n, k):
    hdr("SELFTEST")
    ok = True
    rng = np.random.default_rng(np.random.SeedSequence(list(SEED) + [9]))
    for m, want in ((0.0, "STABLE"), (DELTA / 2, "STABLE"), (2 * DELTA, "SHIFTED"), (-2 * DELTA, "SHIFTED")):
        p, vec = pool_rep(rng, n, k, "normal", 0.0, m)
        v, _w = DA.criterion(RA.pct(vec))
        agree = v == want and abs(p - m) < 1e-12 and float(np.max(np.abs(vec - m))) < 1e-12
        ok = ok and agree
        say("  (a) s 0, m {:<6} point {!r} criterion {:<10} expected {:<10} {}".format(
            m, p, v, want, "agrees" if agree else "DISAGREES"))
    path = os.path.join(DA.ROOT, REAL_LOG)
    if os.path.exists(path):
        hits = pooled_c3_lines(path)
        say("  (b) parser: {} pooled c3 verdict line(s) in {} ({}); decides nothing here".format(
            len(hits), REAL_LOG, ", ".join("line {} {}".format(i, verdict_of(x)) for i, x in hits)))
    else:
        say("  (b) parser: {} not present; skipped".format(REAL_LOG))
    fixture(12, workers, n, k)
    say("  (c) fixture at NF 12 ran (rates are noise; no reading)")
    hdr("dtref_c3pool --selftest {}".format("agrees, exit 0" if ok else "DISAGREES, exit 1"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="DTREF-1 pooled c3 null rate under the paired shape; writes nothing")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--nf", type=int, default=VERDICT_NF)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    hdr("CBO-GAP dtref_c3pool  (ledger N46: PAIRED SHAPE CORRECTION, pooled c3)  writes nothing")
    say("  python   {}".format(platform.python_version()))
    say("  numpy    {}".format(np.__version__))
    say("  platform {}".format(platform.platform()))
    say("  workers  {}".format(a.workers))
    for label, path in (("dtref_c3pool.py", os.path.abspath(__file__)), ("dtref_analysis.py", DA.__file__),
                        ("rerun_analysis.py", RA.__file__), ("rerunlib.py", rl.__file__)):
        say("  {:<17} sha256 {}".format(label, D.sha256_of(path)))
    n, k = sizes()
    say("  shape    POOL3: mean of k {} single cells, n {} (GRID {}), own index matrix each, mode all".format(
        k, n, ROW))
    say("  rows     BOUNDARY m {} s 0.005 laws {}; NO EFFECT m 0 and PLANTED m {}, s 0.005 and 0.02, normal".format(
        DELTA, ",".join(LAWS), 2 * DELTA))
    say("  seeds    SeedSequence(({}, {}, block, law, s index, m index, rep)); NF {}; B {}".format(
        SEED[0], SEED[1], a.nf, B))
    say(DA.delta_line())
    if a.selftest:
        return selftest(a.workers, n, k)
    status = fixture(a.nf, a.workers, n, k)
    if a.nf != VERDICT_NF:
        say("\n  NF {} is not the verdict NF {}: no reading printed".format(a.nf, VERDICT_NF))
    else:
        reading(status)
    hdr("dtref_c3pool done, exit 0  (nothing written)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        say("\nSTOP (exit {}): {}".format(e.code, e.msg))
        sys.exit(e.code)
