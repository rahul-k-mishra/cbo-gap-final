"""
table10est.py  --  CBO-GAP round 2: Table 10's severity S(0.75, 3) in BOTH
averaging orders, round 2's and round 1's, on round-2 data, for BOTH ONSET
rows, ONSET and ONSET-CAL (ledger N47, TABLE 10 ESTIMATOR;
logs/calibration-choice-20261206.log section 3)

WHAT THIS DOES, IN PLAIN LANGUAGE
---------------------------------
Table 10 (manuscript/sn-article.tex 636 to 646; caption 637
"$S(0.75,3)=\\hat\\gamma(3)-\\hat\\gamma(0.75)$ at $\\tau_0=0.1$") shows, per
(diffusion, d), the change in fitted slope from r = 0.75 to r = 3.
logs/calibration-choice-20261206.log section 3 found that round 2's pooled
value and round 1's value are formed in different orders and that whether
they coincide cannot be read from the code. This script computes both
orders on the same round-2 realizations, so they can be compared, for
  ONSET      probe calibration ("regimemap probe (regimemap.py 337-344)")
  ONSET-CAL  calprec2 calibration ("calprec2_beta.csv")
(scripts/rerunlib.py 202, 207). It does not choose between the rows: both
are printed in full with the same estimators. It evolves no trajectory and
writes no file (CLAUDE.md rule 3; the console log is the record). It
writes no manuscript text. It mirrors scripts/table7means.py (N47, TABLE 7
OBJECTIVE MEANS) in structure, imports, identity checks and exit codes.

WHAT IS IMPORTED (CLAUDE.md rule 4)
  rerun_analysis (scripts/): load_runs, phase1, Ctx, window, has_ge,
  task_tid, pct, fmt, na_flag, B; through it rerun.load_plan,
  rerun.check_p1 and the archived regimemap.fit_slope that produces every
  per-realization slope. Nothing is retyped. The per-objective S-slopes,
  their kept realizations and their kind-71 resamples are exactly the
  objects A (logs/rerun-analysis21-20261030-1446.log) printed from.

DEFINITIONS (fixed before first execution)
  Cell c = (row, objective o, d, tau_0 0.1, r). Window: W-full only (the
  window of A's severity lines, scripts/rerun_analysis.py 1278 to 1279,
  ctx.S(..., "full")). At tau_0 0.1 W-ge equals W-full on J10
  (rerun_analysis.has_ge); the run prints the count of cells where it does
  not (expected 0; nothing changes if it is not 0, it is only reported).
  Kept set K(c): the realization indices rep in 0..11 that
  rerun_analysis.cw_task keeps for c (scripts/rerun_analysis.py 704 to
  713: a realization is kept only if its slope is finite in every
  diffusion arm of the cell; so K(c) is the same for both diffusions).
  s_{o,rep}(d, r) is the kept slope on W-full (rerun_analysis
  results[...]["diffs"][diffusion]["slopes"], aligned with "kept").
  The key set of a cell is {(o, rep) : rep in K(c)}, round 1's key
  (zenodo-v1/reboot.py 95, "(x["objective"], x["rep"])").

THE TWO ORDERS (both on round-2 data, per (row, diffusion, d))
  ORDER 2 (round 2, primary in A; scripts/rerun_analysis.py 1276 to 1281,
  951 to 956):
    S_o(r) = mean of s_{o,rep}(d, r) over rep in K(c(o, d, r)), each cell
             over its own kept set (no pairing across r or d);
    y_o    = S_o(3) - S_o(0.75);
    G      = (y_ackley + y_rastrigin + y_sphere) / 3, unweighted
             (rerun_analysis.family: float(np.mean(pts))).
  ORDER 1 (round 1, zenodo-v1/reboot.py 154 to 157):
    Kpair  = the (o, rep) keys present at BOTH r = 0.75 and r = 3 in EVERY
             d of round 1's d set (reboot.py 156: set.intersection over
             DIMS_D of set(A[d]) & set(Bc[d])), DIMS_D parsed at run time
             from zenodo-v1/reboot.py 68;
    R1     = -np.mean([s(d, 0.75)[k] - s(d, 3)[k] for k in sorted(Kpair)])
             (reboot.py 157, the same expression), one mean pooled over
             objectives.
  Both have the orientation slope(3) - slope(0.75) (reboot.py 157 negates
  A - Bc), so they are comparable sign for sign.
  Worked example 1 (full keys): every cell keeps 12; S_o(0.75) = -1.0 for
    each o; S_o(3) = -0.8, -0.9, -0.7, each realization equal to its mean.
    y = +0.2, +0.1, +0.3; G = +0.2000. Kpair = 36 keys, differences 0.2
    (12), 0.1 (12), 0.3 (12): R1 = 7.2 / 36 = +0.2000. Agree.
  Worked example 2 (one cell short): ackley at (d, r 3) keeps reps 0 to 5
    only, slope -0.7 each; ackley at r 0.75 keeps 12: reps 0 to 5 -1.0,
    reps 6 to 11 -0.8 (S = -0.9); rastrigin -1.0 at 0.75 and -0.9 at 3;
    sphere -1.0 and -0.7; all 12 kept. ORDER 2: y = (-0.7 + 0.9) = +0.2,
    +0.1, +0.3; G = +0.2000. ORDER 1: Kpair holds ackley reps 0 to 5
    (difference 0.3 each), rastrigin 12 (0.1), sphere 12 (0.3): R1 =
    (1.8 + 1.2 + 3.6) / 30 = +0.2200. Disagree by 0.02.
  In general the two are equal (to rounding) when Kpair is the full key
  set of every cell involved and the kept counts are equal across
  objectives; otherwise they may differ. This run measures, it does not
  assume.

EVALUABILITY OF ORDER 1 (fixed before first execution; no substitution)
  Round 1's requirement is that a key be present at both r values in ALL
  FIVE d of DIMS_D (reboot.py 68, 156). On round-2 data it is EVALUABLE
  for (row, diffusion) iff (1) every d of round 1's DIMS_D is in the
  round-2 row's d set (rerunlib.GRID[row]["dims"]), (2) r 0.75 and r 3.0
  are in its r set, and (3) every cell (o, d, r) for o in the three
  objectives, d in DIMS_D, r in {0.75, 3.0} exists in the plan for that
  row and has a Phase 1 result. If any fails, the run prints NOT
  EVALUABLE with the failing condition and prints no ORDER 1 value for
  that (row, diffusion): it does NOT intersect over fewer d or use
  per-d keys instead. If evaluable and Kpair is empty, R1 is printed
  "nan (Kpair empty)" and the cell is counted as NOT COMPARABLE, not as
  agreeing or disagreeing.
  Worked example: round-2 d set [5, 10, 20, 40, 80], DIMS_D [5, 10, 20, 40,
  80], r set contains 0.75 and 3.0, all 30 cells present: EVALUABLE. With
  d set [10, 40] (RMAP's): NOT EVALUABLE (d 5, 20, 80 absent).

DISAGREEMENT COUNT (fixed before first execution)
  Per row: the number of (diffusion, d) cells, of 10, where |G - R1| >
  1e-12 (DISAGREE_TOL), the cells listed. 1e-12 is floating rounding only:
  the worked example 1 gives |G - R1| of order 1e-16. This is a count, not
  a test; no inferential claim is made. NULL RATE: not applicable
  (deterministic).
  RELATION line per row (a statement about the estimators, not a test):
    (a) J window: each cell's W-full J list against round 1's J_list,
        parsed from zenodo-v1/regimemap.py 300 and 303, in every cell;
    (b) order: the disagreement count above;
    (c) inputs DIFFERENT by the code for both rows: round 1 seeds s =
        args.seed + k (regimemap.py 334, 375 to 377), round 2
        SeedSequence(rerunlib.traj_key), kind 81; round 1 reads slopes
        written with "{:.6f}" (regimemap.py 396); ONSET-CAL's beta from
        calprec2_beta.csv, round 1's from getbeta (regimemap.py 337 to 344;
        ONSET's beta is getbeta's, logs/calibration-choice-20261206.log
        section 2).
    Printed: "SAME FUNCTION OF DIFFERENT INPUTS (on these key sets)" iff
    (a) same in every cell, ORDER 1 evaluable for both diffusions, and
    (b) 0 disagreements and 0 not comparable; "DIFFERENT FUNCTIONS (...)"
    naming (a) and/or "order differs in n cells" otherwise; "ORDER 1 NOT
    EVALUABLE (...)" if evaluability fails for either diffusion.
    Worked examples: J list equal, evaluable, 0 disagreements: SAME
    FUNCTION OF DIFFERENT INPUTS (on these key sets). 2 disagreements:
    DIFFERENT FUNCTIONS (order differs in 2 cells). d set [10, 40]: ORDER 1
    NOT EVALUABLE (d 5, 20, 80 absent from the round-2 row).

ROUND 1 DATA, COUNTS ONLY
  zenodo-v1/regimemap_D_real.csv (sha256 checked against zenodo-v1.sha256)
  is read for its key structure only: rows, distinct part, tau, d, r;
  per (diffusion, d, r in {0.75, 3}) the number of (objective, rep) keys
  that reboot.cell() would return (with tau=None, as reboot.py 154 to 155
  call it) and the number of rows behind them (more rows than keys means
  cell() overwrote keys); per diffusion the size of round 1's Kpair; the
  count of non-finite slopes. No round-1 slope statistic is computed.

ROUND 1, QUOTED (verbatim at run time, after each file's sha256 equals
both the pinned value and its zenodo-v1.sha256 entry, lines 42 and 48)
  zenodo-v1/reboot.py 68 to 69 and 73 (DIMS_D, RS_D, DIFFS), 76 to 85
  (load), 94 to 98 (cell), 146 to 159 (severity), 288 and 295 to 298 (the
  file read and severity(D) called).
  zenodo-v1/regimemap.py 191 to 196 (fit_slope), 300 to 303 (J grid, d and
  r sets, J_list), 389 to 396 (each slope written with "{:.6f}").

IDENTITY CHECKS (reproduction, not inference; A =
logs/rerun-analysis21-20261030-1446.log, sha256 pinned)
  I1a every S_o(r), r in {0.75, 3}, formatted as A formats it (sign, 4
      decimals), and its kept count, against A's Phase 1 line "M n of 12
      S x" for (row, o, d, r, diffusion, W-full). A's lines: ONSET 3183 to
      3362, ONSET-CAL 10343 to 10522; the reader requires exactly 180
      W-full lines per row (90 cells x 2 diffusions) and no W-ge line.
  I1b every per-objective y_o, and its interval [2.5%, 97.5%] of the
      resampled y_o (ctx.S resamples at r 3 minus those at r 0.75, as
      onset_block forms them), against A's severity unit line for (row,
      diffusion, d, o): ONSET 9757 to 9800, ONSET-CAL 11385 to 11428; the
      reader requires exactly 40 such lines per row (2 diffusions x 5 d x
      (3 unit + 1 pooled)).
  I1c G and its interval against A's pooled line "mean of 3 units" for
      (row, diffusion, d), in the same ranges.
  Worked example: y = 0.27401 prints "+0.2740"; A 9757 reads "+0.2740
  [+0.1754, +0.3678]": pass if the interval also prints "+0.1754",
  "+0.3678"; any differing string: FAIL.
  INTERVALS: an interval is printed as identity-checked only where its
  I1b or I1c check passed; any other interval is printed "NOT USED". No
  interval is formed for ORDER 1 (round 1's order) at all.
  A failure is printed with both strings, nothing is adjusted, every block
  still prints, and the run exits 9. NULL RATE: deterministic; 0 under
  correct inputs.

PARALLEL FORM (CLAUDE.md rule 5)
  Per-cell S-slopes and resamples: rerun_analysis.phase1, a Pool over
  cell-window computations (--workers). The two orders: a second Pool, one
  task per (row, diffusion, d), results in task order (pool.map), so
  nothing depends on the worker count (selftest T4: pool against serial,
  bitwise). Per-worker peak RSS of the second pool is printed. No
  trajectory is evolved.

CHECKS BEFORE ANY STATISTIC (exit 2 with a named message)
  rerunlib.GRID["ONSET"] and GRID["ONSET-CAL"] equal the grid below; B is
  10000; A's sha256 equals A_SHA256; the quoted and read archive files'
  sha256 equal the pinned values and their zenodo-v1.sha256 entries;
  rerun.check_p1; the plan's rerunlib and costprobe2 hashes equal the
  current files'; rerun_analysis.load_runs (sha256.txt of each folder,
  plan match per realization). Every ONSET and ONSET-CAL realization
  present (2160 each, scripts/costprobe2.py 395), else exit 7.

SEEDS
  None drawn on project data. Resample indices are rerun_analysis.boot_idx,
  default_rng(SeedSequence(boot key, kind 71)), the streams A used.
  Selftest fixtures: SeedSequence((20261206, 111, block, k)); kind 111 is
  used by no other script (grep of scripts/, 2026-12-06: 108 gammafit,
  110 table7means).

SELFTEST (--selftest; reads no project data, synthetic values only)
  T1 worked example 1: G = R1 = +0.2000, |G - R1| <= 1e-12; and 50 random
     full-key fixtures agree within 1e-12.
  T2 worked example 2: G +0.2000, R1 +0.2200, reported as disagreeing.
  T3 A readers on synthetic lines in A's formats (Phase 1 and severity,
     both rows) return the written strings; a block with one line missing
     is refused.
  T4 pool against serial on 40 fixture cells: bitwise equal.
  T5 evaluability and relation rules on their worked examples, and an
     empty Kpair reported NOT COMPARABLE.
  T6 quote reader: a synthetic file with a wrong sha256 is refused.
  The selftest exits 0 iff every T passes, else 1.

HOW TO RUN (laptop, from the repository root)
  .venv/bin/python scripts/table10est.py --selftest --workers 2
  .venv/bin/python scripts/table10est.py --workers 2 \\
      --plan-from runs/rerun-plan-20261028-212945 --runs <six folders>
Exit codes: 0 done; 1 selftest failed; 2 input or setup error; 7 a row
incomplete; 9 an identity check failed.
NumPy only; no SciPy, no pandas. Python 3.8 to 3.11 syntax. Writes nothing.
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

ROWS = ["ONSET", "ONSET-CAL"]
DIFFS = ["isotropic", "anisotropic"]
OBJS = ["ackley", "rastrigin", "sphere"]
DIMS = [5, 10, 20, 40, 80]
RS = [0.75, 1.0, 1.25, 1.5, 2.0, 3.0]
TAU = 0.1
M1 = 12
RLO, RHI = 0.75, 3.0
ENTROPY = 20261206
KIND_FIXTURE = 111
DISAGREE_TOL = 1e-12

A_PATH = os.path.join("logs", "rerun-analysis21-20261030-1446.log")
A_SHA256 = "dbe63057d5a6baa39e2c55f05e7eafe18bbdb1f8b3073de29203a2d48f7e811a"
P1_RE = re.compile(r"^  (ONSET|ONSET-CAL)\s+(ONSET|ONSET-CAL)\|regimemap\|(ackley|rastrigin|sphere)\|d(\d+)\|"
                   r"centred\|tau=([0-9.]+)\|r=([0-9.]+)(?:\|\S*)?\s+(isotropic|anisotropic)\s+(W-full|W-ge)\s+"
                   r"M (\d+) of (\d+) S ([+-]\d+\.\d{4}|nan) ")
P1_PER_ROW = 180
SEV_RE = re.compile(r"^  (ONSET|ONSET-CAL)\s+severity S\(0\.75,3\) boundar (isotropic|anisotropic) d=(\d+)\s+"
                    r"(unit|pooled)\s+(ackley|rastrigin|sphere|mean of 3 units)\s+W-full\s+"
                    r"([+-]\d+\.\d{4}|nan) \[([+-]\d+\.\d{4}|nan), ([+-]\d+\.\d{4}|nan)\] ")
SEV_PER_ROW = 40
POOLED = "mean of 3 units"

MANIFEST = "zenodo-v1.sha256"
# zenodo-v1.sha256 42 (reboot.py), 48 (regimemap.py), 49 (regimemap_D_real.csv)
QUOTES = [
    ("reboot.py", "d8834cbb921cb3c7abdb4055243b3f0e5c768ba364b50374c5f3b4ea3af31ffc",
     [(68, 69), (73, 73), (76, 85), (94, 98), (146, 159), (288, 288), (295, 298)]),
    ("regimemap.py", "eb1d704f5cf150a06b82d8eefc672fd62fb3f05aacdc3704a092118da92f14c8",
     [(191, 196), (300, 303), (389, 396)]),
]
DREAL = ("regimemap_D_real.csv", "e641816b024c2e606a52c002c97f7c2d238559cb92663741f3bfccc4304026ab")
JGRID_RE = re.compile(r"^\s+Jinf, Jgrid = (\d+), (\[[0-9, ]+\])\s*$")
JLIST_LINE = "    J_list = [J for J in Jgrid if J <= Jinf // 10]"
DIMSD_RE = re.compile(r"^DIMS_D = (\[[0-9, ]+\])\s*$")
R1_EXPR = "            drops = [-np.mean([A[d][k] - Bc[d][k] for k in keys]) for d in DIMS_D]"
R1_KEYS = "            keys = sorted(set.intersection(*[set(A[d]) & set(Bc[d]) for d in DIMS_D]))"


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
# round 1: manifest, quotes, key counts
# --------------------------------------------------------------------------

def read_manifest(path):
    if not os.path.isfile(path):
        die("manifest: missing {}".format(path))
    out = {}
    with open(path, encoding="utf-8") as fh:
        for ln in fh:
            p = ln.split()
            if len(p) == 2:
                out[p[1]] = p[0]
    return out


def check_archive_file(arch, name, sha, manifest):
    path = os.path.join(arch, name)
    if not os.path.isfile(path):
        die("archive: missing {}".format(path))
    got = sha_file(path)
    if manifest is not None and manifest.get(name) != sha:
        die("archive: pinned sha256 of {} is not its zenodo-v1.sha256 entry ({})".format(name, manifest.get(name)))
    if got != sha:
        die("quote: {} sha256 {} differs from the pinned {}; the relation is NOT DETERMINABLE "
            "FROM THE CODE in this run".format(path, got, sha))
    return path


def read_quotes(arch, quotes, manifest=None):
    """{file: {line number: text}} after each file's sha256 matches."""
    out = {}
    for name, sha, ranges in quotes:
        path = check_archive_file(arch, name, sha, manifest)
        with open(path, encoding="utf-8") as fh:
            lines = fh.read().split("\n")
        out[name] = {}
        for a, b in ranges:
            for n in range(a, b + 1):
                out[name][n] = lines[n - 1].rstrip("\r")
    return out


