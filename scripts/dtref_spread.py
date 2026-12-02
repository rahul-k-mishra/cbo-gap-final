"""
dtref_spread.py  --  CBO-GAP: a DESCRIPTION of the per-realization changes
Delta_r behind the DTREF real run's cell arms (ledger N46, DTREF SPREAD).
Written 2026-12-02 to answer a question raised by Claude's own reading of
logs/dtref-precision-20261202.log, at Rahul's instruction. It changes no
verdict. The STABLE / SHIFTED / UNRESOLVED verdicts recorded in N46 stand
whatever this script prints, and it adds no criterion for the paper.

LAPTOP. Reads only; WRITES NOTHING. Every number it prints is computed
from the slopes of the committed real run, recomputed through
dtref_analysis.py's own code. Gate G1 (dtref_precision.py's gate I) and
gate G2 below tie them to the committed log.

THE QUESTION. Claude's reading of the precision run (reply of 2026-12-02):
"a mean of 12 Deltas whose interval is several times wider than 0.02 can
only come from per-realization Deltas that differ by well over 0.01;
each Delta compares one realization with itself, on the same path and the
same start; so individual Rastrigin realizations' fitted slopes do change
under refinement, by more than the margin, even where the mean change is
unresolved." That was argued from widths, not printed. This script prints
the per-realization Deltas' magnitudes directly, so the statement can be
checked and, if it holds, quoted from a log (rule 2).

DEFINITIONS. For a cell arm (cell, diffusion), window W-full (the primary
window; W-ge is a sensitivity window and is not described here), level l
in (1, 2), and realization r among those kept at every level (as in the
real run; B-RUN excluded 0): Delta_r(l) = s_r(l) - s_r(0), s_r(l) the
fitted slope of r's coupled error at level l (dtref_analysis.phase_slopes,
rerun_analysis.fit_slope). delta = 0.01, the DTREF margin.

WHAT THE SPREAD DOES AND DOES NOT LICENSE (fixed before the code)
  LICENSED, with no assumption beyond the definitions:
  I1 "In realization r of cell arm c, the fitted slope at dt' differs from
     the fitted slope at dt 0.01 by more than 0.01." When |Delta_r| >
     delta this is a computed fact, not an estimate. Both slopes are
     deterministic functions of that realization's errors, and B-RUN
     verified the same initial ensemble and the same coarse path at every
     level. The count k of such realizations in a cell arm is exact.
     Worked example: Deltas (+0.002, -0.015, +0.031, +0.000, ...): k counts
     -0.015 and +0.031 (k 2, one positive, one negative).
  I2 The spread route Claude argued from. The population standard
     deviation (ddof 0) of the Deltas of a cell arm cannot exceed delta
     unless some |Delta_r| > delta. Proof: if every |Delta_r| <= delta,
     then mean(Delta^2) <= delta^2, and variance = mean(Delta^2) -
     mean(Delta)^2 <= delta^2. So SD0 > delta implies k >= 1. The converse
     fails: k >= 1 is possible with SD0 <= delta. A wide interval for the
     mean says SD is large, and through I2 that some realization moved by
     more than delta only if SD0 > delta. A width several times 0.02 makes
     that likely but does not prove it. That is why k is printed directly,
     instead of being inferred from the width. Worked example: Deltas
     (+0.012, 0, 0, 0): SD0 0.0052 <= delta, yet k 1.
  WHAT "UNDER REFINEMENT" MEANS (named; a property of the design, not an
     assumption that could fail): the dt' scheme runs on a finer sampling
     of the same Brownian path. The coarse increments are split by a
     Brownian bridge whose extra normals come from an independent stream
     keyed by the task (N46, PAIRING). So Delta_r is the change from
     refining the scheme on a path the finer scheme sees in more detail.
     It is not the change from step size alone with every random input
     held fixed: no such comparison exists, because a finer scheme needs
     more increments. Sentences say "under refinement", never "due to the
     step size alone". The coupled error compares the finite ensemble
     with the reference ensemble at the same level, so Delta_r includes
     the reference's own change.
  NOT LICENSED:
  N1 That the cell arm's MEAN slope, the quantity the paper reports,
     changes by more than delta. Per-realization changes can cancel. The
     mean change is what DTREF's verdict covers, and that verdict stands.
  N2 A rate for the cell: "a fraction p of this cell's realizations
     change by more than delta". As a property of the cell beyond the 12
     or 15 realizations computed, this needs the ASSUMPTION that the
     realizations are independent draws from one distribution per cell
     arm. The seeds are keyed by realization, so this holds by
     construction, but it is still an assumption about what the sample
     represents. It also needs an interval, which this script does not
     print. Counts only.
  N3 That the change is a discretisation bias of the dt 0.01 scheme. On a
     multimodal objective a small change in the dynamics can send
     particles to different basins and move a realization's slope a lot,
     in either direction. Large |Delta_r| shows that the realization-level
     slope is sensitive to refinement. It shows neither the direction of
     any mean effect nor which level is "right". The sign split (k+, k-)
     is printed as description. No criterion is applied to it.
  N4 Anything in continuous time (N46).
  N5 Any attribution of a difference between rows or objectives (to n, to
     the objective, to r): description only.
  NULL RATE: none. Nothing here classifies a quantity for the paper.

STATISTICS (fixed before the code; floats as computed; |Delta_r| = delta
exactly counts as not more than delta)
  S1 PER CELL ARM (rows CONC, PROBEARM, ONSET; levels L1, L2; W-full):
     n (realizations kept), k = #{r: |Delta_r| > delta}, k+ and k- (the
     signs of those), median |Delta_r|, max |Delta_r|, SD0 (ddof 0), SD1
     (ddof 1), mean Delta (equal to the real run's cell point: gate G2).
  S2 AGGREGATES per (row, level, objective), and for ONSET also per
     (level, objective, diffusion): cell arms; N = total realizations;
     K = total k, K+ and K-; cell arms with k >= 1; cell arms with SD0 >
     delta; median over cell arms of the median |Delta_r|. Also per (row,
     level) over all objectives.
     Worked example: two cell arms with (n 12, k 3, median |D| 0.004) and
     (n 12, k 0, median |D| 0.001): N 24, K 3, arms with k >= 1: 1,
     median of medians 0.0025.

GATES (before anything above is printed)
  G1 dtref_precision.gate_i, imported: the 3308 L1 and L2 record lines
     recomputed by dtref_analysis.dtref_level equal the committed log's,
     line for line; the log's sha256 is pinned (531812ed...).
  G2 For every cell arm at L1 and L2 on W-full, the mean of the Deltas
     used here must equal, as a float, the point of the record
     dtref_level produced for that arm (the record gated by G1), and its
     label must match. Any difference: exit 2.
  NULL RATE: deterministic comparisons; they never fire by chance.

--selftest: dtref_analysis.synth_E on the plan's trajectories (mu 0.02).
G1 is skipped, G2 is run, every section is printed with "SELFTEST:
synthetic, not a result".

OUTPUT (printed; nothing written). The header (every parameter, versions,
workers, sha256 of this script and of every repository module it
imports, the log and its sha256), the input readers' sections, G1, G2,
S1 (one line per cell arm and level), S2. No seed is drawn. Trajectories
are not evolved, so no per-worker RSS is measured. Slopes are fitted in a
multiprocessing pool (--workers).

EXIT CODES  0 printed; 2 an input problem or a gate failed; 7 DTREF
  incomplete (A1).

HOW TO RUN (repository root; Python 3.8 to 3.13, NumPy only): the
dtref_analysis.py real-run arguments, the same folders.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_v] = "1"

import argparse                                                 # noqa: E402
import platform                                                 # noqa: E402
import sys                                                      # noqa: E402

import numpy as np                                              # noqa: E402

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dtref_analysis as A                                      # noqa: E402
import dtref_precision as Pr                                    # noqa: E402

D, RA, rl = A.D, A.RA, A.rl
Stop = A.Stop
ROOT = A.ROOT
DELTA = A.DELTA
say = A.say
hdr = A.hdr


def arms(by_row, res, inst, lev):
    """Per cell arm on W-full at level lev, in dtref_level's order: dict with the Deltas."""
    out = []
    for row, c, w, wl, jid in inst:
        if w != "full":
            continue
        r = res[jid]
        for df in c["diffs"]:
            x = r["sl"][lev][df] - r["sl"][0][df]
            out.append({"row": row, "lev": lev, "label": rl.cell_label(c), "obj": c["obj"], "diff": df,
                        "x": np.asarray(x, dtype=float), "n": len(r["kept"]), "M": r["M"]})
    return out


