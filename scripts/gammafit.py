"""
gammafit.py  --  CBO-GAP round 2: the tex 542 panel model refitted with
gamma-hat itself as the response (ledger N47; R8 SIGN ITEM, DEFICIT
REMOVAL LIST, tex 545)

WHAT THIS DOES, IN PLAIN LANGUAGE
---------------------------------
Round 1 (tex 540 to 545) regressed the deficit -1 - gamma-hat on the
concentration and r coordinates within each (diffusion, d) panel. The
paper has dropped the deficit symbol (N46, SYMBOLS DECIDED): every
regression is written on gamma-hat, and no coefficient may be negated by
hand. This script fits the same model, same terms, with gamma-hat as the
response, so that any number quoted at tex 545 comes from a fit of
gamma-hat. It evolves no trajectory and writes no file: everything is
printed (CLAUDE.md rule 3; the console log is the record).

It fits two inputs (both, by default; logs/tex545-discovery-20261203.log
item 4 lists them):
  R1  round 1: <archive>/regimemap_M_real.csv, the file reboot.py and
      partm.py read (sha256 pinned below). This is the like-for-like
      refit of the data behind tex 545.
  R2  round 2: the RMAP row of the fixed-beta rerun (same grid as Part M),
      read from the rerun run folders through rerun_analysis's own readers
      (plan check, sha256 verification, completeness, per-realization
      slopes, the kind-71 bootstrap streams). This is the data the round-2
      paper reports.
and prints, beside each, the deficit-response coefficients read from
the two logs that hold them:
  L1  round1-zip/cbo-gap/logs_reboot.log, the INTERACTION block (b3 per
      panel, the tex 545 values). No round-1 log holds a, b1 or b2 (N47);
      the script says so and prints nothing in their place.
  L2  logs/rerun-analysis21-20261030-1446.log, the block "RMAP  panel
      model Delta = a + b1 g + b2 h + b3 g h (J3)" (b1, b2, b3, per
      objective and pooled, both windows).
Both logs are read only after their sha256 matches the pinned value.

WHAT IS IMPORTED (CLAUDE.md rule 4)
  rerun_analysis (scripts/): load_runs, phase1, Ctx, windows_for, pct,
  diff_verdict, hetero, B; through it rerun.load_plan, rerun.check_p1 and
  the archived regimemap.fit_slope that produced every rerun slope. Round
  1's slopes are read from the archived CSV's "slope" column, written by
  regimemap.py (fit_slope, lines 191 to 196). Nothing of the dynamics is
  retyped.

THE MODEL (unchanged in its terms from reboot.py 227 to 229 and 253 to
255, partm.py 253 to 257; tex 542 with gamma-hat on the left)
  gamma-hat_c = a + b1 g(tau_0) + b2 h(r) + b3 g(tau_0) h(r)
  g = log10(0.5 / tau_0), h = log(r / 0.5) / log(2), design row
  [1, g, h, g h]; both coordinates vanish at (tau_0, r) = (0.5, 0.5); not
  mean-centred; one interaction term. 20 cells per panel: tau_0 in (0.5,
  0.1, 0.03, 0.01) outer, r in (0.5, 1.0, 1.5, 2.0, 3.0) inner. Ordinary
  least squares (numpy.linalg.lstsq), unweighted, on the cell S-slopes.
  Positive b means gamma-hat increases (the slope flattens) as the
  regressor grows (R8 B9).
  Worked example: cell S-slopes exactly -1.06 + 0.10 g + 0.02 h + 0.005 g h
  give a -1.06, b1 +0.10, b2 +0.02, b3 +0.005 (checked in the selftest,
  T1, with these and other values).

ESTIMAND, INTERVAL, POOLING (notes/ANALYSIS_CRITERIA.md items 0, 1, 3, 6;
referee point R6 as decided there)
  Unit: the objective (ackley, rastrigin, sphere), k = 3 per panel.
  Per unit: the model is fitted to that objective's 20 cell S-slopes
  (S-slope = mean of the realization slopes in the cell, item 0).
  Bootstrap (item 3): B = 10000. Each cell's realizations are resampled
  with replacement within the cell, independently of every other cell
  (stratified; no panel-level joint resampling across cells or
  objectives, unlike reboot.py and partm.py, which resampled the 36
  (objective, rep) keys jointly). On every resample the unit's four
  coefficients are refitted.
    R2: the cell's index stream is rerun_analysis's own,
        default_rng(SeedSequence(boot key, kind 71)).integers(0, n, (B, n)),
        the same stream rerun_analysis used, so the L2 identity check
        below compares like with like.
    R1: chunk ci (resamples b0..b1-1) of a cell draws its indices from
        default_rng(SeedSequence((20261204, 107, block, rep, di, oi, d,
        ti, ri, ci))).integers(0, n, (b1 - b0, n)); block 0 and rep 0 for
        the real data; di, oi, ti, ri index DIFFS, OBJS, TAUS, RS. One
        stream per (cell, chunk): injective, and the same whichever worker
        runs the chunk. (A prefix of one longer draw is not used: NumPy's
        integers does not return the same leading rows for different
        sizes, found by T2 in the pre-run check.) Kind 107 is used by no other script
        (grep, 2026-12-04: 101 dtref bridge, 102 and 103 dtref_analysis,
        104 dtref_shape, 105 dtref_analysis2, 106 dtref_c3pool). Fixture
        data streams use kind 108 (selftest only). The C5 fixture uses
        kind 109 for its data and its resamples (selftest only; C5 below).
  Interval (item 1): two-sided 95% percentile, numpy.percentile(v, [2.5,
  97.5]) over the finite resamples; a resample whose coefficient is not
  finite is counted and excluded; a FLAG line if more than 1% of B.
  Pooled (item 6): the unweighted mean of the k unit coefficients; its
  interval from the B resampled unweighted means. Printed with k,
  sd_units, vbar, tau2_mm, Q, I2 and "tau2 truncated at 0" (rerun_
  analysis.hetero, the item 6 definitions; v_i = bootstrap variance of
  unit i's coefficient, ddof 1). The 1/v-weighted mean enters Q only.
  Worked example (item 6, m6_hetero's): y = -1.00, -0.95, -0.90, v_i =
  0.0009 each: pooled -0.95, sd_units 0.05, vbar 0.0009, tau2_mm 0.0016,
  Q 5.56, I2 0.6400 (checked in the selftest, T4).
  Windows: R1 has one, the archived slope over regimemap's J grid
  ("archived J grid"). R2 has W-full (primary) and W-ge (sensitivity, no
  verdict), as rerun_analysis.windows_for decides.
  The pooled point estimate on R1 equals reboot.py's panel fit exactly:
  OLS is linear in the response and every objective has the same 12 reps,
  so the mean of the three per-objective fits is the fit of the 36-key
  cell means. Only the interval construction differs.

PARALLEL FORM (CLAUDE.md rule 5)
  A multiprocessing.Pool over resample chunks: the B resamples are split
  into NCHUNK = 20 fixed chunks, whatever --workers is, and each chunk's
  coefficients are fitted in a worker. Results are concatenated in chunk
  order, so the numbers do not depend on the worker count (selftest T2
  checks the pool against the same chunks run serially, bitwise). R2's per-cell resampled
  S-slopes come from rerun_analysis.phase1, itself a Pool over cells.

PRE-SPECIFIED CRITERIA (fixed before first execution)
  C1  DIFFERENCE for one coefficient (item 1): the two-sided 95% interval
      excludes 0 (lo > 0 or hi < 0); otherwise "95% interval contains 0".
      Primary window only; W-ge prints "sensitivity, no verdict".
      Worked example: b3 interval [-0.0341, -0.0017]: DIFFERENCE;
      [-0.0197, +0.0109]: 95% interval contains 0.
      NULL RATE: with the coefficient's true value 0, about 0.06 per
      interval, not 0.05. Argued: each coefficient is a fixed linear
      combination of 20 cell means of n = 12 realizations; the percentile
      bootstrap of a mean of n draws has variance (n - 1)/n of the plug-in
      sampling variance, so for normal slopes the interval is a z-interval
      at 1.96 x sqrt(11/12) = 1.877, and 2 P(Z > 1.877) = 0.0605. Measured
      by the selftest null fixture (T3, NF replications x 4 panels,
      printed with its binomial standard error).
  C2  INTERACTION RESOLVED, round 1's rule applied unchanged (partm.py
      P-M2, reboot.py 278 to 282; tex 545 "required three of four with a
      consistent sign"): RESOLVED iff the pooled b3 interval (primary
      window) excludes 0 in at least 3 of the 4 panels and every panel
      that excludes 0 has the same sign of the point estimate; the word is
      then "b3 > 0 (gamma-hat)" or "b3 < 0 (gamma-hat)". Otherwise NOT
      RESOLVED. On gamma-hat, b3 > 0 means the r effect on gamma-hat grows
      (more flattening) with concentration; the round-1 words "sub-" and
      "super-additive" were defined on the deficit and are not used.
      Worked example: four panels, intervals excluding 0 in 1 of 4: NOT
      RESOLVED. In 3 of 4 with point estimates +0.02, +0.03, -0.01: NOT
      RESOLVED (signs differ). In 3 of 4, all positive: RESOLVED, b3 > 0.
      NULL RATE: with b3 = 0 in every panel and independent panels at the
      C1 rate p = 0.0605: P(at least 3 of 4) = 4 p^3 (1 - p) + p^4 =
      0.00084; with equal-sign probability 1/4 for three and 1/8 for four,
      about 0.0002. Argued by construction (panels are disjoint data);
      the null fixture prints the count of RESOLVED among its NF
      replications.
  C3  SURVIVES: round 1's interaction verdict, read from L1 ("NOT
      RESOLVED under the prespecified rule; no sign is claimed", "1 of 4"),
      survives on a given input iff C2 on the gamma-hat fit of that input
      gives the same verdict. If round 1 had been RESOLVED, survival would
      also need the same direction of the r-by-concentration effect; it
      was not, so only the verdict is compared. Printed for R1 and R2.
      Worked example: gamma-hat fit excludes 0 in 1 of 4: NOT RESOLVED,
      SURVIVES. In 3 of 4, all one sign: RESOLVED, DOES NOT SURVIVE.
      NULL RATE: under no interaction, C2 says NOT RESOLVED with
      probability about 0.9998, so SURVIVES fires with that probability;
      C3 is a description of agreement, not a test.
  C4  IDENTITY CHECKS (reproduction, not inference). gamma-hat and the
      deficit are affine (deficit = -1 - gamma-hat; regimemap.py 397,
      reboot.py 246), and OLS is linear in the response, so on the same
      data, design and resample indices each slope coefficient of the
      gamma-hat fit plus the matching deficit coefficient is 0, and each
      gamma-hat interval endpoint plus the opposite deficit endpoint is 0.
      The script never forms a negative of a coefficient; it adds the two
      printed numbers and compares the sum with the tolerance.
      TOL = 0.00005 + 1e-9: the logs print 4 decimals, so a logged number
      is within 0.00005 of its value.
      I1 (R1 against L1, b3 point only, 4 panels): |b3_gamma + b3_L1| <=
         TOL. Intervals are not compared: L1 resampled 36 keys jointly at
         4000 resamples, R1 here resamples within cells at 10000.
      I2 (R2 against L2, every unit and pooled b1, b2, b3, both windows):
         |point_gamma + point_L2| <= TOL, |lo_gamma + hi_L2| <= TOL,
         |hi_gamma + lo_L2| <= TOL.
      Worked example: b3_gamma +0.004812, b3_L1 -0.0048: sum +0.000012,
      pass. b3_gamma +0.0048, b3_L1 +0.0048: sum +0.0096, FAIL.
      A failure means the data, the code or the streams differ from what
      produced the log. It is printed with both numbers, nothing is
      adjusted, every other block still prints, and the run exits 9.
      NULL RATE: deterministic; 0 under correct inputs by the argument
      above (no sampling enters). Selftest T6 exercises pass and fail.
  C5  PER-OBJECTIVE NULL RATE (a calibration measurement, not a test).
      ADDED 2026-12-05, AFTER the real fits of 2026-12-05
      (logs/gammafit-real-round1-20261203.log,
      logs/gammafit-real-rerun-20261205.log), at Rahul's instruction
      (ledger N47, GAMMAFIT C5; design note
      logs/gammafit-c5-design-20261205.log). Pre-specified for this
      addition, before its first execution:
      - C5 measures calibration on synthetic nulls only. It reads no
        project data and is computed only under --selftest.
      - It changes no verdict rule (C1 to C4 are unchanged, word for
        word and in code) and no reading of the real data: the unit-row
        verdict words printed by the real runs are produced by the same
        code as before, and no logged number is reread or relabelled by
        this script.
      - Its sole use is to label the per-objective intervals quoted at
        tex 545 with the rate at which such an interval excludes 0 when
        the true coefficient is 0.
      What it measures: C1 is stated for one coefficient, but T3 measured
      it on the POOLED intervals only (mean of 3 units). The per-objective
      (unit) intervals, printed with a C1 verdict word on every unit row,
      had no measured null rate. C5 counts, for b1, b2 and b3 separately,
      the unit intervals that C1 would call DIFFERENCE when the true value
      is 0.
      Fixture: the construction T3 uses for C1, unchanged: fixture() with
      every b = 0 except a = -1, no per-objective offsets, slope noise
      N(0, 0.05) per realization, 12 realizations per cell, the 2 x 3 x 2
      x 20 cell grid; summarise() and r1_boot() as in T3; the same NF
      (--nf, default 400) and fixture B (--fixture-b, default 2000).
      Only the streams differ, under its own kind 109 (kinds 101 to 108
      are taken: grep of scripts/, 2026-12-05):
        data       SeedSequence((20261204, 109, 0, rep, di, oi, d, ti, ri))
        resamples  SeedSequence((20261204, 109, 1, rep, di, oi, d, ti, ri,
                   chunk)), as r1_boot draws them
      rep = 0 .. NF - 1. No existing stream (107, 108, kind 71) is
      touched, so T1 to T6 print what they printed before.
      Count: per coefficient j in (b1, b2, b3), 2 diffusions x 2 d x 3
      objectives x NF unit intervals (4800 at NF 400); per objective, 2 x
      2 x NF (1600). Rate = DIFFERENCE count / intervals; binomial SE
      sqrt(rate (1 - rate) / intervals). Within one coefficient the
      intervals are independent: each comes from its own fixture cells
      and its own resample streams. b1, b2, b3 of one unit share data and
      are not independent of each other; they are reported separately.
      Worked example (hypothetical counts, not a result): 300 DIFFERENCE
      of 4800 b2 unit intervals gives rate 0.0625, SE 0.0035; tex 545
      would then say that under the null fixture a per-objective b2
      interval excluded 0 at rate 0.0625, not 0.05.
      NULL RATE: C5 is itself the measurement of a null rate; its
      expected value is the C1 value, about 0.0605 per interval, by C1's
      argument (a unit coefficient is a fixed linear combination of 20
      cell means of n = 12 draws, as the pooled one is of 60). No pass
      threshold is set on the measured rate: a threshold would be a
      criterion fixed on the very calibration C5 exists to report. The
      selftest's exit depends only on T7, a structural check: every unit
      interval of the C5 fixture is finite and counted (3 x 12 x NF).
      The C5 block prints the T3 pooled rates (C1) beside it, from the
      same run.
  SIGN AND MAGNITUDE, printed beside each comparison (description, no
  criterion): "opposite" if the two point estimates have opposite signs,
  "same" if the same, "zero" if either is 0; |gamma-hat coefficient|,
  |logged coefficient| and their difference. Worked example: +0.0048
  against -0.0048: opposite; magnitudes 0.0048 and 0.0048, difference
  +0.0000.

CHECKS BEFORE ANY STATISTIC (exit 2 with a named message)
  Grid: rerunlib.GRID["RMAP"] must equal the grid above (diffs, objs,
  dims, taus, rs, M 12). R1: file sha256 equals ROUND1_CSV_SHA256; every
  row has part M and lies on the grid; each of the 240 cells has reps 0 to
  11 exactly once; every slope finite. R2: rerun.check_p1 (archive
  identity), rerun.load_plan (plan PASS flags), the plan's rerunlib and
  costprobe2 hashes equal the current files', rerun_analysis.load_runs
  (sha256.txt, plan match per realization); every RMAP realization
  present, else exit 7. L1 and L2: sha256 equals the pinned value; L1
  yields exactly 4 panel lines, L2 exactly 2 x 2 x 3 x 4 = 48 lines per
  window present.

SELFTEST (--selftest; reads no project data, synthetic values only)
  T1 exact recovery: noise 0, per (panel, objective) coefficients drawn
     from a fixed list; every point and every resampled coefficient
     within 1e-10 of truth. Pass iff all are.
  T2 worker invariance: a noisy fixture fitted through the pool and with
     the same NCHUNK chunks serially in process; arrays bitwise equal.
     Pass iff so.
  T3 null fixture (all b = 0 except a = -1, slope noise N(0, 0.05) per
     realization, 12 per cell), NF replications at --fixture-b resamples:
     DIFFERENCE rate of pooled b1, b2, b3 (C1) and RESOLVED count (C2).
     Pass iff each rate <= 0.10 (C1 expected 0.0605; 0.10 is about 6
     binomial standard errors above it at NF 400) and RESOLVED <= 2.
  T3c coverage fixture: true b = (-1.06, 0.10, 0.02, 0.005) plus
     per-objective offsets, same noise: share of pooled intervals that
     contain the true pooled value. Pass iff >= 0.90 per coefficient
     (expected about 0.94 by the C1 argument).
  T4 hetero: the item 6 worked example reproduces (tau2_mm 0.0016, I2
     0.6400); a k = 2 case with s2 < vbar prints "tau2 truncated at 0".
  T5 log readers on synthetic text in the L1 and L2 formats return the
     written values; a block with 3 L1 lines, or 47 L2 lines, is refused.
  T6 C2, C3 and C4 decision functions on the worked examples above.
  C5 per-objective null fixture (added 2026-12-05; criterion C5 above),
     printed in its own block after T6: DIFFERENCE rate of the unit
     intervals for b1, b2, b3, each overall and per objective, with the
     T3 pooled rates beside them. Report only; no pass threshold.
  T7 structural check of the C5 fixture: every one of its 3 x 12 x NF
     unit intervals is finite and counted. Pass iff so.
  The selftest exits 0 iff every T passes, else 1.

HOW TO RUN (laptop, from the repository root)
  .venv/bin/python scripts/gammafit.py --selftest --workers 2
  .venv/bin/python scripts/gammafit.py --workers 2 \\
      --plan-from runs/rerun-plan-20261028-212945 \\
      --runs <the eighteen run folders of logs/rerun-analysis21-20261030-1446.log, comma-separated>
Exit codes: 0 done; 1 selftest failed; 2 input or setup error; 7 RMAP
incomplete; 9 an identity check (C4) failed.
NumPy only; no SciPy, no pandas. Python 3.8 to 3.11 syntax.
"""

