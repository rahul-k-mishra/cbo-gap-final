"""
r4count.py  --  CBO-GAP: the count behind the Result 4 replacement claim
(ledger N45 "WHAT REPLACES THE CLAIM" and "SOURCE ROW DECIDED"; N46
"RESULT 4 PLACEMENT DECIDED"). Written 2026-12-03 at Rahul's instruction
("find or script the Result 4 replacement count").

LAPTOP. Reads only; WRITES NOTHING. Evolves no trajectory. Every number it
prints is recomputed from the committed ONSET-R run folders through
rerun_analysis.py's own code (cw_task, load_runs, window), and gate G2
ties the recomputation to the committed twenty-one-row analysis, value
for value.

WHY A SCRIPT. No committed log prints this count. The twenty-one-row
analysis (logs/rerun-analysis21-20261030-1446.log, PHASE 1 ONSET-R)
prints one line per cell arm with the rate verdict "upper bound <= -1".
That verdict cannot carry the claim: a cell whose slope is exactly -1
reads "no" about 95% of the time (rerun-tally note, ledger N39 counts),
so a count of "no" says nothing about departure from -1. The claim needs
a criterion that fires when the slope is shown flatter than -1, with its
rate under the null known. That criterion is fixed here, before the code.

THE CLAIM IT SERVES (N45, decided wording, body only; N46 placement):
"cells inside the hypotheses of GHV Theorem 2.6 can fail the
finite-window criterion". GHV 2.6 has no parameter condition, so r plays
no part in being inside it. The source is ONSET-R phase 1: the four
baseline points r 0.3, 0.35, 0.42, 0.5 of all 30 units (3 objectives x 5
dimensions x 2 diffusions), tau_0 0.1, J_inf 50000, M 48, calprec2's
fixed beta, Euler-Maruyama at dt 0.01. 15 cells per r, two diffusion arms
per cell: 60 cells, 120 cell arms.

INPUTS AND GATES (each failure is a named exit, never a traceback)
  G0  --analysis is runs/rerun-analysis-20261030-144722 and its
      sha256.txt hashes to ANALYSIS_MANIFEST_SHA256; every file in it
      verifies. --log is logs/rerun-analysis21-20261030-1446.log and
      hashes to LOG_SHA256; it names that analysis folder ("run dir"),
      the plan given (--plan), the plan csv's sha256, and exactly the ten
      ONSET-R run folders given (--runs), no more, no fewer. The current
      rerun_analysis.py, rerunlib.py, rerun.py and costprobe2.py hash to
      the values that log prints. Exit 2 on any mismatch.
  G1  rerun.load_plan on --plan (its own PASS checks), and
      rerun_analysis.load_runs on the ten folders with the ONSET-R cells
      as the expected set (A0: every folder's sha256.txt verifies; beta,
      sigma, boot key and seed key of every realization equal the plan's).
      Every ONSET-R baseline cell has M 48 realizations of each arm
      present. Exit 2 otherwise.
  G2  For every one of the 120 baseline arms, recomputed through
      rerun_analysis.cw_task on W-full with the cell's own bootstrap key:
      S-slope, lo95, hi95 and the one-sided upper bound equal the
      committed analysis_cells.csv values as floats (exactly), the kept
      count string "48 of 48" and the stored "upper bound <= -1" verdict
      are equal. Exit 3 on any difference, naming the arm.
      Worked example: an arm whose recomputed S-slope is
      -1.0326975645249699 against a stored -1.0326975645249698: exit 3.
  G3  Each baseline cell's beta (repr) equals exactly one row of the
      committed analysis_adequacy.csv (module regimemap, its objective
      and d, law centred, tau0 0.1); that row's provenance gives the
      adequacy tag: "beta_prod" or "beta_adq; C1 found no sufficient
      level" (calprec2's C1, not the rate verdict). Exit 2 if no row or
      two rows match, or the provenance is of another kind. The split
      printed must equal the log's "ONSET-R ... 4" and "... 11" lines;
      the script prints both for the reader, and exits 2 if they differ.

DEFINITIONS. For a cell arm a with kept realization slopes s_1..s_n (n
48; regimemap.fit_slope on W-full, J 10 to 5000): S = mean, sd the
sample SD (ddof 1), se = sd / sqrt(n), t95 = the 0.95 quantile of
Student t with n - 1 degrees of freedom (c5_analysis.tq, imported, the
quantile C5's verdicts use).

CRITERIA (fixed before the code; every one has a NULL RATE line)
  K1  STORED RATE VERDICT, description only: the committed "upper bound
      <= -1" (95th percentile of the resampled S at most -1), copied.
      NULL RATE: for an arm whose true mean slope is -1, "yes" fires at
      nominal 0.05, so "no" fires about 95% of the time. A "no" is
      therefore not evidence of departure, and K1 classifies nothing.
  K2  FLATTER, the claim's criterion: L = S - t95 * se > -1, the one-sided
      95% Student t lower bound for the mean slope lies above -1. It reads
      "the mean fitted slope on this window is flatter than -1"; when it
      does not fire it reads "lower bound at or below -1", never "the
      slope is -1" (rule 10).
      NULL RATE: nominal 0.05 per arm when the arm's true mean slope is
      -1. MEASURED per arm by N0 below, from the arm's own realization
      slopes, and printed beside every verdict. C5's null fixture
      measured the same t rule near nominal at n 15 (ledger N45, C5);
      n 48 is measured here.
      Worked example (illustrative values; the script prints the exact
      t95): n 48, S -0.9600, sd 0.0800: se 0.011547, t95 about 1.68, L
      about -0.979 > -1: FLATTER. S -0.9900, sd 0.0800: L about -1.009:
      not flatter ("lower bound at or below -1").
  K3  PERCENTILE FORM, description only: the 5th percentile of the
      committed bootstrap resamples of S (rerun_analysis's p5, B 10000)
      above -1.
      NULL RATE: nominal 0.05; NOT MEASURED at n 48 (C5's fixture found
      the percentile form above nominal at n 15). Not known, so it
      classifies nothing; printed only so a reader can see where the two
      forms disagree.
  N0  NULL MEASUREMENT for K2, per arm: z_i = s_i - S - 1 (the arm's
      slopes shifted so their mean is -1, shape kept); R_NULL 4000
      samples of n drawn with replacement from z, with
      default_rng(SeedSequence(boot key of the cell + (KIND_NULL,
      diffusion index))) (integers only; injective because boot keys
      are); f(a) = the fraction of samples on which K2 fires. This
      assumes the arm's slope distribution under the null has the shape
      the arm shows; it is the standard resampling null and is labelled
      as such. Its Monte Carlo SE at f 0.05 is sqrt(0.05 x 0.95 / 4000),
      about 0.0034.
      Worked example: slopes with mean -0.96 are shifted by -0.04; if 212
      of 4000 resamples give L > -1, f = 0.0530.
  H   HEADLINE, per diffusion family (isotropic 60 arms; anisotropic 60
      arms), because the two arms of one cell share realization seeds
      (paired, rerun_analysis A0) while different cells have different
      seeds (the trajectory key includes objective, d and r), so arms are
      independent within a family and not across. X = number of FLATTER
      arms; E = sum of f(a); tail = P(X' >= X) for X' Poisson-binomial
      with the per-arm f(a) (exact, by recursion). Classes, fixed as in
      h1null: tail <= 0.001 WELL ABOVE CHANCE; tail > 0.05 NOT ABOVE
      CHANCE; otherwise UNCLEAR. No multiplicity adjustment beyond this
      count; every arm is printed.
      NULL RATE: if every arm is at its null with rate f(a), WELL ABOVE
      fires with probability at most 0.001, by construction of the tail
      (conditional on N0's f being right).
      Worked example: 60 arms each with f 0.05: E 3.0; X 12 gives a tail
      far below 0.001: WELL ABOVE; X 4 gives a tail above 0.05: NOT
      ABOVE.
      The headline is printed twice per family: all 60 arms, and the
      beta_prod arms only (the adequacy split beside it, N45 SOURCE ROW
      DECIDED "with the adequacy split (CAL5) beside it").
  Description, no class: X by objective (Ackley; Sphere; Rastrigin), by
      r, and by adequacy tag; units (objective, d, diffusion) with K2 at
      1, 2, 3 or 4 of the four baseline r.

WHAT A RESULT LICENSES (fixed before the code)
  WELL ABOVE in a family: "In X of 60 [isotropic | anisotropic] cells at
     r <= 0.5, the mean fitted slope over 48 realizations on J 10 to
     5000 is flatter than -1 (one-sided 95% t bound), against E expected
     by chance", with the beta_prod count beside it. Such cells fail the
     finite-window criterion in the sense that their slope is shown to
     differ from -1, not merely not shown to reach it.
  Who is "inside the hypotheses of GHV Theorem 2.6": the Ackley arms now
     (O1 CLOSED); the Sphere and Rastrigin arms only once O7's Table 1
     proofs are applied in the editing pass (N45). The by-objective line
     is printed for that reason. Every unit also needs O3 and the
     initial law's moments (N45), which hold for regimemap's standard
     normal start.
  NOT ABOVE or UNCLEAR: the claim is not made from this row; the paper
     says the ONSET-R baseline did not show flatter-than--1 slopes beyond
     chance (NOT ABOVE) or settled nothing (UNCLEAR), and never that the
     slopes are -1.
  Never licensed by any outcome: anything about the continuous-time
     dynamics (ONSET-R has no DTREF; verdicts are stated "at dt 0.01, not
     tested under refinement", N46); "the rate fails" or any J to
     infinity statement (a finite-window slope, rule 10); any trend in d
     or r (N44 decision); a comparison with ONSET, ONSET-CAL or r > 0.5.

OUTPUT. Header (every parameter, python, numpy, platform, workers,
hashes), the gates, one line per arm, the headline and the descriptive
counts, peak RSS of the main process. Per-worker RSS is not printed: no
trajectory is evolved (rule 6 governs trajectory designs).

Python 3.8 to 3.11 syntax; NumPy only.
"""

