"""
table7means.py  --  CBO-GAP round 2: Table 7's per-cell objective means
(the regime map, manuscript/sn-article.tex 507 to 538) for BOTH round-2
calibrations, RMAP and RMAP-CAL (ledger N47, TABLE 7 OBJECTIVE MEANS;
logs/figure-coverage-20261206.log section 6)

WHAT THIS DOES, IN PLAIN LANGUAGE
---------------------------------
Table 7 shows, per (diffusion, d, tau_0, r), the fitted slope averaged over
the three objectives. logs/figure-coverage-20261206.log section 6 found
that no round-2 log prints that average: logs/rerun-analysis21-20261030-
1446.log (below "A") prints only the per-objective S-slopes. This script
forms the average for the two round-2 rows that cover Table 7's grid:
  RMAP      probe calibration ("regimemap probe (regimemap.py 337-344)")
  RMAP-CAL  calprec2 calibration ("calprec2_beta.csv")
(scripts/rerunlib.py 187 to 209). It does not choose between them: both
are printed in full, side by side, with the same estimator. It evolves no
trajectory and writes no file: everything is printed (CLAUDE.md rule 3;
the console log is the record). It writes no manuscript text.

WHAT IS IMPORTED (CLAUDE.md rule 4)
  rerun_analysis (scripts/): load_runs, phase1, Ctx, window, has_ge,
  task_tid, pct, fmt, na_flag, B; through it rerun.load_plan,
  rerun.check_p1 and the archived regimemap.fit_slope
  (rerun_analysis.fit_slope = cp.MODS["regimemap"].fit_slope) that
  produces every per-realization slope. Nothing is retyped. The
  per-objective S-slopes, their kept realizations and their kind-71
  resamples are exactly the objects A printed from (identity check I1).

THE ESTIMATOR (fixed before first execution)
  For one cell c = (row, diffusion, d, tau_0, r) and window w:
    step 1  per realization i of objective o: s_{o,i} = regimemap.fit_slope
            on window w of that realization's coupled-error curve
            (rerun_analysis ITEM 0).
    step 2  per objective: S_o = mean of s_{o,i} over the n_o kept
            realizations (rerun_analysis.cw_task: a realization is kept
            only if its slope is finite in both diffusion arms).
    step 3  objective mean (PRIMARY): G = (S_ackley + S_rastrigin +
            S_sphere) / 3, unweighted. Order: realizations within an
            objective first, then objectives.
  Interval (description, no verdict): two-sided 95% percentile of the B =
  10000 resampled G, each the unweighted mean over objectives of that
  objective's resampled S_o (rerun_analysis.Ctx.S, streams
  default_rng(SeedSequence(boot key, kind 71)), the streams A used).
  SECONDARY column, round 1's order: P = mean of all kept s_{o,i} of the
  three objectives pooled (sum over o and i, divided by n_a + n_r + n_s).
  Worked example (equal counts): S_o = -1.00, -0.90, -0.80 from 12 each:
  G = -0.9000, P = -0.9000. (Unequal counts, illustrative): 12 slopes of
  -1.00, 6 of -0.50, 12 of -0.80: G = (-1.00 - 0.50 - 0.80) / 3 = -0.7667,
  P = (-12.0 - 3.0 - 9.6) / 30 = -0.8200.
  Windows: W-full (every J of J10 up to J_inf/10 = 5000, the primary
  window of A) for all 120 cells of each row; W-ge (J x tau_0 >= 1;
  sensitivity, as A) only for the 60 cells with tau_0 0.03 or 0.01, where
  it is shorter than W-full (rerun_analysis.has_ge).

ROUND 1, QUOTED (printed verbatim at run time from the archive, after its
sha256 matches the pinned zenodo-v1.sha256 entry; lines 39 and 48 of
zenodo-v1.sha256)
  zenodo-v1/partm.py 104 to 108 (grid), 113 to 131 (load: the slope column
  read as float), 160 to 163 (have: cell -> list of realization rows), 387
  to 410 (latex: the Table 7 body; 404 to 407 form each entry), 414 to 416
  and 426 to 433 (main: the file read, have built, latex called).
  zenodo-v1/regimemap.py 191 to 196 (fit_slope), 300 and 303 (J grid and
  J_list), 334 to 344 (seed counter, getbeta), 362 to 377 (one task per
  realization, seed s incremented), 389 to 396 (each slope written with
  "{:.6f}").
  Round 1's entry, as those lines form it: v = every realization slope of
  the three objectives in the cell, concatenated (partm.py 404 to 406);
  entry = np.mean(v) (407). That is P above, on round 1's realizations.

DECISION RULE V (the relation statement; fixed before first execution)
  V is judged per (row, window) from the code and from counts this run
  measures; it is a statement about the estimator, not a test.
  (a) per-realization slope: SAME FUNCTION iff the window's J list equals
      round 1's J_list, parsed at run time from zenodo-v1/regimemap.py
      300 and 303 ([J for J in Jgrid if J <= Jinf // 10]), in every cell,
      and the slope function is the archived regimemap.fit_slope (by
      import; module hash checked by rerun.check_p1). Otherwise DIFFERENT
      FUNCTIONS (different J window).
  (b) cell entry: G equals P as a function iff n_ackley = n_rastrigin =
      n_sphere in the cell (then both are sum / (3 n)). SAME FUNCTION iff
      that holds in every cell of the (row, window); otherwise DIFFERENT
      FUNCTIONS (different weights) in the cells listed.
  (c) inputs: DIFFERENT, from the code, for every row: round 1's
      realizations are seeded by the counter s = args.seed + k
      (regimemap.py 334, 375 to 377); round 2's by
      SeedSequence(rerunlib.traj_key), kind 81 (scripts/rerun.py 28 to 30,
      38 to 39). Different seeds give different realizations. Round 1's
      entry also reads slopes rounded to 6 decimals (regimemap.py 396,
      partm.py 129); round 2 uses unrounded slopes. RMAP-CAL's beta comes
      from calprec2_beta.csv, round 1's from getbeta (regimemap.py 337 to
      344).
  Printed line per (row, window):
    "SAME FUNCTION OF DIFFERENT INPUTS" iff (a) and (b) are SAME;
    "DIFFERENT FUNCTIONS (...)" naming which of (a), (b) differs, else.
  "SAME FUNCTION OF THE SAME INPUTS" cannot be printed: (c) is DIFFERENT
  by construction. "NOT DETERMINABLE FROM THE CODE" is printed only if a
  quoted file fails its sha256 (then the run stops, exit 2, before any
  statement).
  Worked examples: W-full, every cell 12/12/12, J list [10, ..., 5000]
  equal to round 1's: SAME FUNCTION OF DIFFERENT INPUTS. W-ge at tau_0
  0.01: J list [160, ..., 5000] differs from round 1's: DIFFERENT
  FUNCTIONS (J window). W-full with one cell 12/11/12: DIFFERENT
  FUNCTIONS (weights differ in 1 cell).
  NULL RATE: not applicable; V is deterministic and makes no inferential
  claim.

IDENTITY CHECKS (reproduction, not inference)
  I1  every per-objective S_o, formatted as A formats it (sign, 4
      decimals), and its "M n of 12", equal the string on A's Phase 1 line
      for that (row, objective, d, tau_0, r, diffusion, window). A's
      lines: RMAP 2679 to 3038, RMAP-CAL 9839 to 10198 (720 lines; the
      reader requires exactly 360 per row: 240 W-full, 120 W-ge).
      Worked example: S_o = -1.05651328 prints "-1.0565"; A line 2679 says
      "S -1.0565": pass. "-1.0566": FAIL.
  I2  where n_o is equal across objectives, |G - P| <= 1e-12 (floating
      rounding only).
  A failure is printed with both values, nothing is adjusted, every block
  still prints, and the run exits 9.
  NULL RATE: deterministic; 0 under correct inputs (the same code on the
  same realizations and streams as A).

PARALLEL FORM (CLAUDE.md rule 5)
  Per-cell S-slopes and resamples: rerun_analysis.phase1, a Pool over
  cell-window computations (--workers). Objective means: a second Pool,
  one task per (row, window, diffusion, d, tau_0, r), results in task
  order (pool.map), so nothing depends on the worker count (selftest T4
  checks pool against serial, bitwise). Per-worker peak RSS of the second
  pool is printed. No trajectory is evolved.

CHECKS BEFORE ANY STATISTIC (exit 2 with a named message)
  rerunlib.GRID["RMAP"] and GRID["RMAP-CAL"] equal the grid below; B is
  10000; A's sha256 equals A_SHA256; the quoted archive files' sha256 equal
  their zenodo-v1.sha256 entries; rerun.check_p1; the plan's rerunlib and
  costprobe2 hashes equal the current files'; rerun_analysis.load_runs
  (sha256.txt of each folder, plan match per realization). Every RMAP and
  RMAP-CAL realization present (2880 each), else exit 7.

SELFTEST (--selftest; reads no project data, synthetic values only)
  T1 equal counts: G and P of the worked example, and of random fixtures
     (seed SeedSequence((20261206, 110, k))), agree within 1e-12.
  T2 unequal counts: the worked example gives G -0.7667, P -0.8200, and
     the cell is reported as "weights differ".
  T3 A reader on synthetic lines in A's format (both rows, truncated
     labels, W-full and W-ge) returns the written values; a block with
     one line missing is refused.
  T4 pool against serial on a fixture of 40 cells: bitwise equal.
  T5 rule V on its three worked examples.
  T6 quote reader: a synthetic file with a wrong sha256 is refused.
  Kind 110 is used by no other script (grep of scripts/, 2026-12-06:
  101 to 109 taken). The selftest exits 0 iff every T passes, else 1.

HOW TO RUN (laptop, from the repository root)
  .venv/bin/python scripts/table7means.py --selftest --workers 2
  .venv/bin/python scripts/table7means.py --workers 2 \\
      --plan-from runs/rerun-plan-20261028-212945 --runs <six folders>
Exit codes: 0 done; 1 selftest failed; 2 input or setup error; 7 a row
incomplete; 9 an identity check (I1 or I2) failed.
NumPy only; no SciPy, no pandas. Python 3.8 to 3.11 syntax. Writes nothing.
"""