import os

THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
for _v in THREAD_VARS:
    os.environ[_v] = "1"

import argparse                                                 # noqa: E402
import csv                                                      # noqa: E402
import hashlib                                                  # noqa: E402
import math                                                     # noqa: E402
import multiprocessing                                          # noqa: E402
import platform                                                 # noqa: E402
import re                                                       # noqa: E402
import resource                                                 # noqa: E402
import sys                                                      # noqa: E402
import time                                                     # noqa: E402

import numpy as np                                              # noqa: E402

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import rerun_analysis as ra                                     # noqa: E402

rl = ra.rl

B = ra.B
ENTROPY = 20261204
KIND_BOOT_R1 = 107
KIND_FIXTURE = 108
KIND_C5 = 109
NCHUNK = 20
DIFFS = ["isotropic", "anisotropic"]
OBJS = ["ackley", "rastrigin", "sphere"]
DIMS = [10, 40]
TAUS = [0.5, 0.1, 0.03, 0.01]
RS = [0.5, 1.0, 1.5, 2.0, 3.0]
M1 = 12
COEF = ["a", "b1", "b2", "b3"]
TOL = 0.00005 + 1e-9
FLAG_FRAC = 0.01

ROUND1_CSV = "regimemap_M_real.csv"
ROUND1_CSV_SHA256 = "44d1e67fd77a6362fa4079ee7e0b13d3b83687c15573ecaa9d410fce272a79b5"
L1_PATH = os.path.join("round1-zip", "cbo-gap", "logs_reboot.log")
L1_SHA256 = "bc3fb23cf3dd998b2bcf868eb015cbecae7d8aa590f4ff38e69e98ccf4ae616e"
L2_PATH = os.path.join("logs", "rerun-analysis21-20261030-1446.log")
L2_SHA256 = "dbe63057d5a6baa39e2c55f05e7eafe18bbdb1f8b3073de29203a2d48f7e811a"