import os
import sys

sys.dont_write_bytecode = True

import argparse                                                 # noqa: E402
import csv                                                      # noqa: E402
import math                                                     # noqa: E402
import multiprocessing                                          # noqa: E402
import platform                                                 # noqa: E402
import resource                                                 # noqa: E402
import time                                                     # noqa: E402

import numpy as np                                              # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import rerun                                                    # noqa: E402
import rerunlib as rl                                           # noqa: E402
import rerun_analysis as RA                                     # noqa: E402
import c5_analysis as C5                                        # noqa: E402

ANALYSIS_DIR = "rerun-analysis-20261030-144722"
ANALYSIS_MANIFEST_SHA256 = "ea3ab87da7275f6bcc5b6428a58e16df41c1ae0426cc2f0e1b01efc5a3cf2eb6"
LOG_NAME = "rerun-analysis21-20261030-1446.log"
LOG_SHA256 = "dbe63057d5a6baa39e2c55f05e7eafe18bbdb1f8b3073de29203a2d48f7e811a"
ROW = "ONSET-R"
NBASE = rl.ONSETR_NBASE
BASE_RS = list(rl.ONSETR_RS[:NBASE])
R_NULL = 4000
KIND_NULL = 4101
T_P = 0.95
WELL, NOTABOVE = 0.001, 0.05
OBJ_ORDER = ["ackley", "sphere", "rastrigin"]


