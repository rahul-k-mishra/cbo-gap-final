"""
dtref_precision.py  --  CBO-GAP: a DESCRIPTION of the DTREF real run's
intervals (ledger N46, DTREF PRECISION). Written 2026-12-02 to answer two
questions raised by Claude's reading of
logs/dtref-analysis-real-20261202-2.log, at Rahul's instruction. It changes
no verdict. The STABLE / SHIFTED / UNRESOLVED verdicts recorded in N46
stand whatever this script prints. It adds no criterion for the paper.

LAPTOP. Reads only; WRITES NOTHING. Every number it prints is a
recomputation of the committed real run, checked line for line against
that run's log (gate I below), or a summary of those recomputed numbers.

THE TWO QUESTIONS
  Q-O  ONSET: unit primary was 17 of 162 STABLE at L1 and 9 at L2, with 138
       and 151 UNRESOLVED. Is UNRESOLVED there a matter of interval width
       (precision) or of estimates that lie beyond the margin (substance)?
  Q-P  PROBEARM: the pooled change of c1 dimension d40-d2 at tau_0 0.01
       (W-full, mean of 12 units) is UNRESOLVED at L2, +0.00570 [-0.00390,
       +0.01481]. Claude's stated hypothesis H (reply of 2026-12-02): the
       Rastrigin/centred unit, which is SHIFTED at L2, lifts the upper end
       past 0.01.

INPUTS. The same as dtref_analysis.py's real run (--dtref, --gate, --rerun,
--plan, --timing, --rows), read through dtref_analysis.py's own readers
(A0, A0-PY, L0 admission, A1, B-RUN), imported and not retyped. --log is
the committed real-run log (default logs/dtref-analysis-real-20261202-2.log)
and must have sha256 REAL_LOG_SHA256. --selftest replaces the inputs by
dtref_analysis.synth_E on the plan's trajectories (mu 0.02), skips gate I
and prints "SELFTEST: synthetic, not a result" on every section.

GATE I  IDENTITY WITH THE COMMITTED RUN (before anything else is printed)
  The real run's status (the RULE's statuses and rates) is rebuilt from
  dtref_analysis.VERDICT_EXPECT. dtref_analysis.dtref_level is run at L1
  and L2 on the same rows, and its output lines are captured. Every
  captured line beginning "  L1 " or "  L2 " must equal, in order, the
  log's lines beginning the same way between its "L1 (dt" header and its
  "COUNTS per level" header. One line different, missing or extra: exit 2,
  nothing below is printed. So every number below comes from records
  identical, as printed, to the committed run's (rule 2). The log's
  sha256 is checked first. Worked example: the log line "  L2 PROBEARM  c1
  dimension d40-d2 ... pooled ... +0.00570 [-0.00390, +0.01481] UNRESOLVED
  k 12 ..." must be reproduced character for character.
  NULL RATE: deterministic string comparison; it fires by chance never.

NOTATION. For one record: p its estimate, [lo, hi] its 95% percentile
interval (rerun_analysis.pct), W = hi - lo its width. delta = 0.01, the
DTREF margin. The STABLE band (-delta, +delta) is 2 delta = 0.02 wide.
Fact of the criterion, not a new one: an interval with W > 2 delta cannot
lie inside (-delta, +delta), so it cannot be STABLE wherever it is centred.

PART O  ONSET PRECISION (fixed before the code; description, no verdict)
  Records: every DTREF record at L1 and L2, window role primary (ONSET has
  only W-full). Kind: cell, unit or pooled (as in the COUNTS table).
  O1 WIDTH. Per (row, level, kind): n; W at minimum, 25th, 50th, 75th
     percentile (numpy.percentile, linear) and maximum; the number with
     W <= 2 delta and with W > 2 delta. Printed for ONSET and, as a
     reference, for CONC and PROBEARM (15 realizations per cell; ONSET has
     12). The rows differ in more than n (design, objectives, r up to 3 in
     ONSET), so no difference between them is attributed to n by this
     script.
     O1-N (ONSET only). W15 = W x sqrt(12 / 15): the width the same
     interval would have with 15 realizations per cell if the percentile
     width scaled as 1 / sqrt(n) at fixed per-realization spread. An
     approximation, stated as one. Printed: the number with W15 <= 2
     delta. It says how many ONSET intervals the step from 12 to 15
     realizations alone would bring within the band's width.
     Worked example: W 0.0240 gives W15 0.02147, still > 0.02; W 0.0220
     gives W15 0.01968 <= 0.02.
  O2 UNRESOLVED BY POSITION AND WIDTH. Per (row, level, kind), the
     UNRESOLVED records split into:
     A  |p| <= delta and W > 2 delta: the estimate is inside the band and
        the interval is wider than the band; its width alone keeps it from
        STABLE.
     B  |p| <= delta and W <= 2 delta: the estimate is inside the band and
        the interval could fit, but it crosses a bound: near the margin.
     C  |p| > delta: the estimate lies beyond the margin; the interval
        reaches back inside the band, which alone keeps it from SHIFTED.
        Printed as C (W > 2 delta) and C (W <= 2 delta).
     |p| = delta exactly counts as inside. Floats as computed, not the
     5-decimal print.
     Worked examples: p +0.004, [-0.015, +0.023], W 0.038: A.
     p +0.008, [-0.001, +0.017], W 0.018: B. p -0.018, [-0.040, +0.004],
     W 0.044: C (W > 2 delta).
     How the counts are read (fixed now): they are quoted as counts, "a of
     N UNRESOLVED are A", and so on. No threshold on a, b or c turns them
     into "width" or "substance". A says the interval is too wide to show
     stability; it does NOT say the true change is inside the band. C says
     the estimate is beyond the margin; it does NOT say the change is real
     (that would be SHIFTED, and it is not).
     Printed for ONSET and, as a reference, CONC and PROBEARM.
  O3 BY OBJECTIVE (ONSET only). Per (level, kind cell or unit,
     objective): STABLE, SHIFTED, UNRESOLVED, not used; A, B, C among the
     UNRESOLVED; median W. Objective: the third field of a cell's label
     (ONSET|regimemap|<objective>|...), a unit's label for units. Pooled
     records have no objective and are not split.
  NULL RATE (O1 to O3): none. They are descriptions; nothing they print
  classifies a quantity for the paper.

PART P  PROBEARM LEAVE-ONE-UNIT-OUT (fixed before the code)
  Target T: row PROBEARM, level L2, quantity "c1 dimension d40-d2", group
  "tau0=0.01", window W-full: the pooled unweighted mean of 12 units
  (objective x law), as rerun_analysis.Stats.family computes it: point =
  mean of the unit points, bootstrap vector = mean of the unit bootstrap
  vectors (each unit's from its cells' own index matrices, kind 71).
  For each unit u of the 12: T without u = the same mean over the other
  11 units. Printed per u: u's own point and interval, T without u's
  point and interval, and hi(T without u) - hi(T).
  READING OF H, fixed now. H: the Rastrigin/centred unit lifts the upper
  end of T past 0.01.
    SUPPORTS H: hi(T without rastrigin/centred) < 0.01 AND, for every
      other unit u, hi(T without u) >= 0.01. Only that unit's removal
      brings the upper end below the margin.
    SUPPORTS H ONLY IN PART (not specific): hi(T without
      rastrigin/centred) < 0.01, and at least one other unit's removal
      also gives hi < 0.01 (those units are named). The upper end sits
      near 0.01 and more than one unit moves it below.
    DOES NOT SUPPORT H: hi(T without rastrigin/centred) >= 0.01.
    H DOES NOT APPLY: hi(T) itself < 0.01 (there is no upper end past
      0.01 to lift; on the committed run hi(T) is +0.01481, so this case
      can arise only in --selftest). Checked first.
  Worked examples: without rastrigin/centred hi +0.0072 and every other
  removal hi between +0.0130 and +0.0160: SUPPORTS H. Without it hi
  +0.0095, without griewank/centred hi +0.0098: SUPPORTS H ONLY IN PART
  (griewank/centred). Without it hi +0.0121: DOES NOT SUPPORT H.
  What it is not: T without u is a pooled mean over 11 units, a different
  estimand. It is never reported as the pooled change and never given a
  STABLE / SHIFTED / UNRESOLVED verdict. T's verdict stays UNRESOLVED, as
  recorded in N46, whatever the reading of H.
  P2 (description only; H is not read on them). The same leave-one-out
  is printed for the other four pooled quantities at L2 that contain the
  shifted cell (PROBEARM|mechanism|rastrigin|d40|centred|tau=0.01) with
  weight +1: "c2 target 0.01-0.5" d=40; "CON(0.01, 0.5) = contrast 7" and
  "CON(0.01, 0.1)", change = d40-d2; "TMM".
  A target not found among the captured families: exit 2.
  NULL RATE: not known. The reading of H is a description of where one
  pooled interval's upper end sits, not a test; it decides nothing for
  the paper.

OUTPUT (printed; nothing written). Header: every parameter, python,
numpy, platform, workers, the sha256 of this script and of every module
it imports from the repository, the log and its sha256. Then the input
readers' sections, gate I, PART O, PART P. No seed is drawn: the only
random numbers are the bootstrap index matrices, rebuilt from the cells'
keys (kind 71) exactly as in the real run. Trajectories are not evolved,
so no per-worker RSS is measured (rule 5 asks for it where trajectories
are evolved); slopes are fitted in a multiprocessing pool (--workers).

EXIT CODES  0 printed; 2 an input problem, gate I failed, or a target is
  missing; 7 DTREF incomplete (A1).

HOW TO RUN (repository root; Python 3.8 to 3.13, NumPy only): the
dtref_analysis.py real-run arguments, the same folders.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse                                                 # noqa: E402
import io                                                       # noqa: E402
import math                                                     # noqa: E402
import platform                                                 # noqa: E402
import sys                                                      # noqa: E402

import numpy as np                                              # noqa: E402

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dtref_analysis as A                                      # noqa: E402

D, RA, rl = A.D, A.RA, A.rl
Stop = A.Stop
ROOT = A.ROOT
DELTA = A.DELTA
BAND = 2 * DELTA
REAL_LOG = "logs/dtref-analysis-real-20261202-2.log"
REAL_LOG_SHA256 = "531812edaf1ecc36f9e931e0f90212420129b828f21db49fa7b4acc34d29c38e"
N_ONSET, N_REF = 12, 15
H_UNIT = "rastrigin/centred"
P_TARGET = ("c1 dimension d40-d2", "tau0=0.01")
P2_TARGETS = (("c2 target 0.01-0.5", "d=40"),
              ("CON(0.01, 0.5) = contrast 7", "change = d40-d2"),
              ("CON(0.01, 0.1)", "change = d40-d2"),
              ("TMM", "change(0.01) - mean(change(0.5), change(0.1))"))

say = A.say
hdr = A.hdr
CAPTURED = {}
BaseStats = A.DStats


class CapStats(BaseStats):
    """dtref_analysis.DStats, unchanged, that also keeps the unit points and vectors of the PART P targets."""

    def family(self, row, quantity, group, units, wlabel, primary, equiv=False, orient=False, note=""):
        if self.lev == 2 and row == "PROBEARM" and wlabel == "W-full" and \
                (quantity, group) in (P_TARGET,) + P2_TARGETS:
            CAPTURED[(quantity, group)] = [(u[0], u[1], np.array(u[2], dtype=float)) for u in units]
        return BaseStats.family(self, row, quantity, group, units, wlabel, primary, equiv, orient, note)


def status_from_expect():
    return dict(((c, f), (A.status_of(float(r)), float(r))) for c, f, r in A.VERDICT_EXPECT)


def run_levels(by_row, res, inst, status):
    """dtref_level at L1 and L2 with CapStats; returns (records, captured output lines)."""
    lines = []
    orig_say, orig_stats = A.say, A.DStats
    A.say = lambda s="": lines.append(s)
    A.DStats = CapStats
    try:
        recs = []
        for lev in A.LEVELS:
            recs.extend(A.dtref_level(by_row, res, inst, lev, status))
    finally:
        A.say, A.DStats = orig_say, orig_stats
    out = []
    for s in lines:
        out.extend(s.split("\n"))
    return recs, out


def log_record_lines(path):
    with io.open(path, "r", encoding="ascii", newline="") as fh:
        lines = [x.rstrip("\r") for x in fh.read().split("\n")]
    start = [i for i, x in enumerate(lines) if x.startswith("L1 (dt ")]
    end = [i for i, x in enumerate(lines) if x.startswith("COUNTS per level")]
    if len(start) != 1 or len(end) != 1 or start[0] > end[0]:
        raise Stop(2, "I: {} does not have one L1 section and one COUNTS section".format(path))
    return [x for x in lines[start[0]:end[0]] if x.startswith("  L1 ") or x.startswith("  L2 ")]


def gate_i(captured, path):
    hdr("GATE I  recomputed DTREF records against the committed log, line for line")
    mine = [x for x in captured if x.startswith("  L1 ") or x.startswith("  L2 ")]
    theirs = log_record_lines(path)
    if mine != theirs:
        n = min(len(mine), len(theirs))
        k = next((i for i in range(n) if mine[i] != theirs[i]), n)
        say("  I FAIL  {} recomputed lines, {} in the log; first difference at record {}".format(
            len(mine), len(theirs), k))
        if k < len(theirs):
            say("    log        {}".format(theirs[k]))
        if k < len(mine):
            say("    recomputed {}".format(mine[k]))
        raise Stop(2, "I: the recomputation does not reproduce {}; nothing is printed from it".format(path))
    say("  I PASS  {} record lines recomputed, each equal to the committed log's".format(len(mine)))


def kind_of(r):
    return r["level"] if r["level"] in ("cell", "unit") else "pooled"


def objective_of(r):
    if kind_of(r) == "cell":
        return r["group"].split("|")[2]
    return r["unit"]


def wid(r):
    return r["hi"] - r["lo"]


def cat_of(r):
    inside = abs(r["point"]) <= DELTA
    wide = wid(r) > BAND
    if inside:
        return "A" if wide else "B"
    return "Cw" if wide else "Cn"


def vword(r):
    return "not used" if r["not_used"] else r["verdict"]


def f5(x):
    return "{:+.5f}".format(x) if np.isfinite(x) else "nan"


def u5(x):
    return "{:.5f}".format(x) if np.isfinite(x) else "nan"


def part_o(recs, tag):
    prim = [r for r in recs if r["role"] == "primary"]
    rows = [x for x in rl.ROWS if any(r["row"] == x for r in prim)]
    hdr("PART O  ONSET PRECISION  (description, no verdict){}".format(tag))
    say("  delta {}; band width 2 delta {}; W = hi - lo of the 95% percentile interval; primary window only".format(
        DELTA, BAND))
    say("\n  O1 WIDTH  (ONSET n {} per cell; CONC and PROBEARM n {}, printed as a reference; the rows differ in "
        "more than n)".format(N_ONSET, N_REF))
    say("  {:<9} {:<4} {:<7} {:>4} {:>9} {:>9} {:>9} {:>9} {:>9} {:>8} {:>8} {:>11}".format(
        "row", "lev", "kind", "n", "W min", "W q25", "W median", "W q75", "W max", "W<=0.02", "W>0.02",
        "W15<=0.02"))
    for row in rows:
        for lev in A.LEVELS:
            for kind in ("cell", "unit", "pooled"):
                g = [r for r in prim if r["row"] == row and r["lev"] == lev and kind_of(r) == kind]
                if not g:
                    continue
                w = np.array([wid(r) for r in g])
                q = np.percentile(w, [25, 50, 75])
                n15 = "-"
                if row == "ONSET":
                    n15 = str(int(np.sum(w * math.sqrt(float(N_ONSET) / N_REF) <= BAND)))
                say("  {:<9} L{:<3} {:<7} {:>4} {:>9} {:>9} {:>9} {:>9} {:>9} {:>8} {:>8} {:>11}".format(
                    row, lev, kind, len(g), u5(w.min()), u5(q[0]), u5(q[1]), u5(q[2]), u5(w.max()),
                    int(np.sum(w <= BAND)), int(np.sum(w > BAND)), n15))
    say("  W15 = W x sqrt({}/{}): the width with {} realizations if width scaled as 1/sqrt(n) at fixed spread "
        "(an approximation; ONSET only)".format(N_ONSET, N_REF, N_REF))
    say("\n  O2 UNRESOLVED BY POSITION AND WIDTH  (A |p|<=delta, W>2delta; B |p|<=delta, W<=2delta; C |p|>delta)")
    say("  {:<9} {:<4} {:<7} {:>11} {:>6} {:>6} {:>12} {:>12}".format(
        "row", "lev", "kind", "UNRESOLVED", "A", "B", "C W>0.02", "C W<=0.02"))
    for row in rows:
        for lev in A.LEVELS:
            for kind in ("cell", "unit", "pooled"):
                g = [r for r in prim if r["row"] == row and r["lev"] == lev and kind_of(r) == kind
                     and vword(r) == "UNRESOLVED"]
                if not [r for r in prim if r["row"] == row and r["lev"] == lev and kind_of(r) == kind]:
                    continue
                cc = dict((k, sum(1 for r in g if cat_of(r) == k)) for k in ("A", "B", "Cw", "Cn"))
                say("  {:<9} L{:<3} {:<7} {:>11} {:>6} {:>6} {:>12} {:>12}".format(
                    row, lev, kind, len(g), cc["A"], cc["B"], cc["Cw"], cc["Cn"]))
    say("  read as counts only: A = too wide to show stability (not: the change is inside the band); "
        "C = estimate beyond the margin (not: the change is real)")
    say("\n  O3 ONSET BY OBJECTIVE  (cell and unit; pooled records have no objective)")
    say("  {:<4} {:<5} {:<10} {:>7} {:>8} {:>11} {:>9} {:>5} {:>5} {:>5} {:>10}".format(
        "lev", "kind", "objective", "STABLE", "SHIFTED", "UNRESOLVED", "not used", "A", "B", "C", "W median"))
    on = [r for r in prim if r["row"] == "ONSET"]
    for lev in A.LEVELS:
        for kind in ("cell", "unit"):
            g0 = [r for r in on if r["lev"] == lev and kind_of(r) == kind]
            for obj in sorted(set(objective_of(r) for r in g0)):
                g = [r for r in g0 if objective_of(r) == obj]
                v = [vword(r) for r in g]
                un = [r for r in g if vword(r) == "UNRESOLVED"]
                say("  L{:<3} {:<5} {:<10} {:>7} {:>8} {:>11} {:>9} {:>5} {:>5} {:>5} {:>10}".format(
                    lev, kind, obj, v.count("STABLE"), v.count("SHIFTED"), v.count("UNRESOLVED"),
                    v.count("not used"), sum(1 for r in un if cat_of(r) == "A"),
                    sum(1 for r in un if cat_of(r) == "B"), sum(1 for r in un if cat_of(r) in ("Cw", "Cn")),
                    u5(float(np.median([wid(r) for r in g])))))


def loo_table(key, units):
    pts = np.array([u[1] for u in units])
    vecs = np.vstack([u[2] for u in units])
    q = RA.pct(vecs.mean(axis=0))
    say("\n  {} | {}  L2 W-full  pooled mean of {} units: {} [{}, {}]".format(
        key[0], key[1], len(units), f5(float(pts.mean())), f5(q["lo"]), f5(q["hi"])))
    say("  {:<22} {:>10} {:>21}   {:>10} {:>21} {:>12}".format(
        "left out", "unit p", "unit [lo, hi]", "pooled p", "pooled [lo, hi] w/o u", "hi change"))
    out = {}
    for i, (lab, p, v) in enumerate(units):
        keep = [j for j in range(len(units)) if j != i]
        qu = RA.pct(v)
        ql = RA.pct(vecs[keep].mean(axis=0))
        pl = float(pts[keep].mean())
        out[lab] = ql["hi"]
        say("  {:<22} {:>10} [{}, {}]   {:>10} [{}, {}] {:>12}".format(
            lab, f5(p), f5(qu["lo"]), f5(qu["hi"]), f5(pl), f5(ql["lo"]), f5(ql["hi"]), f5(ql["hi"] - q["hi"])))
    return out


def part_p(tag):
    hdr("PART P  PROBEARM LEAVE-ONE-UNIT-OUT at L2  (description, no verdict){}".format(tag))
    missing = [k for k in (P_TARGET,) + P2_TARGETS if k not in CAPTURED]
    if missing:
        raise Stop(2, "P: target(s) not found among the captured families: {}".format(missing))
    say("  T without u is a pooled mean over the other units: a different estimand, never reported as the pooled "
        "change, never given a verdict. T's verdict (N46) is unchanged.")
    his = loo_table(P_TARGET, CAPTURED[P_TARGET])
    if H_UNIT not in his:
        raise Stop(2, "P: unit {} is not among the target's units {}".format(H_UNIT, sorted(his)))
    h = his[H_UNIT]
    others = sorted(u for u, x in his.items() if u != H_UNIT and x < DELTA)
    hT = RA.pct(np.vstack([u[2] for u in CAPTURED[P_TARGET]]).mean(axis=0))["hi"]
    if not hT >= DELTA:
        reading = "H DOES NOT APPLY (hi of T is {}, already below {})".format(f5(hT), DELTA)
    elif not h < DELTA:
        reading = "DOES NOT SUPPORT H (hi without {} is {}, not below {})".format(H_UNIT, f5(h), DELTA)
    elif others:
        reading = "SUPPORTS H ONLY IN PART (not specific: removing {} also gives hi below {})".format(
            ", ".join(others), DELTA)
    else:
        reading = "SUPPORTS H (hi without {} is {}; every other removal leaves hi at or above {})".format(
            H_UNIT, f5(h), DELTA)
    say("\n  READING OF H (fixed in the docstring): {}".format(reading))
    say("\n  P2  the same leave-one-out for the other pooled quantities containing the shifted cell (description "
        "only; H is not read on them)")
    for k in P2_TARGETS:
        loo_table(k, CAPTURED[k])


def main():
    ap = argparse.ArgumentParser(description="DTREF precision description (ledger N46); writes nothing")
    ap.add_argument("--dtref", action="append", default=[])
    ap.add_argument("--rerun", action="append", default=[])
    ap.add_argument("--gate", action="append", default=[])
    ap.add_argument("--py-detcheck", action="append", default=[])
    ap.add_argument("--rows", default=A.SCOPE)
    ap.add_argument("--plan", default=D.DEFAULT_PLAN)
    ap.add_argument("--timing", default=",".join(D.DEFAULT_TIMING))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--log", default=REAL_LOG)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    a.timing = [x for x in a.timing.split(",") if x]
    rows = D.parse_rows(a.rows)
    hdr("CBO-GAP dtref_precision  (ledger N46, DTREF PRECISION: description of the real run; no verdict)  "
        "writes nothing")
    say("  python   {}".format(platform.python_version()))
    say("  numpy    {}".format(np.__version__))
    say("  platform {}".format(platform.platform()))
    say("  workers  {}".format(a.workers))
    say("  {:<19} sha256 {}".format("dtref_precision.py", D.sha256_of(os.path.abspath(__file__))))
    for label, path in A.module_hashes():
        say("  {:<19} sha256 {}".format(label, D.sha256_of(path)))
    say("  rows     {}".format(",".join(rows)))
    say("  plan     {}".format(D.base(a.plan)))
    say("  timing   {}".format(",".join(D.base(x) for x in a.timing)))
    say("  delta {}  band 2 delta {}  B {}  bootstrap indices: rerun_analysis.boot_idx(rerunlib.boot_key(cell, "
        "owner), n kept), kind {} (as the real run; no seed drawn)".format(DELTA, BAND, A.B, rl.KIND_BOOT))
    say("  status   rebuilt from dtref_analysis.VERDICT_EXPECT: {}".format(
        "; ".join("{} {} {:.4f}".format(c, f, float(r)) for c, f, r in A.VERDICT_EXPECT)))
    say("  PART P   target {} | {}; H unit {}; P2 {}".format(P_TARGET[0], P_TARGET[1], H_UNIT,
                                                            " ; ".join(" | ".join(k) for k in P2_TARGETS)))
    for f in a.dtref:
        say("  dtref    {}".format(f))
    for f in a.gate:
        say("  gate     {}".format(f))
    for f in a.rerun:
        say("  rerun    {}".format(f))
    for f in a.py_detcheck:
        say("  py-detcheck {}".format(f))
    status = status_from_expect()
    if a.selftest:
        tag = "  SELFTEST: synthetic, not a result"
        say("  mode     SELFTEST (dtref_analysis.synth_E, mu {}; gate I skipped)".format(2 * DELTA))
        cells, _walls, _psha = D.inputs(a)
        rts = D.traj_tasks(cells, rows)
        by_row = dict((row, [c for c in cells if c["row"] == row]) for row in rows)
        E, bad = A.synth_E(rts, 2 * DELTA), set()
    else:
        tag = ""
        if not (a.dtref and a.rerun and a.gate):
            raise Stop(2, "--dtref, --rerun and --gate are required (or --selftest)")
        logp = os.path.join(ROOT, a.log)
        lsha = D.sha256_of(logp)
        say("  log      {} sha256 {}".format(a.log, lsha))
        if lsha != REAL_LOG_SHA256:
            raise Stop(2, "I: {} sha256 {} is not the pinned {}".format(a.log, lsha, REAL_LOG_SHA256))
        cells, _walls, psha = D.inputs(a)
        rts = D.traj_tasks(cells, rows)
        rts_by_tid = dict((rt["tid"], rt) for rt in rts)
        want = set("{}|L{}".format(rt["tid"], lev) for rt in rts for lev in A.LEVELS)
        gates = A.read_gates([os.path.abspath(x) for x in a.gate], ",".join(rows))
        DT, prms = A.read_dtref([os.path.abspath(x) for x in a.dtref], want, rts_by_tid, ",".join(rows))
        p0 = list(prms.values())[0]
        if p0.get("plan_sha256") != psha:
            raise Stop(2, "A0: the --dtref folders' plan_sha256 {} is not the plan's {}".format(
                p0.get("plan_sha256"), psha))
        A.check_python(prms, gates, a.py_detcheck)
        L0 = A.read_l0([os.path.abspath(x) for x in a.rerun], rts_by_tid)
        missing = [rt["tid"] for rt in rts if rt["tid"] not in L0] + \
            [t for t in sorted(want) if t not in DT]
        if missing:
            say("  INCOMPLETE: {} trajectories or tasks missing (A1). Nothing computed. Exit 7.".format(len(missing)))
            return 7
        say("\n  A1 complete: {} L0 rows, {} DTREF tasks".format(len(rts), len(want)))
        bad = A.b_run(rts, L0, DT)
        E = {0: dict((t, A.e_of(r)) for t, r in L0.items())}
        for lev in A.LEVELS:
            E[lev] = dict((rt["tid"], A.e_of(DT["{}|L{}".format(rt["tid"], lev)])) for rt in rts)
        by_row = dict((row, [c for c in cells if c["row"] == row]) for row in rows)
    hdr("SLOPES  every cell-window instance, levels L0, L1, L2, paired (dtref_analysis.phase_slopes)")
    res, inst = A.phase_slopes(by_row, E, bad, a.workers)
    recs, captured = run_levels(by_row, res, inst, status)
    if a.selftest:
        say("\n  SELFTEST: gate I skipped; {} records, {} record lines captured".format(
            len(recs), sum(1 for x in captured if x.startswith("  L1 ") or x.startswith("  L2 "))))
    else:
        gate_i(captured, os.path.join(ROOT, a.log))
    if "ONSET" in rows:
        part_o(recs, tag)
    if "PROBEARM" in rows:
        part_p(tag)
    hdr("dtref_precision done, exit 0  (nothing written; no verdict changed){}".format(tag))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        say("\nSTOP (exit {}): {}".format(e.code, e.msg))
        sys.exit(e.code)