L1_HEAD = "INTERACTION b3 per panel, 4000 resamples"
L1_RE = re.compile(r"^\s+(isotropic|anisotropic)\s+(\d+)\s+([+-]\d+\.\d{4})\s+"
                   r"\[([+-]\d+\.\d{4}),([+-]\d+\.\d{4})\]\s+(YES|no)\s*$")
L1_COUNT_RE = re.compile(r"^\s+intervals excluding zero: (\d+) of 4\s*$")
L2_HEAD = "RMAP  panel model Delta = a + b1 g + b2 h + b3 g h (J3)"
L2_END = "partm P-M4 (RMAP against ONSET"
L2_RE = re.compile(r"^\s+RMAP\s+panel (b[123])\s+(isotropic|anisotropic) d=(\d+)\s+(unit|pooled)\s+"
                   r"(ackley|rastrigin|sphere|mean of 3 units)\s+(W-full|W-ge)\s+([+-]\d+\.\d{4}) "
                   r"\[([+-]\d+\.\d{4}), ([+-]\d+\.\d{4})\]")


def say(s=""):
    print(s)
    sys.stdout.flush()


def hdr(s):
    say("")
    say("-" * 100)
    say(s)
    say("-" * 100)


def f4(x):
    return ra.fmt(x, 4)


def die(msg, code=2):
    sys.stderr.write(msg + "\n")
    say("  STOP: " + msg)
    sys.exit(code)


def sha_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for blk in iter(lambda: fh.read(1 << 20), b""):
            h.update(blk)
    return h.hexdigest()


def rss_mb():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0


# --------------------------------------------------------------------------
# design
# --------------------------------------------------------------------------

def design():
    X = []
    for t in TAUS:
        for r in RS:
            g = math.log10(0.5 / t)
            h = math.log(r / 0.5) / math.log(2.0)
            X.append([1.0, g, h, g * h])
    return np.array(X)


XD = design()


def fit(Y):
    """OLS of Y (20, or 20 x n) on the design; returns 4 (or 4 x n)."""
    return np.linalg.lstsq(XD, Y, rcond=None)[0]


# --------------------------------------------------------------------------
# R1-style bootstrap: per-cell streams, pool over resample chunks
# --------------------------------------------------------------------------

def chunks(nb):
    edges = [int(round(nb * i / float(NCHUNK))) for i in range(NCHUNK + 1)]
    return [(edges[i], edges[i + 1]) for i in range(NCHUNK) if edges[i + 1] > edges[i]]


def r1_chunk(a):
    """a: (slopes (2,3,2,4,5,n), prefix list, chunk index ci, b0, b1).
    Returns (b0, coefs (2,3,2,4,b1-b0), worker peak RSS MB)."""
    slopes, prefix, ci, b0, b1 = a
    n = slopes.shape[-1]
    out = np.empty((2, 3, 2, 4, b1 - b0))
    for di in range(2):
        for oi in range(3):
            for dd in range(2):
                Y = np.empty((20, b1 - b0))
                for ti in range(4):
                    for ri in range(5):
                        ss = np.random.SeedSequence(list(prefix) + [di, oi, DIMS[dd], ti, ri, ci])
                        idx = np.random.default_rng(ss).integers(0, n, size=(b1 - b0, n))
                        Y[ti * 5 + ri] = slopes[di, oi, dd, ti, ri][idx].mean(axis=1)
                out[di, oi, dd] = fit(Y)
    return b0, out, rss_mb()