def gate_g2(all_arms, recs, check):
    hdr("GATE G2  per-realization Deltas against the gated cell records (mean = the record's point, as a float)")
    cell_recs = {}
    for r in recs:
        if r["quantity"] == "cell Delta" and r["window"] == "W-full":
            cell_recs.setdefault(r["lev"], []).append(r)
    bad = []
    n = 0
    for lev in A.LEVELS:
        mine = [a for a in all_arms if a["lev"] == lev]
        theirs = cell_recs.get(lev, [])
        if len(mine) != len(theirs):
            bad.append("L{}: {} arms here, {} cell records".format(lev, len(mine), len(theirs)))
            continue
        for a, r in zip(mine, theirs):
            n += 1
            p = float(a["x"].mean()) if a["n"] else float("nan")
            unit = "{} M {} of {}".format(a["diff"], a["n"], a["M"])
            if r["group"] != a["label"] or r["unit"] != unit or not (p == r["point"] or (np.isnan(p) and
                                                                                       np.isnan(r["point"]))):
                bad.append("L{} {} {}: mean {!r} vs record {!r} ({})".format(lev, a["label"], a["diff"], p,
                                                                            r["point"], r["unit"]))
    for b in bad[:10]:
        say("  G2 FAIL " + b)
    if bad:
        raise Stop(2, "G2: {} cell arm(s) differ from the gated records".format(len(bad)))
    say("  G2 PASS  {} cell arms at L1 and L2: label, kept count and mean equal to the gated record{}".format(
        n, "" if check else " (SELFTEST: records not gated by G1)"))