def say(s=""):
    print(s, flush=True)


def stop(code, msg):
    sys.stderr.write("{}\n".format(msg))
    say("STOP ({}): {}".format(code, msg))
    sys.exit(code)


def f4(x):
    return "{:+.4f}".format(x) if np.isfinite(x) else "nan"


def file_sha(p):
    return rl.file_sha(p)


def _res(p):
    """A path printed in the log: absolute as printed, else relative to the repository root."""
    return os.path.realpath(p if os.path.isabs(p) else os.path.join(ROOT, p))


# --------------------------------------------------------------------------
# G0: pins
# --------------------------------------------------------------------------

def g0(analysis, logp, plan, runs):
    if os.path.basename(os.path.normpath(analysis)) != ANALYSIS_DIR:
        stop(2, "G0: --analysis must be runs/{}".format(ANALYSIS_DIR))
    ms = file_sha(os.path.join(analysis, "sha256.txt"))
    if ms != ANALYSIS_MANIFEST_SHA256:
        stop(2, "G0: {} sha256.txt hashes to {}, pinned {}".format(analysis, ms, ANALYSIS_MANIFEST_SHA256))
    rels = rl.verify_folder(analysis)
    if os.path.basename(logp) != LOG_NAME:
        stop(2, "G0: --log must be logs/{}".format(LOG_NAME))
    ls = file_sha(logp)
    if ls != LOG_SHA256:
        stop(2, "G0: {} hashes to {}, pinned {}".format(logp, ls, LOG_SHA256))
    lines = open(logp, encoding="utf-8").read().splitlines()
    want = {}
    log_runs = []
    rundir = None
    plan_sha = None
    split = {}
    for ln in lines:
        s = ln.strip()
        for k in ("rerun_analysis sha256 ",):
            if s.startswith(k):
                want["rerun_analysis.py"] = s.split()[-1]
        for k, f in (("costprobe2_sha256", "costprobe2.py"), ("rerun_sha256", "rerun.py"),
                     ("rerunlib_sha256", "rerunlib.py")):
            if s.startswith(k + " "):
                want[f] = s.split()[-1]
        if s.startswith("run  "):
            log_runs.append(s[5:].strip())
        if s.startswith("run dir "):
            rundir = s[8:].strip()
        if s.startswith("plan rerun_plan.csv sha256 "):
            plan_sha = s.split()[3]
        if s.startswith("plan ") and not s.startswith("plan rerun_plan"):
            want["plan"] = s.split()[1]
        if s.startswith(ROW + " ") and s.split()[-1].isdigit():
            if "target | beta_adq; C1 found no sufficient level" in s:
                split["beta_adq"] = int(s.split()[-1])
            elif "target | beta_prod" in s:
                split["beta_prod"] = int(s.split()[-1])
    for f in ("rerun_analysis.py", "rerunlib.py", "rerun.py", "costprobe2.py"):
        if f not in want:
            stop(2, "G0: the log prints no sha256 for {}".format(f))
        h = file_sha(os.path.join(HERE, f))
        if h != want[f]:
            stop(2, "G0: scripts/{} hashes to {}, the log's run used {}".format(f, h, want[f]))
    if rundir is None or os.path.basename(os.path.normpath(rundir)) != ANALYSIS_DIR:
        stop(2, "G0: the log's run dir is {}, not {}".format(rundir, ANALYSIS_DIR))
    if want.get("plan") is None or _res(want["plan"]) != os.path.realpath(plan):
        stop(2, "G0: --plan {} is not the log's plan {}".format(plan, want.get("plan")))
    onsetr_log = sorted(_res(r) for r in log_runs if "rerun-onsetr-" in os.path.basename(r))
    given = sorted(os.path.realpath(r) for r in runs)
    if onsetr_log != given or len(given) != 10:
        stop(2, "G0: --runs must be exactly the log's ten ONSET-R folders:\n  {}".format("\n  ".join(onsetr_log)))
    if plan_sha is None:
        stop(2, "G0: the log prints no plan csv sha256")
    if sorted(split) != ["beta_adq", "beta_prod"]:
        stop(2, "G0: the log's ONSET-R adequacy split lines were not found")
    return rels, plan_sha, split, want


