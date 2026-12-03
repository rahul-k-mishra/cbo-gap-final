"""
dtref_analysis2.py  --  CBO-GAP: the pre-registered analysis of DTREF-2, the
time-step refinement of TAU8, SIGMA, ANISO and ONSET-R (ledger N46, DTREF
ANALYSIS 2 DESIGN, approved by Rahul 2026-12-03 before any DTREF-2 task ran;
the queue is notes/queues/dtref2.json).

LAPTOP. Reads only; WRITES NOTHING. Every number it prints is a reading of
committed run folders or of its own synthetic fixtures. Evolves no
trajectory.

WHAT IT DOES, IN PLAIN LANGUAGE
-------------------------------
The new abstract quotes numbers from TAU8 (K-3), SIGMA and ANISO (K-9) and
ONSET-R (K-10), all fitted to the explicit Euler-Maruyama scheme at dt 0.01.
DTREF-2 reran the same realizations at dt 0.005 (L1) and 0.0025 (L2) on the
same Brownian path and initial ensemble. For every realization this script
fits the slope at each level exactly as rerun_analysis.py fits it, takes the
difference from the dt 0.01 slope of the same realization (the committed
rerun row), and asks, for every cell arm and every statistic rerun_analysis
computes for these rows (plus ONSET-R's EX, below), whether the mean
difference is inside +-0.01 (STABLE), outside it (SHIFTED), or neither can be
said (UNRESOLVED), under DTREF-1's criterion, unchanged. Three things that
carry no margin are described at each dt without a verdict: the ONSET-R
crossing counts, the Result 4 count (r4count's K2), and TAU8's
operating-level counts. A finite-window slope is never called a rate; a
difference not found is never called an equivalence except by STABLE, an
equivalence test with a stated margin and a measured false rate (CLAUDE.md
rule 10). No dt measurement is a continuous-time statement (N46).

RELATION TO dtref_analysis.py. This is a new script. It imports
dtref_analysis.py (readers, admission, B-RUN, slopes, the criterion, the
per-level context, the tally), rerun_analysis.py (the statistics), and
r4count.py (K2, its null N0 and the headline H), and changes none of them,
so DTREF-1's analysis reproduces unchanged. Retyped here, and only because
dtref_analysis's versions read its module-level shape table: the null
fixture's shape table and job list, null_rep (same arithmetic), the RULE
(same arithmetic), and the verdict printer (same as DStats, plus the SKEWED
BEYOND override below).

INPUTS (each folder read only after its sha256.txt verifies; exit 2 otherwise)
  --dtref DIR, repeated: every fetched DTREF-2 shard folder (set y), every
      accepted attempt, attempts that stopped at exit 5 included. NOT the
      drill's folders, NOT folders IMG marked superseded.
  --rerun DIR, repeated: the twelve committed folders holding these rows'
      dt 0.01 rows (L0): rerun-cal-s0of2, rerun-cal-s1of2 and the ten
      rerun-onsetr folders (the profile's "committed" list in
      notes/queues/dtref2.json).
  --gate DIR, repeated: every gate folder the --dtref folders name.
  --py-detcheck LOG, repeated: A0-PY evidence (dtref_analysis's rule).
  --fixture-log LOG: the committed NF 12000 null-fixture log of THIS script
      (--null-only --nf 12000), real run only.
  --shape-log LOG: the committed dtref_shape.py log over the DTREF-2 shards,
      real run only (FIXTURE LAW FOR THE REAL RUN).
  --plan, --timing: dtref.py's defaults.

A0, A0-PY, L0 ADMISSION, B-RUN: dtref_analysis's, imported and unchanged
  (its docstring), with rows TAU8,SIGMA,ANISO,ONSET-R. NULL RATE:
  deterministic string, hash and git checks; none fires by chance.
A1  COMPLETE: every trajectory of the four rows (dtref.traj_tasks, K2
  owners) has its committed L0 row and both DTREF rows. The DTREF task count
  must equal EXPECT_TASKS = 67104, the plan's total
  (logs/dtref-plan-reopen-20261203.log line 50), else exit 2 (the plan the
  queue ran is not the plan this script rebuilds). Otherwise every row's
  count is printed, "INCOMPLETE: analysis refused", exit 7. NULL RATE:
  deterministic.

ESTIMATOR: dtref_analysis's, unchanged (per-realization slope by
  rerun_analysis.fit_slope on rerun_analysis.window, Delta_r = s_r(l) -
  s_r(0), B 10000 resamples with the cell's own index matrix applied to the
  same kept realizations at every level and in both arms). A statistic's
  DTREF difference is rerun_analysis's own code for it run on mean Deltas;
  every statistic below is linear in cell S-slopes, so this is stat(l) -
  stat(0) resample by resample.

STATISTICS UNDER THE CRITERION (exactly what rerun_analysis computes for the
row, plus EX)
  TAU8     every cell arm (diffusion "none"); rerun_analysis.conc_like:
           c1 d40 - d5 per tau_0, c2 0.01 - 0.3 per d, CON(0.1, 0.3),
           CON(0.01, 0.3), CON(0.01, 0.1), TMM, REGF b_d, b_tau, b_dtau on
           3 d x 8 tau_0; units the six objectives, pooled k 6.
  SIGMA    every cell arm; rerun_analysis.paired_gaps (c3 aniso - iso per
           (d, r, tau_0)); target_contrast_paired (c2 0.01 - 0.1 per arm
           and (d, r)); sigma_a2 (A2, OLS coefficient of slope on r per arm
           and (d, tau_0)); units the four objectives, pooled k 4.
  ANISO    every cell arm; paired_gaps (c3 per (d, r, sigma, sub-arm,
           tau_0)); target_contrast_paired (c2 per arm); units four
           objectives, pooled k 4.
  ONSET-R  every cell arm, all 17 r; EX (new), per unit (objective, d,
           diffusion) and r >= 0.6:
             EX(r) = S(r) - (S(0.3) + S(0.35) + S(0.42) + S(0.5)) / 4,
           the excess over the unit's baseline that rerunlib.crossing
           thresholds. Five different cells, each with its own index
           matrix. No pooling, no trend (O-R8).
           Worked example (illustrative): baseline slopes -1.00, -0.99,
           -1.01, -1.00 (mean -1.00), S(1.4) -0.87: EX(1.4) = +0.13; its
           Delta at L1 is EX_L1(1.4) - EX_L0(1.4).
  Windows: W-full everywhere; W-ge where rerun_analysis computes it
  (tau_0 < 0.1: TAU8, SIGMA and ANISO at tau_0 0.01), its verdict printed
  as role "sensitivity" exactly as DTREF-1 did.

THE CRITERION (N46, unchanged; dtref_analysis.criterion, imported)
  delta = 0.01. On the 95% percentile interval [lo, hi] of the mean Delta
  (2.5th and 97.5th percentiles of the B finite resamples):
    STABLE      -delta < lo and hi < +delta
    SHIFTED     lo > +delta or hi < -delta
    UNRESOLVED  otherwise.
  Worked example: [-0.004, +0.007] STABLE; [+0.013, +0.021] SHIFTED;
  [-0.002, +0.015] UNRESOLVED. No verdict, reason printed, when more than
  1% of resamples are non-finite or the interval is not finite. Counts per
  (level, row, kind, window role). No multiplicity adjustment, no
  family-wise claim; every line is printed.
  NULL RATE: at most 0.025 per quantity for each of STABLE and SHIFTED by
  construction, asymptotically in M; MEASURED by the null fixture below,
  per family (cell, unit, pooled), and every verdict reads its family's
  status under the RULE.

NULL FIXTURE (dtref_analysis's model; new shapes and sizes only)
  A cell holds n synthetic per-realization Deltas, m + s e, e of unit
  variance from normal, t3 (scaled) or centred lognormal sigma 0.75
  (scaled) (dtref_analysis.noise, imported). A unit is sum_j w_j (cell j's
  resampled mean) over independent cells, each with its own B 10000 index
  matrix; the cell with the largest |w_j| carries m = mu / w_j, so the
  unit's true value is mu. A pooled figure is the mean of k independent
  units. Multi-cell shapes run in law modes "all" and "one" (one is t3 and
  lognormal only), as in DTREF-1; single-cell shapes in "all" only (for
  them the two modes are the same draw).
  Shapes (each with the statistic's own weights, at the row's n):
    cell    C1     (1)                      n 12 (SIGMA, ANISO), 15 (TAU8),
                                            48 (ONSET-R): every cell arm.
    unit    D2     (+1, -1)                 n 12, 15: c1, c2 in TAU8; c2 in
                                            SIGMA and ANISO.
            CON4   (+1, -1, -1, +1)         n 15: TAU8 CON pairs.
            TMM6   (+1, -1, -1/2, +1/2,     n 15: TAU8 TMM.
                    -1/2, +1/2)
            RG8d, RG8t, RG8dt               n 15: rows b_d, b_tau, b_dtau of
                   pinv(X), X = [1, log2 d, log10(1/tau_0), log2 d
                   log10(1/tau_0)] on TAU8's 3 d x 8 tau_0 (d outer, tau_0
                   inner, conc_like's order), scaled to max |w| = 1.
            A2R6   row 0 of pinv([r, 1])    n 12: SIGMA's A2 over its six r,
                   scaled to max |w| = 1.
            PAIR   (1)                      n 12: the c3 aniso - iso gap of
                   SIGMA and ANISO. Both arms of a cell are resampled with
                   ONE index matrix (rerun_analysis Ctx.S: the cell's boot
                   key, not the arm's), so the resampled gap is the mean of
                   n per-realization differences: one sample of n. Its
                   shape is a single cell on the law of those differences,
                   counted in family unit (ledger N46, PAIRED SHAPE
                   CORRECTION: DTREF-1 modelled this gap as D2).
            EX5    (+1, -1/4, -1/4, -1/4,   n 48: ONSET-R's EX.
                    -1/4)
    pooled  D2 k 6 (n 15, TAU8 c1, c2) and k 4 (n 12, SIGMA and ANISO c2);
            CON4, TMM6, RG8d, RG8t, RG8dt k 6 (n 15); A2R6 k 4 (n 12);
            PAIR k 4 (n 12).
  The k and n values are rebuilt from rerunlib.GRID at start and checked
  against these (exit 2 if they differ).
  Blocks:
    BOUNDARY   mu = delta, s = 0.005, every shape, its laws and modes, its
               n: the null of STABLE and of SHIFTED.
    NO EFFECT  mu = 0, s 0.005 and 0.02, normal: one shape per family at
               each n the family has (cell C1 at 12, 15, 48; unit D2/all
               at 12, 15 and EX5/all at 48; pooled D2/all k 6 at 15 and
               k 4 at 12). STABLE's rate (power, reported) and SHIFTED's
               (a null).
    PLANTED    mu = 2 delta, same grid: SHIFTED's rate (power, reported)
               and STABLE's (a null).
  Seeds SeedSequence((20261203, 105, block, shape, n, law, s, mu, rep)),
  kind 105 used by no other script (checked by grep 2026-12-03: 101
  dtref.py's bridge, 102 and 103 dtref_analysis's, 104 dtref_shape's).
  RULE (dtref_analysis's, unchanged): per criterion and family, r = the
  largest rate over that family's null rows. r <= 0.025: used. 0.025 < r
  <= 0.05: used, "null rate r" beside every verdict. r > 0.05: NOT USED;
  the verdict column reads "not used (null rate r; criterion C)" and the
  interval is still printed. A cell arm reads family cell; every unit
  (contrast, CON, TMM, REGF coefficient, A2, c3, EX) family unit; a pooled
  figure family pooled.
  Worked example: BOUNDARY STABLE rates in family unit 0.021, 0.031, 0.044
  and PLANTED STABLE 0.000: r 0.044, unit STABLE prints "STABLE (null rate
  0.0440)". A cell r of 0.0511 prints "not used (null rate 0.0511;
  criterion STABLE)".
  NULL RATE (of the RULE's own reading): Monte Carlo SE about 0.0014 at a
  rate of 0.025 with NF 12000; more rows in a family raise its maximum by
  noise alone, which the RULE accepts (as DTREF-1).
  --null-only runs the fixture alone (exit 0). --nf N sets NF for
  --null-only and --selftest (default 400, all three laws).

FIXTURE LAW FOR THE REAL RUN (the registered N46 procedure, fixed now; it
  chooses nothing). Before any run folder is read:
  F1 BOTH LOGS COMMITTED. --fixture-log and --shape-log are tracked by git
     and unchanged against HEAD. Else exit 2.
  F2 SHAPE OUTCOME. The --shape-log header prints rows
     TAU8,SIGMA,ANISO,ONSET-R, a dtref_shape.py sha256 equal to the current
     scripts/dtref_shape.py, and exactly the --dtref folders of this run
     (as real paths); it has exactly one line beginning "OVERALL " whose
     outcome is SYMMETRIC, LOGNORMAL STAYS or SKEWED BEYOND, and it ends
     "dtref_shape done, exit 0". Else exit 2.
  F3 SAME FIXTURE CODE AND ENVIRONMENT. The --fixture-log header shows
     python and numpy equal to the running ones, platform equal except
     the kernel release (dtref_analysis's R2 rule), every module hash
     printed by this script equal (this file's own included: the fixture
     must come from this exact file), the delta line, the fixture line for
     NF 12000 over the three laws and every shape line equal. Else exit 2.
  F4 TABLE PARSE. Its table rows follow in this script's job order for NF
     12000 over the three laws, each beginning with this script's text for
     the job and its four rates re-formatting to the same text. Else exit 2.
  F5 PARSER CHECK. The RULE on the parsed rows reproduces the log's own
     RULE and NULL RATE lines string for string. Else exit 2.
  F6 LAW BY OUTCOME (N46 consequences, as registered for DTREF-1):
       SYMMETRIC        the lognormal rows are dropped; the RULE is applied
                        to the normal and t3 rows.
       LOGNORMAL STAYS  every row is kept.
       SKEWED BEYOND    every row is kept, and STABLE is NOT USED in every
                        family whatever its r ("the fixture's worst law
                        understates the data"); SHIFTED reads its r.
     Printed rates have 4 decimals; if the status at r - 0.00005 and at r
     + 0.00005 differs, exit 2 (the status cannot be read).
  F7 SPOT REDRAW. Every kept row whose rate equals its family's r (ties
     included) is redrawn at NF 12000 with its seeds; all four printed
     rates must equal the log's text. Else exit 2.
  NULL RATE (F1 to F7): deterministic; exact comparisons and seeded draws.
  LIMITATION (N46; carried into any sentence resting on a STABLE drawn
  from a SYMMETRIC outcome): the t3 envelope is generous at small n;
  SYMMETRIC means consistent with the fixture's symmetric laws, not
  unskewed; the law is chosen after the shards exist, mechanically, under
  a rule fixed before they did.

DESCRIPTION AT EACH LEVEL, L0 included (no DTREF verdict; realizations kept
at every level, so L0 can differ from the published figure only through a
B-RUN exclusion or a bad point, and the kept counts are printed)
  (a) ONSET-R CROSSING. rerun_analysis.onsetr_block (imported) on the
      level's S-slopes: r_delta at delta 0.05, 0.10 (primary) and 0.20, its
      hybrid interval and verdict class per unit, and the primary verdict
      counts per diffusion (the abstract's "26 of 30 above 1" at L0).
      NULL RATE: none, no criterion. Why no DTREF verdict: delta is a
      margin for slopes; r_delta is a location on a 17-point grid and no
      margin for it was fixed before DTREF-1 or before DTREF-2. EX's
      verdicts are the tested layer beneath it.
  (b) K2 (THE RESULT 4 COUNT). r4count's criterion on the 120 baseline
      arms (r 0.3, 0.35, 0.42, 0.5) at the level: L = S - t(0.95, n-1) se
      > -1 FLATTER; N0 per arm (r4count.null_rate, R_NULL 4000, seed boot
      key + (4101, diffusion index), unchanged); H per diffusion family
      (Poisson-binomial tail; WELL ABOVE <= 0.001, NOT ABOVE > 0.05, else
      UNCLEAR); by objective, r, adequacy tag (r4count's tags from the
      committed analysis folder it pins). Printed by r4count.report,
      imported. NULL RATE: r4count's (nominal 0.05 per arm, measured by
      N0; WELL ABOVE at most 0.001 given N0).
      L0 REPRODUCTION (exit 3 on failure): when every baseline arm keeps
      all 48 realizations, the L0 block from "PER ARM" to the K1 line must
      equal logs/r4count-20261203.log's (sha256 pinned), line for line.
      Otherwise "not compared" and the drops are printed.
  (c) TAU8 OPERATING LEVEL. Per tau_0, the number of the 18 cells (6
      objectives x 3 d) whose one-sided 95% upper bound (95th percentile of
      the resampled S-slope, W-full) is at most -1: rerun_analysis's rate
      verdict, at each level. NULL RATE: none for a count; for one cell
      whose true slope is exactly -1 "yes" fires about 5% of the time, so
      a count is a description, stated at each dt.

--selftest. dtref_analysis.synth_E (imported, kind 103, unchanged) on every
  DTREF-2 trajectory: log E_J(L0) = a + (-1 + g) log J + e, level shift
  (mu + 0.003 z) log J; run at mu = 0 and mu = 0.02 through the same code as
  a real run from the slopes onwards (file checks not exercised; the L0
  reproduction of (b) is skipped: the data are synthetic). Expected, as a
  plumbing check, not a rate: cell arms STABLE at mu 0 and SHIFTED at mu
  0.02 wherever the family's STABLE / SHIFTED is used; contrasts and EX
  STABLE in both (a uniform shift cancels in a difference with weights
  summing to zero), REGF b_tau and b_dtau and A2 included; the description
  blocks print at three levels. Exit 0. Prints counts only.

OUTPUT (printed; nothing written). Header (every parameter, versions,
  workers, hashes, shapes, seeds); the fixture (table and RULE, or F1 to
  F7); A0, A0-PY, L0 admission, A1; B-RUN; slopes and drops; per level L1,
  L2: cell arms, then each row's statistics with estimate, interval,
  verdict and window role; counts; the three description blocks at L0, L1,
  L2; main-process peak RSS.

EXIT CODES  0 printed; 2 an input problem; 3 the L0 K2 block does not
  reproduce r4count's log; 7 DTREF-2 incomplete (nothing computed).

HOW TO RUN (repository root; Python 3.8 to 3.13, NumPy only)
    python -B scripts/dtref_analysis2.py --selftest --workers 2
    python -B scripts/dtref_analysis2.py --null-only --nf 12000 --workers 4
    python -B scripts/dtref_analysis2.py --workers 4 \\
        --fixture-log logs/<the committed NF 12000 log> \\
        --shape-log logs/<the committed dtref_shape log over DTREF-2> \\
        --dtref runs/<shard folder> ... --gate runs/<gate folder> \\
        --rerun runs/<each of the twelve committed folders>
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse                                                 # noqa: E402
import io                                                       # noqa: E402
import math                                                     # noqa: E402
import multiprocessing                                          # noqa: E402
import platform                                                 # noqa: E402
import resource                                                 # noqa: E402
import sys                                                      # noqa: E402
import time                                                     # noqa: E402

import numpy as np                                              # noqa: E402

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import dtref_analysis as DA                                     # noqa: E402
import r4count as R4                                            # noqa: E402

D, RA, rl, RR, C5A = DA.D, DA.RA, DA.rl, DA.RR, DA.C5A
Stop = DA.Stop
say, hdr, fmt = DA.say, DA.hdr, DA.fmt
ROOT = os.path.dirname(HERE)

SCOPE = "TAU8,SIGMA,ANISO,ONSET-R"
DELTA = DA.DELTA
B = DA.B
LEVELS = DA.LEVELS
NOMINAL, FLAG_RATE = DA.NOMINAL, DA.FLAG_RATE
NF = 400
VERDICT_NF = 12000
NULL_SEED = (20261203, 105)
NULL_LAWS = DA.NULL_LAWS
SYMMETRIC_LAWS = ("normal", "t3")
RATE_HALF_ULP = DA.RATE_HALF_ULP
OUTCOMES = ("SYMMETRIC", "LOGNORMAL STAYS", "SKEWED BEYOND")
EXPECT_TASKS = 67104
R4_LOG = "logs/r4count-20261203.log"
R4_LOG_SHA256 = "352f79a2aa57a1b3dbee45e159101d900218f5effda524b6a0b423fa8e4f8428"
EXPECT_N = {"TAU8": 15, "SIGMA": 12, "ANISO": 12, "ONSET-R": 48}
EXPECT_K = {"TAU8": 6, "SIGMA": 4, "ANISO": 4}


# ----------------------------------------------------------------------
# fixture shapes (the statistics' own weights)
# ----------------------------------------------------------------------

def regf8_weights():
    g = rl.GRID["TAU8"]
    X = np.array([[1.0, math.log2(d), math.log10(1.0 / t), math.log2(d) * math.log10(1.0 / t)]
                  for d in g["dims"] for t in g["taus"]])
    P = np.linalg.pinv(X)
    return [tuple(float(x) for x in P[j] / np.abs(P[j]).max()) for j in (1, 2, 3)]


def a2_weights():
    X = np.array([[r, 1.0] for r in rl.GRID["SIGMA"]["rs"]])
    P = np.linalg.pinv(X)
    return tuple(float(x) for x in P[0] / np.abs(P[0]).max())


def ex_weights():
    nb = rl.ONSETR_NBASE
    return tuple([1.0] + [-1.0 / nb] * nb)


def grid_sizes():
    """n per row (GRID M) and k per row (number of objectives), checked against the design."""
    n = dict((r, int(rl.GRID[r]["M"])) for r in EXPECT_N)
    k = dict((r, len(rl.GRID[r]["objs"])) for r in EXPECT_K)
    if n != EXPECT_N or k != EXPECT_K:
        raise Stop(2, "fixture sizes: GRID gives n {} k {}, the design fixed n {} k {}".format(n, k, EXPECT_N,
                                                                                          EXPECT_K))
    if rl.GRID["TAU8"].get("laws", ["centred"]) != ["centred"]:
        raise Stop(2, "fixture sizes: TAU8 has more than one law; its unit is not the objective")
    return n, k


def modes_of(w):
    return DA.LAW_MODES if len(w) > 1 else ("all",)


def make_shapes():
    """(name, family, weights, mode, k, ns)."""
    n, k = grid_sizes()
    nt, ns_, no = n["TAU8"], n["SIGMA"], n["ONSET-R"]
    kt, ks = k["TAU8"], k["SIGMA"]
    rgd, rgt, rgdt = regf8_weights()
    a2 = a2_weights()
    d2, con4, tmm6 = (1.0, -1.0), (1.0, -1.0, -1.0, 1.0), (1.0, -1.0, -0.5, 0.5, -0.5, 0.5)
    out = [("C1", "cell", (1.0,), "all", 1, tuple(sorted(set([ns_, nt, no]))))]
    units = (("D2", d2, (ns_, nt)), ("CON4", con4, (nt,)), ("TMM6", tmm6, (nt,)), ("RG8d", rgd, (nt,)),
             ("RG8t", rgt, (nt,)), ("RG8dt", rgdt, (nt,)), ("A2R6", a2, (ns_,)), ("PAIR", (1.0,), (ns_,)),
             ("EX5", ex_weights(), (no,)))
    for nm, w, ns in units:
        for md in modes_of(w):
            out.append((nm, "unit", w, md, 1, ns))
    pooled = (("D2", d2, kt, (nt,)), ("D2", d2, ks, (ns_,)), ("CON4", con4, kt, (nt,)),
              ("TMM6", tmm6, kt, (nt,)), ("RG8d", rgd, kt, (nt,)), ("RG8t", rgt, kt, (nt,)),
              ("RG8dt", rgdt, kt, (nt,)), ("A2R6", a2, ks, (ns_,)), ("PAIR", (1.0,), ks, (ns_,)))
    for nm, w, kk, ns in pooled:
        for md in modes_of(w):
            out.append((nm, "pooled", w, md, kk, ns))
    return tuple(out)


SHAPES = make_shapes()


def shape_label(si):
    nm, _f, w, md, k, _ns = SHAPES[si]
    base = nm if len(w) == 1 else "{}/{}".format(nm, md)
    return base if k == 1 else "{} k{}".format(base, k)


def shape_index(name, fam, md, k):
    for i, x in enumerate(SHAPES):
        if (x[0], x[1], x[3], x[4]) == (name, fam, md, k):
            return i
    raise KeyError(name)


def null_rep(rng, si, n, law, s, mu):
    """dtref_analysis.null_rep's arithmetic on this script's shape table."""
    _nm, _fam, w, md, k, _ns = SHAPES[si]
    a = int(np.argmax(np.abs(np.array(w))))
    vecs, pts = [], []
    for _u in range(k):
        v = np.zeros(B)
        p = 0.0
        for j, wj in enumerate(w):
            lj = law if (md == "all" or j == a) else "normal"
            x = (mu / w[a] if j == a else 0.0) + s * DA.noise(rng, lj, n)
            idx = rng.integers(0, n, size=(B, n))
            v += wj * x[idx].mean(axis=1)
            p += wj * float(x.mean())
        vecs.append(v)
        pts.append(p)
    return float(np.mean(pts)), np.mean(np.vstack(vecs), axis=0)


def null_task(a):
    blk, si, n, li, sidx, s, midx, mu, nf = a
    cnt = {"STABLE": 0, "SHIFTED": 0, "UNRESOLVED": 0, None: 0}
    for rep in range(nf):
        rng = np.random.default_rng(np.random.SeedSequence(list(NULL_SEED) + [blk, si, n, li, sidx, midx, rep]))
        _p, vec = null_rep(rng, si, n, NULL_LAWS[li], s, mu)
        v, _why = DA.criterion(RA.pct(vec))
        cnt[v] += 1
    return a, cnt


def power_shapes():
    """(shape index, n) for NO EFFECT and PLANTED: one shape per family at each n the family has."""
    n, k = grid_sizes()
    out = [(0, x) for x in SHAPES[0][5]]
    out += [(shape_index("D2", "unit", "all", 1), x) for x in (n["SIGMA"], n["TAU8"])]
    out += [(shape_index("EX5", "unit", "all", 1), n["ONSET-R"])]
    out += [(shape_index("D2", "pooled", "all", k["TAU8"]), n["TAU8"]),
            (shape_index("D2", "pooled", "all", k["SIGMA"]), n["SIGMA"])]
    return out


def fixture_jobs(nf, laws):
    jobs = []
    for si in range(len(SHAPES)):
        for n in SHAPES[si][5]:
            for li in range(len(NULL_LAWS)):
                if NULL_LAWS[li] not in laws:
                    continue
                if SHAPES[si][3] == "one" and NULL_LAWS[li] == "normal":
                    continue
                jobs.append((0, si, n, li, 0, 0.005, 0, DELTA, nf))
    for blk, mu, midx in ((1, 0.0, 1), (2, 2 * DELTA, 2)):
        for si, n in power_shapes():
            for sidx, s in ((0, 0.005), (1, 0.02)):
                jobs.append((blk, si, n, 0, sidx, s, midx, mu, nf))
    return jobs


def row_prefix(a):
    blk, si, n, li, _sidx, s, _midx, mu, _nf = a
    return "  {:<10} {:<7} {:<16} {:>3} {:<9} {:>6} {:>6}   ".format(
        DA.BLOCK_NAMES[blk], SHAPES[si][1], shape_label(si), n, NULL_LAWS[li], s, mu)


def apply_rule(rows, half_ulp=0.0):
    """dtref_analysis.apply_rule's arithmetic on this script's shape table."""
    status, setters = {}, {}
    lines = ["  RULE: r = largest rate over the rows that are a null for the criterion in the family;",
             "  r <= {} used; {} < r <= {} used with 'null rate r'; r > {} NOT USED".format(
                 NOMINAL, NOMINAL, FLAG_RATE, FLAG_RATE)]
    for crit in ("STABLE", "SHIFTED"):
        for fam in ("cell", "unit", "pooled"):
            if crit == "STABLE":
                rr = [(x[0], x[1]) for x in rows if x[0][0] in (0, 2) and SHAPES[x[0][1]][1] == fam]
            else:
                rr = [(x[0], x[2]) for x in rows if x[0][0] in (0, 1) and SHAPES[x[0][1]][1] == fam]
            r = max(v for _a, v in rr)
            st = DA.status_of(r)
            if half_ulp > 0 and DA.status_of(r - half_ulp) != DA.status_of(r + half_ulp):
                raise Stop(2, "F6: {} {} r {:.4f} is within {} of a RULE threshold; its status cannot be read "
                              "from 4 decimals".format(crit, fam, r, half_ulp))
            status[(crit, fam)] = (st, r, "")
            setters[(crit, fam)] = [a for a, v in rr if v == r]
            lines.append("  NULL RATE {:<8} family {:<7} r {:.4f} over {:>2} null rows: {}".format(
                crit, fam, r, len(rr), {"used": "used", "flagged": "used, with 'null rate {:.4f}'".format(r),
                                        "not used": "NOT USED as a verdict"}[st]))
    return status, lines, setters


def run_jobs(jobs, workers):
    pool = multiprocessing.Pool(processes=workers)
    try:
        return dict(pool.map(null_task, jobs, chunksize=1))
    finally:
        pool.close()
        pool.join()


def null_fixture(workers, nf=NF, laws=NULL_LAWS):
    hdr("NULL FIXTURE  (synthetic; DTREF-2 shapes)  B {}  NF {} per row  delta {}  laws {}".format(
        B, nf, DELTA, ",".join(laws)))
    jobs = fixture_jobs(nf, laws)
    say("  {} rows".format(len(jobs)))
    t0 = time.time()
    res = run_jobs(jobs, workers)
    say(DA.TABLE_HEAD)
    rows = []
    for a in jobs:
        rs, rh, ru, rn = DA.rates_of(res[a], nf)
        rows.append((a, rs, rh))
        say(row_prefix(a) + DA.rate_text(rs, rh, ru, rn))
    status, lines, _setters = apply_rule(rows)
    say()
    for ln in lines:
        say(ln)
    say("\n  power (reported, decides nothing): NO EFFECT rows' STABLE rate and PLANTED rows' SHIFTED rate are")
    say("  in the table above; {} rows".format(len([x for x in rows if x[0][0] in (1, 2)])))
    say("  fixture wall time {:.0f} s, {} workers".format(time.time() - t0, workers))
    return status


def fixture_param_line(nf, laws):
    return "  null fixture: NF {}  seeds SeedSequence(({}, {}, ...))  laws {}  {} shapes (DTREF-2, N46)".format(
        nf, NULL_SEED[0], NULL_SEED[1], ",".join(laws), len(SHAPES))


def shape_lines():
    return ["    shape {:>2} {:<7} {:<16} k {:>2}  n {:<10} w ({})".format(
        si, fam, shape_label(si), k, ",".join(str(x) for x in ns), ", ".join("{:+.4f}".format(x) for x in w))
        for si, (nm, fam, w, md, k, ns) in enumerate(SHAPES)]


def module_hashes():
    return (("dtref_analysis2.py", os.path.abspath(__file__)), ("dtref_analysis.py", DA.__file__),
            ("dtref.py", D.__file__), ("rerun_analysis.py", RA.__file__), ("c5_analysis.py", C5A.__file__),
            ("r4count.py", R4.__file__), ("rerunlib.py", rl.__file__), ("rerun.py", RR.__file__))


# ----------------------------------------------------------------------
# FIXTURE LAW FOR THE REAL RUN, F1 to F7
# ----------------------------------------------------------------------

def rel_of(path):
    return os.path.relpath(os.path.abspath(path), ROOT).replace(os.sep, "/")


def read_lines(path):
    with io.open(path, "r", encoding="utf-8", newline="") as fh:
        return [x.rstrip("\r") for x in fh.read().split("\n")]


def shape_outcome(slog, dtref_folders, rows):
    """F2: the outcome printed by the committed dtref_shape log over exactly these folders."""
    lines = read_lines(slog)
    probs = []
    if ("  rows     {}".format(",".join(rows))) not in lines:
        probs.append("its rows line is not '{}'".format(",".join(rows)))
    want_sha = D.sha256_of(os.path.join(HERE, "dtref_shape.py"))
    if ("  {:<17} sha256 {}".format("dtref_shape.py", want_sha)) not in lines:
        probs.append("it was not written by the current scripts/dtref_shape.py ({}...)".format(want_sha[:8]))
    logged = sorted(R4._res(x[len("  dtref    "):].strip()) for x in lines if x.startswith("  dtref    "))
    given = sorted(os.path.realpath(x) for x in dtref_folders)
    if logged != given:
        probs.append("its dtref folders ({}) are not this run's ({})".format(len(logged), len(given)))
    ov = [x for x in lines if x.startswith("OVERALL ")]
    outcome = None
    if len(ov) != 1:
        probs.append("{} OVERALL lines, expected 1".format(len(ov)))
    else:
        hit = [o for o in OUTCOMES if ov[0].startswith("OVERALL {}:".format(o))]
        if len(hit) != 1:
            probs.append("OVERALL line {!r} names no known outcome".format(ov[0]))
        else:
            outcome = hit[0]
    if not any(x.startswith("dtref_shape done, exit 0") for x in lines):
        probs.append("it does not end 'dtref_shape done, exit 0'")
    for p in probs:
        say("  F2 FAIL {}".format(p))
    if probs:
        raise Stop(2, "F2: {} is not a completed dtref_shape run over this run's folders".format(slog))
    say("  F2 PASS  {}: OVERALL {} over the {} --dtref folders".format(rel_of(slog), outcome, len(given)))
    return outcome


def reread_fixture(workers, flog, slog, dtref_folders, rows):
    hdr("NULL FIXTURE REREAD  (real run; FIXTURE LAW FOR THE REAL RUN, F1 to F7)")
    for p in (flog, slog):
        why = C5A._committed_unmodified(rel_of(p))
        if why:
            raise Stop(2, "F1: " + why)
    say("  F1 PASS  {} and {} committed, unmodified; sha256 {} and {}".format(
        rel_of(flog), rel_of(slog), D.sha256_of(flog), D.sha256_of(slog)))
    outcome = shape_outcome(slog, dtref_folders, rows)
    lines = read_lines(flog)
    starts = [i for i, x in enumerate(lines) if x.startswith("NULL FIXTURE  (synthetic; DTREF-2 shapes)")]
    if len(starts) != 1:
        raise Stop(2, "F3: {} has {} fixture table headers, expected 1".format(flog, len(starts)))
    head = lines[:starts[0]]
    probs = []

    def one_line(prefix):
        hit = [x for x in head if x.startswith(prefix)]
        if len(hit) != 1:
            probs.append("header has {} lines beginning {!r}".format(len(hit), prefix.strip()))
            return None
        return hit[0][len(prefix):]

    py, npv, plat = one_line("  python   "), one_line("  numpy    "), one_line("  platform ")
    if py is not None and py != platform.python_version():
        probs.append("python: log {}, running {}".format(py, platform.python_version()))
    if npv is not None and npv != np.__version__:
        probs.append("numpy: log {}, running {}".format(npv, np.__version__))
    run_plat, rel = platform.platform(), platform.release()
    if plat is not None:
        if rel and rel in run_plat:
            pre, post = run_plat[:run_plat.index(rel)], run_plat[run_plat.index(rel) + len(rel):]
            if not (plat.startswith(pre) and plat.endswith(post)):
                probs.append("platform: log {}, running {}".format(plat, run_plat))
        elif plat != run_plat:
            probs.append("platform: log {}, running {}".format(plat, run_plat))
    for label, mpath in module_hashes():
        got = one_line("  {:<18} sha256 ".format(label))
        if got is not None and got != D.sha256_of(mpath):
            probs.append("{} sha256: log {}, running {}".format(label, got, D.sha256_of(mpath)))
    for want in [DA.delta_line(), fixture_param_line(VERDICT_NF, NULL_LAWS)] + shape_lines():
        if head.count(want) != 1:
            probs.append("header line not found exactly once: {!r}".format(want.strip()))
    for p in probs:
        say("  F3 FAIL " + p)
    if probs:
        raise Stop(2, "F3: {} was not written by this file's fixture in this environment".format(flog))
    say("  F3 PASS  python {}, numpy {}; platform log {} / running {}; {} module hashes equal; fixture and {} "
        "shape lines equal".format(py, npv, plat, run_plat, len(module_hashes()), len(SHAPES)))
    jobs = fixture_jobs(VERDICT_NF, NULL_LAWS)
    i = starts[0] + 1
    while i < len(lines) and (lines[i].startswith("=") or lines[i].startswith("  {} rows".format(len(jobs)))):
        i += 1
    if i >= len(lines) or lines[i] != DA.TABLE_HEAD:
        raise Stop(2, "F4: the table header of {} is not this script's".format(flog))
    parsed, text = [], {}
    for k, a in enumerate(jobs):
        ln = lines[i + 1 + k] if i + 1 + k < len(lines) else ""
        pre = row_prefix(a)
        if not ln.startswith(pre):
            raise Stop(2, "F4: table row {} is {!r}; expected it to begin {!r}".format(k, ln, pre))
        try:
            vals = [float(x) for x in ln[len(pre):].split()]
        except ValueError:
            vals = []
        if len(vals) != 4 or DA.rate_text(*vals) != ln[len(pre):]:
            raise Stop(2, "F4: table row {}: rates {!r} do not parse".format(k, ln[len(pre):]))
        parsed.append((a, vals[0], vals[1]))
        text[a] = ln[len(pre):]
    if (lines[i + 1 + len(jobs)] if i + 1 + len(jobs) < len(lines) else None) != "":
        raise Stop(2, "F4: {} has more than {} table rows, or no blank line after them".format(flog, len(jobs)))
    say("  F4 PASS  {} table rows parsed in job order".format(len(jobs)))
    _st, rule_lines, _s = apply_rule(parsed)
    j = i + 1 + len(jobs) + 1
    if lines[j:j + len(rule_lines)] != rule_lines:
        raise Stop(2, "F5: the RULE on the parsed rows does not reproduce {}'s RULE lines".format(flog))
    say("  F5 PASS  the RULE reproduces the log's {} RULE and NULL RATE lines".format(len(rule_lines)))
    if outcome == "SYMMETRIC":
        kept = [x for x in parsed if NULL_LAWS[x[0][3]] in SYMMETRIC_LAWS]
    else:
        kept = list(parsed)
    say("\n  F6  outcome {}: rows kept {} of {} (lognormal {})".format(
        outcome, len(kept), len(parsed), "dropped" if outcome == "SYMMETRIC" else "kept"))
    status, rule_lines, setters = apply_rule(kept, RATE_HALF_ULP)
    for ln in rule_lines:
        say(ln)
    if outcome == "SKEWED BEYOND":
        for fam in ("cell", "unit", "pooled"):
            st_, r_, _w = status[("STABLE", fam)]
            status[("STABLE", fam)] = ("not used", r_, "SKEWED BEYOND: the fixture's worst law understates the data")
        say("  F6  SKEWED BEYOND: STABLE NOT USED in every family, whatever its r")
    spot = [a for a in jobs if any(a in v for v in setters.values())]
    hdr("F7  SPOT REDRAW  the {} rows that set r, at NF {} with their seeds".format(len(spot), VERDICT_NF))
    t0 = time.time()
    res = run_jobs(spot, workers)
    diff = []
    say(DA.TABLE_HEAD)
    for a in spot:
        got = DA.rate_text(*DA.rates_of(res[a], a[8]))
        same = got == text[a]
        say(row_prefix(a) + got + "   log " + text[a].strip() + ("  equal" if same else "  DIFFERENT"))
        if not same:
            diff.append(row_prefix(a).strip())
    say("  spot redraw wall time {:.0f} s, {} workers".format(time.time() - t0, workers))
    if diff:
        raise Stop(2, "F7: this machine does not reproduce the rows the decision rests on: {}".format("; ".join(diff)))
    say("  F7 PASS  {} of {} setter rows reproduced".format(len(spot), len(spot)))
    if outcome == "SYMMETRIC":
        say("  LIMITATION (N46): SYMMETRIC means consistent with the fixture's symmetric laws, not unskewed; the")
        say("  law was chosen after the shards existed, mechanically, under a rule fixed before they did.")
    return status


# ----------------------------------------------------------------------
# verdict printer (DA.DStats plus the override reason)
# ----------------------------------------------------------------------

class VStats(RA.Stats):
    def __init__(self, lev, status):
        RA.Stats.__init__(self)
        self.lev = lev
        self.status = status
        self.recs = []

    def one(self, row, quantity, group, level, unit, wlabel, point, vec, primary, equiv=False, orient=False,
            note="", het=None, cells=None):
        q = RA.pct(vec)
        v, why = DA.criterion(q)
        fam = {"cell": "cell", "unit": "unit"}.get(level, "pooled")
        shown = v or why
        if v in ("STABLE", "SHIFTED"):
            st, r, reason = self.status[(v, fam)]
            if st == "flagged":
                shown = "{} (null rate {:.4f})".format(v, r)
            elif st == "not used":
                shown = "not used ({}; criterion {})".format(reason or "null rate {:.4f}".format(r), v)
                v = None
        role = "primary" if primary else "sensitivity"
        rec = {"lev": self.lev, "row": row, "quantity": quantity, "group": group, "level": level, "unit": unit,
               "window": wlabel, "role": role, "point": point, "lo": q["lo"], "hi": q["hi"], "verdict": v,
               "shown": shown, "not_used": shown.startswith("not used")}
        self.recs.append(rec)
        extra = ""
        if het is not None:
            extra = "  k {} sd_units {} I2 {}".format(het["k"], fmt(het["sd_units"]), het["I2"])
        say("  L{} {:<8} {:<26} {:<34} {:<7} {:<22} {:<6} {:<11} {} [{}, {}] {}{}".format(
            self.lev, row, quantity[:26], group[:34], level, unit[:22], wlabel, role, fmt(point, 5),
            fmt(q["lo"], 5), fmt(q["hi"], 5), shown, extra))
        return rec


# ----------------------------------------------------------------------
# the statistics for one level
# ----------------------------------------------------------------------

def ex_block(ctx, st):
    row = "ONSET-R"
    g = rl.GRID[row]
    rs, nb, t = g["rs"], rl.ONSETR_NBASE, g["tau"]
    hdr("L{} minus L0: ONSET-R EX(r) = S(r) - mean S over the {} baseline r, per unit, r >= {}".format(
        ctx.lev, nb, rs[nb]))
    for df in g["diffs"]:
        for d in g["dims"]:
            for o in g["objs"]:
                base = [ctx.cell(row, obj=o, d=d, tau=t, r=r) for r in rs[:nb]]
                if any(RA.has_ge(c) for c in base):
                    raise Stop(2, "EX: ONSET-R has a W-ge window; the design fixed W-full only")
                bs = [ctx.S(c, df, "full") for c in base]
                bp = sum(x[0] for x in bs) / nb
                bv = np.mean(np.vstack([x[1] for x in bs]), axis=0)
                for r in rs[nb:]:
                    c = ctx.cell(row, obj=o, d=d, tau=t, r=r)
                    p, v = ctx.S(c, df, "full")
                    st.one(row, "EX excess over baseline", "{} d={} r={}".format(df, d, r), "unit", o, "W-full",
                           p - bp, v - bv, True)


def level_stats(by_row, res, inst, lev, status):
    ctx = DA.LevelCtx(by_row, res, lev, True)
    st = VStats(lev, status)
    hdr("L{} (dt {!r}) minus L0: CELL ARMS (every cell, diffusion and window of the four rows)".format(
        lev, D.dt_of(lev)))
    for row, c, w, wl, jid in inst:
        r = res[jid]
        for df in c["diffs"]:
            p, v = ctx.S(c, df, w)
            st.one(row, "cell Delta", rl.cell_label(c), "cell", "{} M {} of {}".format(df, len(r["kept"]), r["M"]),
                   wl, p, v, w == "full")
    if "TAU8" in by_row:
        hdr("L{} minus L0: TAU8 (rerun_analysis.conc_like on mean Deltas)".format(lev))
        RA.conc_like(ctx, st, "TAU8")
    for row in ("SIGMA", "ANISO"):
        if row in by_row:
            hdr("L{} minus L0: {} c3 and c2 (rerun_analysis.paired_gaps, target_contrast_paired)".format(lev, row))
            RA.paired_gaps(ctx, st, row)
            RA.target_contrast_paired(ctx, st, row)
    if "SIGMA" in by_row:
        RA.sigma_a2(ctx, st)
    if "ONSET-R" in by_row:
        ex_block(ctx, st)
    return st.recs


# ----------------------------------------------------------------------
# descriptions at each level
# ----------------------------------------------------------------------

def tau8_operating(ctx, by_row):
    g = rl.GRID["TAU8"]
    hdr("L{} TAU8 operating level: cells with one-sided 95% upper bound <= -1 (W-full), by tau_0; "
        "description".format(ctx.lev))
    for t in g["taus"]:
        cs = [c for c in by_row["TAU8"] if c["tau"] == t]
        yes = 0
        for c in cs:
            for df in c["diffs"]:
                _p, v = ctx.S(c, df, "full")
                if RA.pct(v)["p95"] <= -1.0:
                    yes += 1
        say("  L{} TAU8 tau0 {:<5} yes {:>2} of {:>2}".format(ctx.lev, t, yes, sum(len(c["diffs"]) for c in cs)))


def tags_from_analysis():
    analysis = os.path.join(ROOT, "runs", R4.ANALYSIS_DIR)
    ms = D.sha256_of(os.path.join(analysis, "sha256.txt"))
    if ms != R4.ANALYSIS_MANIFEST_SHA256:
        raise Stop(2, "K2 tags: {} sha256.txt hashes to {}, r4count pins {}".format(analysis, ms,
                                                                                 R4.ANALYSIS_MANIFEST_SHA256))
    rels = rl.verify_folder(analysis)
    return R4.read_adequacy(analysis, rels)


def k2_level(ctx, by_row, res, adq, compare):
    """r4count's K2, N0, H and description on the level's slopes. Returns the printed lines."""
    lev = ctx.lev
    hdr("L{} RESULT 4 COUNT (r4count K2 on the 120 baseline arms, kept realizations); description".format(lev))
    base = [c for c in by_row["ONSET-R"] if c["r"] in R4.BASE_RS]
    if len(base) != 15 * R4.NBASE:
        raise Stop(2, "K2: {} baseline cells, expected {}".format(len(base), 15 * R4.NBASE))
    arms, full = [], True
    for c in base:
        jid = (rl.key_str(rl.boot_key(c, c["owner"])), tuple(RA.window(c, "full")))
        r_ = res[jid]
        full = full and len(r_["kept"]) == c["M"]
        tag = R4.adequacy_tag(c, adq)
        for di, df in enumerate(c["diffs"]):
            s = np.asarray(r_["sl"][lev][df], dtype=float)
            p, v = ctx.S(c, df, "full")
            q = RA.pct(v)
            t95 = C5A.tqc(R4.T_P, float(s.size - 1))
            arms.append({"obj": c["obj"], "d": c["d"], "r": c["r"], "df": df, "tag": tag, "slopes": s, "S": p,
                         "p5": q["p5"], "k1": "yes" if q["p95"] <= -1.0 else "no",
                         "L": R4.t_lower(s, t95),
                         "f": R4.null_rate(s, t95, [int(x) for x in rl.boot_key(c, c["owner"])] + [R4.KIND_NULL, di])})
    for a in arms:
        a["flat"] = a["L"] > -1.0
    arms.sort(key=lambda x: (R4.OBJ_ORDER.index(x["obj"]), x["d"], x["df"] != "isotropic", x["r"]))
    got = []
    keep = R4.say

    def grab(s=""):
        keep(s)
        got.extend(str(s).split("\n"))
    R4.say = grab
    try:
        R4.report(arms)
    finally:
        R4.say = keep
    if lev == 0 and compare:
        if not full:
            say("  L0 REPRODUCTION of {}: not compared (a baseline realization was dropped; kept counts above)".format(
                R4_LOG))
        else:
            check_r4_log(got)
    return got


def block_of(lines):
    i = [k for k, x in enumerate(lines) if x.startswith("PER ARM  (W-full")]
    j = [k for k, x in enumerate(lines) if x.startswith("  K1 stored 'upper bound <= -1'")]
    if len(i) != 1 or len(j) != 1 or j[0] < i[0]:
        return None
    return lines[i[0]:j[0] + 1]


def check_r4_log(got):
    path = os.path.join(ROOT, R4_LOG)
    why = C5A._committed_unmodified(R4_LOG)
    if why:
        raise Stop(2, "K2 L0: " + why)
    sha = D.sha256_of(path)
    if sha != R4_LOG_SHA256:
        raise Stop(2, "K2 L0: {} sha256 {} is not the pinned {}".format(R4_LOG, sha, R4_LOG_SHA256))
    want = block_of(read_lines(path))
    mine = block_of(got)
    if want is None or mine is None:
        raise Stop(2, "K2 L0: the PER ARM to K1 block was not found once in {} or in this run".format(R4_LOG))
    if want != mine:
        for k, (a, b) in enumerate(zip(want + [""] * len(mine), mine + [""] * len(want))):
            if a != b:
                say("  first difference at block line {}:\n    log  {!r}\n    here {!r}".format(k, a, b))
                break
        raise Stop(3, "K2 L0: the L0 block does not reproduce {}".format(R4_LOG))
    say("  L0 REPRODUCTION PASS  the PER ARM to K1 block equals {} line for line ({} lines)".format(
        R4_LOG, len(want)))


def describe_levels(by_row, res, compare):
    adq = tags_from_analysis() if "ONSET-R" in by_row else None
    for lev in (0,) + LEVELS:
        ctx = DA.LevelCtx(by_row, res, lev, False)
        if "ONSET-R" in by_row:
            hdr("L{} (dt {!r}) ONSET-R CROSSING (rerun_analysis.onsetr_block on the level's S-slopes); no DTREF "
                "verdict".format(lev, D.dt_of(lev)))
            counts = RA.onsetr_block(ctx, [])
            for df in rl.GRID["ONSET-R"]["diffs"]:
                cc = sorted((k[1], v) for k, v in counts.items() if k[0] == df)
                say("  L{} ONSET-R primary verdict counts, {}: {}".format(
                    lev, df, "; ".join("{} {}".format(a, b) for a, b in cc)))
            k2_level(ctx, by_row, res, adq, compare)
        if "TAU8" in by_row:
            tau8_operating(ctx, by_row)


# ----------------------------------------------------------------------
# the analysis
# ----------------------------------------------------------------------

def analyse(by_row, E, bad, workers, status, compare=True):
    hdr("SLOPES  every cell-window instance, levels L0, L1, L2, paired")
    res, inst = DA.phase_slopes(by_row, E, bad, workers)
    for row, c, w, wl, jid in inst:
        for d_ in res[jid]["dropped"]:
            say("  {} {} {} rep {} key {}: dropped at every level{}: {}".format(
                row, rl.cell_label(c), wl, d_[0], d_[1], " and from both arms" if len(c["diffs"]) > 1 else "",
                d_[2]))
    recs = []
    for lev in LEVELS:
        recs.extend(level_stats(by_row, res, inst, lev, status))
    DA.tally(recs, "COUNTS per level, row, kind and window role (no multiplicity adjustment, no family-wise claim)")
    describe_levels(by_row, res, compare)
    return recs, res


def selftest(a, rows, status):
    hdr("SELFTEST  (synthetic E on the plan's DTREF-2 trajectories; plumbing check, not a result)")
    cells, _walls, _psha = D.inputs(a)
    rts = D.traj_tasks(cells, rows)
    by_row = dict((row, [c for c in cells if c["row"] == row]) for row in rows)
    for mu in (0.0, 2 * DELTA):
        hdr("SELFTEST mu = {}".format(mu))
        recs, _res = analyse(by_row, DA.synth_E(rts, mu), set(), a.workers, status, compare=False)
        n = {}
        for r in recs:
            kind = "{} {}".format(r["row"], r["level"] if r["level"] in ("cell", "unit") else "pooled")
            if r["quantity"].startswith("EX"):
                kind += " EX"
            vv = r["verdict"]
            if r["not_used"]:
                vv = "not used ({})".format("STABLE" if "criterion STABLE" in r["shown"] else "SHIFTED")
            n.setdefault(kind, {}).setdefault(str(vv), 0)
            n[kind][str(vv)] += 1
        say("\n  SELFTEST mu {} counts:".format(mu))
        for k in sorted(n):
            say("    {:<20} {}".format(k, dict(sorted(n[k].items()))))
    return 0


def main():
    ap = argparse.ArgumentParser(description="DTREF-2 analysis (ledger N46); writes nothing")
    ap.add_argument("--dtref", action="append", default=[])
    ap.add_argument("--rerun", action="append", default=[])
    ap.add_argument("--gate", action="append", default=[])
    ap.add_argument("--py-detcheck", action="append", default=[])
    ap.add_argument("--fixture-log", default=None)
    ap.add_argument("--shape-log", default=None)
    ap.add_argument("--rows", default=SCOPE)
    ap.add_argument("--plan", default=D.DEFAULT_PLAN)
    ap.add_argument("--timing", default=",".join(D.DEFAULT_TIMING))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--null-only", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--nf", type=int, default=NF)
    ap.add_argument("--archive", default=None)
    ap.add_argument("--outdir", default=None)
    a = ap.parse_args()
    t_start = time.time()
    a.timing = [x for x in a.timing.split(",") if x]
    rows = D.parse_rows(a.rows)
    hdr("CBO-GAP dtref_analysis2  (ledger N46: DTREF-2, the pre-registered analysis)  writes nothing")
    say("  python   {}".format(platform.python_version()))
    say("  numpy    {}".format(np.__version__))
    say("  platform {}".format(platform.platform()))
    say("  workers  {}".format(a.workers))
    for label, path in module_hashes():
        say("  {:<18} sha256 {}".format(label, D.sha256_of(path)))
    say("  rows     {}".format(",".join(rows)))
    say("  plan     {}".format(D.base(a.plan)))
    say("  timing   {}".format(",".join(D.base(x) for x in a.timing)))
    say(DA.delta_line())
    say("  bootstrap indices: rerun_analysis.boot_idx(rerunlib.boot_key(cell, owner), n kept), kind {}".format(
        rl.KIND_BOOT))
    say("  K2: r4count (R_NULL {}, null seed boot key + ({}, diffusion index), t(0.95, n - 1))".format(
        R4.R_NULL, R4.KIND_NULL))
    say("  expected DTREF tasks {} (logs/dtref-plan-reopen-20261203.log)".format(EXPECT_TASKS))
    real = not (a.null_only or a.selftest)
    if real:
        say("  null fixture (real run): REREAD from --fixture-log, law by --shape-log's OUTCOME, setter rows "
            "redrawn at NF {}; FIXTURE LAW FOR THE REAL RUN, F1 to F7".format(VERDICT_NF))
        say(fixture_param_line(VERDICT_NF, NULL_LAWS))
    else:
        say(fixture_param_line(a.nf, NULL_LAWS))
    for ln in shape_lines():
        say(ln)
    for label, xs in (("dtref", a.dtref), ("gate", a.gate), ("rerun", a.rerun), ("py-detcheck", a.py_detcheck)):
        for f in xs:
            say("  {:<8} {}".format(label, f))
    if a.fixture_log:
        say("  fixture-log {}".format(a.fixture_log))
    if a.shape_log:
        say("  shape-log   {}".format(a.shape_log))
    if real and a.nf != NF:
        raise Stop(2, "--nf is for --null-only or --selftest")
    if real and not (a.dtref and a.rerun and a.gate and a.fixture_log and a.shape_log):
        raise Stop(2, "--dtref, --rerun, --gate, --fixture-log and --shape-log are required (or --null-only / "
                      "--selftest)")
    if real:
        status = reread_fixture(a.workers, os.path.abspath(a.fixture_log), os.path.abspath(a.shape_log),
                                [os.path.abspath(x) for x in a.dtref], rows)
    else:
        status = null_fixture(a.workers, a.nf)
    if a.null_only:
        hdr("dtref_analysis2 --null-only done, exit 0")
        return 0
    if a.selftest:
        rc = selftest(a, rows, status)
        say("\n  wall {:.0f} s   peak RSS (main process) {:.1f} MB".format(
            time.time() - t_start, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0))
        hdr("dtref_analysis2 --selftest done, exit {}".format(rc))
        return rc
    cells, _walls, psha = D.inputs(a)
    rts = D.traj_tasks(cells, rows)
    rts_by_tid = dict((rt["tid"], rt) for rt in rts)
    want = set("{}|L{}".format(rt["tid"], lev) for rt in rts for lev in LEVELS)
    if len(want) != EXPECT_TASKS:
        raise Stop(2, "A1: the plan rebuilds {} DTREF tasks for {}, the queue's plan printed {}".format(
            len(want), ",".join(rows), EXPECT_TASKS))
    gates = DA.read_gates([os.path.abspath(x) for x in a.gate], ",".join(rows))
    DT, prms = DA.read_dtref([os.path.abspath(x) for x in a.dtref], want, rts_by_tid, ",".join(rows))
    p0 = list(prms.values())[0]
    if p0.get("plan_sha256") != psha:
        raise Stop(2, "A0: the --dtref folders' plan_sha256 {} is not the plan's {}".format(p0.get("plan_sha256"),
                                                                                           psha))
    DA.check_python(prms, gates, a.py_detcheck)
    L0 = DA.read_l0([os.path.abspath(x) for x in a.rerun], rts_by_tid)
    say("\n  L0 ADMISSION: every gate used recorded A2 PASS (W0 = the committed row, string for string, on its image)")
    hdr("A1  completeness")
    ok = True
    for row in rows:
        mine = [rt for rt in rts if rt["scope_row"] == row]
        have0 = sum(1 for rt in mine if rt["tid"] in L0)
        have = sum(1 for rt in mine for lev in LEVELS if "{}|L{}".format(rt["tid"], lev) in DT)
        good = have0 == len(mine) and have == 2 * len(mine)
        ok = ok and good
        say("  {:<9} trajectories {:>5}  L0 present {:>5}  DTREF tasks {:>5} of {:>5}  {}".format(
            row, len(mine), have0, have, 2 * len(mine), "complete" if good else "INCOMPLETE"))
    if not ok:
        say("\n  INCOMPLETE: analysis refused (A1). Nothing computed. Exit 7.")
        return 7
    bad = DA.b_run(rts, L0, DT)
    E = {0: dict((t, DA.e_of(r)) for t, r in L0.items())}
    for lev in LEVELS:
        E[lev] = dict((rt["tid"], DA.e_of(DT["{}|L{}".format(rt["tid"], lev)])) for rt in rts)
    by_row = dict((row, [c for c in cells if c["row"] == row]) for row in rows)
    analyse(by_row, E, bad, a.workers, status)
    say("\n  wall {:.0f} s   peak RSS (main process) {:.1f} MB".format(
        time.time() - t_start, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0))
    hdr("dtref_analysis2 done, exit 0  (nothing written)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        say("\nSTOP (exit {}): {}".format(e.code, e.msg))
        sys.exit(e.code)