def stats(a):
    x = a["x"]
    ax = np.abs(x)
    big = x[ax > DELTA]
    return {"n": int(x.size), "k": int(big.size), "kp": int(np.sum(big > 0)), "km": int(np.sum(big < 0)),
            "med": float(np.median(ax)) if x.size else float("nan"),
            "max": float(ax.max()) if x.size else float("nan"),
            "sd0": float(np.std(x, ddof=0)) if x.size else float("nan"),
            "sd1": float(np.std(x, ddof=1)) if x.size > 1 else float("nan"),
            "mean": float(x.mean()) if x.size else float("nan")}


def u5(v):
    return "{:.5f}".format(v) if np.isfinite(v) else "nan"


def f5(v):
    return "{:+.5f}".format(v) if np.isfinite(v) else "nan"


def s1(all_arms, tag):
    hdr("S1  PER CELL ARM, W-full: realizations with |Delta_r| > {} (description, no verdict){}".format(DELTA, tag))
    say("  {:<3} {:<9} {:<11} {:>3} {:>3} {:>3} {:>3} {:>10} {:>10} {:>9} {:>9} {:>10}  {}".format(
        "lev", "row", "diffusion", "n", "k", "k+", "k-", "med |D|", "max |D|", "SD0", "SD1", "mean D", "cell"))
    for a in all_arms:
        s = a["s"]
        say("  L{:<2} {:<9} {:<11} {:>3} {:>3} {:>3} {:>3} {:>10} {:>10} {:>9} {:>9} {:>10}  {}".format(
            a["lev"], a["row"], a["diff"], s["n"], s["k"], s["kp"], s["km"], u5(s["med"]), u5(s["max"]),
            u5(s["sd0"]), u5(s["sd1"]), f5(s["mean"]), a["label"]))


def agg_line(name, g):
    N = sum(a["s"]["n"] for a in g)
    K = sum(a["s"]["k"] for a in g)
    Kp = sum(a["s"]["kp"] for a in g)
    Km = sum(a["s"]["km"] for a in g)
    with_k = sum(1 for a in g if a["s"]["k"] >= 1)
    sd_big = sum(1 for a in g if a["s"]["sd0"] > DELTA)
    meds = [a["s"]["med"] for a in g if np.isfinite(a["s"]["med"])]
    mm = float(np.median(meds)) if meds else float("nan")
    say("  {:<40} {:>5} {:>6} {:>6} {:>6} {:>6} {:>9} {:>10} {:>13}".format(
        name, len(g), N, K, Kp, Km, with_k, sd_big, u5(mm)))


