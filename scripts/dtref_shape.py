"""DTREF shape measurement (ledger N46, SHAPE MEASUREMENT): which null-fixture law
the measured distribution of the per-realization Deltas licenses. Pre-registered
2026-11-30, before any DTREF shard was fetched; approved by Rahul the same day.
Writes nothing.

WHY
  dtref_analysis.py's null fixture (N46, NULL FIXTURE FAMILIES) puts every
  STABLE null rate above the 0.05 ceiling only through its lognormal law
  (centred lognormal, sigma 0.75, unit variance): a stress law chosen by
  Claude and fitted to nothing (logs/dtref-analysis-null-nf12000-20261128.log).
  Whether the real Deltas are that skewed decides whether the law belongs
  in the fixture. This script measures it, on the shape of the Deltas
  only, under a rule fixed before any row is read.

DATA
  Every DTREF shard folder of the queue (all 10; A1 completeness is
  required, exit 7 otherwise) with its gate folder(s) and the six rerun
  folders of the L0 rows, admitted exactly as dtref_analysis.py admits
  them (its readers, imported: A0, A0-PY, L0 admission, A1, B-RUN). The
  drill and shard 0 alone cannot be used: shard 0 holds one to three
  realizations of each unit and no whole cell (N46, SHAPE MEASUREMENT).
  Per-realization S-slopes by dtref_analysis.phase_slopes (imported): for
  each distinct (cell, window) computation, each diffusion, the
  realizations kept at every level (B-RUN and bad points excluded, as the
  analysis excludes them). A unit is (cell, diffusion, window); a shared
  cell is counted once. For level l in (1, 2) the unit's Deltas are
  D_r = S_r(l) - S_r(0), r over its kept realizations, n = their number.

STATISTICS (per unit, location and scale free)
  m_k = mean((D - mean(D))^k); g1 = m3 / m2^1.5 (sample skewness);
  g2 = m4 / m2^2 - 3 (sample excess kurtosis). A unit with n < 8 or
  m2 = 0 is EXCLUDED (counted, not used).
  Worked example: D = (0, 0, 0, 1) gives mean 0.25, m2 0.1875,
  m3 0.09375, m4 0.08203; g1 = 1.1547, g2 = -0.6667.
  Sets: units grouped by (level, window W-full or W-ge, design n M = 15
  for CONC and PROBEARM, 12 for ONSET); m = the number of sets present
  (at most 8). Per set, over its non-excluded units:
    T1 = median |g1|
    T2 = fraction of units with |g1| > q(n), q(n) the 97.5th percentile
         of |g1| under t3 at the unit's n (simulated, 200000 draws per n)
    K  = median g2
  NOTHING ELSE about the Deltas is printed: no mean, no interval, no
  location, no per-unit value. The script reads the rows that carry the
  verdicts and prints only their shape.

REFERENCE (simulated here; seeds SeedSequence((20261128, 104, ...)),
  kind 104 used by no other script)
  For each set and each fixture law (normal, t3, lognormal sigma 0.75,
  each scaled to unit variance by dtref_analysis.noise, imported), R =
  2000 synthetic sets (drawn in blocks of 100, the block start in the
  seed) with the same list of unit sizes n as the set's non-excluded
  units; T1, T2, K computed on each exactly as above.
  Envelope percentile P = 100 (1 - 0.05 / m) (Bonferroni over sets: a
  symmetric truth passes every set with probability at least 0.95).
  E_t3 = the P-th percentile of T1, T2, K under t3; E_ln = the P-th
  percentile of T1 and T2 under lognormal. POWER = the fraction of the R
  lognormal sets that satisfy T1 <= E_t3(T1), T2 <= E_t3(T2) and
  K <= E_t3(K) (lognormal data the test would call symmetric). The normal
  law's percentiles are printed for reference and decide nothing.

RULE (fixed 2026-11-30, before any row is read)
  Per set, in this order:
    SYMMETRIC       T1 <= E_t3(T1), T2 <= E_t3(T2), K <= E_t3(K), POWER
                    <= 0.05 and EXCLUDED <= 5% of the set's units.
    SKEWED BEYOND   T1 > E_ln(T1) or T2 > E_ln(T2).
    LOGNORMAL STAYS otherwise (skew present and covered by lognormal
                    0.75; or kurtosis above t3's envelope; or POWER >
                    0.05; or EXCLUDED > 5%: the set cannot license
                    dropping lognormal). The reason is printed.
  Overall: the worst set (SYMMETRIC < LOGNORMAL STAYS < SKEWED BEYOND).
  Consequences (N46):
    SYMMETRIC       lognormal is dropped from the null fixture for all
                    three families; the rates are reread from
                    logs/dtref-analysis-null-nf12000-20261128.log without
                    the lognormal rows (the normal and t3 rows are
                    unchanged, no new fixture run).
    LOGNORMAL STAYS lognormal stays; option (a) interval or (d)
                    estimand (N46).
    SKEWED BEYOND   the fixture's worst law understates the data; no
                    STABLE verdict is usable until a fixture law at least
                    as skewed has been run, in addition to (a) or (d).
  Worked example (illustrative values, not from any run): m = 4, P 98.75;
  a set with T1 0.41, T2 0.031, K 0.20 against E_t3 (0.47, 0.052, 0.95),
  E_ln (0.88, 0.21), POWER 0.000, EXCLUDED 0 of 288: SYMMETRIC. A second
  set with T1 0.62: not SYMMETRIC, not beyond E_ln: LOGNORMAL STAYS
  (skew). Overall LOGNORMAL STAYS.

LIMITATION (part of the rule, N46; any manuscript sentence resting on a
  SYMMETRIC outcome must carry it)
  At n 12 and 15 the sampling distribution of g1 under t3 is wide, so the
  t3 envelope is generous: a skew smaller than lognormal 0.75's but large
  enough to lift fixture rows above the 0.05 ceiling could pass as
  SYMMETRIC. POWER is measured against lognormal 0.75 only. SYMMETRIC
  means the Deltas are consistent with the fixture's symmetric laws, not
  that they are unskewed, and the law is chosen after the rows exist
  (mechanically, by this rule).

SELFTEST (--selftest; synthetic units only, no run read)
  Builds sets of 288 units at n 15 and 180 at n 12 from one law and runs
  the classifier: normal and t3 data must give SYMMETRIC, lognormal 0.75
  data must not. Seeds kind 104 with a distinct branch. Exit 0 if all three
  agree, 1 otherwise.

EXIT CODES  0 printed (also --selftest when it agrees); 1 selftest
  disagrees; 2 an input problem; 7 A1 incomplete (not all shards).

HOW TO RUN (repository root; Python 3.8 to 3.13, NumPy only)
    python -B scripts/dtref_shape.py --selftest --workers 2
    python -B scripts/dtref_shape.py --workers 2 \\
        --dtref runs/<shard folder> ... (all ten) \\
        --gate runs/<gate folder> \\
        --rerun runs/<each of the six rerun folders dtref_analysis.py names>
  with --py-detcheck LOG per python version when the shards span two.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse                                                 # noqa: E402
import multiprocessing                                          # noqa: E402
import platform                                                 # noqa: E402
import sys                                                      # noqa: E402

import numpy as np                                              # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import dtref_analysis as DA                                     # noqa: E402

D, RA, rl, RR, C5A = DA.D, DA.RA, DA.rl, DA.RR, DA.C5A
Stop = DA.Stop
say, hdr = DA.say, DA.hdr

SEED = (20261128, 104)
R_REF = 2000
R_BLOCK = 100
Q_DRAWS = 200000
N_MIN = 8
EXCL_MAX = 0.05
POWER_MAX = 0.05
ALPHA = 0.05
LAWS = DA.NULL_LAWS
RANK = {"SYMMETRIC": 0, "LOGNORMAL STAYS": 1, "SKEWED BEYOND": 2}


def moments(x):
    """g1, g2 along the last axis (population central moments)."""
    d = x - x.mean(axis=-1, keepdims=True)
    m2 = (d ** 2).mean(axis=-1)
    m3 = (d ** 3).mean(axis=-1)
    m4 = (d ** 4).mean(axis=-1)
    with np.errstate(divide="ignore", invalid="ignore"):
        return m3 / m2 ** 1.5, m4 / m2 ** 2 - 3.0, m2


def draws(rng, law, shape):
    flat = int(np.prod(shape))
    return DA.noise(rng, law, flat).reshape(shape)


def q975(n):
    rng = np.random.default_rng(np.random.SeedSequence(list(SEED) + [1, n]))
    g1, _g2, _m2 = moments(draws(rng, "t3", (Q_DRAWS, n)))
    return float(np.percentile(np.abs(g1), 97.5))


def stats(g1, g2, ns, Q):
    """T1, T2, K along the last axis; g1, g2 (..., U), ns (U,)."""
    q = np.array([Q[n] for n in ns])
    return (np.median(np.abs(g1), axis=-1), np.mean(np.abs(g1) > q, axis=-1), np.median(g2, axis=-1))


def ref_task(a):
    skey, li, ns, Q = a
    by_n = {}
    for i, n in enumerate(ns):
        by_n.setdefault(n, []).append(i)
    G1 = np.empty((R_REF, len(ns)))
    G2 = np.empty((R_REF, len(ns)))
    for n in sorted(by_n):
        idx = by_n[n]
        for b0 in range(0, R_REF, R_BLOCK):
            rng = np.random.default_rng(np.random.SeedSequence(list(SEED) + [2] + list(skey) + [li, n, b0]))
            g1, g2, _m2 = moments(draws(rng, LAWS[li], (min(R_BLOCK, R_REF - b0), len(idx), n)))
            G1[b0:b0 + R_BLOCK, idx] = g1
            G2[b0:b0 + R_BLOCK, idx] = g2
    return (skey, li), stats(G1, G2, ns, Q)


def classify(sets, workers, Q):
    """sets: {skey: {"g1": array, "g2": array, "n": list, "excl": int, "units": int, "label": str}}."""
    m = len(sets)
    P = 100.0 * (1.0 - ALPHA / m)
    jobs = [(sk, li, list(sets[sk]["n"]), Q) for sk in sorted(sets) for li in range(len(LAWS))]
    pool = multiprocessing.Pool(processes=workers)
    try:
        ref = dict(pool.map(ref_task, jobs, chunksize=1))
    finally:
        pool.close()
        pool.join()
    say("  sets m {}; envelope percentile P = 100 (1 - {} / m) = {:.4f}; R {} per law and set".format(
        m, ALPHA, P, R_REF))
    out = {}
    for sk in sorted(sets):
        s = sets[sk]
        T1, T2, K = stats(s["g1"][None, :], s["g2"][None, :], s["n"], Q)
        T1, T2, K = float(T1[0]), float(T2[0]), float(K[0])
        env = dict((LAWS[li], [float(np.percentile(v, P)) for v in ref[(sk, li)]]) for li in range(len(LAWS)))
        et3, eln = env["t3"], env["lognormal"]
        l1, l2, lk = ref[(sk, LAWS.index("lognormal"))]
        power = float(np.mean((l1 <= et3[0]) & (l2 <= et3[1]) & (lk <= et3[2])))
        ef = s["excl"] / float(s["units"]) if s["units"] else 1.0
        why = []
        if T1 > et3[0]:
            why.append("T1 above t3 envelope (skew)")
        if T2 > et3[1]:
            why.append("T2 above t3 envelope (skewed tail of units)")
        if K > et3[2]:
            why.append("K above t3 envelope (kurtosis)")
        if power > POWER_MAX:
            why.append("POWER {:.4f} > {}".format(power, POWER_MAX))
        if ef > EXCL_MAX:
            why.append("EXCLUDED {:.4f} > {}".format(ef, EXCL_MAX))
        if not why:
            br = "SYMMETRIC"
        elif T1 > eln[0] or T2 > eln[1]:
            br = "SKEWED BEYOND"
        else:
            br = "LOGNORMAL STAYS"
        out[sk] = br
        say("\n  SET {}: units {}  excluded {} ({:.4f})  used {}".format(s["label"], s["units"], s["excl"], ef,
                                                                       len(s["n"])))
        say("    measured  T1 {:.4f}  T2 {:.4f}  K {:+.4f}".format(T1, T2, K))
        for law in LAWS:
            say("    P-th pct under {:<9}  T1 {:.4f}  T2 {:.4f}  K {:+.4f}{}".format(
                law, env[law][0], env[law][1], env[law][2], "  (reference only)" if law == "normal" else ""))
        say("    POWER (lognormal sets called symmetric) {:.4f}".format(power))
        say("    BRANCH {}{}".format(br, "" if br == "SYMMETRIC" else ": " + "; ".join(why)))
    overall = max(out.values(), key=lambda b: RANK[b])
    return overall, out


def units_from(res, inst):
    """g1, g2 per unit, grouped into sets; one unit per (distinct computation, diffusion, level)."""
    wl_of = {}
    for _row, _c, _w, wl, jid in inst:
        wl_of[jid] = wl
    sets = {}
    for jid in sorted(res, key=str):
        r = res[jid]
        wl = wl_of[jid]
        for lev in DA.LEVELS:
            for df in sorted(r["sl"][lev]):
                skey = (lev, 0 if wl == "W-full" else 1, r["M"])
                s = sets.setdefault(skey, {"g1": [], "g2": [], "n": [], "excl": 0, "units": 0,
                                           "label": "L{} {} M {}".format(lev, wl, r["M"])})
                s["units"] += 1
                x = r["sl"][lev][df] - r["sl"][0][df]
                if x.size < N_MIN:
                    s["excl"] += 1
                    continue
                g1, g2, m2 = moments(x)
                if not (m2 > 0 and np.isfinite(g1) and np.isfinite(g2)):
                    s["excl"] += 1
                    continue
                s["g1"].append(float(g1))
                s["g2"].append(float(g2))
                s["n"].append(int(x.size))
    for s in sets.values():
        s["g1"], s["g2"] = np.array(s["g1"]), np.array(s["g2"])
    return sets


def selftest(workers, Q):
    hdr("SELFTEST (synthetic units; no run read)")
    ok = True
    for li, law in enumerate(LAWS):
        sets = {}
        for M, U in ((15, 288), (12, 180)):
            rng = np.random.default_rng(np.random.SeedSequence(list(SEED) + [3, li, M]))
            g1, g2, _m2 = moments(draws(rng, law, (U, M)))
            sets[(1, 0, M)] = {"g1": g1, "g2": g2, "n": [M] * U, "excl": 0, "units": U,
                               "label": "selftest {} M {}".format(law, M)}
        overall, _ = classify(sets, workers, Q)
        want = law != "lognormal"
        agree = (overall == "SYMMETRIC") == want
        ok = ok and agree
        say("\n  SELFTEST law {:<9} overall {:<16} expected {:<20} {}".format(
            law, overall, "SYMMETRIC" if want else "not SYMMETRIC", "agrees" if agree else "DISAGREES"))
    hdr("dtref_shape --selftest {}".format("agrees, exit 0" if ok else "DISAGREES, exit 1"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="DTREF shape measurement (ledger N46); writes nothing")
    ap.add_argument("--dtref", action="append", default=[])
    ap.add_argument("--rerun", action="append", default=[])
    ap.add_argument("--gate", action="append", default=[])
    ap.add_argument("--py-detcheck", action="append", default=[])
    ap.add_argument("--rows", default=DA.SCOPE)
    ap.add_argument("--plan", default=D.DEFAULT_PLAN)
    ap.add_argument("--timing", default=",".join(D.DEFAULT_TIMING))
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--archive", default=None)
    ap.add_argument("--outdir", default=None)
    a = ap.parse_args()
    a.timing = [x for x in a.timing.split(",") if x]
    rows = D.parse_rows(a.rows)
    hdr("CBO-GAP dtref_shape  (ledger N46: SHAPE MEASUREMENT, pre-registered 2026-11-30)  writes nothing")
    say("  python   {}".format(platform.python_version()))
    say("  numpy    {}".format(np.__version__))
    say("  platform {}".format(platform.platform()))
    say("  workers  {}".format(a.workers))
    for label, path in (("dtref_shape.py", os.path.abspath(__file__)), ("dtref_analysis.py", DA.__file__),
                        ("dtref.py", D.__file__), ("rerun_analysis.py", RA.__file__), ("rerunlib.py", rl.__file__)):
        say("  {:<17} sha256 {}".format(label, D.sha256_of(path)))
    say("  rows     {}".format(",".join(rows)))
    say("  seeds SeedSequence(({}, {}, ...)); R {}; q(n) from {} t3 draws; n min {}; excluded max {}; "
        "power max {}; alpha {} (Bonferroni over sets)".format(SEED[0], SEED[1], R_REF, Q_DRAWS, N_MIN, EXCL_MAX,
                                                              POWER_MAX, ALPHA))
    say("  laws {} (dtref_analysis.noise)".format(",".join(LAWS)))
    for f in a.dtref:
        say("  dtref    {}".format(f))
    for f in a.gate:
        say("  gate     {}".format(f))
    for f in a.rerun:
        say("  rerun    {}".format(f))
    for f in a.py_detcheck:
        say("  py-detcheck {}".format(f))
    Q = dict((n, q975(n)) for n in range(N_MIN, 16))
    say("  q(n) = 97.5th pct of |g1| under t3: " + ", ".join("n {} {:.4f}".format(n, Q[n]) for n in sorted(Q)))
    if a.selftest:
        return selftest(a.workers, Q)
    if not (a.dtref and a.rerun and a.gate):
        raise Stop(2, "--dtref, --rerun and --gate are required (or --selftest)")
    cells, _walls, psha = D.inputs(a)
    rts = D.traj_tasks(cells, rows)
    rts_by_tid = dict((rt["tid"], rt) for rt in rts)
    want = set("{}|L{}".format(rt["tid"], lev) for rt in rts for lev in DA.LEVELS)
    gates = DA.read_gates([os.path.abspath(x) for x in a.gate], ",".join(rows))
    DT, prms = DA.read_dtref([os.path.abspath(x) for x in a.dtref], want, rts_by_tid, ",".join(rows))
    p0 = list(prms.values())[0]
    if p0.get("plan_sha256") != psha:
        raise Stop(2, "A0: the --dtref folders' plan_sha256 {} is not the plan's {}".format(
            p0.get("plan_sha256"), psha))
    DA.check_python(prms, gates, a.py_detcheck)
    L0 = DA.read_l0([os.path.abspath(x) for x in a.rerun], rts_by_tid)
    hdr("A1  completeness (the rule reads all shards)")
    ok = True
    for row in rows:
        mine = [rt for rt in rts if rt["scope_row"] == row]
        have0 = sum(1 for rt in mine if rt["tid"] in L0)
        have = sum(1 for rt in mine for lev in DA.LEVELS if "{}|L{}".format(rt["tid"], lev) in DT)
        good = have0 == len(mine) and have == 2 * len(mine)
        ok = ok and good
        say("  {:<9} trajectories {:>5}  L0 present {:>5}  DTREF tasks {:>5} of {:>5}  {}".format(
            row, len(mine), have0, have, 2 * len(mine), "complete" if good else "INCOMPLETE"))
    if not ok:
        say("\n  INCOMPLETE: measurement refused (A1). Nothing computed. Exit 7.")
        return 7
    bad = DA.b_run(rts, L0, DT)
    E = {0: dict((t, DA.e_of(r)) for t, r in L0.items())}
    for lev in DA.LEVELS:
        E[lev] = dict((rt["tid"], DA.e_of(DT["{}|L{}".format(rt["tid"], lev)])) for rt in rts)
    by_row = dict((row, [c for c in cells if c["row"] == row]) for row in rows)
    hdr("SLOPES (dtref_analysis.phase_slopes)")
    res, inst = DA.phase_slopes(by_row, E, bad, a.workers)
    sets = units_from(res, inst)
    hdr("SHAPE PER SET AND RULE")
    overall, _per = classify(sets, a.workers, Q)
    cons = {"SYMMETRIC": "lognormal dropped from the null fixture; rates reread from "
                         "logs/dtref-analysis-null-nf12000-20261128.log without the lognormal rows",
            "LOGNORMAL STAYS": "lognormal stays; option (a) interval or (d) estimand (N46)",
            "SKEWED BEYOND": "the fixture's worst law understates the data; no STABLE verdict usable until a "
                             "law at least as skewed is run, plus (a) or (d)"}[overall]
    hdr("OVERALL {}: {}".format(overall, cons))
    if overall == "SYMMETRIC":
        say("  LIMITATION (N46): the t3 envelope is generous at n 12 and 15; a skew smaller than lognormal 0.75's")
        say("  but large enough to lift rows above the ceiling could pass; POWER covers lognormal 0.75 only.")
    hdr("dtref_shape done, exit 0  (nothing written)")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Stop as e:
        say("\nSTOP (exit {}): {}".format(e.code, e.msg))
        sys.exit(e.code)