import os

THREAD_VARS = ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
               "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS")
for _v in THREAD_VARS:
    os.environ[_v] = "1"

import argparse                                                 # noqa: E402
import hashlib                                                  # noqa: E402
import multiprocessing                                          # noqa: E402
import platform                                                 # noqa: E402
import re                                                       # noqa: E402
import resource                                                 # noqa: E402
import sys                                                      # noqa: E402
import tempfile                                                 # noqa: E402
import time                                                     # noqa: E402

import numpy as np                                              # noqa: E402

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

import rerun_analysis as ra                                     # noqa: E402

rl = ra.rl
B = ra.B

ROWS = ["RMAP", "RMAP-CAL"]
DIFFS = ["isotropic", "anisotropic"]
OBJS = ["ackley", "rastrigin", "sphere"]
DIMS = [10, 40]
TAUS = [0.5, 0.1, 0.03, 0.01]
RS = [0.5, 1.0, 1.5, 2.0, 3.0]
M1 = 12
WINDOWS = [("full", "W-full"), ("ge", "W-ge")]
ENTROPY = 20261206
KIND_FIXTURE = 110
I2_TOL = 1e-12

A_PATH = os.path.join("logs", "rerun-analysis21-20261030-1446.log")
A_SHA256 = "dbe63057d5a6baa39e2c55f05e7eafe18bbdb1f8b3073de29203a2d48f7e811a"
A_RE = re.compile(r"^  (RMAP|RMAP-CAL)\s+(RMAP|RMAP-CAL)\|regimemap\|(ackley|rastrigin|sphere)\|d(\d+)\|centred\|"
                  r"tau=([0-9.]+)\|r=([0-9.]+)(?:\|\S*)?\s+(isotropic|anisotropic)\s+(W-full|W-ge)\s+"
                  r"M (\d+) of (\d+) S ([+-]\d+\.\d{4}|nan) ")