def round1_jlist(q):
    m = JGRID_RE.match(q["regimemap.py"][300])
    if not m:
        die("quote: regimemap.py 300 does not read 'Jinf, Jgrid = <int>, [<ints>]'")
    if q["regimemap.py"][303] != JLIST_LINE:
        die("quote: regimemap.py 303 is not {!r}".format(JLIST_LINE))
    jinf = int(m.group(1))
    grid = [int(x) for x in m.group(2).strip("[]").split(",")]
    return [J for J in grid if J <= jinf // 10]


def round1_dims(q):
    m = DIMSD_RE.match(q["reboot.py"][68])
    if not m:
        die("quote: reboot.py 68 does not read 'DIMS_D = [<ints>]'")
    if q["reboot.py"][156] != R1_KEYS or q["reboot.py"][157] != R1_EXPR:
        die("quote: reboot.py 156 to 157 are not the expressions this script reproduces")
    return [int(x) for x in m.group(1).strip("[]").split(",")]


def print_quotes(q):
    hdr("ROUND 1  the lines where Table 10's entries were formed (verbatim; sha256 verified)")
    for name, sha, ranges in QUOTES:
        say("  {}  sha256 {}  (equal to its zenodo-v1.sha256 entry)".format(os.path.join("zenodo-v1", name), sha))
        for a, b in ranges:
            for n in range(a, b + 1):
                say("  zenodo-v1/{} {}: {}".format(name, n, q[name][n]))
            say("")


def round1_counts(arch, manifest, dims_d):
    """Key structure of regimemap_D_real.csv as reboot.cell() sees it. Counts only."""
    path = check_archive_file(arch, DREAL[0], DREAL[1], manifest)
    rows = []
    with open(path, newline="") as fh:
        for x in csv.DictReader(fh):
            rows.append(x)
    hdr("ROUND 1 DATA  zenodo-v1/{} (sha256 verified), key structure only; no slope statistic".format(DREAL[0]))
    say("  rows {}".format(len(rows)))
    for col in ("part", "tau", "d", "r", "diffusion", "objective"):
        vals = sorted(set(x[col] for x in rows), key=lambda v: (len(v), v))
        say("  distinct {:<10} {}".format(col, vals))
    nonfin = sum(1 for x in rows if not math.isfinite(float(x["slope"])))
    say("  non-finite slopes {}".format(nonfin))
    say("  d set of round 1: reboot.py 68 DIMS_D {}; in the file {}".format(
        dims_d, sorted(set(int(x["d"]) for x in rows))))
    for df in DIFFS:
        keysets = {}
        for d in dims_d:
            for r in (RLO, RHI):
                sel = [x for x in rows if x["diffusion"] == df and int(x["d"]) == d and abs(float(x["r"]) - r) < 1e-9]
                ks = set((x["objective"], int(x["rep"])) for x in sel)
                keysets[(d, r)] = ks
                say("  {:<11} d={:<2} r={:<4} rows {:>3}  keys (objective, rep) {:>3}{}".format(
                    df, d, r, len(sel), len(ks), "  (rows > keys: cell() overwrites)" if len(sel) > len(ks) else ""))
        kp = set.intersection(*[keysets[(d, RLO)] & keysets[(d, RHI)] for d in dims_d])
        say("  {:<11} round 1 Kpair (keys at r 0.75 and 3 in all of {}) size {}".format(df, dims_d, len(kp)))


# --------------------------------------------------------------------------
# A, the round-2 analysis log
# --------------------------------------------------------------------------

def read_p1_lines(lines):
    """{(row, obj, d, r, diff): (S string, n kept, M, line no)}; exactly P1_PER_ROW W-full lines per row."""
    out = {}
    per = dict((r, 0) for r in ROWS)
    for ln, s in enumerate(lines, start=1):
        m = P1_RE.match(s)
        if not m:
            continue
        row, lab, obj, d, tau, r, df, wl, n, M, S = m.groups()
        if row != lab:
            die("A: line {}: row {} with label {}".format(ln, row, lab))
        if wl != "W-full":
            die("A: line {}: {} W-ge line; none expected at tau_0 0.1".format(ln, row))
        k = (row, obj, int(d), float(r), df)
        if k in out:
            die("A: line {}: {} already read at line {}".format(ln, k, out[k][3]))
        out[k] = (S, int(n), int(M), ln)
        per[row] += 1
    for row in ROWS:
        if per[row] != P1_PER_ROW:
            die("A: {} Phase 1 lines for {}, expected {}".format(per[row], row, P1_PER_ROW))
    return out


def read_sev_lines(lines):
    """{(row, diff, d, unit): (point, lo, hi, line no)}; exactly SEV_PER_ROW lines per row."""
    out = {}
    per = dict((r, 0) for r in ROWS)
    for ln, s in enumerate(lines, start=1):
        m = SEV_RE.match(s)
        if not m:
            continue
        row, df, d, level, unit, p, lo, hi = m.groups()
        if (level == "pooled") != (unit == POOLED):
            die("A: line {}: level {} with unit {}".format(ln, level, unit))
        k = (row, df, int(d), unit)
        if k in out:
            die("A: line {}: {} already read at line {}".format(ln, k, out[k][3]))
        out[k] = (p, lo, hi, ln)
        per[row] += 1
    for row in ROWS:
        if per[row] != SEV_PER_ROW:
            die("A: {} severity S(0.75,3) lines for {}, expected {}".format(per[row], row, SEV_PER_ROW))
    return out


def read_a(path):
    if not os.path.isfile(path):
        die("A: missing {}".format(path))
    got = sha_file(path)
    if got != A_SHA256:
        die("A: {} sha256 {} differs from the pinned {}".format(path, got, A_SHA256))
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    return read_p1_lines(lines), read_sev_lines(lines)


# --------------------------------------------------------------------------
# the two orders (pure; runs in the pool)
# --------------------------------------------------------------------------

def order_task(a):
    """a: (key, per, kpair, vecs).
    per: {obj: {r: {rep: slope}}} for this (row, diffusion, d), kept reps only.
    kpair: sorted list of (obj, rep) keys, or None when ORDER 1 is not evaluable.
    vecs: {obj: {r: (B,) resamples of S_o(r)}}.
    Returns S_o(r), n_o(r), y_o, G (ORDER 2), R1 (ORDER 1), intervals, RSS."""
    key, per, kpair, vecs = a
    S, n, y, yq = {}, {}, {}, {}
    for o in OBJS:
        S[o], n[o] = {}, {}
        for r in (RLO, RHI):
            v = np.array([per[o][r][k] for k in sorted(per[o][r])], dtype=float)
            S[o][r] = float(v.mean()) if v.size else float("nan")
            n[o][r] = int(v.size)
        y[o] = S[o][RHI] - S[o][RLO]
        yq[o] = ra.pct(vecs[o][RHI] - vecs[o][RLO])
    pts = np.array([y[o] for o in OBJS])
    G = float(np.mean(pts))
    Gv = np.vstack([vecs[o][RHI] - vecs[o][RLO] for o in OBJS]).mean(axis=0)
    Gq = ra.pct(Gv)
    if kpair is None:
        R1 = None
    elif len(kpair) == 0:
        R1 = float("nan")
    else:
        Aa = dict(((o, rep), per[o][RLO][rep]) for (o, rep) in kpair)
        Bc = dict(((o, rep), per[o][RHI][rep]) for (o, rep) in kpair)
        R1 = float(-np.mean([Aa[k] - Bc[k] for k in kpair]))
    return {"key": key, "S": S, "n": n, "y": y, "yq": yq, "G": G, "Gq": Gq, "R1": R1, "rss": rss_mb()}


def run_orders(pool, tasks, serial=False):
    if serial:
        return [order_task(t) for t in tasks]
    return pool.map(order_task, tasks, chunksize=1)


def compare(G, R1):
    """'agree', 'DISAGREE' or 'NOT COMPARABLE' for one cell."""
    if R1 is None or not math.isfinite(R1) or not math.isfinite(G):
        return "NOT COMPARABLE"
    return "agree" if abs(G - R1) <= DISAGREE_TOL else "DISAGREE"


def evaluability(row_dims, row_rs, dims_d, missing_cells):
    """None if ORDER 1 is evaluable, else the reason string."""
    why = []
    absent = [d for d in dims_d if d not in row_dims]
    if absent:
        why.append("d {} absent from the round-2 row".format(", ".join(str(d) for d in absent)))
    rabs = [r for r in (RLO, RHI) if r not in row_rs]
    if rabs:
        why.append("r {} absent from the round-2 row".format(", ".join(str(r) for r in rabs)))
    if missing_cells:
        why.append("{} cells without a Phase 1 result".format(missing_cells))
    return "; ".join(why) if why else None


def relation(jl_same, not_eval, n_dis, n_nc):
    if not_eval:
        return "ORDER 1 NOT EVALUABLE ({})".format(not_eval)
    why = []
    if not jl_same:
        why.append("J window")
    if n_dis:
        why.append("order differs in {} cell{}".format(n_dis, "" if n_dis == 1 else "s"))
    if n_nc:
        why.append("{} cell{} not comparable".format(n_nc, "" if n_nc == 1 else "s"))
    if not why:
        return "SAME FUNCTION OF DIFFERENT INPUTS (on these key sets)"
    return "DIFFERENT FUNCTIONS ({})".format("; ".join(why))


# --------------------------------------------------------------------------
# round-2 inputs through rerun_analysis's own readers
# --------------------------------------------------------------------------

def check_grid():
    for row in ROWS:
        g = rl.GRID[row]
        ok = (list(g["diffs"]) == DIFFS and list(g["objs"]) == OBJS and list(g["dims"]) == DIMS and
              [float(x) for x in g["rs"]] == RS and float(g["tau"]) == TAU and int(g["M"]) == M1)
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
        owners = sorted(set(c["owner"] for c in rc))
        say("  {:<9} cells {}  realizations {}  present {}  owners {}{}".format(
            row, len(rc), len(need), have, owners, "  beta pending" if pending else ""))
        if pending or have != len(need) or len(need) != 2160:
            die("{} incomplete; nothing computed".format(row), 7)
    hdr("PHASE 1  per-objective S-slopes and kind-71 resamples (rerun_analysis.phase1, Pool over cells)")
    results = {}
    ra.phase1(list(ROWS), by_row, real, workers, results)
    ctx = ra.Ctx(dict((row, by_row[row]) for row in ROWS), results, real)
    return ctx


def cell_slopes(ctx, c, df):
    """{rep: slope} over the kept reps of cell c, W-full."""
    Js = tuple(ra.window(c, "full"))
    res = ctx.res[(rl.key_str(rl.boot_key(c, c["owner"])), Js)]
    dd = res["diffs"][df]
    if "slopes" not in dd:
        return {}
    return dict((int(rep), float(s)) for rep, s in zip(res["kept"], dd["slopes"]))


def build_tasks(ctx, dims_d):
    tasks, meta, ev = [], [], {}
    nge = 0
    for row in ROWS:
        g = rl.GRID[row]
        for df in DIFFS:
            missing = 0
            percell = {}
            for o in OBJS:
                for d in sorted(set(DIMS) | set(dims_d)):
                    for r in (RLO, RHI):
                        try:
                            c = ctx.cell(row, obj=o, d=d, tau=TAU, r=r)
                            sl = cell_slopes(ctx, c, df)
                        except KeyError:
                            continue
                        if ra.has_ge(c):
                            nge += 1
                        percell[(o, d, r)] = (c, sl)
            for o in OBJS:
                for d in dims_d:
                    for r in (RLO, RHI):
                        if (o, d, r) not in percell:
                            missing += 1
            reason = evaluability([int(x) for x in g["dims"]], [float(x) for x in g["rs"]], dims_d, missing)
            kpair = None
            if reason is None:
                sets = []
                for d in dims_d:
                    for r in (RLO, RHI):
                        sets.append(set((o, rep) for o in OBJS for rep in percell[(o, d, r)][1]))
                kpair = sorted(set.intersection(*sets))
            ev[(row, df)] = (reason, kpair)
            for d in DIMS:
                per, vecs, cs, jls = {}, {}, [], []
                for o in OBJS:
                    per[o], vecs[o] = {}, {}
                    for r in (RLO, RHI):
                        if (o, d, r) not in percell:
                            die("{} {} d={} r={}: cell absent or without a Phase 1 result".format(row, o, d, r))
                        c, sl = percell[(o, d, r)]
                        per[o][r] = sl
                        vecs[o][r] = ctx.S(c, df, "full")[1]
                        cs.append(c)
                        jls.append(list(ra.window(c, "full")))
                key = (row, df, d)
                tasks.append((key, per, kpair, vecs))
                meta.append({"key": key, "cells": cs, "jls": jls})
    return tasks, meta, ev, nge


# --------------------------------------------------------------------------
# printing
# --------------------------------------------------------------------------

def print_keysets(row, tasks, ev):
    hdr("{}  KEY SETS AND KEPT COUNTS (kept set per cell, W-full; the same for both diffusions by "
        "rerun_analysis 704 to 713)".format(row))
    seen = set()
    for key, per, kpair, vecs in tasks:
        if key[0] != row:
            continue
        _, df, d = key
        for o in OBJS:
            for r in (RLO, RHI):
                k = (d, o, r)
                if k in seen:
                    continue
                seen.add(k)
                reps = sorted(per[o][r])
                dropped = [x for x in range(M1) if x not in per[o][r]]
                say("  d={:<2} {:<9} r={:<4} kept {:>2} of {}  reps {}  dropped {}".format(
                    d, o, r, len(reps), M1, reps, dropped if dropped else "none"))
    for df in DIFFS:
        reason, kpair = ev[(row, df)]
        if reason:
            say("  {:<11} ORDER 1 NOT EVALUABLE: {}".format(df, reason))
            continue
        full = len(OBJS) * M1
        byo = dict((o, sum(1 for k in kpair if k[0] == o)) for o in OBJS)
        absent = [k for k in ((o, x) for o in OBJS for x in range(M1)) if k not in set(kpair)]
        say("  {:<11} ORDER 1 EVALUABLE; Kpair size {} of {} (ackley {}, rastrigin {}, sphere {}); keys absent {}".format(
            df, len(kpair), full, byo["ackley"], byo["rastrigin"], byo["sphere"], absent if absent else "none"))


def print_row(row, res_by_key, P1, SEV, r1jl, metas, ev):
    hdr("{}  S(0.75,3) per (diffusion, d): ORDER 2 G (round 2) and ORDER 1 R1 (round 1's order), both on "
        "round-2 data".format(row))
    i1 = 0
    dis, nc = [], []
    jl_same = True
    for m in metas:
        k = m["key"]
        if k[0] != row:
            continue
        _, df, d = k
        x = res_by_key[k]
        if any(jl != r1jl for jl in m["jls"]):
            jl_same = False
        marks, lines = [], []
        for o in OBJS:
            for r in (RLO, RHI):
                ak = (row, o, d, r, df)
                if ak not in P1:
                    marks.append("I1a {} r={} no A line".format(o, r))
                    i1 += 1
                    continue
                S_txt, n_txt, M_txt, ln = P1[ak]
                lines.append(str(ln))
                if S_txt != f4(x["S"][o][r]) or n_txt != x["n"][o][r] or M_txt != M1:
                    marks.append("I1a {} r={} A {} M {} of {} vs {} M {} of {}".format(
                        o, r, S_txt, n_txt, M_txt, f4(x["S"][o][r]), x["n"][o][r], M1))
                    i1 += 1
        unit_ok = {}
        for o in OBJS + [POOLED]:
            sk = (row, df, d, o)
            if o == POOLED:
                mine = (f4(x["G"]), f4(x["Gq"]["lo"]), f4(x["Gq"]["hi"]))
            else:
                mine = (f4(x["y"][o]), f4(x["yq"][o]["lo"]), f4(x["yq"][o]["hi"]))
            if sk not in SEV:
                marks.append("I1{} {} no A line".format("c" if o == POOLED else "b", o))
                unit_ok[o] = False
                i1 += 1
                continue
            p, lo, hi, ln = SEV[sk]
            lines.append(str(ln))
            if (p, lo, hi) != mine:
                marks.append("I1{} {} A {} [{}, {}] vs {} [{}, {}]".format(
                    "c" if o == POOLED else "b", o, p, lo, hi, mine[0], mine[1], mine[2]))
                unit_ok[o] = False
                i1 += 1
            else:
                unit_ok[o] = True
        cmp_ = compare(x["G"], x["R1"])
        if cmp_ == "DISAGREE":
            dis.append(k)
        elif cmp_ == "NOT COMPARABLE" and x["R1"] is not None:
            nc.append(k)
        r1txt = "NOT EVALUABLE" if x["R1"] is None else (
            "nan (Kpair empty)" if not math.isfinite(x["R1"]) else f4(x["R1"]))
        gdiff = "" if x["R1"] is None or not math.isfinite(x["R1"]) else " G-R1 {:+.2e}".format(x["G"] - x["R1"])
        say("  {:<11} d={:<2} ORDER 2 G {} ORDER 1 R1 {}{}  -> {}".format(df, d, f4(x["G"]), r1txt, gdiff, cmp_))
        for o in OBJS:
            iv = "[{}, {}] identity-checked (I1b)".format(f4(x["yq"][o]["lo"]), f4(x["yq"][o]["hi"])) if unit_ok[o] \
                else "interval NOT USED"
            say("      {:<9} S(0.75) {} (n {}) S(3) {} (n {}) y {} {}".format(
                o, f4(x["S"][o][RLO]), x["n"][o][RLO], f4(x["S"][o][RHI]), x["n"][o][RHI], f4(x["y"][o]), iv))
        giv = "[{}, {}] identity-checked (I1c)".format(f4(x["Gq"]["lo"]), f4(x["Gq"]["hi"])) if unit_ok[POOLED] \
            else "interval NOT USED"
        na = ra.na_flag(m["cells"])
        say("      G interval {}; ORDER 1: no interval formed; A lines {}; I1 {}{}{}".format(
            giv, ",".join(lines), "FAIL" if marks else "pass", ("  " + "; ".join(marks)) if marks else "",
            ("  [not adequate: " + na + "]") if na else ""))
    return i1, dis, nc, jl_same


# --------------------------------------------------------------------------
# selftest
# --------------------------------------------------------------------------

def _fixture(s075, s3):
    """per from {o: {rep: slope}} at r 0.75 and r 3."""
    return dict((o, {RLO: dict(s075[o]), RHI: dict(s3[o])}) for o in OBJS)


def _zv():
    return dict((o, {RLO: np.zeros(8), RHI: np.zeros(8)}) for o in OBJS)


def selftest(pool):
    ok = True
    hdr("SELFTEST  synthetic values only; no project data read")
    # T1 worked example 1
    s075 = dict((o, dict((k, -1.0) for k in range(12))) for o in OBJS)
    s3 = {"ackley": dict((k, -0.8) for k in range(12)), "rastrigin": dict((k, -0.9) for k in range(12)),
          "sphere": dict((k, -0.7) for k in range(12))}
    kp = sorted((o, k) for o in OBJS for k in range(12))
    z = order_task(("t", _fixture(s075, s3), kp, _zv()))
    t1 = f4(z["G"]) == "+0.2000" and f4(z["R1"]) == "+0.2000" and compare(z["G"], z["R1"]) == "agree"
    for k in range(50):
        rng = np.random.default_rng(np.random.SeedSequence((ENTROPY, KIND_FIXTURE, 1, k)))
        a = dict((o, dict((j, float(rng.normal(-1.0, 0.1))) for j in range(12))) for o in OBJS)
        b = dict((o, dict((j, float(rng.normal(-0.8, 0.1))) for j in range(12))) for o in OBJS)
        z = order_task(("t", _fixture(a, b), kp, _zv()))
        t1 = t1 and compare(z["G"], z["R1"]) == "agree"
    say("  T1 worked example 1 G = R1 = +0.2000, and 50 random full-key fixtures agree within {}: {}".format(
        DISAGREE_TOL, "PASS" if t1 else "FAIL"))
    ok = ok and t1
    # T2 worked example 2
    s075b = dict((o, dict((k, -1.0) for k in range(12))) for o in OBJS)
    for k in range(6, 12):
        s075b["ackley"][k] = -0.8
    s3b = {"ackley": dict((k, -0.7) for k in range(6)), "rastrigin": dict((k, -0.9) for k in range(12)),
           "sphere": dict((k, -0.7) for k in range(12))}
    kp2 = sorted([("ackley", k) for k in range(6)] + [(o, k) for o in ("rastrigin", "sphere") for k in range(12)])
    z = order_task(("t", _fixture(s075b, s3b), kp2, _zv()))
    t2 = f4(z["G"]) == "+0.2000" and f4(z["R1"]) == "+0.2200" and compare(z["G"], z["R1"]) == "DISAGREE"
    say("  T2 worked example 2: G {} (expect +0.2000) R1 {} (expect +0.2200) {}: {}".format(
        f4(z["G"]), f4(z["R1"]), compare(z["G"], z["R1"]), "PASS" if t2 else "FAIL"))
    ok = ok and t2
    # T3 A readers
    p1, want1 = [], {}
    sv, want2 = [], {}
    for row in ROWS:
        for o in OBJS:
            for d in DIMS:
                for r in RS:
                    for df in DIFFS:
                        s = -1.0 + 0.001 * len(p1)
                        lab = "{0}|regimemap|{1}|d{2}|centred|tau=0.1|r={3}|Jinf50000|T1.0".format(row, o, d, r)[:57]
                        p1.append("  {:<9} {} {:<12} W-full M 12 of 12 S {} [-1.1, -0.9] ub95 -0.9".format(
                            row, lab, df, f4(s)))
                        want1[(row, o, d, r, df)] = (f4(s), 12, 12, len(p1))
        for df in DIFFS:
            for d in DIMS:
                for u in OBJS + [POOLED]:
                    v = 0.001 * len(sv)
                    sv.append("  {:<9} {:<26} {:<34} {:<7} {:<22} {:<7} {} [{}, {}] DIFFERENCE".format(
                        row, "severity S(0.75,3) boundary-spanning"[:26], "{} d={}".format(df, d),
                        "pooled" if u == POOLED else "unit", u, "W-full", f4(v), f4(v - 0.1), f4(v + 0.1)))
                    want2[(row, df, d, u)] = (f4(v), f4(v - 0.1), f4(v + 0.1), len(sv))
                sv.append("  {:<9} {:<26} {:<34} {:<7} {:<22} {:<7} +0.0100 [+0.0000, +0.0200] DIFFERENCE".format(
                    row, "severity S(0.75,3) boundary-spanning trend per doubling of d"[:26], df, "unit",
                    "ackley", "W-full"))
    try:
        t3a = read_p1_lines(p1) == want1
    except SystemExit:
        t3a = False
    try:
        got2 = read_sev_lines(sv)
        t3b = got2 == want2
    except SystemExit:
        t3b = False
    r1 = r2 = False
    try:
        read_p1_lines(p1[1:])
    except SystemExit:
        r1 = True
    try:
        read_sev_lines(sv[1:])
    except SystemExit:
        r2 = True
    t3 = t3a and t3b and r1 and r2
    say("  T3 A readers: Phase 1 {} lines exact {}; severity {} lines exact {} (trend lines ignored); "
        "one line missing refused {} / {}: {}".format(len(p1), t3a, len(want2), t3b, r1, r2, "PASS" if t3 else "FAIL"))
    ok = ok and t3
    # T4 pool against serial
    tasks = []
    for k in range(40):
        rng = np.random.default_rng(np.random.SeedSequence((ENTROPY, KIND_FIXTURE, 4, k)))
        a = dict((o, dict((j, float(rng.normal(-1.0, 0.1))) for j in range(12) if rng.random() > 0.05)) for o in OBJS)
        b = dict((o, dict((j, float(rng.normal(-0.8, 0.1))) for j in range(12) if rng.random() > 0.05)) for o in OBJS)
        kk = sorted(set((o, j) for o in OBJS for j in a[o]) & set((o, j) for o in OBJS for j in b[o]))
        vv = dict((o, {RLO: rng.normal(-1.0, 0.03, B), RHI: rng.normal(-0.8, 0.03, B)}) for o in OBJS)
        tasks.append((("t", k), _fixture(a, b), kk, vv))
    pa = run_orders(pool, tasks)
    pb = run_orders(pool, tasks, serial=True)
    t4 = len(pa) == len(pb) == 40 and all(
        x["key"] == y["key"] and x["G"] == y["G"] and (x["R1"] == y["R1"] or (x["R1"] != x["R1"] and y["R1"] != y["R1"]))
        and x["Gq"] == y["Gq"] and x["yq"] == y["yq"] for x, y in zip(pa, pb))
    say("  T4 pool against serial, 40 fixture cells, bitwise: {}".format("PASS" if t4 else "FAIL"))
    ok = ok and t4
    # T5 evaluability and relation
    e1 = evaluability(DIMS, RS, [5, 10, 20, 40, 80], 0) is None
    e2 = evaluability([10, 40], [0.5, 1.0, 1.5, 2.0, 3.0], [5, 10, 20, 40, 80], 0) == \
        "d 5, 20, 80 absent from the round-2 row; r 0.75 absent from the round-2 row"
    v1 = relation(True, None, 0, 0) == "SAME FUNCTION OF DIFFERENT INPUTS (on these key sets)"
    v2 = relation(True, None, 2, 0) == "DIFFERENT FUNCTIONS (order differs in 2 cells)"
    v3 = relation(True, "d 5, 20, 80 absent from the round-2 row", 0, 0) == \
        "ORDER 1 NOT EVALUABLE (d 5, 20, 80 absent from the round-2 row)"
    z = order_task(("t", _fixture(s075, s3), [], _zv()))
    v4 = compare(z["G"], z["R1"]) == "NOT COMPARABLE"
    z = order_task(("t", _fixture(s075, s3), None, _zv()))
    v5 = z["R1"] is None and compare(z["G"], z["R1"]) == "NOT COMPARABLE"
    t5 = e1 and e2 and v1 and v2 and v3 and v4 and v5
    say("  T5 evaluability {} / {}; relation {} / {} / {}; empty Kpair NOT COMPARABLE {}; not evaluable no R1 {}: {}".format(
        e1, e2, v1, v2, v3, v4, v5, "PASS" if t5 else "FAIL"))
    ok = ok and t5
    # T6 quote reader
    tmp = tempfile.mkdtemp(prefix="table10est-selftest-")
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
    ap.add_argument("--manifest", default=os.path.join(ROOT, MANIFEST), help="zenodo-v1.sha256")
    ap.add_argument("--outdir", default=None, help="unused: this script writes nothing")
    a = ap.parse_args()
    a.runs = [f for x in a.runs for f in x.split(",") if f]
    arch = a.archive or rl.cp.ARCH
    t0 = time.time()

    say("=" * 100)
    say("CBO-GAP table10est -- Table 10 severity S(0.75,3) in both orders, ONSET and ONSET-CAL "
        "(N47, TABLE 10 ESTIMATOR){}".format("  SELFTEST" if a.selftest else ""))
    say("=" * 100)
    say("  table10est sha256 {}".format(sha_file(os.path.abspath(__file__))))
    say("  rerun_analysis sha256 {}".format(sha_file(os.path.join(HERE, "rerun_analysis.py"))))
    say("  python {}   numpy {}   platform {}   workers {}".format(
        platform.python_version(), np.__version__, platform.platform(), a.workers))
    say("  rows {} (both calibrations; none chosen)   grid: diffs {}  objs {}  d {}  r {}  tau_0 {}  reps {}".format(
        ROWS, DIFFS, OBJS, DIMS, RS, TAU, M1))
    say("  quantity: S(0.75,3) = slope(r 3) - slope(r 0.75), W-full, per (row, diffusion, d)")
    say("  ESTIMATOR ORDER 2 (round 2; scripts/rerun_analysis.py 1276 to 1281, 951 to 956): S_o(r) = mean of the"
        " kept realization slopes of cell (o, d, r), each cell over its own kept set; y_o = S_o(3) - S_o(0.75);"
        " G = (y_ackley + y_rastrigin + y_sphere) / 3, unweighted. Unpaired; realizations first, then objectives.")
    say("  ESTIMATOR ORDER 1 (round 1; zenodo-v1/reboot.py 154 to 157): Kpair = (objective, rep) keys kept at"
        " r 0.75 and r 3 in every d of round 1's DIMS_D; R1 = -mean over Kpair of [s(0.75) - s(3)]. Paired;"
        " one mean pooled over objectives. Both computed on round-2 data.")
    say("  ORDER 1 evaluable only if every d of DIMS_D, r 0.75 and r 3 are present for the row; no weaker"
        " condition is substituted")
    say("  disagreement: |G - R1| > {} (count per row; not a test)".format(DISAGREE_TOL))
    say("  intervals: ORDER 2 only (2.5%, 97.5% of B {} resamples, as A); printed as identity-checked only where"
        " I1b/I1c passed, else NOT USED; none for ORDER 1".format(B))
    say("  seeds: none drawn on project data; resample indices rerun_analysis.boot_idx,"
        " default_rng(SeedSequence(boot key, kind {})), the streams A used; selftest fixtures"
        " SeedSequence(({}, {}, block, k))".format(rl.KIND_BOOT, ENTROPY, KIND_FIXTURE))
    say("  identity: I1a S_o and kept n against A Phase 1 (ONSET 3183 to 3362, ONSET-CAL 10343 to 10522);"
        " I1b y_o and interval, I1c G and interval against A severity lines (ONSET 9757 to 9800,"
        " ONSET-CAL 11385 to 11428); A = {}, sha256 {}".format(A_PATH, A_SHA256[:16] + "..."))
    say("  archive {}   manifest {}   plan {}".format(arch, a.manifest, a.plan_from))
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
        say("table10est selftest exit {}".format(0 if ok else 1))
        sys.exit(0 if ok else 1)

    if not a.plan_from or not a.runs:
        die("--plan-from and --runs are required")
    hdr("INPUTS")
    manifest = read_manifest(a.manifest)
    q = read_quotes(arch, QUOTES, manifest)
    r1jl = round1_jlist(q)
    dims_d = round1_dims(q)
    say("  quoted files sha256 verified (pinned and zenodo-v1.sha256): {}".format(", ".join(n for n, _, _ in QUOTES)))
    say("  round 1 J_list (zenodo-v1/regimemap.py 300, 303): {}".format(r1jl))
    say("  round 1 d set (zenodo-v1/reboot.py 68 DIMS_D): {}".format(dims_d))
    for row in ROWS:
        say("  round 2 d set {:<9} (rerunlib.GRID): {}   r set {}".format(row, list(rl.GRID[row]["dims"]),
                                                                        list(rl.GRID[row]["rs"])))
    P1, SEV = read_a(os.path.join(ROOT, A_PATH))
    for row in ROWS:
        l1 = sorted(v[3] for k, v in P1.items() if k[0] == row)
        l2 = sorted(v[3] for k, v in SEV.items() if k[0] == row)
        say("  A {:<9} Phase 1 lines {} ({} to {}); severity S(0.75,3) lines {} ({} to {})".format(
            row, len(l1), l1[0], l1[-1], len(l2), l2[0], l2[-1]))
    round1_counts(arch, manifest, dims_d)
    ctx = rerun_inputs(a.plan_from, a.runs, a.workers)
    tasks, metas, ev, nge = build_tasks(ctx, dims_d)
    say("  (cell, diffusion) instances with W-ge shorter than W-full (has_ge): {}".format(nge))
    hdr("EVALUABILITY OF ORDER 1 ON ROUND-2 DATA")
    for row in ROWS:
        for df in DIFFS:
            reason, kpair = ev[(row, df)]
            say("  {:<9} {:<11} {}".format(row, df, "EVALUABLE" if reason is None else "NOT EVALUABLE: " + reason))
    hdr("ORDERS  Pool over {} (row, diffusion, d) tasks, {} workers".format(len(tasks), a.workers))
    pool = multiprocessing.Pool(processes=a.workers)
    try:
        res = run_orders(pool, tasks)
    finally:
        pool.close()
        pool.join()
    res_by_key = dict((x["key"], x) for x in res)
    print_quotes(q)
    fails = 0
    verdicts = []
    for row in ROWS:
        print_keysets(row, tasks, ev)
        i1, dis, nc, jl_same = print_row(row, res_by_key, P1, SEV, r1jl, metas, ev)
        fails += i1
        noteval = "; ".join("{}: {}".format(df, ev[(row, df)][0]) for df in DIFFS if ev[(row, df)][0])
        verdicts.append((row, jl_same, noteval, dis, nc, i1))
    hdr("RELATION TO ROUND 1  (docstring, DISAGREEMENT COUNT)")
    say("  Round 1 formed each entry at zenodo-v1/reboot.py 154 to 157 from regimemap_D_real.csv (reboot.py 288,"
        " 295), each slope regimemap.fit_slope over J_list {} (regimemap.py 300, 303), written with '{{:.6f}}'"
        " (regimemap.py 396).".format(r1jl))
    say("  (c) inputs DIFFERENT for both rows by the code: round 1 seeds s = args.seed + k (regimemap.py 334,"
        " 375 to 377); round 2 SeedSequence(rerunlib.traj_key), kind 81; round 1 read slopes at 6 decimals;"
        " ONSET-CAL's beta from calprec2_beta.csv, round 1's from getbeta (regimemap.py 337 to 344).")
    for row, jl_same, noteval, dis, nc, i1 in verdicts:
        say("  {:<9} (a) J list {}; (b) cells where |G - R1| > {}: {} of 10{}; not comparable {}  ->  {}".format(
            row, "same as round 1 in every cell" if jl_same else "differs from round 1", DISAGREE_TOL, len(dis),
            (" (" + "; ".join("{} d={}".format(k[1], k[2]) for k in dis) + ")") if dis else "", len(nc),
            relation(jl_same, noteval or None, len(dis), len(nc))))
    hdr("SUMMARY")
    say("  order tasks {}; per-worker peak RSS (order pool) max {:.1f} MB; main {:.1f} MB".format(
        len(res), max(x["rss"] for x in res), rss_mb()))
    for row, jl_same, noteval, dis, nc, i1 in verdicts:
        say("  {:<9} I1 failures {}  disagreements {}  not comparable {}".format(row, i1, len(dis), len(nc)))
    say("  identity failures total {}".format(fails))
    say("  no calibration chosen; no manuscript text written")
    say("  wall {:.1f} s".format(time.time() - t0))
    code = 9 if fails else 0
    say("table10est exit {}".format(code))
    sys.exit(code)


if __name__ == "__main__":
    main()