# --------------------------------------------------------------------------
# readers of the committed analysis folder
# --------------------------------------------------------------------------

def read_cells(analysis, rels):
    path = rl.find_file(analysis, rels, "analysis_cells.csv")
    out = {}
    for r in csv.DictReader(open(path, newline="")):
        if r["row"] != ROW or r["window"] != "W-full":
            continue
        k = (r["cell"], r["diffusion"])
        if k in out:
            stop(2, "G2: analysis_cells.csv holds {} twice".format(k))
        out[k] = r
    return out


def read_adequacy(analysis, rels):
    path = rl.find_file(analysis, rels, "analysis_adequacy.csv")
    return [r for r in csv.DictReader(open(path, newline="")) if r["module"] == "regimemap"]


def adequacy_tag(c, adq):
    hit = [r for r in adq if r["objective"] == c["obj"] and int(r["d"]) == c["d"] and r["law"] == "centred"
           and abs(float(r["tau0"]) - c["tau"]) < 1e-12 and repr(float(r["beta"])) == repr(c["beta"])]
    if len(hit) != 1:
        stop(2, "G3: {} matches {} adequacy rows".format(rl.cell_label(c), len(hit)))
    p = hit[0]["provenance"]
    if p.startswith("beta_prod"):
        return "beta_prod"
    if p.startswith("beta_adq; C1 found no sufficient level"):
        return "beta_adq"
    stop(2, "G3: {}: provenance {!r} is of an unexpected kind".format(rl.cell_label(c), p))


# --------------------------------------------------------------------------
# statistics
# --------------------------------------------------------------------------

def t_lower(s, t95):
    n = s.size
    return float(s.mean() - t95 * s.std(ddof=1) / math.sqrt(n))