A_PER_ROW = 360

# zenodo-v1.sha256 39 (partm.py) and 48 (regimemap.py)
QUOTES = [
    ("partm.py", "1306f97a4e8718c5d49be1f51e1872046e9db0dd8320265f4d474ad1959ba53a",
     [(104, 108), (113, 131), (160, 163), (387, 410), (414, 416), (426, 433)]),
    ("regimemap.py", "eb1d704f5cf150a06b82d8eefc672fd62fb3f05aacdc3704a092118da92f14c8",
     [(191, 196), (300, 300), (303, 303), (334, 344), (362, 377), (389, 396)]),
]
JGRID_RE = re.compile(r"^\s+Jinf, Jgrid = (\d+), (\[[0-9, ]+\])\s*$")
JLIST_LINE = "    J_list = [J for J in Jgrid if J <= Jinf // 10]"


def say(s=""):
    print(s)
    sys.stdout.flush()


def hdr(s):
    say("")
    say("-" * 100)
    say(s)
    say("-" * 100)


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


def f4(x):
    return ra.fmt(x, 4)


# --------------------------------------------------------------------------
# round 1, quoted
# --------------------------------------------------------------------------

def read_quotes(arch, quotes):
    """Returns {file: {line number: text}} after each file's sha256 matches.
    A mismatch is 'NOT DETERMINABLE FROM THE CODE' for this run: exit 2."""
    out = {}
    for name, sha, ranges in quotes:
        path = os.path.join(arch, name)
        if not os.path.isfile(path):
            die("quote: missing {}".format(path))
        got = sha_file(path)
        if got != sha:
            die("quote: {} sha256 {} differs from the pinned {}; the relation is NOT DETERMINABLE "
                "FROM THE CODE in this run".format(path, got, sha))
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        out[name] = {}
        for a, b in ranges:
            for n in range(a, b + 1):
                out[name][n] = lines[n - 1].rstrip("\r")
    return out