def s2(all_arms, tag):
    hdr("S2  AGGREGATES over cell arms, W-full (description, no verdict){}".format(tag))
    say("  {:<40} {:>5} {:>6} {:>6} {:>6} {:>6} {:>9} {:>10} {:>13}".format(
        "group", "arms", "N", "K", "K+", "K-", "arms k>=1", "arms SD0>d", "med med |D|"))
    rows = [x for x in rl.ROWS if any(a["row"] == x for a in all_arms)]
    for row in rows:
        for lev in A.LEVELS:
            g0 = [a for a in all_arms if a["row"] == row and a["lev"] == lev]
            agg_line("{} L{} all objectives".format(row, lev), g0)
            for obj in sorted(set(a["obj"] for a in g0)):
                agg_line("{} L{} {}".format(row, lev, obj), [a for a in g0 if a["obj"] == obj])
            if row == "ONSET":
                for obj in sorted(set(a["obj"] for a in g0)):
                    for df in sorted(set(a["diff"] for a in g0)):
                        g = [a for a in g0 if a["obj"] == obj and a["diff"] == df]
                        if g:
                            agg_line("{} L{} {} {}".format(row, lev, obj, df), g)
    say("  K counts realizations with |Delta_r| > {} (I1: exact, about the realizations computed). Not a rate for "
        "the cell (N2), not a mean change (N1), not a bias (N3).".format(DELTA))


def main():
    ap = argparse.ArgumentParser(description="DTREF per-realization spread description (ledger N46); writes nothing")
    ap.add_argument("--dtref", action="append", default=[])
    ap.add_argument("--rerun", action="append", default=[])
    ap.add_argument("--gate", action="append", default=[])
    ap.add_argument("--py-detcheck", action="append", default=[])
    ap.add_argument("--rows", default=A.SCOPE)
    ap.add_argument("--plan", default=D.DEFAULT_PLAN)
    ap.add_argument("--timing", default=",".join(D.DEFAULT_TIMING))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--log", default=Pr.REAL_LOG)
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    a.timing = [x for x in a.timing.split(",") if x]
    rows = D.parse_rows(a.rows)
    hdr("CBO-GAP dtref_spread  (ledger N46, DTREF SPREAD: per-realization Deltas of the real run; no verdict)  "
        "writes nothing")
    say("  python   {}".format(platform.python_version()))
    say("  numpy    {}".format(np.__version__))
    say("  platform {}".format(platform.platform()))
    say("  workers  {}".format(a.workers))
    say("  {:<19} sha256 {}".format("dtref_spread.py", D.sha256_of(os.path.abspath(__file__))))
    say("  {:<19} sha256 {}".format("dtref_precision.py", D.sha256_of(Pr.__file__)))
    for label, path in A.module_hashes():
        say("  {:<19} sha256 {}".format(label, D.sha256_of(path)))
    say("  rows     {}".format(",".join(rows)))
    say("  plan     {}".format(D.base(a.plan)))
    say("  timing   {}".format(",".join(D.base(x) for x in a.timing)))
    say("  delta {}  window W-full  levels L1, L2 against L0  |Delta_r| = delta counts as not more (no seed drawn; "
        "no bootstrap used)".format(DELTA))
    for f in a.dtref:
        say("  dtref    {}".format(f))
    for f in a.gate:
        say("  gate     {}".format(f))
    for f in a.rerun:
        say("  rerun    {}".format(f))
    for f in a.py_detcheck:
        say("  py-detcheck {}".format(f))
    status = Pr.status_from_expect()
    if a.selftest:
        tag = "  SELFTEST: synthetic, not a result"
        say("  mode     SELFTEST (dtref_analysis.synth_E, mu {}; G1 skipped)".format(2 * DELTA))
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
        if lsha != Pr.REAL_LOG_SHA256:
            raise Stop(2, "G1: {} sha256 {} is not the pinned {}".format(a.log, lsha, Pr.REAL_LOG_SHA256))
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
        missing = [rt["tid"] for rt in rts if rt["tid"] not in L0] + [t for t in sorted(want) if t not in DT]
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
    recs, captured = Pr.run_levels(by_row, res, inst, status)
    if a.selftest:
        say("\n  SELFTEST: G1 skipped; {} records".format(len(recs)))
    else:
        Pr.gate_i(captured, os.path.join(ROOT, a.log))
    all_arms = []
    for lev in A.LEVELS:
        all_arms.extend(arms(by_row, res, inst, lev))
    gate_g2(all_arms, recs, not a.selftest)
    for x in all_arms:
        x["s"] = stats(x)
    s1(all_arms, tag)
    s2(all_arms, tag)
    hdr("dtref_spread done, exit 0  (nothing written; no verdict changed){}".format(tag))
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        say("\nSTOP (exit {}): {}".format(e.code, e.msg))
        sys.exit(e.code)