def r1_boot(pool, slopes, prefix, nb, serial=False):
    jobs = [(slopes, prefix, ci, b0, b1) for ci, (b0, b1) in enumerate(chunks(nb))]
    res = [r1_chunk(j) for j in jobs] if serial else pool.map(r1_chunk, jobs, chunksize=1)
    res.sort(key=lambda z: z[0])
    return np.concatenate([z[1] for z in res], axis=-1), [z[2] for z in res]


def points_from_slopes(slopes):
    """(2,3,2,4,5,n) slopes -> (2,3,2,4) coefficients on cell S-slopes."""
    cm = slopes.mean(axis=-1)
    out = np.empty((2, 3, 2, 4))
    for di in range(2):
        for oi in range(3):
            for dd in range(2):
                out[di, oi, dd] = fit(cm[di, oi, dd].reshape(20))
    return out


def coef_chunk(a):
    """a: (b0, Y chunk (2,3,2,20,c)). Returns (b0, coefs (2,3,2,4,c), RSS)."""
    b0, Y = a
    out = np.empty(Y.shape[:3] + (4, Y.shape[-1]))
    for di in range(2):
        for oi in range(3):
            for dd in range(2):
                out[di, oi, dd] = fit(Y[di, oi, dd])
    return b0, out, rss_mb()


# --------------------------------------------------------------------------
# reporting (item 1, item 6)
# --------------------------------------------------------------------------

def summarise(pts, vecs, primary):
    """pts (2,3,2,4), vecs (2,3,2,4,B'). Returns dict (di,dd,j) ->
    {'units': [(obj, point, q)], 'pooled': (point, q, verdict, het, flag)}."""
    out = {}
    nb = vecs.shape[-1]
    for di in range(2):
        for dd in range(2):
            for j in range(4):
                units = []
                vi = []
                for oi in range(3):
                    q = ra.pct(vecs[di, oi, dd, j])
                    units.append((OBJS[oi], float(pts[di, oi, dd, j]), q,
                                  ra.diff_verdict(q) if primary else "sensitivity, no verdict"))
                    vi.append(float(np.nanvar(vecs[di, oi, dd, j], ddof=1)))
                pv = vecs[di, :, dd, j].mean(axis=0)
                q = ra.pct(pv)
                het = ra.hetero(pts[di, :, dd, j], vi)
                flag = "FLAG non-finite above 1%" if q["nf"] > FLAG_FRAC * nb else ""
                out[(di, dd, j)] = {"units": units,
                                    "pooled": (float(pts[di, :, dd, j].mean()), q,
                                               ra.diff_verdict(q) if primary else "sensitivity, no verdict",
                                               het, flag)}
    return out


def print_summary(label, wlabel, S, nb):
    hdr("{}  gamma-hat = a + b1 g + b2 h + b3 g h, window {}".format(label, wlabel))
    say("  {:<12} {:<4} {:<3} {:<7} {:<16} {:>8}  {:<20} {:<26} {}".format(
        "diffusion", "d", "", "level", "unit", "estimate", "95% interval", "verdict", "non-finite / heterogeneity"))
    for di in range(2):
        for dd in range(2):
            for j in range(4):
                e = S[(di, dd, j)]
                for (o, p, q, v) in e["units"]:
                    say("  {:<12} {:<4} {:<3} {:<7} {:<16} {:>8}  [{}, {}]  {:<26} {} of {}".format(
                        DIFFS[di], DIMS[dd], COEF[j], "unit", o, f4(p), f4(q["lo"]), f4(q["hi"]), v, q["nf"], nb))
                p, q, v, het, flag = e["pooled"]
                say("  {:<12} {:<4} {:<3} {:<7} {:<16} {:>8}  [{}, {}]  {:<26} {} of {}  k {} sd_units {} vbar {} "
                    "tau2_mm {} Q {} I2 {} {} {}".format(
                        DIFFS[di], DIMS[dd], COEF[j], "pooled", "mean of 3 units", f4(p), f4(q["lo"]), f4(q["hi"]),
                        v, q["nf"], nb, het["k"], f4(het["sd_units"]), ra.fmt(het["vbar"], 6),
                        ra.fmt(het["tau2_mm"], 6), ra.fmt(het.get("Q", float("nan")), 4), het["I2"],
                        het["trunc"], flag))
            say("")


# --------------------------------------------------------------------------
# decision functions (C2, C3, C4) and comparison helpers
# --------------------------------------------------------------------------

def c2(panels):
    """panels: list of (point, lo, hi). Returns (n_excl, verdict)."""
    ex = [p for (p, lo, hi) in panels if (lo > 0 or hi < 0)]
    signs = set(int(np.sign(p)) for p in ex)
    if len(ex) >= 3 and len(signs) == 1 and 0 not in signs:
        return len(ex), "RESOLVED, b3 {} 0 (gamma-hat)".format(">" if signs.pop() > 0 else "<")
    return len(ex), "NOT RESOLVED"


def c3(round1_verdict, gamma_verdict):
    r1 = "NOT RESOLVED" if round1_verdict.startswith("NOT RESOLVED") else "RESOLVED"
    gv = "NOT RESOLVED" if gamma_verdict.startswith("NOT RESOLVED") else "RESOLVED"
    if r1 == "RESOLVED":
        return "UNDECIDABLE HERE (round 1 resolved; direction comparison not specified)"
    return "SURVIVES" if gv == r1 else "DOES NOT SURVIVE"


def ident(x, y):
    """C4: x + y within TOL. Returns (sum, ok)."""
    s = x + y
    return s, bool(abs(s) <= TOL)


def relation(x, y):
    sx, sy = np.sign(x), np.sign(y)
    if sx == 0 or sy == 0:
        return "zero"
    return "same" if sx == sy else "opposite"


# --------------------------------------------------------------------------
# log readers
# --------------------------------------------------------------------------

def read_l1_lines(lines):
    """Returns ({(diff, d): (b3, lo, hi, excl, lineno)}, count, verdict,
    count_line, verdict_line). Exit 2 on any deviation."""
    try:
        h = next(i for i, s in enumerate(lines) if s.strip() == L1_HEAD)
    except StopIteration:
        die("L1: header {!r} not found".format(L1_HEAD))
    out = {}
    count = verdict = None
    cl = vl = None
    for i in range(h + 1, min(h + 40, len(lines))):
        s = lines[i].rstrip("\r\n")
        m = L1_RE.match(s)
        if m:
            key = (m.group(1), int(m.group(2)))
            if key in out:
                die("L1: panel {} twice".format(key))
            out[key] = (float(m.group(3)), float(m.group(4)), float(m.group(5)), m.group(6) == "YES", i + 1)
            continue
        m = L1_COUNT_RE.match(s)
        if m:
            count, cl = int(m.group(1)), i + 1
            continue
        if count is not None and s.strip():
            verdict, vl = s.strip(), i + 1
            break
    want = set((df, d) for df in DIFFS for d in DIMS)
    if set(out) != want or count is None or verdict is None:
        die("L1: expected 4 panel lines, a count line and a verdict line; found {} panels".format(len(out)))
    return out, count, verdict, cl, vl


def read_l2_lines(lines):
    """Returns {(coef, diff, d, level, unit, window): (pt, lo, hi, lineno)}."""
    try:
        h = next(i for i, s in enumerate(lines) if s.strip() == L2_HEAD)
    except StopIteration:
        die("L2: header {!r} not found".format(L2_HEAD))
    out = {}
    end = None
    for i in range(h + 1, len(lines)):
        s = lines[i].rstrip("\r\n")
        if L2_END in s:
            end = i
            break
        m = L2_RE.match(s)
        if m:
            lev = m.group(4)
            unit = m.group(5) if lev == "unit" else "pooled"
            key = (m.group(1), m.group(2), int(m.group(3)), lev, unit, m.group(6))
            if key in out:
                die("L2: line {} repeats {}".format(i + 1, key))
            out[key] = (float(m.group(7)), float(m.group(8)), float(m.group(9)), i + 1)
        elif s.strip() and not s.strip().startswith("-"):
            die("L2: unparsed line {} inside the block: {!r}".format(i + 1, s[:80]))
    if end is None:
        die("L2: end marker {!r} not found".format(L2_END))
    wins = sorted(set(k[5] for k in out))
    for w in wins:
        n = sum(1 for k in out if k[5] == w)
        if n != 48:
            die("L2: window {} has {} lines, expected 48".format(w, n))
    if "W-full" not in wins:
        die("L2: no W-full lines")
    return out