def round1_jlist(q):
    """Round 1's J_list from regimemap.py 300 and 303, as text."""
    m = JGRID_RE.match(q["regimemap.py"][300])
    if not m:
        die("quote: regimemap.py 300 does not read 'Jinf, Jgrid = <int>, [<ints>]'")
    if q["regimemap.py"][303] != JLIST_LINE:
        die("quote: regimemap.py 303 is not {!r}".format(JLIST_LINE))
    jinf = int(m.group(1))
    grid = [int(x) for x in m.group(2).strip("[]").split(",")]
    return [J for J in grid if J <= jinf // 10]


def print_quotes(arch, q):
    hdr("ROUND 1  the lines where Table 7's entries were formed (verbatim; sha256 verified)")
    for name, sha, ranges in QUOTES:
        say("  {}  sha256 {}  (zenodo-v1.sha256 entry)".format(os.path.join("zenodo-v1", name), sha))
        for a, b in ranges:
            for n in range(a, b + 1):
                say("  zenodo-v1/{} {}: {}".format(name, n, q[name][n]))
            say("")


# --------------------------------------------------------------------------
# A, the round-2 analysis log
# --------------------------------------------------------------------------

def read_a_lines(lines):
    """{(row, obj, d, tau, r, diff, wlabel): (S string, n kept, M, line no)}.
    Requires exactly A_PER_ROW lines per row."""
    out = {}
    per = dict((r, 0) for r in ROWS)
    for ln, s in enumerate(lines, start=1):
        m = A_RE.match(s)
        if not m:
            continue
        row, lab, obj, d, tau, r, df, wl, n, M, S = m.groups()
        if row != lab:
            die("A: line {}: row {} with label {}".format(ln, row, lab))
        k = (row, obj, int(d), float(tau), float(r), df, wl)
        if k in out:
            die("A: line {}: {} already read at line {}".format(ln, k, out[k][3]))
        out[k] = (S, int(n), int(M), ln)
        per[row] += 1
    for row in ROWS:
        if per[row] != A_PER_ROW:
            die("A: {} Phase 1 lines for {}, expected {}".format(per[row], row, A_PER_ROW))
    return out


def read_a(path):
    if not os.path.isfile(path):
        die("A: missing {}".format(path))
    got = sha_file(path)
    if got != A_SHA256:
        die("A: {} sha256 {} differs from the pinned {}".format(path, got, A_SHA256))
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    return read_a_lines(lines)


# --------------------------------------------------------------------------
# the estimator (pure; runs in the pool)
# --------------------------------------------------------------------------

def cell_task(a):
    """a: (key, [slopes_o (n_o,) for o in OBJS], [vec_o (B,) for o in OBJS]).
    Returns key, S_o, n_o, G, P, interval of G, worker peak RSS."""
    key, slopes, vecs = a
    S = [float(np.mean(s)) if len(s) else float("nan") for s in slopes]
    n = [int(len(s)) for s in slopes]
    G = float(sum(S) / 3.0)
    allv = np.concatenate([np.asarray(s, dtype=float) for s in slopes])
    P = float(np.mean(allv)) if allv.size else float("nan")
    Gv = (vecs[0] + vecs[1] + vecs[2]) / 3.0
    q = ra.pct(Gv)
    return {"key": key, "S": S, "n": n, "G": G, "P": P, "q": q, "rss": rss_mb()}


def run_cells(pool, tasks, serial=False):
    if serial:
        return [cell_task(t) for t in tasks]
    return pool.map(cell_task, tasks, chunksize=4)


def rule_v(jl_same, n_unequal_cells):
    """Rule V for one (row, window): jl_same bool (every cell's J list equals
    round 1's), n_unequal_cells int (cells whose n_o differ)."""
    why = []
    if not jl_same:
        why.append("J window")
    if n_unequal_cells:
        why.append("weights differ in {} cell{}".format(n_unequal_cells, "" if n_unequal_cells == 1 else "s"))
    if not why:
        return "SAME FUNCTION OF DIFFERENT INPUTS"
    return "DIFFERENT FUNCTIONS ({})".format("; ".join(why))


# --------------------------------------------------------------------------
# round-2 inputs through rerun_analysis's own readers
# --------------------------------------------------------------------------

def check_grid():
    for row in ROWS:
        g = rl.GRID[row]
        ok = (list(g["diffs"]) == DIFFS and list(g["objs"]) == OBJS and list(g["dims"]) == DIMS and
              [float(x) for x in g["taus"]] == TAUS and [float(x) for x in g["rs"]] == RS and int(g["M"]) == M1)
        if not ok:
            die("rerunlib.GRID[{!r}] {} differs from this script's grid".format(row, g))


def rerun_inputs(plan, runs, workers):
    if not ra.rerun.check_p1():
        die("rerun.check_p1 failed (archive identity)")
    pparams, cells, plan_sha = ra.rerun.load_plan(plan)
    hs = ra.rerun.script_hashes()
    for k in ("rerunlib_sha256", "costprobe2_sha256"):
        if pparams.get(k) != hs[k]:
            die("plan built with a different {} ({} vs {})".format(k, pparams.get(k), hs[k]))
    say("  plan {}  rerun_plan.csv sha256 {}".format(plan, plan_sha))
    expected = {}
    for c in cells:
        if c["beta"] is None or c["row"] != c["owner"]:
            continue
        for df in c["diffs"]:
            for rep in range(c["M"]):
                expected[ra.task_tid(c, df, rep)] = (c, df)
    hdr("A0  reading run folders (rerun_analysis.load_runs)")
    real = ra.load_runs(runs, expected)
    by_row = {}
    for c in cells:
        by_row.setdefault(c["row"], []).append(c)
    for row in ROWS:
        rc = by_row.get(row, [])
        need = [(c, df, rep) for c in rc for df in c["diffs"] for rep in range(c["M"])]
        have = sum(1 for (c, df, rep) in need if ra.task_tid(c, df, rep) in real)
        pending = any(c["beta"] is None for c in rc)
        say("  {:<9} cells {}  realizations {}  present {}{}".format(row, len(rc), len(need), have,
                                                                    "  beta pending" if pending else ""))
        if pending or have != len(need) or len(need) != 2880:
            die("{} incomplete; nothing computed".format(row), 7)
    hdr("PHASE 1  per-objective S-slopes and kind-71 resamples (rerun_analysis.phase1, Pool over cells)")
    results = {}
    ra.phase1(list(ROWS), by_row, real, workers, results)
    ctx = ra.Ctx(dict((row, by_row[row]) for row in ROWS), results, real)
    return ctx


def build_tasks(ctx):
    """Tasks in a fixed order, and per task the cells and J list."""
    tasks, meta = [], []
    for row in ROWS:
        for w, wl in WINDOWS:
            for di, df in enumerate(DIFFS):
                for d in DIMS:
                    for t in TAUS:
                        for r in RS:
                            cs = [ctx.cell(row, obj=o, d=d, tau=t, r=r) for o in OBJS]
                            if w == "ge" and not any(ra.has_ge(c) for c in cs):
                                continue
                            jls = [list(ra.window(c, w)) for c in cs]
                            slopes, vecs = [], []
                            for c in cs:
                                Js = tuple(ra.window(c, w))
                                res = ctx.res[(rl.key_str(rl.boot_key(c, c["owner"])), Js)]
                                dd = res["diffs"][df]
                                slopes.append(np.array(dd["slopes"]) if "slopes" in dd else np.array([]))
                                vecs.append(ctx.S(c, df, w)[1])
                            key = (row, wl, df, d, t, r)
                            tasks.append((key, slopes, vecs))
                            meta.append({"key": key, "cells": cs, "jls": jls})
    return tasks, meta


# --------------------------------------------------------------------------
# printing
# --------------------------------------------------------------------------

def print_row(row, wl, res_by_key, A, r1jl, metas):
    hdr("{}  {}  objective mean G per cell (Table 7 layout; mean over ackley, rastrigin, sphere)".format(row, wl))
    say("  {:<16} {:>6} | {}".format("panel", "tau_0", " | ".join("r={:<4} G      ".format(r) for r in RS)))
    for df in DIFFS:
        for d in DIMS:
            lab = "{}, d={}".format("iso" if df == "isotropic" else "aniso", d)
            for t in TAUS:
                vals = []
                for r in RS:
                    k = (row, wl, df, d, t, r)
                    vals.append("{:<14}".format(f4(res_by_key[k]["G"]) if k in res_by_key else "(= W-full)"))
                say("  {:<16} {:>6} | {}".format(lab, "{:.2f}".format(t), " | ".join(vals)))
            say("")
    hdr("{}  {}  per cell: S per objective (n kept), G, P (round 1's order), G - P, 95% interval of G, "
        "A lines, I1".format(row, wl))
    i1 = 0
    i2 = 0
    unequal = []
    jl_same = True
    for m in metas:
        k = m["key"]
        if k[0] != row or k[1] != wl:
            continue
        x = res_by_key[k]
        _, _, df, d, t, r = k
        if any(jl != r1jl for jl in m["jls"]):
            jl_same = False
        marks = []
        lines = []
        for oi, o in enumerate(OBJS):
            ak = (row, o, d, t, r, df, wl)
            if ak not in A:
                marks.append("{} no A line".format(o))
                i1 += 1
                continue
            S_txt, n_txt, M_txt, ln = A[ak]
            lines.append(str(ln))
            if S_txt != f4(x["S"][oi]) or n_txt != x["n"][oi] or M_txt != M1:
                marks.append("{} A {} M {} of {} vs {} M {} of {}".format(o, S_txt, n_txt, M_txt, f4(x["S"][oi]),
                                                                       x["n"][oi], M1))
                i1 += 1
        eq = len(set(x["n"])) == 1
        if not eq:
            unequal.append(k)
        elif not abs(x["G"] - x["P"]) <= I2_TOL:
            marks.append("I2 FAIL |G-P| {:.3e}".format(abs(x["G"] - x["P"])))
            i2 += 1
        na = ra.na_flag(m["cells"])
        say("  {:<11} d={:<2} tau0={:<4} r={:<3} S {} {} {} (n {}/{}/{}) G {} P {} G-P {:+.2e} [{}, {}] nf {} "
            "A {} I1 {}{}{}".format(df, d, t, r, f4(x["S"][0]), f4(x["S"][1]), f4(x["S"][2]),
                                   x["n"][0], x["n"][1], x["n"][2], f4(x["G"]), f4(x["P"]), x["G"] - x["P"],
                                   f4(x["q"]["lo"]), f4(x["q"]["hi"]), x["q"]["nf"], ",".join(lines),
                                   "FAIL" if [z for z in marks if not z.startswith("I2")] else "pass",
                                   ("  " + "; ".join(marks)) if marks else "",
                                   ("  [not adequate: " + na + "]") if na else ""))
    return i1, i2, unequal, jl_same


# --------------------------------------------------------------------------
# selftest
# --------------------------------------------------------------------------

def selftest(pool):
    ok = True
    hdr("SELFTEST  synthetic values only; no project data read")
    # T1
    t1 = True
    z = cell_task(("t", [np.full(12, -1.0), np.full(12, -0.9), np.full(12, -0.8)], [np.zeros(4)] * 3))
    t1 = t1 and abs(z["G"] + 0.9) < 1e-12 and abs(z["P"] + 0.9) < 1e-12
    for k in range(50):
        rng = np.random.default_rng(np.random.SeedSequence((ENTROPY, KIND_FIXTURE, 1, k)))
        sl = [rng.normal(-1.0, 0.1, 12) for _ in OBJS]
        z = cell_task(("t", sl, [rng.normal(size=B) for _ in OBJS]))
        t1 = t1 and abs(z["G"] - z["P"]) <= I2_TOL
    say("  T1 equal counts, G = P within {}: {}".format(I2_TOL, "PASS" if t1 else "FAIL"))
    ok = ok and t1
    # T2
    z = cell_task(("t", [np.full(12, -1.0), np.full(6, -0.5), np.full(12, -0.8)], [np.zeros(4)] * 3))
    t2 = f4(z["G"]) == "-0.7667" and f4(z["P"]) == "-0.8200" and len(set(z["n"])) > 1
    say("  T2 unequal counts: G {} (expect -0.7667) P {} (expect -0.8200), weights differ {}: {}".format(
        f4(z["G"]), f4(z["P"]), len(set(z["n"])) > 1, "PASS" if t2 else "FAIL"))
    ok = ok and t2
    # T3
    syn = []
    want = {}
    ln = 0
    for row in ROWS:
        for o in OBJS:
            for d in DIMS:
                for t in TAUS:
                    for r in RS:
                        for df in DIFFS:
                            for wl in (["W-full", "W-ge"] if t < 0.1 else ["W-full"]):
                                s = -1.0 + 0.001 * len(syn)
                                lab = "{0}|regimemap|{1}|d{2}|centred|tau={3}|r={4}|Jinf50000|T1.0".format(
                                    row, o, d, t, r)[:57]
                                syn.append("  {:<9} {} {:<12} {:<6} M 12 of 12 S {} [-1.1, -0.9] ub95 -0.9".format(
                                    row, lab, df, wl, f4(s)))
                                ln = len(syn)
                                want[(row, o, d, t, r, df, wl)] = (f4(s), 12, 12, ln)
    try:
        got = read_a_lines(syn)
        t3a = got == want
    except SystemExit:
        t3a = False
    refused = False
    try:
        read_a_lines(syn[1:])
    except SystemExit:
        refused = True
    t3 = t3a and refused
    say("  T3 A reader: {} lines read back exactly {}; one line missing refused {}: {}".format(
        len(syn), t3a, refused, "PASS" if t3 else "FAIL"))
    ok = ok and t3
    # T4
    tasks = []
    for k in range(40):
        rng = np.random.default_rng(np.random.SeedSequence((ENTROPY, KIND_FIXTURE, 4, k)))
        tasks.append((("t", k), [rng.normal(-1.0, 0.1, 12) for _ in OBJS], [rng.normal(-1.0, 0.03, B) for _ in OBJS]))
    a = run_cells(pool, tasks)
    b = run_cells(pool, tasks, serial=True)
    t4 = all(x["key"] == y["key"] and x["S"] == y["S"] and x["G"] == y["G"] and x["P"] == y["P"] and
             x["q"] == y["q"] for x, y in zip(a, b)) and len(a) == len(b) == 40
    say("  T4 pool against serial, 40 fixture cells, bitwise: {}".format("PASS" if t4 else "FAIL"))
    ok = ok and t4
    # T5
    e1 = rule_v(True, 0) == "SAME FUNCTION OF DIFFERENT INPUTS"
    e2 = rule_v(False, 0) == "DIFFERENT FUNCTIONS (J window)"
    e3 = rule_v(True, 1) == "DIFFERENT FUNCTIONS (weights differ in 1 cell)"
    t5 = e1 and e2 and e3
    say("  T5 rule V worked examples: {} / {} / {}: {}".format(e1, e2, e3, "PASS" if t5 else "FAIL"))
    ok = ok and t5
    # T6
    tmp = tempfile.mkdtemp(prefix="table7means-selftest-")
    try:
        with open(os.path.join(tmp, "q.py"), "x") as fh:
            fh.write("a\nb\nc\n")
        refused = False
        try:
            read_quotes(tmp, [("q.py", "0" * 64, [(1, 2)])])
        except SystemExit:
            refused = True
        good = read_quotes(tmp, [("q.py", sha_file(os.path.join(tmp, "q.py")), [(1, 2)])])
        t6 = refused and good == {"q.py": {1: "a", 2: "b"}}
    finally:
        os.remove(os.path.join(tmp, "q.py"))
        os.rmdir(tmp)
    say("  T6 quote reader: wrong sha256 refused {}; right sha256 reads lines: {}".format(
        refused, "PASS" if t6 else "FAIL"))
    ok = ok and t6
    return ok


# --------------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--plan-from", default=None)
    ap.add_argument("--runs", action="append", default=[])
    ap.add_argument("--archive", default=None, help="archive directory (default: costprobe2.ARCH)")
    ap.add_argument("--outdir", default=None, help="unused: this script writes nothing")
    a = ap.parse_args()
    a.runs = [f for x in a.runs for f in x.split(",") if f]
    arch = a.archive or rl.cp.ARCH
    t0 = time.time()

    say("=" * 100)
    say("CBO-GAP table7means -- Table 7 objective means, RMAP and RMAP-CAL (N47, TABLE 7 OBJECTIVE MEANS){}".format(
        "  SELFTEST" if a.selftest else ""))
    say("=" * 100)
    say("  table7means sha256 {}".format(sha_file(os.path.abspath(__file__))))
    say("  rerun_analysis sha256 {}".format(sha_file(os.path.join(HERE, "rerun_analysis.py"))))
    say("  python {}   numpy {}   platform {}   workers {}".format(
        platform.python_version(), np.__version__, platform.platform(), a.workers))
    say("  rows {} (both calibrations; none chosen)   grid: diffs {}  objs {}  d {}  tau_0 {}  r {}  reps {}".format(
        ROWS, DIFFS, OBJS, DIMS, TAUS, RS, M1))
    say("  ESTIMATOR (order): s_(o,i) = regimemap.fit_slope on the window, per realization; S_o = mean of s_(o,i)"
        " over the n_o kept realizations of objective o; G = (S_ackley + S_rastrigin + S_sphere) / 3, unweighted."
        " Realizations within objective first, then objectives. Secondary P = mean of all kept s_(o,i) pooled"
        " over the three objectives (round 1's order).")
    say("  interval of G: two-sided 95% percentile of B {} resampled G (unweighted mean over objectives of each"
        " objective's resampled S_o); description, no verdict".format(B))
    say("  windows: W-full all 120 cells per row (primary, as A); W-ge only where shorter (tau_0 0.03, 0.01)")
    say("  seeds: none drawn on project data; resample indices rerun_analysis.boot_idx,"
        " default_rng(SeedSequence(boot key, kind {})), the streams A used; selftest fixtures"
        " SeedSequence(({}, {}, block, k))".format(rl.KIND_BOOT, ENTROPY, KIND_FIXTURE))
    say("  identity: I1 S_o and n_o against A ({}, sha256 {}); I2 |G - P| <= {} where n_o are equal".format(
        A_PATH, A_SHA256[:16] + "...", I2_TOL))
    say("  archive {}   plan {}".format(arch, a.plan_from))
    for f in a.runs:
        say("  run  {}".format(f))
    say("  writes nothing; this console output is the record")
    if B != 10000:
        die("rerun_analysis.B is {}, expected 10000".format(B))
    check_grid()

    if a.selftest:
        pool = multiprocessing.Pool(processes=a.workers)
        try:
            ok = selftest(pool)
        finally:
            pool.close()
            pool.join()
        say("\n  wall {:.1f} s   peak RSS (main process) {:.1f} MB".format(time.time() - t0, rss_mb()))
        say("table7means selftest exit {}".format(0 if ok else 1))
        sys.exit(0 if ok else 1)

    if not a.plan_from or not a.runs:
        die("--plan-from and --runs are required")
    hdr("INPUTS")
    q = read_quotes(arch, QUOTES)
    r1jl = round1_jlist(q)
    say("  quoted files sha256 verified: {}".format(", ".join(n for n, _, _ in QUOTES)))
    say("  round 1 J_list (zenodo-v1/regimemap.py 300, 303): {}".format(r1jl))
    A = read_a(os.path.join(ROOT, A_PATH))
    lns = sorted(v[3] for v in A.values())
    say("  A {} sha256 verified; Phase 1 lines {} ({} per row), lines {} to {}".format(
        A_PATH, len(A), A_PER_ROW, lns[0], lns[-1]))
    ctx = rerun_inputs(a.plan_from, a.runs, a.workers)
    tasks, metas = build_tasks(ctx)
    hdr("OBJECTIVE MEANS  Pool over {} (row, window, diffusion, d, tau_0, r) tasks, {} workers".format(
        len(tasks), a.workers))
    pool = multiprocessing.Pool(processes=a.workers)
    try:
        res = run_cells(pool, tasks)
    finally:
        pool.close()
        pool.join()
    res_by_key = dict((x["key"], x) for x in res)
    print_quotes(arch, q)
    fails = 0
    verdicts = []
    for row in ROWS:
        for w, wl in WINDOWS:
            i1, i2, unequal, jl_same = print_row(row, wl, res_by_key, A, r1jl, metas)
            fails += i1 + i2
            verdicts.append((row, wl, jl_same, unequal, i1, i2))
    hdr("RELATION TO ROUND 1  (rule V; docstring)")
    say("  Round 1 formed each entry at zenodo-v1/partm.py 404 to 407: v = every realization slope of the three"
        " objectives concatenated, entry = np.mean(v); slopes from regimemap_M_real.csv (partm.py 416), each"
        " regimemap.fit_slope over J_list {} (regimemap.py 300, 303), written with '{{:.6f}}'"
        " (regimemap.py 396).".format(r1jl))
    say("  (c) inputs DIFFERENT for both rows by the code: round 1 seeds s = args.seed + k (regimemap.py 334,"
        " 375 to 377); round 2 SeedSequence(rerunlib.traj_key), kind 81; round 1 read slopes at 6 decimals;"
        " RMAP-CAL's beta from calprec2_beta.csv, round 1's from getbeta (regimemap.py 337 to 344).")
    for row, wl, jl_same, unequal, i1, i2 in verdicts:
        say("  {:<9} {:<6} (a) J list {}; (b) cells with unequal n_o: {}{}  ->  {}".format(
            row, wl, "same as round 1 in every cell" if jl_same else "differs from round 1",
            len(unequal), (" " + "; ".join("{} d={} tau0={} r={}".format(k[2], k[3], k[4], k[5]) for k in unequal))
            if unequal else "", rule_v(jl_same, len(unequal))))
    hdr("SUMMARY")
    say("  objective-mean tasks {}; per-worker peak RSS (objective-mean pool) max {:.1f} MB; main {:.1f} MB".format(
        len(res), max(x["rss"] for x in res), rss_mb()))
    for row, wl, jl_same, unequal, i1, i2 in verdicts:
        say("  {:<9} {:<6} I1 failures {}  I2 failures {}".format(row, wl, i1, i2))
    say("  identity failures total {}".format(fails))
    say("  no calibration chosen; no manuscript text written")
    say("  wall {:.1f} s".format(time.time() - t0))
    code = 9 if fails else 0
    say("table7means exit {}".format(code))
    sys.exit(code)


if __name__ == "__main__":
    main()