def null_rate(s, t95, seed):
    n = s.size
    z = s - s.mean() - 1.0
    rng = np.random.default_rng(np.random.SeedSequence(seed))
    idx = rng.integers(0, n, size=(R_NULL, n))
    zz = z[idx]
    lb = zz.mean(axis=1) - t95 * zz.std(axis=1, ddof=1) / math.sqrt(n)
    return float(np.mean(lb > -1.0))


def pb_tail(ps, x):
    """P(X >= x) for X Poisson-binomial with success probabilities ps."""
    dist = np.zeros(len(ps) + 1)
    dist[0] = 1.0
    for p in ps:
        dist[1:] = dist[1:] * (1.0 - p) + dist[:-1] * p
        dist[0] = dist[0] * (1.0 - p)
    return float(dist[x:].sum())


def klass(tail):
    if tail <= WELL:
        return "WELL ABOVE CHANCE"
    if tail > NOTABOVE:
        return "NOT ABOVE CHANCE"
    return "UNCLEAR"


def evaluate(arms, t95):
    """arms: list of dicts with slopes, seed, and labels. Adds L, flat, f."""
    for a in arms:
        a["L"] = t_lower(a["slopes"], t95)
        a["flat"] = a["L"] > -1.0
        a["f"] = null_rate(a["slopes"], t95, a["seed"])
    return arms


def headline(arms, label):
    x = sum(1 for a in arms if a["flat"])
    ps = [a["f"] for a in arms]
    e = float(sum(ps))
    tail = pb_tail(ps, x)
    say("  {:<34} arms {:>3}  FLATTER X {:>3}  E {:7.3f}  P(X' >= X) {:.3g}  {}".format(
        label, len(arms), x, e, tail, klass(tail)))
    return x, e, tail


def describe(arms):
    say("\n  by objective (who is inside GHV 2.6 now: Ackley, O1 CLOSED; Sphere and Rastrigin after O7)")
    for df in ("isotropic", "anisotropic"):
        for o in OBJ_ORDER:
            sub = [a for a in arms if a["df"] == df and a["obj"] == o]
            say("    {:<12} {:<10} FLATTER {:>2} of {:>2}   E {:6.3f}".format(
                df, o, sum(a["flat"] for a in sub), len(sub), sum(a["f"] for a in sub)))
    say("\n  by r")
    for df in ("isotropic", "anisotropic"):
        for r in BASE_RS:
            sub = [a for a in arms if a["df"] == df and a["r"] == r]
            say("    {:<12} r {:<5} FLATTER {:>2} of {:>2}".format(df, r, sum(a["flat"] for a in sub), len(sub)))
    say("\n  by adequacy tag")
    for df in ("isotropic", "anisotropic"):
        for tg in ("beta_prod", "beta_adq"):
            sub = [a for a in arms if a["df"] == df and a["tag"] == tg]
            say("    {:<12} {:<10} FLATTER {:>2} of {:>2}".format(df, tg, sum(a["flat"] for a in sub), len(sub)))
    say("\n  units (objective, d, diffusion): number of the four baseline r at which K2 fires")
    units = {}
    for a in arms:
        units.setdefault((a["obj"], a["d"], a["df"]), []).append(a["flat"])
    for df in ("isotropic", "anisotropic"):
        hist = [0] * (NBASE + 1)
        for k, v in units.items():
            if k[2] == df:
                hist[sum(v)] += 1
        say("    {:<12} ".format(df) + "  ".join("{} of 4: {:>2}".format(i, hist[i]) for i in range(NBASE + 1)))
    say("\n  K3 (percentile form, description only) disagrees with K2 in {} of {} arms".format(
        sum(1 for a in arms if (a["p5"] > -1.0) != a["flat"]), len(arms)))
    say("  K1 stored 'upper bound <= -1' (description only): yes {}, no {}".format(
        sum(1 for a in arms if a["k1"] == "yes"), sum(1 for a in arms if a["k1"] == "no")))