def read_log(path, sha, enc):
    if not os.path.isfile(path):
        die("missing log {}".format(path))
    got = sha_file(path)
    if got != sha:
        die("log {} sha256 {} differs from the pinned {}".format(path, got, sha))
    with open(path, "r", encoding=enc, newline="") as fh:
        return fh.read().split("\n")


# --------------------------------------------------------------------------
# inputs
# --------------------------------------------------------------------------

def check_grid():
    g = rl.GRID["RMAP"]
    ok = (list(g["diffs"]) == DIFFS and list(g["objs"]) == OBJS and list(g["dims"]) == DIMS and
          [float(x) for x in g["taus"]] == TAUS and [float(x) for x in g["rs"]] == RS and int(g["M"]) == M1)
    if not ok:
        die("rerunlib.GRID['RMAP'] {} differs from this script's grid".format(g))


def grid_index(vals, x, tol):
    for i, v in enumerate(vals):
        if abs(v - x) < tol:
            return i
    return None


def read_round1(path):
    if not os.path.isfile(path):
        die("R1: missing {}".format(path))
    got = sha_file(path)
    if got != ROUND1_CSV_SHA256:
        die("R1: {} sha256 {} differs from the pinned {}".format(path, got, ROUND1_CSV_SHA256))
    S = np.full((2, 3, 2, 4, 5, M1), np.nan)
    seen = np.zeros((2, 3, 2, 4, 5, M1), dtype=int)
    n = 0
    with open(path, newline="") as fh:
        for ln, x in enumerate(csv.DictReader(fh), start=2):
            if x["part"] != "M":
                die("R1: line {}: part {!r}, expected M".format(ln, x["part"]))
            try:
                di = DIFFS.index(x["diffusion"])
                oi = OBJS.index(x["objective"])
                dd = DIMS.index(int(x["d"]))
            except ValueError:
                die("R1: line {}: off the grid ({}, {}, {})".format(ln, x["diffusion"], x["objective"], x["d"]))
            ti = grid_index(TAUS, float(x["tau"]), 1e-12)
            ri = grid_index(RS, float(x["r"]), 1e-9)
            rep = int(x["rep"])
            if ti is None or ri is None or not (0 <= rep < M1):
                die("R1: line {}: tau {} r {} rep {} off the grid".format(ln, x["tau"], x["r"], x["rep"]))
            s = float(x["slope"])
            if not np.isfinite(s):
                die("R1: line {}: slope not finite".format(ln))
            S[di, oi, dd, ti, ri, rep] = s
            seen[di, oi, dd, ti, ri, rep] += 1
            n += 1
    if not np.all(seen == 1):
        die("R1: {} (cell, rep) slots not filled exactly once".format(int(np.sum(seen != 1))))
    say("  R1 read {}  sha256 {}  rows {}  cells 240 x 12 reps, all finite, part M".format(path, got, n))
    return S


def rerun_inputs(plan, runs, workers):
    """Returns {window label: (pts (2,3,2,4) of S-slopes per cell -> reshaped
    later, Y (2,3,2,20,B), primary)} built with rerun_analysis's readers."""
    if not ra.rerun.check_p1():
        die("R2: rerun.check_p1 failed (archive identity)")
    pparams, cells, plan_sha = ra.rerun.load_plan(plan)
    hs = ra.rerun.script_hashes()
    for k in ("rerunlib_sha256", "costprobe2_sha256"):
        if pparams.get(k) != hs[k]:
            die("R2: plan built with a different {} ({} vs {})".format(k, pparams.get(k), hs[k]))
    say("  R2 plan {}  rerun_plan.csv sha256 {}".format(plan, plan_sha))
    expected = {}
    for c in cells:
        if c["beta"] is None or c["row"] != c["owner"]:
            continue
        for df in c["diffs"]:
            for rep in range(c["M"]):
                expected[ra.task_tid(c, df, rep)] = (c, df)
    hdr("R2 A0  reading run folders (rerun_analysis.load_runs)")
    real = ra.load_runs(runs, expected)
    by_row = {}
    for c in cells:
        by_row.setdefault(c["row"], []).append(c)
    rc = by_row.get("RMAP", [])
    need = [(c, df, rep) for c in rc for df in c["diffs"] for rep in range(c["M"])]
    have = sum(1 for (c, df, rep) in need if ra.task_tid(c, df, rep) in real)
    pending = any(c["beta"] is None for c in rc)
    say("  RMAP cells {}  realizations {}  present {}{}".format(len(rc), len(need), have,
                                                             "  beta pending" if pending else ""))
    if pending or have != len(need) or sum(len(c["diffs"]) for c in rc) != 240:
        die("R2: RMAP incomplete; nothing computed", 7)
    hdr("R2 phase 1  per-cell S-slopes and kind-71 resamples (rerun_analysis.phase1, Pool over cells)")
    results = {}
    ra.phase1(["RMAP"], by_row, real, workers, results)
    ctx = ra.Ctx({"RMAP": rc}, results, real)
    out = {}
    for w, wl, prim in ra.windows_for(rc):
        P = np.empty((2, 3, 2, 20))
        Y = np.empty((2, 3, 2, 20, B))
        for di, df in enumerate(DIFFS):
            for oi, o in enumerate(OBJS):
                for dd, d in enumerate(DIMS):
                    for ti, t in enumerate(TAUS):
                        for ri, r in enumerate(RS):
                            p, v = ctx.S(ctx.cell("RMAP", obj=o, d=d, tau=t, r=r), df, w)
                            P[di, oi, dd, ti * 5 + ri] = p
                            Y[di, oi, dd, ti * 5 + ri] = v
        out[wl] = (P, Y, prim)
    return out


def fit_r2(pool, P, Y):
    pts = np.empty((2, 3, 2, 4))
    for di in range(2):
        for oi in range(3):
            for dd in range(2):
                pts[di, oi, dd] = fit(P[di, oi, dd])
    jobs = [(b0, Y[..., b0:b1]) for (b0, b1) in chunks(Y.shape[-1])]
    res = pool.map(coef_chunk, jobs, chunksize=1)
    res.sort(key=lambda z: z[0])
    return pts, np.concatenate([z[1] for z in res], axis=-1), [z[2] for z in res]


# --------------------------------------------------------------------------
# comparisons
# --------------------------------------------------------------------------

def compare_l1(label, S, L1):
    """S: summary of the primary window. Prints b3 against L1. Returns
    number of I1 failures."""
    tab, count, verdict, cl, vl = L1
    hdr("{}: gamma-hat fit beside the round-1 deficit fit (L1 {})".format(label, L1_PATH))
    say("  L1 line {}: 'intervals excluding zero: {} of 4'; line {}: {!r}".format(cl, count, vl, verdict))
    say("  L1 holds b3 only. a, b1, b2 of the deficit fit: no round-1 log (N47); none printed.")
    say("  {:<12} {:<4} {:>9} {:<20} {:<26} | {:>9} {:<20} {:<4} {:>5} | {:<9} {:>8} {:>8} {:>9} {}".format(
        "diffusion", "d", "b3 gamma", "95% (this fit)", "verdict", "b3 L1", "95% (L1)", "excl", "line",
        "sign", "|gamma|", "|L1|", "|g|-|L1|", "I1 sum"))
    fails = 0
    for di, df in enumerate(DIFFS):
        for dd, d in enumerate(DIMS):
            p, q, v, het, flag = S[(di, dd, 3)]["pooled"]
            lb, llo, lhi, lex, ln = tab[(df, d)]
            s, ok = ident(p, lb)
            fails += 0 if ok else 1
            say("  {:<12} {:<4} {:>9} [{}, {}]  {:<26} | {:>9} [{}, {}] {:<4} {:>5} | {:<9} {:>8.4f} {:>8.4f} {:>9} "
                "{} {}".format(df, d, f4(p), f4(q["lo"]), f4(q["hi"]), v, f4(lb), f4(llo), f4(lhi),
                               "YES" if lex else "no", ln, relation(p, lb), abs(p), abs(lb), f4(abs(p) - abs(lb)),
                               ra.fmt(s, 6), "pass" if ok else "FAIL"))
    return fails