def report(arms):
    say("\n" + "-" * 100)
    say("PER ARM  (W-full, J 10 to 5000; K2 = one-sided 95% t lower bound above -1; f = N0 null rate)")
    say("-" * 100)
    say("  {:<10} {:>3} {:<12} {:<5} {:<9} {:>3} {:>8} {:>8} {:<8} {:>6} {:>8} {:<4}".format(
        "objective", "d", "diffusion", "r", "tag", "n", "S", "L", "K2", "f", "p5", "K1"))
    for a in arms:
        say("  {:<10} {:>3} {:<12} {:<5} {:<9} {:>3} {:>8} {:>8} {:<8} {:6.4f} {:>8} {:<4}".format(
            a["obj"], a["d"], a["df"], a["r"], a["tag"], a["slopes"].size, f4(a["S"]), f4(a["L"]),
            "FLATTER" if a["flat"] else "lb<=-1", a["f"], f4(a["p5"]), a["k1"]))
    say("\n" + "-" * 100)
    say("HEADLINE  (H; classes: tail <= {} WELL ABOVE, > {} NOT ABOVE, else UNCLEAR)".format(WELL, NOTABOVE))
    say("-" * 100)
    for df in ("isotropic", "anisotropic"):
        fam = [a for a in arms if a["df"] == df]
        headline(fam, "{} all".format(df))
        headline([a for a in fam if a["tag"] == "beta_prod"], "{} beta_prod only".format(df))
    describe(arms)


# --------------------------------------------------------------------------
# main
# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--plan", required=True)
    ap.add_argument("--runs", action="append", default=[])
    ap.add_argument("--analysis", required=True)
    ap.add_argument("--log", required=True)
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    a.runs = [f for x in a.runs for f in x.split(",") if f]
    t0 = time.time()

    say("=" * 100)
    say("CBO-GAP r4count -- the Result 4 replacement count (ONSET-R phase 1; description + K2; writes nothing)")
    say("=" * 100)
    say("  r4count sha256 {}".format(file_sha(os.path.abspath(__file__))))
    say("  c5_analysis sha256 {}  (tq only)".format(file_sha(os.path.join(HERE, "c5_analysis.py"))))
    say("  python {}   numpy {}   platform {}   workers {}".format(
        platform.python_version(), np.__version__, platform.platform(), a.workers))
    say("  row {}  baseline r {}  window W-full  R_NULL {}  null seed: boot key + ({}, diffusion index)".format(
        ROW, ", ".join(str(r) for r in BASE_RS), R_NULL, KIND_NULL))
    say("  K2: L = S - t(0.95, n-1) se > -1; H classes tail <= {} / > {}".format(WELL, NOTABOVE))
    say("  plan {}".format(a.plan))
    say("  analysis {}".format(a.analysis))
    say("  log {}".format(a.log))
    for f in a.runs:
        say("  run  {}".format(f))

    say("\nG0  pins")
    rels, plan_sha_log, split_log, want = g0(a.analysis, a.log, a.plan, a.runs)
    say("  G0 PASS  analysis manifest, log, four script hashes, plan and ten ONSET-R folders as the log names them")

    say("\nG1  plan and run folders")
    pparams, cells, plan_sha = rerun.load_plan(a.plan)
    if plan_sha != plan_sha_log:
        stop(2, "G1: plan csv sha256 {} differs from the log's {}".format(plan_sha, plan_sha_log))
    oc = [c for c in cells if c["row"] == ROW]
    if any(c["owner"] != ROW or c["beta"] is None for c in oc):
        stop(2, "G1: an ONSET-R cell is not owned by ONSET-R or has no beta")
    expected = {}
    for c in oc:
        for df in c["diffs"]:
            for rep in range(c["M"]):
                expected[RA.task_tid(c, df, rep)] = (c, df)
    real = RA.load_runs(a.runs, expected)
    base = [c for c in oc if c["r"] in BASE_RS]
    if len(base) != 15 * NBASE:
        stop(2, "G1: {} baseline cells, expected {}".format(len(base), 15 * NBASE))
    for c in base:
        if c["M"] != 48 or sorted(c["diffs"]) != ["anisotropic", "isotropic"]:
            stop(2, "G1: {}: M {} diffs {}".format(rl.cell_label(c), c["M"], c["diffs"]))
        for df in c["diffs"]:
            for rep in range(c["M"]):
                if RA.task_tid(c, df, rep) not in real:
                    stop(2, "G1: {} {} rep {} not present".format(rl.cell_label(c), df, rep))
    say("  G1 PASS  plan sha256 {}; {} baseline cells, 48 realizations of each arm present".format(plan_sha, len(base)))

    jobs = []
    for c in base:
        Js = list(RA.window(c, "full"))
        E = dict((df, dict((rep, real[RA.task_tid(c, df, rep)]["E"]) for rep in range(c["M"]))) for df in c["diffs"])
        keys = dict((rep, rl.key_str(rl.traj_key(c, c["owner"], rep))) for rep in range(c["M"]))
        jobs.append({"id": rl.cell_label(c), "bkey": rl.boot_key(c, c["owner"]), "Js": Js, "diffs": c["diffs"],
                     "reps": list(range(c["M"])), "E": E, "keys": keys, "curv": False})
    pool = multiprocessing.Pool(processes=a.workers)
    try:
        res = dict((o["id"], o) for o in pool.imap_unordered(RA.cw_task, jobs, chunksize=1))
    finally:
        pool.close()
        pool.join()

    say("\nG2  recomputed arms against analysis_cells.csv (exact)")
    stored = read_cells(a.analysis, rels)
    adq = read_adequacy(a.analysis, rels)
    t95 = C5.tqc(T_P, 47.0)
    arms = []
    tagcount = {"beta_prod": 0, "beta_adq": 0}
    for c in base:
        lab = rl.cell_label(c)
        o = res[lab]
        tag = adequacy_tag(c, adq)
        tagcount[tag] += 1
        for di, df in enumerate(c["diffs"]):
            s = o["diffs"][df]
            k = (lab, df)
            if k not in stored:
                stop(3, "G2: {} {} absent from analysis_cells.csv".format(lab, df))
            r = stored[k]
            mstr = "{} of {}".format(len(o["kept"]), c["M"])
            ver = "yes" if s["q"]["p95"] <= -1.0 else "no"
            pairs = [("S_slope", s["S"]), ("lo95", s["q"]["lo"]), ("hi95", s["q"]["hi"]),
                     ("one_sided_upper95", s["q"]["p95"])]
            for name, v in pairs:
                if float(r[name]) != v:
                    stop(3, "G2: {} {} {}: recomputed {!r}, stored {}".format(lab, df, name, v, r[name]))
            if r["M"] != mstr or mstr != "48 of 48":
                stop(3, "G2: {} {} M: recomputed {}, stored {}".format(lab, df, mstr, r["M"]))
            if r["upper_bound_le_minus1"] != ver:
                stop(3, "G2: {} {} verdict: recomputed {}, stored {}".format(lab, df, ver, r["upper_bound_le_minus1"]))
            arms.append({"obj": c["obj"], "d": c["d"], "r": c["r"], "df": df, "tag": tag,
                         "slopes": np.asarray(s["slopes"], dtype=float), "S": s["S"], "p5": s["q"]["p5"],
                         "k1": ver, "seed": [int(x) for x in rl.boot_key(c, c["owner"])] + [KIND_NULL, di]})
    if len(arms) != 120:
        stop(3, "G2: {} arms, expected 120".format(len(arms)))
    say("  G2 PASS  120 arms: S-slope, lo95, hi95, one-sided upper bound, M and verdict equal the committed values")

    say("\nG3  adequacy tags")
    ncell = dict((k, v // NBASE) for k, v in tagcount.items())
    say("  baseline cells per tag: beta_prod {}  beta_adq {}  (per r: {} and {} of 15)".format(
        tagcount["beta_prod"], tagcount["beta_adq"], ncell["beta_prod"], ncell["beta_adq"]))
    say("  the log's ONSET-R split: beta_prod {}  beta_adq (C1 found no sufficient level) {}".format(
        split_log["beta_prod"], split_log["beta_adq"]))
    if ncell["beta_prod"] != split_log["beta_prod"] or ncell["beta_adq"] != split_log["beta_adq"]:
        stop(2, "G3: the per-r tag counts differ from the log's split")
    for tg in ("beta_adq",):
        names = sorted(set((x["obj"], x["d"]) for x in arms if x["tag"] == tg))
        say("  {} betas: {}".format(tg, ", ".join("{} d {}".format(o_, d_) for o_, d_ in names)))
    say("  G3 PASS")

    say("\n  t(0.95, 47) = {:.6f}  (c5_analysis.tqc)".format(t95))
    arms.sort(key=lambda x: (OBJ_ORDER.index(x["obj"]), x["d"], x["df"] != "isotropic", x["r"]))
    evaluate(arms, t95)
    report(arms)

    say("\n  wall {:.1f} s   peak RSS (main process) {:.1f} MB".format(
        time.time() - t0, resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024.0))
    say("  wrote nothing")


if __name__ == "__main__":
    main()