def compare_l2(label, sums, L2):
    """sums: {wlabel: summary}. Prints every L2 line beside the gamma-hat
    fit. Returns number of I2 failures."""
    hdr("{}: gamma-hat fit beside the round-2 deficit fit (L2 {})".format(label, L2_PATH))
    say("  I2: point sum, lo_gamma + hi_L2, hi_gamma + lo_L2, each within {:.9f}".format(TOL))
    fails = 0
    n = 0
    for wl in sorted(sums):
        S = sums[wl]
        for di, df in enumerate(DIFFS):
            for dd, d in enumerate(DIMS):
                for j in (1, 2, 3):
                    e = S[(di, dd, j)]
                    rows = [(o, p, q) for (o, p, q, v) in e["units"]]
                    pp, pq = e["pooled"][0], e["pooled"][1]
                    rows.append(("pooled", pp, pq))
                    for (u, p, q) in rows:
                        key = (COEF[j], df, d, "pooled" if u == "pooled" else "unit", u, wl)
                        if key not in L2:
                            say("  {} {} d={} {} {} {}: no L2 line".format(wl, df, d, COEF[j], u, "-"))
                            fails += 1
                            continue
                        lp, llo, lhi, ln = L2[key]
                        s0, ok0 = ident(p, lp)
                        s1, ok1 = ident(q["lo"], lhi)
                        s2, ok2 = ident(q["hi"], llo)
                        ok = ok0 and ok1 and ok2
                        fails += 0 if ok else 1
                        n += 1
                        say("  {:<7} {:<12} d={:<3} {:<3} {:<10} gamma {:>8} [{}, {}] | L2 line {:>5} {:>8} [{}, {}] | "
                            "{:<9} |g| {:.4f} |L2| {:.4f} | sums {} {} {} {}".format(
                                wl, df, d, COEF[j], u, f4(p), f4(q["lo"]), f4(q["hi"]), ln, f4(lp), f4(llo),
                                f4(lhi), relation(p, lp), abs(p), abs(lp), ra.fmt(s0, 6), ra.fmt(s1, 6),
                                ra.fmt(s2, 6), "pass" if ok else "FAIL"))
    say("\n  I2: {} comparisons, {} failed".format(n, fails))
    return fails


def survive_block(label, S, L1):
    tab, count, verdict, cl, vl = L1
    panels = []
    for di in range(2):
        for dd in range(2):
            p, q, v, het, flag = S[(di, dd, 3)]["pooled"]
            panels.append((p, q["lo"], q["hi"]))
    nex, gv = c2(panels)
    say("  {}: C2 on gamma-hat pooled b3: intervals excluding 0: {} of 4 -> {}".format(label, nex, gv))
    say("  {}: round 1 (L1 lines {} and {}): {} of 4, {!r}".format(label, cl, vl, count, verdict))
    say("  {}: C3: {}".format(label, c3(verdict, gv)))


# --------------------------------------------------------------------------
# selftest
# --------------------------------------------------------------------------

def fixture(block, rep, coefs, offsets, noise, kind=KIND_FIXTURE):
    """Synthetic slopes (2,3,2,4,5,12): cell value from coefs + offsets[oi]
    plus N(0, noise) per realization, kind 108 streams (kind 109 for C5;
    the default keeps every T1 to T3c stream as it was)."""
    S = np.empty((2, 3, 2, 4, 5, M1))
    for di in range(2):
        for oi in range(3):
            for dd in range(2):
                b = np.asarray(coefs[di][dd], float) + np.asarray(offsets[oi], float)
                mu = XD.dot(b)
                for ti in range(4):
                    for ri in range(5):
                        rng = np.random.default_rng(np.random.SeedSequence(
                            [ENTROPY, kind, block, rep, di, oi, DIMS[dd], ti, ri]))
                        S[di, oi, dd, ti, ri] = mu[ti * 5 + ri] + noise * rng.standard_normal(M1)
    return S


def c5_block(pool, nf, fb, c1_ndiff, c1_n):
    """C5: DIFFERENCE rate of the per-objective (unit) intervals under the
    T3 null construction, kind 109 streams. Prints its own block with the
    T3 pooled (C1) rates beside it. Returns T7 (every unit interval finite
    and counted)."""
    hdr("C5  PER-OBJECTIVE NULL RATE (unit intervals; synthetic null, kind {}; report only, no pass threshold)".format(
        KIND_C5))
    zero = [[[-1.0, 0.0, 0.0, 0.0]] * 2] * 2
    zoff = [[0.0] * 4] * 3
    ndiff = np.zeros((3, 4), dtype=int)   # objective x coefficient
    nfin = np.zeros((3, 4), dtype=int)
    for rep in range(nf):
        S = fixture(0, rep, zero, zoff, 0.05, kind=KIND_C5)
        sm = summarise(points_from_slopes(S), r1_boot(pool, S, [ENTROPY, KIND_C5, 1, rep], fb)[0], True)
        for di in range(2):
            for dd in range(2):
                for j in (1, 2, 3):
                    for oi, (o, p, q, v) in enumerate(sm[(di, dd, j)]["units"]):
                        if np.isfinite(q["lo"]) and np.isfinite(q["hi"]):
                            nfin[oi, j] += 1
                        if v == "DIFFERENCE":
                            ndiff[oi, j] += 1
    nunit = 4 * nf
    ntot = 3 * nunit
    say("  fixture: as T3 (a = -1, b1 = b2 = b3 = 0, no offsets, noise N(0, 0.05), 12 per cell), NF {}, B {}".format(
        nf, fb))
    say("  intervals per coefficient: 2 diffusions x 2 d x 3 objectives x NF = {}; per objective {}".format(
        ntot, nunit))
    say("  expected about 0.0605 per interval (C1 argument); rate = DIFFERENCE / intervals; SE = sqrt(r (1 - r) / n)")
    say("")
    say("  {:<4} {:<22} {:>10} {:>7} {:>8} {:>8}".format("coef", "level", "DIFFERENCE", "of", "rate", "SE"))
    for j in (1, 2, 3):
        k = int(ndiff[:, j].sum())
        r = k / float(ntot)
        se = math.sqrt(max(r * (1 - r), 1e-12) / ntot)
        say("  {:<4} {:<22} {:>10} {:>7} {:>8.4f} {:>8.4f}".format(COEF[j], "unit, all objectives", k, ntot, r, se))
        for oi in range(3):
            k = int(ndiff[oi, j])
            r = k / float(nunit)
            se = math.sqrt(max(r * (1 - r), 1e-12) / nunit)
            say("  {:<4} {:<22} {:>10} {:>7} {:>8.4f} {:>8.4f}".format(COEF[j], "unit, " + OBJS[oi], k, nunit, r, se))
        k = int(c1_ndiff[j])
        r = k / float(c1_n)
        se = math.sqrt(max(r * (1 - r), 1e-12) / c1_n)
        say("  {:<4} {:<22} {:>10} {:>7} {:>8.4f} {:>8.4f}   (C1, T3 above, kind 108 fixture)".format(
            COEF[j], "pooled (C1, T3)", k, c1_n, r, se))
        say("")
    t7 = bool(np.all(nfin[:, 1:] == nunit))
    say("  T7 C5 fixture: finite unit intervals {} of {} expected  {}".format(
        int(nfin[:, 1:].sum()), 3 * ntot, "PASS" if t7 else "FAIL"))
    return t7


def selftest(pool, workers, nf, fb):
    res = {}
    hdr("SELFTEST  synthetic values only; no project data read")
    # T1
    coefs = [[[-1.06, 0.10, 0.02, 0.005], [-1.02, 0.25, 0.12, -0.02]],
             [[-1.04, 0.16, 0.07, 0.021], [-0.98, 0.24, 0.07, 0.004]]]
    offs = [[0.0, 0.0, 0.0, 0.0], [0.01, -0.03, 0.002, 0.004], [-0.02, 0.01, -0.005, -0.003]]
    S = fixture(1, 0, coefs, offs, 0.0)
    pts = points_from_slopes(S)
    vec, _ = r1_boot(pool, S, [ENTROPY, KIND_BOOT_R1, 1, 0], fb)
    err = 0.0
    for di in range(2):
        for oi in range(3):
            for dd in range(2):
                tr = np.asarray(coefs[di][dd]) + np.asarray(offs[oi])
                err = max(err, float(np.max(np.abs(pts[di, oi, dd] - tr))),
                          float(np.max(np.abs(vec[di, oi, dd] - tr[:, None]))))
    res["T1"] = err <= 1e-10
    say("  T1 exact recovery: largest |coefficient - truth| over points and {} resamples: {:.3e}  {}".format(
        fb, err, "PASS" if res["T1"] else "FAIL"))
    # T2
    S = fixture(2, 0, coefs, offs, 0.05)
    v_pool, _ = r1_boot(pool, S, [ENTROPY, KIND_BOOT_R1, 2, 0], fb)
    v_one, _ = r1_boot(pool, S, [ENTROPY, KIND_BOOT_R1, 2, 0], fb, serial=True)
    res["T2"] = bool(np.array_equal(v_pool, v_one))
    say("  T2 worker invariance ({} chunks through a pool of {} workers against the same chunks serially): bitwise equal {}  {}".format(
        len(chunks(fb)), workers, res["T2"], "PASS" if res["T2"] else "FAIL"))
    # T3 null and T3c coverage
    zero = [[[-1.0, 0.0, 0.0, 0.0]] * 2] * 2
    zoff = [[0.0] * 4] * 3
    ndiff = np.zeros(4, dtype=int)
    nres = 0
    cover = np.zeros(4, dtype=int)
    for rep in range(nf):
        S = fixture(3, rep, zero, zoff, 0.05)
        sm = summarise(points_from_slopes(S), r1_boot(pool, S, [ENTROPY, KIND_BOOT_R1, 3, rep], fb)[0], True)
        panels = []
        for di in range(2):
            for dd in range(2):
                for j in (1, 2, 3):
                    if sm[(di, dd, j)]["pooled"][2] == "DIFFERENCE":
                        ndiff[j] += 1
                p, q = sm[(di, dd, 3)]["pooled"][:2]
                panels.append((p, q["lo"], q["hi"]))
        nres += 1 if c2(panels)[1].startswith("RESOLVED") else 0
        S = fixture(4, rep, coefs, offs, 0.05)
        sm = summarise(points_from_slopes(S), r1_boot(pool, S, [ENTROPY, KIND_BOOT_R1, 4, rep], fb)[0], True)
        for di in range(2):
            for dd in range(2):
                tr = np.asarray(coefs[di][dd]) + np.mean(np.asarray(offs), axis=0)
                for j in range(4):
                    q = sm[(di, dd, j)]["pooled"][1]
                    cover[j] += 1 if (q["lo"] <= tr[j] <= q["hi"]) else 0
    npan = 4 * nf
    t3 = True
    for j in (1, 2, 3):
        r = ndiff[j] / float(npan)
        se = math.sqrt(max(r * (1 - r), 1e-12) / npan)
        ok = r <= 0.10
        t3 = t3 and ok
        say("  T3 null fixture: pooled {} DIFFERENCE {} of {} = {:.4f} (binomial SE {:.4f}; expected about 0.0605; "
            "pass iff <= 0.10) {}".format(COEF[j], ndiff[j], npan, r, se, "PASS" if ok else "FAIL"))
    ok = nres <= 2
    t3 = t3 and ok
    say("  T3 null fixture: C2 RESOLVED in {} of {} replications (expected about 0.0002 x NF; pass iff <= 2) "
        "{}".format(nres, nf, "PASS" if ok else "FAIL"))
    res["T3"] = t3
    t3c = True
    for j in range(4):
        r = cover[j] / float(npan)
        ok = r >= 0.90
        t3c = t3c and ok
        say("  T3c coverage fixture: pooled {} interval contains the true pooled value in {} of {} = {:.4f} "
            "(expected about 0.94; pass iff >= 0.90) {}".format(COEF[j], cover[j], npan, r, "PASS" if ok else "FAIL"))
    res["T3c"] = t3c
    # T4
    h = ra.hetero([-1.00, -0.95, -0.90], [0.0009] * 3)
    h2 = ra.hetero([0.04, 0.06], [0.0004, 0.0001])
    res["T4"] = (abs(h["tau2_mm"] - 0.0016) < 1e-12 and h["I2"] == "0.6400" and
                 h2["trunc"].startswith("tau2 truncated at 0"))
    say("  T4 hetero: tau2_mm {:.6f} I2 {}; k 2 case: {!r}  {}".format(
        h["tau2_mm"], h["I2"], h2["trunc"], "PASS" if res["T4"] else "FAIL"))
    # T5
    l1 = ["x", L1_HEAD, "", "  isotropic    10      -0.0048    [-0.0197,+0.0109]        no",
          "  isotropic    40      -0.0180    [-0.0341,-0.0017]        YES",
          "  anisotropic  10      +0.0213    [-0.0002,+0.0428]        no",
          "  anisotropic  40      +0.0038    [-0.0140,+0.0211]        no", "",
          "  intervals excluding zero: 1 of 4", "  NOT RESOLVED under the prespecified rule; no sign is claimed"]
    t, cnt, vd, _, _ = read_l1_lines(l1)
    ok5 = (t[("isotropic", 40)][:4] == (-0.018, -0.0341, -0.0017, True) and cnt == 1 and vd.startswith("NOT"))
    l2 = [L2_HEAD]
    for w in ("W-full", "W-ge"):
        for df in DIFFS:
            for d in DIMS:
                for b in ("b1", "b2", "b3"):
                    for u in OBJS + ["mean of 3 units"]:
                        lev = "pooled" if u.startswith("mean") else "unit"
                        l2.append("  RMAP      panel {:<20} {} d={:<30} {:<7} {:<22} {:<7} -0.0123 [-0.0456, +0.0789] "
                                  "x".format(b, df, d, lev, u, w))
    l2.append("  " + L2_END + " ...")
    t2 = read_l2_lines(l2)
    ok5 = ok5 and len(t2) == 96 and t2[("b2", "anisotropic", 40, "unit", "sphere", "W-ge")][:3] == (-0.0123, -0.0456, 0.0789)
    refused = 0
    say("  T5: two refusals are expected next (malformed synthetic blocks):")
    for bad, fn in ((l1[:4] + l1[5:], read_l1_lines), (l2[:5] + l2[6:], read_l2_lines)):
        try:
            fn(bad)
        except SystemExit as e:
            refused += 1 if e.code == 2 else 0
    res["T5"] = ok5 and refused == 2
    say("  T5 log readers: values read back {}; malformed blocks refused {} of 2  {}".format(
        ok5, refused, "PASS" if res["T5"] else "FAIL"))
    # T6
    e1 = c2([(-0.0048, -0.0197, 0.0109), (-0.0180, -0.0341, -0.0017), (0.0213, -0.0002, 0.0428),
             (0.0038, -0.0140, 0.0211)])
    e2 = c2([(0.02, 0.01, 0.03), (0.03, 0.01, 0.05), (-0.01, -0.02, -0.001), (0.0, -0.1, 0.1)])
    e3 = c2([(0.02, 0.01, 0.03), (0.03, 0.01, 0.05), (0.01, 0.002, 0.02), (0.0, -0.1, 0.1)])
    i_ok = ident(0.004812, -0.0048)
    i_bad = ident(0.0048, 0.0048)
    res["T6"] = (e1 == (1, "NOT RESOLVED") and e2 == (3, "NOT RESOLVED") and e3 == (3, "RESOLVED, b3 > 0 (gamma-hat)")
                 and c3("NOT RESOLVED under the prespecified rule", e1[1]) == "SURVIVES"
                 and c3("NOT RESOLVED under the prespecified rule", e3[1]) == "DOES NOT SURVIVE"
                 and i_ok[1] and not i_bad[1] and relation(0.0048, -0.0048) == "opposite")
    say("  T6 decisions: {} / {} / {}; C3 {} / {}; C4 {} {}  {}".format(
        e1, e2, e3, c3("NOT RESOLVED", e1[1]), c3("NOT RESOLVED", e3[1]), i_ok, i_bad,
        "PASS" if res["T6"] else "FAIL"))
    # C5 and T7 (added 2026-12-05): per-objective null rate
    res["T7"] = c5_block(pool, nf, fb, ndiff, npan)
    allok = all(res.values())
    say("\n  SELFTEST {}  ({})".format("PASS" if allok else "FAIL",
                                       ", ".join("{} {}".format(k, "pass" if v else "FAIL") for k, v in res.items())))
    return allok


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--nf", type=int, default=400, help="selftest fixture replications")
    ap.add_argument("--fixture-b", type=int, default=2000, help="selftest resamples per fixture fit")
    ap.add_argument("--source", choices=["both", "round1", "rerun"], default="both")
    ap.add_argument("--plan-from", default=None)
    ap.add_argument("--runs", action="append", default=[])
    ap.add_argument("--archive", default=None)
    ap.add_argument("--outdir", default=None, help="unused: this script writes nothing")
    a = ap.parse_args()
    a.runs = [f for x in a.runs for f in x.split(",") if f]
    t0 = time.time()

    say("=" * 100)
    say("CBO-GAP gammafit -- tex 542 panel model refitted on gamma-hat (N47){}".format(
        "  SELFTEST" if a.selftest else ""))
    say("=" * 100)
    say("  gammafit sha256 {}".format(sha_file(os.path.abspath(__file__))))
    say("  rerun_analysis sha256 {}".format(sha_file(os.path.join(HERE, "rerun_analysis.py"))))
    say("  python {}   numpy {}   platform {}   workers {}".format(
        platform.python_version(), np.__version__, platform.platform(), a.workers))
    say("  model: gamma-hat = a + b1 g + b2 h + b3 g h; g = log10(0.5/tau_0), h = log2(r/0.5); rows [1, g, h, g h];")
    say("         OLS (lstsq), unweighted, 20 cell S-slopes per (diffusion, d, objective); not mean-centred")
    say("  grid: diffs {}  objs {}  d {}  tau_0 {}  r {}  reps {}".format(DIFFS, OBJS, DIMS, TAUS, RS, M1))
    say("  B {} (fixture B {})  NCHUNK {}  interval two-sided 95% percentile [2.5, 97.5]; DIFFERENCE iff it excludes 0".format(
        B, a.fixture_b if a.selftest else "-", NCHUNK))
    say("  pooled = unweighted mean of k 3 objective coefficients; item 6 heterogeneity (k, sd_units, vbar, tau2_mm, Q, I2)")
    say("  seeds: R1 default_rng(SeedSequence(({}, {}, block, rep, di, oi, d, ti, ri, chunk))).integers(0, n, (b1 - b0, n)),"
        " block 0 rep 0 for data".format(ENTROPY, KIND_BOOT_R1))
    say("         R2 rerun_analysis.boot_idx: default_rng(SeedSequence(boot key, kind {}))".format(rl.KIND_BOOT))
    say("         fixtures: data SeedSequence(({}, {}, block, rep, di, oi, d, ti, ri)), blocks 1 to 4".format(
        ENTROPY, KIND_FIXTURE))
    say("         C5 fixture: data SeedSequence(({0}, {1}, 0, rep, di, oi, d, ti, ri)), resamples"
        " SeedSequence(({0}, {1}, 1, rep, di, oi, d, ti, ri, chunk)) (selftest only)".format(ENTROPY, KIND_C5))
    say("  C2 rule: RESOLVED iff >= 3 of 4 pooled b3 intervals exclude 0 with one sign; C4 TOL {:.9f}".format(TOL))
    say("  source {}   plan {}   nf {}".format(a.source, a.plan_from, a.nf if a.selftest else "-"))
    for f in a.runs:
        say("  run  {}".format(f))
    say("  writes nothing; this console output is the record")
    if B != 10000:
        die("rerun_analysis.B is {}, expected 10000 (item 3)".format(B))
    check_grid()

    pool = multiprocessing.Pool(processes=a.workers)
    try:
        if a.selftest:
            ok = selftest(pool, a.workers, a.nf, a.fixture_b)
            say("\n  wall {:.1f} s   peak RSS (main process) {:.1f} MB".format(time.time() - t0, rss_mb()))
            say("gammafit selftest exit {}".format(0 if ok else 1))
            sys.exit(0 if ok else 1)

        if a.source in ("both", "rerun") and (not a.plan_from or not a.runs):
            die("--plan-from and --runs are required for the rerun source")
        hdr("INPUTS")
        L1 = read_l1_lines(read_log(os.path.join(ROOT, L1_PATH), L1_SHA256, "latin-1"))
        say("  L1 {} sha256 verified; b3 lines {}".format(
            L1_PATH, ", ".join(str(v[4]) for k, v in sorted(L1[0].items()))))
        L2 = None
        if a.source in ("both", "rerun"):
            L2 = read_l2_lines(read_log(os.path.join(ROOT, L2_PATH), L2_SHA256, "utf-8"))
            say("  L2 {} sha256 verified; {} lines, lines {} to {}".format(
                L2_PATH, len(L2), min(v[3] for v in L2.values()), max(v[3] for v in L2.values())))
        fails = 0
        rss = []
        if a.source in ("both", "round1"):
            arch = rl.cp.ARCH if hasattr(rl.cp, "ARCH") else os.path.join(ROOT, "zenodo-v1")
            S1 = read_round1(os.path.join(arch, ROUND1_CSV))
            pts = points_from_slopes(S1)
            vec, r = r1_boot(pool, S1, [ENTROPY, KIND_BOOT_R1, 0, 0], B)
            rss += r
            sm1 = summarise(pts, vec, True)
            print_summary("R1 round 1 (regimemap_M_real.csv)", "archived J grid", sm1, B)
            fails += compare_l1("R1", sm1, L1)
        if a.source in ("both", "rerun"):
            data = rerun_inputs(a.plan_from, a.runs, a.workers)
            sums = {}
            for wl in sorted(data):
                P, Y, prim = data[wl]
                pts, vec, r = fit_r2(pool, P, Y)
                rss += r
                sums[wl] = summarise(pts, vec, prim)
                print_summary("R2 round-2 rerun RMAP", wl, sums[wl], B)
            fails += compare_l2("R2", sums, L2)
            hdr("R2: gamma-hat fit (W-full) beside the round-1 deficit fit (L1), different data; no identity check")
            tab = L1[0]
            for di, df in enumerate(DIFFS):
                for dd, d in enumerate(DIMS):
                    p, q, v, het, flag = sums["W-full"][(di, dd, 3)]["pooled"]
                    lb, llo, lhi, lex, ln = tab[(df, d)]
                    say("  {:<12} d={:<3} b3 gamma {} [{}, {}] {:<26} | L1 line {} b3 {} [{}, {}] {} | {} |g| {:.4f} "
                        "|L1| {:.4f} |g|-|L1| {}".format(df, d, f4(p), f4(q["lo"]), f4(q["hi"]), v, ln, f4(lb),
                                                         f4(llo), f4(lhi), "YES" if lex else "no", relation(p, lb),
                                                         abs(p), abs(lb), f4(abs(p) - abs(lb))))
        hdr("C2 / C3  does the round-1 interaction result survive on gamma-hat?")
        if a.source in ("both", "round1"):
            survive_block("R1", sm1, L1)
        if a.source in ("both", "rerun"):
            survive_block("R2 W-full", sums["W-full"], L1)
        hdr("SUMMARY")
        say("  per-worker peak RSS (resample-chunk workers) max {:.1f} MB; main {:.1f} MB".format(
            max(rss) if rss else float("nan"), rss_mb()))
        say("  C4 identity failures: {}".format(fails))
        say("  wall {:.1f} s".format(time.time() - t0))
        code = 9 if fails else 0
        say("gammafit exit {}".format(code))
        sys.exit(code)
    finally:
        pool.close()
        pool.join()


if __name__ == "__main__":
    main()
