"""
refcheck.py  --  CBO-GAP: mechanical check of file-and-line citations in the N46 and N47 logs

Ledger N47, REFERENCE VERIFICATION (2026-12-06; Rahul's instruction, PART 3).
Design note: logs/refcheck-design-20261206.log.

WHY
---
Three line-reference errors surfaced in two days: the bibliography lines of
logs/tex52-citations-20261205.log two lines high and copied onward; the
mkfig5.py lines of logs/r2-label-audit-20261203.log forty lines high;
regimemap.sigma_of cited as 160 to 165 where it is 162 to 167. The editing
pass will be driven by such citations, so they are checked by a program,
not by eye.

WHAT IT DOES
------------
1. SCOPE. Reads every file directly under --logs-dir (default logs/) and
   keeps a log iff its HEADER (its first 60 lines) contains, case ignored,
   each of the words "python", "numpy", "platform" and "worker" (the
   CLAUDE.md rule 5 header) AND the token N46 or N47 (regex \bN4[67]\b,
   case kept). Every other log that mentions N46 or N47 anywhere is listed
   as "not in scope" with the reason, so nothing is dropped silently.
   EXCLUDED: a log whose header contains "CBO-GAP refcheck" (this script's
   own console logs and its design note). They report citations rather
   than make them, and the selftest log quotes synthetic paths that are
   not in the repository; they are listed as OUT with that reason.
   EXCLUDED: a log whose header contains "CBO-GAP refcheck triage" (a hand
   triage of a refcheck pass, e.g. logs/refcheck-triage-20261206.log, line
   2 of which begins with that marker). It is tested before the marker
   above and listed as OUT with its own reason. Why it exists: a triage
   log records citations rather than making them; it repeats verbatim the
   cited forms it classifies, so re-reading it would produce mismatches
   that are copies of ones already classified, and every later triage
   log would do the same to its predecessor. Matched by the header marker,
   never by file name (added 2026-12-06, ledger N47 REFERENCE
   VERIFICATION, TRIAGE EXCLUSION; logs/refcheck-triage-exclusion-
   20261206.log). The marker contains "CBO-GAP refcheck", so the triage
   log was already OUT before this rule, under the wrong reason; the rule
   changes the reason and puts the case under test, not the scope.
   Worked example: a log whose line 1 is "CBO-GAP refcheck triage (N47)"
   followed by a rule 5 header is OUT with the triage reason; a log whose
   line 1 is "CBO-GAP refcheck (N47)" is OUT with the self reason.
   Worked example: a log whose line 6 reads "python 3.12.3  numpy 2.5.3
   platform Linux ...  workers 2" and whose line 2 reads "... (N47)" is in
   scope; a kgrun log with no "numpy" in its first 60 lines is not, even
   if line 200 says N46.

2. EXTRACTION (a worker pool over logs). A CITATION is a file reference
   followed by one or more line numbers or line ranges. Recognised forms:
     PATH:N  PATH:N-M                       e.g. zenodo-v1/mkfig5.py:69
     PATH N  PATH N-M  PATH N to M          e.g. zenodo-v1/regimemap.py 162 to 167
     PATH line N  PATH lines N to M  PATH (line N   e.g. scripts/rerunlib.py (line 430
     lists: PATH N, M, K-L and P            e.g. partm.py 212, 256
     WORDS FORM: PATH W1 [W2 [W3]] (N ...   e.g. regimemap.py fit_slope (191-196)
                                                 rerun_analysis.py rmap_panel (1166-1167)
     ALIAS N (same number forms, no colon)  e.g. tex 545, ledger 8950, R2 104
   WORDS FORM (added 2026-12-06, after the first selftest). Tried only when
   neither PATH:N nor PATH N matches right after the path. One to three
   WORDS, each a run of letters, digits, "_" and "." that starts with a
   letter or "_", separated from the path, from each other and from the
   opening "(" by spaces or tabs; then "(" and the same number forms as
   PATH N (optionally "line"/"lines" first), lists included. Rejected if
   any word is a file name (ends in one of the extensions below) or an
   alias of the log, so a number is never given to a file named before
   another file ("mkfig4.py reads regimemap_M_summary.csv (line 8)" cites
   regimemap_M_summary.csv 8 only). Not on PATH: aliases, and no "(":
   "partm.py docstring 35" is not extracted (it is listed under NOT
   EXTRACTED). Worked examples: "regimemap.py fit_slope (191-196)" gives
   regimemap.py 191 to 196; "src/alpha.py the sigma_of helper (5)" gives
   src/alpha.py 5 (three words); "src/alpha.py is the sigma_of helper (5)"
   gives nothing (four words) and is listed under NOT EXTRACTED;
   "rerun_analysis.py rmap_panel (round 2)" gives nothing ("round" is not
   a number). NULL RATE (words form): under the null "the number is not a
   line of that file" the form fires on any PATH W (N pattern, e.g.
   "gammafit.py with feature_version (3, 8)" gives gammafit.py 3 and 8.
   Not bounded; such a false citation carries no quote of that file, so it
   is MISMATCH or NOQUOTE and printed in full, never MATCH unless the
   attributed quote is on those lines.
   PATH is a token of letters, digits, "_", ".", "-" and "/" ending in one
   of the extensions .py .log .tex .csv .md .txt .json .yml .yaml .sh
   .service .timer .sha256 .lock .bib .cfg .toml, not preceded by "/",
   "~", a word character, "." or "-" (so absolute paths such as
   /kaggle/input/... and home paths ~/cbo-refs/... are never citations:
   they are not files of the repository). N-M ranges take "-" or an en
   dash with no space around it; "to" ranges take spaces.
   A number is NOT a line number when it is followed directly by ".digit"
   (a decimal, 1.24), by "-digit" after a range (a date, 2026-12-05), by a
   letter, "_", "%" or "/" (a hash or unit, 2d62bea8, 5MB, 1/2), or by a
   space and one of the words lines, rows, pages, bytes, files, entries,
   chars, MB, KB, GB, s (a count: "mkfig5.py 43 lines").
   Worked example: "zenodo-v1/regimemap.py 162-167: docstring" gives one
   citation, path zenodo-v1/regimemap.py, range 162 to 167;
   "scripts/gammafit.py 2d62bea8" gives none; "x.py 2026-12-05" gives none.
   ALIASES. Two defaults: tex = manuscript/sn-article.tex, ledger =
   notes/DEFECT_LEDGER.md. A log may define more: "NAME = PATH" with NAME a
   capital letter followed by at most three letters or digits (S, R2, L1),
   anywhere in the log; the alias then applies to the whole log. An alias
   is matched only as a separate word ("sn-article.tex 542" is a PATH
   citation, never also a "tex 542" citation).
   BARE OR PARTIAL PATHS ("mkfig5.py:69", "cbo-gap/logs_reboot.log 91").
   Resolved in this order: (a) the token itself is a path in the tree;
   (b) the nearest EARLIER mention in the same log of a longer path ending
   in "/" + token that is in the tree; (c) exactly one path in the tree
   ends in "/" + token; otherwise UNRESOLVABLE (ambiguous or missing).
   Worked example: a log that says "zenodo-v1/mkfig5.py:42" on line 20 and
   "mkfig5.py:69" on line 56 resolves the second to zenodo-v1/mkfig5.py by
   (b), even if round1-zip/ also holds a mkfig5.py.
   NOT EXTRACTED (added 2026-12-06). A citation the rules above do not
   recognise yields no citation, so without this list it would appear
   nowhere in the report: under-extraction would be silent. Every
   CANDIDATE that yields no citation is therefore listed, by log line.
   A candidate is
     (a) a file token: letters, digits, "_", ".", "-", "~" and "/" ending
         in one of the extensions, absolute and home paths included
         (/kaggle/x.py, ~/x/alpha.py), not itself the path of an
         extracted citation; listed iff a NUMBER occurs on its log line
         outside the token, or on the next log line when the token is the
         last text on its line (only spaces or , ; : ( after it), or on
         the previous log line when the token is the first text on its
         line;
     (b) an alias word (as matched for citations, outside file tokens),
         not the start of an extracted citation; listed iff a NUMBER
         occurs after it on its log line.
   A NUMBER is a run of digits with no letter, digit, "_" or "." directly
   before it and no letter, digit or "_" directly after it ("[T10]",
   "2d62bea8" and "N47" hold none; "2026-12-05", "1.5", "(5" do).
   Worked examples: "src/alpha.py 10 lines long" (a count) is listed;
   "partm.py docstring 35:" is listed; "zenodo-v1/partm.py" ending a line
   whose next line is "    (212, 256)" is listed; "Q = src/alpha.py
   defines an alias  [T10]" is not (no number).
   The count of listed log lines is printed beside the four classes; it is
   not a class and does not enter the CLEAN verdict, because real logs
   hold many lines naming a file next to a number that is not a line
   number (versions, dates, counts), so a verdict on it would never be
   clean and would say nothing. The list is the instrument: every listed
   line that the editing pass uses is checked by hand.
   NULL RATE (NOT EXTRACTED): under the null "this candidate is not a
   citation" it is listed whenever a number is near it: not bounded, a
   false listing costs one reading. Under the null "this candidate is a
   citation the rules miss" it is missed only if no number is on its
   line or, at the line's edge, on the adjacent line: a citation whose
   number is two or more log lines away from the file name. Measured on
   the selftest fixture: planted unextracted lines, all listed (T6).

3. QUOTES. A quote is attributed to a citation, and the citation is then
   checked against it, as follows.
   - Double-quoted spans "..." (straight quotes paired within each log
     line; at most 3 log lines and 400 characters) and typographic spans
     “...”; a straight quote left open on one line closes on the next
     line with an odd count of quotes (at most 3 lines), else is dropped,
     so one stray quote never shifts later pairs. Single-quoted spans '...' only within one line, at least 4
     characters, with no word character on either outer side (so the
     apostrophes of "tex 52's" and "Rahul's" never open a quote).
   - A quote is attributed to the citation on the same log line (the line
     where the quote opens) that ends nearest before the quote's start; if
     none ends before it on that line, to the nearest citation starting
     after it on that line; if the line has no citation, the quote is not
     attributed to anything.
   - TABLE FORM: a citation that is the first text on its log line and is
     followed by 3 or more spaces and further text takes that further text
     (to end of line, stripped) as a quote, unless a quoted span on that
     line is already attributed to it.
   - A quote is split at "..." and at the ellipsis character into
     FRAGMENTS; each fragment is stripped of surrounding spaces and of
     leading and trailing , . ; : and whitespace is collapsed to single
     spaces. Fragments shorter than 8 characters are dropped; a quote with
     no fragment left is ignored (counted as "short quotes ignored").
   Worked example: log line 'zenodo-v1/x.py 5: "def sigma_of(d, lam):"'
   gives one citation (x.py, line 5) with one quote, one fragment
   "def sigma_of(d, lam):".

4. RESOLUTION (a worker pool over citations). Each citation is resolved
   against the repository at a NAMED COMMIT, given by --commit:
     --commit REV    every citation is read at REV (any git revision,
                     resolved once to its full hash and printed);
     --commit added  each log's citations are read at the commit that
                     ADDED that log (git log --diff-filter=A, oldest), i.e.
                     the files as they stood when the log was committed.
   The file is read with "git show COMMIT:PATH" (never from the working
   tree). Lines are numbered from 1; a final newline does not make a line;
   a trailing CR is removed from each line.

5. CLASSIFICATION, one class per citation (pre-specified):
   UNRESOLVABLE  the file cannot be identified at the commit: path not in
                 the tree, ambiguous bare name, alias undefined, binary
                 file, git error, or (with --commit added) the log is not
                 committed.
   MISMATCH      the file is identified but the citation is wrong: a line
                 number below 1 or beyond the end of the file, a reversed
                 range, or at least one attributed quote of which some
                 fragment is not in the cited text. A quote is checked
                 against each cited range separately (the cited lines of
                 that range joined with single spaces) and passes iff every
                 fragment occurs in one and the same range.
   MATCH         identified, every range inside the file, at least one
                 attributed quote, and every attributed quote passes.
                 Marked "text not unique" when the first fragment also
                 occurs at a line outside the cited ranges.
   NOQUOTE       identified, every range inside the file, no attributed
                 quote: nothing to compare. The actual content of the
                 cited lines is printed for reading.
   For every MISMATCH whose quote failed, the whole file is searched for
   the quote (windows of as many consecutive lines as the first cited
   range, at most 5) and up to 5 starting lines where it does occur are
   printed ("found at"). This is what exposes an offset such as forty
   lines.
   Worked examples. File zenodo-v1/mkfig5.py has 43 lines.
     "mkfig5.py:69" with no quote          -> MISMATCH (beyond end, 43 lines)
     "mkfig5.py:29 'severity outside the admissible region'" where line 29
       holds that text                     -> MATCH
     "regimemap.py 160 to 165" with a quote of the return line, which is
       line 167                            -> MISMATCH, found at 162 (a
       6-line window starting at 162 contains it)
     "regimemap.py 162-167" with no quote  -> NOQUOTE, six lines printed
     "src/missing.py 3"                    -> UNRESOLVABLE (not in tree)

   NULL RATE (MATCH): under the null "the cited line does not contain what
     the log says", MATCH fires only if every fragment of at least 8
     characters also occurs on the wrongly cited lines. Argued: possible
     only for text repeated in the file (e.g. a repeated code line); such a
     MATCH carries the "text not unique" mark. Measured on the selftest
     fixture: planted wrong citations with quotes, 0 classified MATCH is
     the pass condition (T2).
   NULL RATE (MISMATCH): under the null "the citation is right", MISMATCH
     fires when a quote is attributed to the wrong citation, is a
     paraphrase, or quotes rendered text rather than source. Not bounded;
     every MISMATCH is printed with the cited line, the actual line and the
     file, so a false MISMATCH costs one reading, never a wrong reliance.
   NULL RATE (UNRESOLVABLE, scope): deterministic rules; no sampling.
   A NOQUOTE citation is NOT verified by this script. It is verified only
   by reading the printed content against the log's claim.

6. REPORT. Header (every parameter, script sha256, python, numpy, platform,
   workers, commit hash(es)); scope (in, out with reason); per-log counts;
   every MISMATCH (log:line, the citation as written, file, cited
   range(s), each failed quote, the actual cited lines, "found at"); every
   UNRESOLVABLE with its reason; every MATCH marked "text not unique";
   every NOQUOTE with its actual lines (ranges longer than 12 lines: first
   6 and last 3); every NOT EXTRACTED log line with its candidates and its
   text; then the totals: MATCH (resolved and matching), MISMATCH
   (resolved but mismatched), UNRESOLVABLE, NOQUOTE (resolved, nothing to
   compare), and their sum, and the fifth count, NOT EXTRACTED (log
   lines; outside the sum). Per-log counts carry all five. Output lines
   are sorted by (log, line, column), so the report does not depend on
   the worker count or scheduling.

   CLEAN iff MISMATCH = 0 and UNRESOLVABLE = 0. Exit 0 clean, 1 not clean,
   2 usage or input error (no repository, bad --commit, no log in scope).

SELFTEST (--selftest). Builds a synthetic git repository in a new
temporary directory (tempfile.mkdtemp; nothing under the project is
written or read), with known files, two commits (the second inserts one
line at the top of src/alpha.py) and synthetic logs carrying planted
correct and incorrect citations, each line tagged with a marker [Tnn] and
its expected classes. Checks:
  T1 scope: in-scope and excluded logs exactly as planted; the planted
     triage log (header "CBO-GAP refcheck triage", rule 5 header, N47, a
     wrong citation) is OUT with the triage reason, and the planted
     self-output log is OUT with the self reason.
  T2 classification at --commit added: for every keyed line (a line with a
     marker, or an unmarked fixture line keyed by its line number) the
     classes found equal the planted ones, in order of column; no citation
     on any other line; planted wrong-but-quoted citations, each
     identified by (log, line, position among the citations of that line):
     every one extracted, every one MISMATCH, 0 MATCH; "found at" equals
     the planted true line where planted. The count is per citation, not
     per line (the first selftest, logs/refcheck-selftest-20261206.log,
     counted per line and so counted the correct Q 7 of the T11 line, which
     shares its line with the wrong Q 6).
  T3 named commit: at the second commit the shifted-file citation of T2
     that was MATCH becomes MISMATCH with "found at" one line lower.
  T4 worker invariance: the sorted results through a pool of --workers
     equal those of a serial in-process run.
  T5 exit code: the fixture is not clean, so a full report run returns 1;
     a fixture restricted to the correct citations returns 0.
  T6 NOT EXTRACTED: the listed lines of the fixture, with their number of
     candidates, equal the planted ones exactly; the clean fixture lists
     none.
Exit 0 iff T1 to T6 pass, else 1.

NOT IN SCOPE. Page citations of PDFs (~/cbo-refs) are not file-and-line
citations and are not read. Forms other than those of item 2 are not
extracted, e.g. "reboot.py (response 246" (a word inside the
parenthesis), "partm.py docstring 35" (no parenthesis), a file name and
its number on different log lines; each such line is listed under NOT
EXTRACTED when item 2's candidate rule reaches it.

Writes nothing: the console output is the record (tee it to logs/ under
noclobber). No randomness: no seeds. No trajectories: no RSS measurement.
Python 3.8 to 3.11 syntax, standard library only (NumPy is imported only to
print its version, if present).
"""

import argparse
import hashlib
import multiprocessing
import os
import platform
import re
import shutil
import subprocess
import sys
import tempfile

HEADER_LINES = 60
MIN_FRAG = 8
MAX_QUOTE_LINES = 3
MAX_QUOTE_CHARS = 400
SHOW_FULL = 12
FOUND_MAX = 5
DEFAULT_ALIASES = [("tex", "manuscript/sn-article.tex"), ("ledger", "notes/DEFECT_LEDGER.md")]
EXTS = "py|log|tex|csv|md|txt|json|yml|yaml|sh|service|timer|sha256|lock|bib|cfg|toml"

PATH_RE = re.compile(r"(?<![\w/~.\-])((?:[\w.\-]+/)*[\w\-][\w.\-]*\.(?:" + EXTS + r"))(?![\w/])")
ALIASDEF_RE = re.compile(r"(?<![\w.\-])([A-Z][A-Za-z0-9]{0,3})[ \t]*=[ \t]*((?:[\w.\-]+/)*[\w\-][\w.\-]*\.(?:" + EXTS + r"))(?![\w/])")
NUM = r"(\d+)(?:[-\u2013](\d+)|[ \t]+to[ \t]+(\d+))?"
COLON_RE = re.compile(r":(\d+)(?:[-\u2013](\d+))?")
SPACE_RE = re.compile(r"[ \t]+\(?(?:lines?[ \t]+)?" + NUM)
LIST_RE = re.compile(r"(?:,[ \t]+and[ \t]+|,[ \t]*|[ \t]+and[ \t]+):?" + NUM)
WORDS_RE = re.compile(r"((?:[ \t]+[A-Za-z_][\w.]*){1,3})[ \t]+\((?:lines?[ \t]+)?" + NUM)
EXT_END_RE = re.compile(r"\.(?:" + EXTS + r")$")
CAND_RE = re.compile(r"(?<![\w.\-/~])((?:~?/)?(?:[\w.\-~]+/)*[\w\-][\w.\-]*\.(?:" + EXTS + r"))(?![\w/])")
DIGIT_RE = re.compile(r"(?<![\w.])\d+(?!\w)")
COUNT_WORDS = ("lines", "line", "rows", "pages", "bytes", "files", "entries", "chars", "MB", "KB", "GB", "s")
HEAD_WORDS = ("python", "numpy", "platform", "worker")
TAG_RE = re.compile(r"\bN4[67]\b")
ANYTAG_RE = re.compile(r"\bN4[67]\b")
SELF_MARK = "CBO-GAP refcheck"
TRIAGE_MARK = "CBO-GAP refcheck triage"
TRIAGE_WHY = "a refcheck triage log; it records citations, it does not make them ('{}' in the header)".format(TRIAGE_MARK)
SELF_WHY = "this script's own output or design note ('{}' in the header)".format(SELF_MARK)


def say(s=""):
    sys.stdout.write(s + "\n")
    sys.stdout.flush()


def hdr(s):
    say("-" * 100)
    say(s)
    say("-" * 100)


# ----------------------------------------------------------------------------- git helpers

def git(repo, args, binary=False):
    p = subprocess.run(["git", "-C", repo] + args, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if p.returncode != 0:
        raise RuntimeError("git {} failed: {}".format(" ".join(args), p.stderr.decode("utf-8", "replace").strip()))
    return p.stdout if binary else p.stdout.decode("utf-8", "replace")


def rev_hash(repo, rev):
    return git(repo, ["rev-parse", "--verify", rev + "^{commit}"]).strip()


def added_commit(repo, relpath):
    try:
        out = git(repo, ["log", "--diff-filter=A", "--format=%H", "--", relpath]).split()
    except RuntimeError:
        return None
    return out[-1] if out else None


def tree_paths(repo, commit):
    return git(repo, ["ls-tree", "-r", "--name-only", commit]).splitlines()


# ----------------------------------------------------------------------------- scope

def scope_of(text):
    """Return (in_scope, reason). Pre-specified rule: docstring item 1."""
    head = "\n".join(text.split("\n")[:HEADER_LINES])
    if TRIAGE_MARK in head:
        return False, TRIAGE_WHY
    if SELF_MARK in head:
        return False, SELF_WHY
    low = head.lower()
    missing = [w for w in HEAD_WORDS if w not in low]
    tagged = TAG_RE.search(head) is not None
    if not missing and tagged:
        return True, "rule 5 header and N46/N47 in the first {} lines".format(HEADER_LINES)
    if missing:
        return False, "no rule 5 header (missing in the first {} lines: {})".format(HEADER_LINES, ", ".join(missing))
    return False, "rule 5 header but no N46/N47 in the first {} lines".format(HEADER_LINES)


# ----------------------------------------------------------------------------- extraction

def _num_ok(text, end):
    """Guards after a line number (docstring item 2)."""
    rest = text[end:end + 12]
    if re.match(r"\.\d", rest) or re.match(r"[-\u2013]\d", rest) or re.match(r"[A-Za-z_%/]", rest):
        return False
    m = re.match(r"[ \t]+([A-Za-z]+)", rest)
    if m and m.group(1) in COUNT_WORDS:
        return False
    return True


def _range(m, i):
    a = int(m.group(i))
    b = m.group(i + 1) or m.group(i + 2)
    return (a, int(b) if b else a)


def _linespec(text, pos, allow_colon, words_ok=None):
    """Parse line numbers starting at pos. Return (ranges, end) or (None, pos).

    words_ok: None, or a function of the intervening words that says whether
    the WORDS FORM (docstring item 2) is accepted; tried only when neither
    the colon nor the space form matches at pos.
    """
    ranges = []
    end = pos
    m = COLON_RE.match(text, pos) if allow_colon else None
    if m:
        r = (int(m.group(1)), int(m.group(2)) if m.group(2) else int(m.group(1)))
    else:
        m = SPACE_RE.match(text, pos)
        if m:
            r = _range(m, 1)
        elif words_ok is not None:
            m = WORDS_RE.match(text, pos)
            if not m or not words_ok(m.group(1)):
                return None, pos
            r = _range(m, 2)
        else:
            return None, pos
    if not _num_ok(text, m.end()):
        return None, pos
    ranges.append(r)
    end = m.end()
    while True:
        m = LIST_RE.match(text, end)
        if not m or not _num_ok(text, m.end()):
            break
        ranges.append(_range(m, 1))
        end = m.end()
    return ranges, end


def _quotes(text, line_starts, lines):
    """All quote spans: list of (start, end, kind, inner) (docstring item 3).

    Straight double quotes are paired within each log line. A line with an
    odd count leaves its last quote open; it is closed by the first quote of
    the next line that also has an odd count, if that line is at most
    MAX_QUOTE_LINES - 1 lines further on and no blank line intervenes;
    otherwise the open quote is dropped. So one stray quote never shifts the
    pairing of later lines.
    """
    out = []
    pending = None
    for i, ln in enumerate(lines):
        if not ln.strip():
            pending = None
            continue
        idx = [line_starts[i] + k for k, ch in enumerate(ln) if ch == '"']
        if pending is not None and (i - pending[1]) >= MAX_QUOTE_LINES:
            pending = None
        if pending is not None and len(idx) % 2 == 1:
            s, e = pending[0], idx[0]
            inner = text[s + 1:e]
            if len(inner) <= MAX_QUOTE_CHARS:
                out.append((s, e + 1, "dq", inner))
            idx = idx[1:]
            pending = None
        elif pending is not None and idx:
            pending = None
        for k in range(0, len(idx) - 1, 2):
            s, e = idx[k], idx[k + 1]
            out.append((s, e + 1, "dq", text[s + 1:e]))
        if len(idx) % 2 == 1:
            pending = (idx[-1], i)
    for m in re.finditer(u"\u201c([^\u201d]{1,%d})\u201d" % MAX_QUOTE_CHARS, text):
        if m.group(1).count("\n") < MAX_QUOTE_LINES:
            out.append((m.start(), m.end(), "dq", m.group(1)))
    for m in re.finditer(r"(?<![\w'])'([^'\n]{4,}?)'(?![\w'])", text):
        out.append((m.start(), m.end(), "sq", m.group(1)))
    out.sort()
    return out


def fragments(q):
    parts = re.split(r"\.\.\.|\u2026", q)
    fr = []
    for p in parts:
        p = re.sub(r"\s+", " ", p).strip().strip(",.;:").strip()
        if len(p) >= MIN_FRAG:
            fr.append(p)
    return fr


def extract(job):
    """Worker: (log relpath, text) -> dict with citations and counts."""
    log, text = job
    lines = text.split("\n")
    starts = []
    off = 0
    for ln in lines:
        starts.append(off)
        off += len(ln) + 1

    def line_of(pos):
        lo, hi = 0, len(starts) - 1
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if starts[mid] <= pos:
                lo = mid
            else:
                hi = mid - 1
        return lo + 1

    aliases = dict(DEFAULT_ALIASES)
    for m in ALIASDEF_RE.finditer(text):
        if m.group(1) not in ("tex", "ledger"):
            aliases[m.group(1)] = m.group(2)

    def words_ok(words):
        for w in words.split():
            if w in aliases or EXT_END_RE.search(w):
                return False
        return True

    cits = []
    mentions = []
    spans = []
    cited_path_ends = set()
    cited_alias_starts = set()
    for m in PATH_RE.finditer(text):
        tok = m.group(1)
        mentions.append((m.start(), tok))
        spans.append((m.start(), m.end()))
        ranges, end = _linespec(text, m.end(), True, words_ok)
        if ranges:
            cits.append({"start": m.start(), "end": end, "kind": "path", "token": tok, "ranges": ranges})
            cited_path_ends.add(m.end())
    alias_words = []
    for name, target in aliases.items():
        are = re.compile(r"(?<![\w.\-])" + re.escape(name) + r"(?=[ \t])")
        for m in are.finditer(text):
            if any(s <= m.start() < e for (s, e) in spans):
                continue
            alias_words.append((m.start(), m.end(), name))
            ranges, end = _linespec(text, m.end(), False)
            if ranges:
                cits.append({"start": m.start(), "end": end, "kind": "alias", "token": name,
                             "target": target, "ranges": ranges})
                cited_alias_starts.add(m.start())
    # NOT EXTRACTED candidates (docstring item 2)
    unext = {}
    for m in CAND_RE.finditer(text):
        if m.end() in cited_path_ends:
            continue
        i = line_of(m.start()) - 1
        ln = lines[i]
        ts, te = m.start() - starts[i], m.end() - starts[i]
        hit = DIGIT_RE.search(ln[:ts] + " " + ln[te:]) is not None
        if not hit and not ln[te:].strip(" \t,;:(") and i + 1 < len(lines):
            hit = DIGIT_RE.search(lines[i + 1]) is not None
        if not hit and not ln[:ts].strip() and i > 0:
            hit = DIGIT_RE.search(lines[i - 1]) is not None
        if hit:
            unext.setdefault(i + 1, []).append(m.group(1))
    for (s, e, name) in alias_words:
        if s in cited_alias_starts:
            continue
        i = line_of(s) - 1
        if DIGIT_RE.search(lines[i][e - starts[i]:]) is not None:
            unext.setdefault(i + 1, []).append(name)
    unext_list = [{"log": log, "line": k, "tokens": v, "text": lines[k - 1].strip()[:200]}
                  for k, v in sorted(unext.items())]
    cits.sort(key=lambda c: c["start"])
    for c in cits:
        c["log"] = log
        c["line"] = line_of(c["start"])
        c["col"] = c["start"] - starts[c["line"] - 1] + 1
        c["raw"] = text[c["start"]:c["end"]].replace("\n", " ")
        c["quotes"] = []
        if c["kind"] == "path":
            base = c["token"]
            ctx = None
            for (pos, tok) in mentions:
                if pos >= c["start"]:
                    break
                if tok != base and tok.endswith("/" + base):
                    ctx = tok
            c["ctx"] = ctx
    # quotes
    short = 0
    by_line = {}
    for c in cits:
        by_line.setdefault(c["line"], []).append(c)
    for (s, e, kind, inner) in _quotes(text, starts, lines):
        ql = line_of(s)
        cand = by_line.get(ql, [])
        before = [c for c in cand if c["end"] <= s]
        after = [c for c in cand if c["start"] >= e]
        tgt = before[-1] if before else (after[0] if after else None)
        if tgt is None:
            continue
        fr = fragments(inner)
        if not fr:
            short += 1
            continue
        tgt["quotes"].append({"kind": kind, "text": re.sub(r"\s+", " ", inner).strip(), "frags": fr})
    # table form
    for c in cits:
        ln = lines[c["line"] - 1]
        lead = len(ln) - len(ln.lstrip())
        if c["col"] - 1 != lead or c["quotes"]:
            continue
        rest = text[c["end"]:starts[c["line"] - 1] + len(ln)]
        m = re.match(r"[ \t]{3,}(\S.*)$", rest)
        if m:
            fr = fragments(m.group(1))
            if fr:
                c["quotes"].append({"kind": "table", "text": m.group(1).strip(), "frags": fr})
            else:
                short += 1
    for c in cits:
        del c["start"], c["end"]
    return {"log": log, "cits": cits, "short": short, "aliases": sorted(aliases.items()), "unext": unext_list}


# ----------------------------------------------------------------------------- resolution

_W = {}


def _winit(repo):
    _W["repo"] = repo
    _W["files"] = {}
    _W["trees"] = {}


def _tree(commit):
    if commit not in _W["trees"]:
        paths = tree_paths(_W["repo"], commit)
        _W["trees"][commit] = (set(paths), paths)
    return _W["trees"][commit]


def _file(commit, path):
    key = (commit, path)
    if key not in _W["files"]:
        raw = git(_W["repo"], ["show", "{}:{}".format(commit, path)], binary=True)
        if b"\0" in raw:
            _W["files"][key] = None
        else:
            t = raw.decode("utf-8", "replace")
            ls = t.split("\n")
            if ls and ls[-1] == "":
                ls = ls[:-1]
            _W["files"][key] = [x[:-1] if x.endswith("\r") else x for x in ls]
    return _W["files"][key]


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def resolve(c):
    """Worker: classify one citation (docstring items 4 and 5)."""
    r = dict(c)
    r["found"] = []
    r["notunique"] = False
    commit = c.get("commit")
    if commit is None:
        r["cls"], r["why"] = "UNRESOLVABLE", "log not committed (--commit added)"
        return r
    try:
        pset, plist = _tree(commit)
    except RuntimeError as ex:
        r["cls"], r["why"] = "UNRESOLVABLE", "git error: {}".format(ex)
        return r
    path = None
    if c["kind"] == "alias":
        if c["target"] in pset:
            path = c["target"]
        else:
            r["cls"], r["why"] = "UNRESOLVABLE", "alias {} -> {} not in tree".format(c["token"], c["target"])
            return r
    else:
        tok = c["token"]
        if tok in pset:
            path = tok
        elif c.get("ctx") and c["ctx"] in pset:
            path = c["ctx"]
        else:
            cand = [p for p in plist if p.endswith("/" + tok)]
            if len(cand) == 1:
                path = cand[0]
            elif not cand:
                r["cls"], r["why"] = "UNRESOLVABLE", "{} not in tree".format(tok)
                return r
            else:
                r["cls"], r["why"] = "UNRESOLVABLE", "ambiguous name {}: {} candidates ({})".format(
                    tok, len(cand), ", ".join(cand[:4]))
                return r
    r["path"] = path
    try:
        fl = _file(commit, path)
    except RuntimeError as ex:
        r["cls"], r["why"] = "UNRESOLVABLE", "git error: {}".format(ex)
        return r
    if fl is None:
        r["cls"], r["why"] = "UNRESOLVABLE", "binary file {}".format(path)
        return r
    n = len(fl)
    r["nlines"] = n
    bad = []
    for (a, b) in c["ranges"]:
        if a > b:
            bad.append("reversed range {}-{}".format(a, b))
        elif a < 1 or b > n:
            bad.append("line {} beyond end of file ({} lines)".format(b if b > n else a, n))
    if bad:
        r["cls"], r["why"] = "MISMATCH", "; ".join(bad)
        return r
    if not c["quotes"]:
        r["cls"], r["why"] = "NOQUOTE", ""
        return r
    texts = [norm(" ".join(fl[a - 1:b])) for (a, b) in c["ranges"]]
    failed = []
    for q in c["quotes"]:
        if not any(all(f in t for f in q["frags"]) for t in texts):
            failed.append(q)
    if failed:
        r["cls"], r["why"] = "MISMATCH", "{} of {} quotes not on the cited lines".format(len(failed), len(c["quotes"]))
        r["failed"] = [q["text"] for q in failed]
        a0, b0 = c["ranges"][0]
        w = max(1, min(5, b0 - a0 + 1))
        q = failed[0]
        for i in range(n):
            t = norm(" ".join(fl[i:i + w]))
            if all(f in t for f in q["frags"]):
                r["found"].append(i + 1)
                if len(r["found"]) >= FOUND_MAX:
                    break
        return r
    r["cls"], r["why"] = "MATCH", ""
    f0 = c["quotes"][0]["frags"][0]
    inside = set()
    for (a, b) in c["ranges"]:
        inside.update(range(a, b + 1))
    for i in range(n):
        if (i + 1) not in inside and f0 in norm(fl[i]):
            r["notunique"] = True
            break
    return r


def content_lines(c):
    """Actual cited lines for printing (needs the worker file cache: done in worker)."""
    out = []
    if c.get("path") is None or c["cls"] in ("UNRESOLVABLE",):
        return out
    fl = _file(c["commit"], c["path"])
    n = len(fl)
    for (a, b) in c["ranges"]:
        if a > b or a < 1:
            continue
        b2 = min(b, n)
        idx = list(range(a, b2 + 1))
        if len(idx) > SHOW_FULL:
            idx = idx[:6] + [None] + idx[-3:]
        for i in idx:
            if i is None:
                out.append("        ...")
            else:
                out.append("        L{}: {}".format(i, fl[i - 1][:200]))
    return out


def resolve_and_show(c):
    r = resolve(c)
    r["show"] = content_lines(r) if r["cls"] != "UNRESOLVABLE" else []
    return r


# ----------------------------------------------------------------------------- driver

def run_check(repo, logs_dir, commit_arg, workers, serial=False, quiet=False, only_logs=None):
    """Return (exit_code, results, scope_in, scope_out, info). Prints the report unless quiet."""
    p = say if not quiet else (lambda s="": None)
    absdir = os.path.join(repo, logs_dir)
    names = sorted(x for x in os.listdir(absdir) if os.path.isfile(os.path.join(absdir, x)))
    if only_logs is not None:
        names = [x for x in names if x in only_logs]
    jobs = []
    scope_in, scope_out = [], []
    for nm in names:
        rel = logs_dir.rstrip("/") + "/" + nm
        with open(os.path.join(absdir, nm), "rb") as fh:
            raw = fh.read()
        text = raw.decode("utf-8", "replace").replace("\r\n", "\n")
        ok, why = scope_of(text)
        if ok:
            scope_in.append((rel, why))
            jobs.append((rel, text))
        elif ANYTAG_RE.search(text):
            scope_out.append((rel, why))
    if not jobs:
        p("  no log in scope")
        return 2, [], scope_in, scope_out, {}
    if commit_arg == "added":
        commits = {rel: added_commit(repo, rel) for (rel, _) in jobs}
    else:
        h = rev_hash(repo, commit_arg)
        commits = {rel: h for (rel, _) in jobs}
    if serial:
        ext = [extract(j) for j in jobs]
    else:
        pool = multiprocessing.Pool(processes=workers, initializer=_winit, initargs=(repo,))
        ext = pool.map(extract, jobs, chunksize=1)
    cits = []
    short = 0
    for e in ext:
        short += e["short"]
        for c in e["cits"]:
            c["commit"] = commits[c["log"]]
            cits.append(c)
    if serial:
        _winit(repo)
        res = [resolve_and_show(c) for c in cits]
    else:
        res = pool.map(resolve_and_show, cits, chunksize=8)
        pool.close()
        pool.join()
    res.sort(key=lambda r: (r["log"], r["line"], r["col"]))
    unext = sorted((u for e in ext for u in e["unext"]), key=lambda u: (u["log"], u["line"]))
    info = {"short": short, "commits": commits, "aliases": {e["log"]: e["aliases"] for e in ext}, "unext": unext}
    if not quiet:
        report(res, scope_in, scope_out, info)
    bad = sum(1 for r in res if r["cls"] in ("MISMATCH", "UNRESOLVABLE"))
    return (0 if bad == 0 else 1), res, scope_in, scope_out, info


def fmt_ranges(rs):
    return ", ".join(str(a) if a == b else "{}-{}".format(a, b) for (a, b) in rs)


def report(res, scope_in, scope_out, info):
    hdr("SCOPE  ({} logs in, {} logs mentioning N46/N47 out)".format(len(scope_in), len(scope_out)))
    for rel, why in scope_in:
        c = info["commits"][rel]
        say("  IN   {}   commit {}".format(rel, c[:12] if c else "NONE (not committed)"))
    for rel, why in scope_out:
        say("  OUT  {}   ({})".format(rel, why))
    hdr("ALIASES PER LOG (defaults tex, ledger; others defined in the log)")
    for rel, al in sorted(info["aliases"].items()):
        extra = [a for a in al if a[0] not in ("tex", "ledger")]
        if extra:
            say("  {}: {}".format(rel, ", ".join("{} = {}".format(a, b) for a, b in extra)))
    hdr("PER-LOG COUNTS  (MATCH / MISMATCH / UNRESOLVABLE / NOQUOTE / NOT EXTRACTED lines)")
    zero = {"MATCH": 0, "MISMATCH": 0, "UNRESOLVABLE": 0, "NOQUOTE": 0, "NOTEXT": 0}
    per = {}
    for r in res:
        d = per.setdefault(r["log"], dict(zero))
        d[r["cls"]] += 1
    for u in info["unext"]:
        d = per.setdefault(u["log"], dict(zero))
        d["NOTEXT"] += 1
    for rel, _ in scope_in:
        d = per.get(rel, zero)
        say("  {:<60s} {:6d} {:6d} {:6d} {:6d} {:6d}".format(rel, d["MATCH"], d["MISMATCH"], d["UNRESOLVABLE"],
                                                             d["NOQUOTE"], d["NOTEXT"]))

    def head(r):
        return "  {}:{}  [{}]  {}".format(r["log"], r["line"], r["raw"], r.get("path", r["token"]))

    hdr("MISMATCH  (resolved but mismatched)")
    for r in res:
        if r["cls"] != "MISMATCH":
            continue
        say(head(r))
        say("      cited {}   file has {} lines   reason: {}".format(fmt_ranges(r["ranges"]), r.get("nlines"), r["why"]))
        for q in r.get("failed", []):
            say("      quoted:  {}".format(q[:200]))
        say("      actual cited line(s):")
        for s in r["show"] or ["        (none inside the file)"]:
            say(s)
        if r.get("failed"):
            say("      quote found at: {}".format(", ".join(str(x) for x in r["found"]) if r["found"] else "nowhere in the file"))
    hdr("UNRESOLVABLE")
    for r in res:
        if r["cls"] == "UNRESOLVABLE":
            say(head(r) + "   reason: " + r["why"])
    hdr("MATCH, TEXT NOT UNIQUE IN FILE  (MATCH, but the quoted text also occurs outside the cited lines)")
    for r in res:
        if r["cls"] == "MATCH" and r["notunique"]:
            say(head(r) + "   cited " + fmt_ranges(r["ranges"]))
    hdr("NOQUOTE  (resolved, no quote to compare: actual content for reading)")
    for r in res:
        if r["cls"] != "NOQUOTE":
            continue
        say(head(r) + "   cited " + fmt_ranges(r["ranges"]))
        for s in r["show"]:
            say(s)
    hdr("NOT EXTRACTED  (a file or alias token with a number near it that yielded no citation; read each line)")
    for u in info["unext"]:
        say("  {}:{}  candidates: {}".format(u["log"], u["line"], ", ".join(u["tokens"])))
        say("        | {}".format(u["text"]))
    n = {k: sum(1 for r in res if r["cls"] == k) for k in ("MATCH", "MISMATCH", "UNRESOLVABLE", "NOQUOTE")}
    hdr("TOTALS")
    say("  resolved and matching (MATCH)          {:6d}   of which text not unique {}".format(
        n["MATCH"], sum(1 for r in res if r["cls"] == "MATCH" and r["notunique"])))
    say("  resolved but mismatched (MISMATCH)     {:6d}".format(n["MISMATCH"]))
    say("  unresolvable (UNRESOLVABLE)            {:6d}".format(n["UNRESOLVABLE"]))
    say("  resolved, nothing to compare (NOQUOTE) {:6d}   (not verified by this script; read the content above)".format(n["NOQUOTE"]))
    say("  citations                              {:6d}".format(len(res)))
    say("  NOT EXTRACTED (log lines)              {:6d}   ({} candidates; not citations, outside the sum and the verdict;"
        " every listed line the editing pass uses is checked by hand)".format(
            len(info["unext"]), sum(len(u["tokens"]) for u in info["unext"])))
    say("  short quotes ignored (< {} chars)       {:6d}".format(MIN_FRAG, info["short"]))
    say("  verdict: {}".format("CLEAN" if n["MISMATCH"] == 0 and n["UNRESOLVABLE"] == 0 else "NOT CLEAN"))


# ----------------------------------------------------------------------------- selftest

HEAD5 = ("SYNTHETIC LOG {tag}\n  python 3.x   numpy n/a   platform synthetic   workers 1\n"
         "  writes nothing\n\n")

ALPHA = ["import math", "", "", "", "def sigma_of(d, lam):", "    # docstring line",
         "    return math.sqrt(2.0 * lam)", "", "def other():", "    return 0"]


def _w(path, text):
    d = os.path.dirname(path)
    if d and not os.path.isdir(d):
        os.makedirs(d)
    with open(path, "x", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def build_fixture(root):
    """Synthetic repository. Returns (expected, wrong_quoted_markers, found_expect)."""
    g = ["git", "-C", root, "-c", "user.name=refcheck-selftest", "-c", "user.email=selftest@invalid",
         "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null"]
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", root], check=True)
    _w(os.path.join(root, "src/alpha.py"), "\n".join(ALPHA) + "\n")
    _w(os.path.join(root, "zen/beta.py"), "x = 1\ny = 'zen beta line two'\n")
    _w(os.path.join(root, "other/beta.py"), "x = 1\ny = 'other beta line two'\n")
    _w(os.path.join(root, "manuscript/sn-article.tex"),
       "\\section{A}\n\nThe quantitative theory has moved.\n")
    _w(os.path.join(root, "notes/DEFECT_LEDGER.md"), "# ledger\n- N47 GAMMAFIT readings entry\n")
    # marker -> expected classes in order of position on that line
    lines_a = [
        ('  src/alpha.py 5: "def sigma_of(d, lam):"  [T01]', ["MATCH"]),
        ('  src/alpha.py:3: "def sigma_of(d, lam):"  [T02]', ["MISMATCH"]),
        ('  src/alpha.py 5 to 7 ("return math.sqrt(2.0 * lam)")  [T03]', ["MATCH"]),
        ('  src/alpha.py 40 is cited here  [T04]', ["MISMATCH"]),
        ('  alpha.py 7 bare name, unique in tree  [T05]', ["NOQUOTE"]),
        ('  beta.py 2 bare name, two candidates  [T06]', ["UNRESOLVABLE"]),
        ('  zen/beta.py 1 then beta.py 2: "zen beta line two"  [T07]', ["NOQUOTE", "MATCH"]),
        ('  src/missing.py 3  [T08]', ["UNRESOLVABLE"]),
        ('  tex 3: "The quantitative theory has moved."  [T09]', ["MATCH"]),
        ('  Q = src/alpha.py defines an alias  [T10]', []),
        ('  Q 7 "return math.sqrt(2.0 * lam)" and Q 6 "return math.sqrt(2.0 * lam)"  [T11]', ["MATCH", "MISMATCH"]),
        ('  src/alpha.py 5, 7 and 9-10 list  [T12]', ["NOQUOTE"]),
        ('  src/alpha.py 2026-12-05 is a date, src/alpha.py 1.5 a decimal, src/alpha.py 2d62bea8 a hash  [T13]', []),
        ('  src/alpha.py 10 lines long is a count  [T14]', []),
        ('  src/alpha.py 7      return math.sqrt(2.0 * lam)', ["MATCH"]),
        ('  src/alpha.py 6      return math.sqrt(2.0 * lam)', ["MISMATCH"]),
        ('  src/alpha.py 5 to 7: "def sigma_of(d, lam): ... return math.sqrt(2.0 * lam)"  [T17]', ["MATCH"]),
        ('  src/alpha.py 7: "return math.sqrt(2.0', ["MATCH"]),
        ('  * lam)" spans two log lines  [T18b]', []),
        ('  ledger 2 "N47 GAMMAFIT readings entry"  [T19]', ["MATCH"]),
        ("  sn-article.tex 3 'quantitative theory'  and Rahul's note, it's fine  [T20]", ["MATCH"]),
        ('  /abs/src/alpha.py 5 and ~/x/alpha.py 5 are outside the repository  [T21]', []),
        ('  src/alpha.py 8 "def sigma_of(d, lam):"  [T22]', ["MISMATCH"]),
        # added 2026-12-06: the WORDS FORM (right and wrong) and NOT EXTRACTED lines
        ('  src/alpha.py sigma_of (5-7): "return math.sqrt(2.0 * lam)"  [T24]', ["MATCH"]),
        ('  src/alpha.py sigma_of (8-10): "return math.sqrt(2.0 * lam)"  [T25]', ["MISMATCH"]),
        ('  src/alpha.py other helper (9-10) is cited  [T26]', ["NOQUOTE"]),
        ('  src/alpha.py other helper (40-41)  [T27]', ["MISMATCH"]),
        ('  src/alpha.py sigma_of (line 5): "def sigma_of(d, lam):"  [T28]', ["MATCH"]),
        ('  src/alpha.py reads zen/beta.py (line 2): "zen beta line two"  [T29]', ["MATCH"]),
        ('  alpha.py fit_slope (6): "def sigma_of(d, lam):"  [T30]', ["MISMATCH"]),
        ('  src/alpha.py the sigma_of helper (5)  [T31]', ["NOQUOTE"]),
        ('  src/alpha.py is the sigma_of helper (5)  [T32]', []),
        ('  wrapped citation src/alpha.py', []),
        ('  (5) on the next log line  [T33]', []),
        ('  zen/beta.py near alpha.py (line 7)  [T34]', ["NOQUOTE"]),
    ]
    # The two table-form lines and the first line of the two-line quote carry no marker,
    # because a marker would become part of the quote; nor does the first line of T33, whose
    # file name must end its line; every line is keyed by its line number.
    body = "\n".join(t for t, _ in lines_a) + "\n"
    _w(os.path.join(root, "logs/a.log"), HEAD5.format(tag="(N47)") + body)
    _w(os.path.join(root, "logs/b.log"), "SYNTHETIC LOG without header (N47)\n  src/alpha.py 5\n")
    _w(os.path.join(root, "logs/c.log"), HEAD5.format(tag="(N45)") + "  filler\n" * HEADER_LINES
       + "  N47 mentioned only after the header; src/alpha.py 5\n")
    _w(os.path.join(root, "logs/e.log"), "CBO-GAP refcheck (N47)\n" + HEAD5.format(tag="(N47)")
       + "  src/missing.py 3\n")
    # triage log (added 2026-12-06): in scope by header but for the triage marker
    _w(os.path.join(root, "logs/f.log"), "CBO-GAP refcheck triage (N47)\n" + HEAD5.format(tag="(N47)")
       + '  src/alpha.py:3: "def sigma_of(d, lam):"  class A, correction 5\n')
    subprocess.run(g + ["add", "-A"], check=True)
    subprocess.run(g + ["commit", "-q", "-m", "fixture 1"], check=True)
    c1 = rev_hash(root, "HEAD")
    # second commit: one line inserted at the top of src/alpha.py
    os.remove(os.path.join(root, "src/alpha.py"))
    _w(os.path.join(root, "src/alpha.py"), "# inserted line\n" + "\n".join(ALPHA) + "\n")
    subprocess.run(g + ["commit", "-q", "-am", "fixture 2"], check=True)
    c2 = rev_hash(root, "HEAD")
    # uncommitted in-scope log
    _w(os.path.join(root, "logs/d.log"), HEAD5.format(tag="(N46)") + '  src/alpha.py 5: "def sigma_of(d, lam):"  [T23]\n')
    hl = HEAD5.count("\n")
    expected = {}
    for i, (t, cls) in enumerate(lines_a):
        expected[("logs/a.log", hl + i + 1)] = cls
    expected[("logs/d.log", hl + 1)] = ["UNRESOLVABLE"]
    def ln_of(pred):
        hits = [hl + i + 1 for i, (t, _) in enumerate(lines_a) if pred(t)]
        if len(hits) != 1:
            raise RuntimeError("selftest fixture key matches {} lines, not 1".format(len(hits)))
        return hits[0]

    # Planted wrong-but-quoted citations, each as (log, line, position among the citations of
    # that line in column order). T11 holds two citations: Q 7 (right, position 0) and Q 6
    # (wrong, position 1); only position 1 is planted wrong.
    wq_pos = {"[T02]": 0, "[T11]": 1, "[T22]": 0, "[T25]": 0, "[T30]": 0}
    wrong_quoted = [("logs/a.log", ln_of(lambda t, m=m: m in t), p) for m, p in sorted(wq_pos.items())]
    wrong_quoted.append(("logs/a.log", ln_of(lambda t: t.startswith("  src/alpha.py 6 ")), 0))
    wrong_quoted.sort()
    found_expect = {("logs/a.log", hl + 2): [5], ("logs/a.log", hl + 23): [5],
                    ("logs/a.log", ln_of(lambda t: "[T25]" in t)): [5],
                    ("logs/a.log", ln_of(lambda t: "[T30]" in t)): [5]}
    # NOT EXTRACTED: (log, line) -> number of candidates listed on that line
    unext_expect = {("logs/a.log", ln_of(lambda t: "[T13]" in t)): 3,
                    ("logs/a.log", ln_of(lambda t: "[T14]" in t)): 1,
                    ("logs/a.log", ln_of(lambda t: "[T21]" in t)): 2,
                    ("logs/a.log", ln_of(lambda t: "[T29]" in t)): 1,
                    ("logs/a.log", ln_of(lambda t: "[T32]" in t)): 1,
                    ("logs/a.log", ln_of(lambda t: t == "  wrapped citation src/alpha.py")): 1,
                    ("logs/a.log", ln_of(lambda t: "[T34]" in t)): 1}
    return c1, c2, expected, wrong_quoted, found_expect, hl, unext_expect


def selftest(workers):
    root = tempfile.mkdtemp(prefix="refcheck-selftest-")
    say("  fixture repository: {} (temporary, synthetic; removed at the end)".format(root))
    allpass = True
    try:
        c1, c2, expected, wrong_quoted, found_expect, hl, unext_expect = build_fixture(root)
        # T1
        code, res, sin, sout, info = run_check(root, "logs", "added", workers, quiet=True)
        ins = sorted(r for r, _ in sin)
        outs = sorted(r for r, _ in sout)
        why = dict(sout)
        t1 = (ins == ["logs/a.log", "logs/d.log"]
              and outs == ["logs/b.log", "logs/c.log", "logs/e.log", "logs/f.log"]
              and why.get("logs/e.log") == SELF_WHY and why.get("logs/f.log") == TRIAGE_WHY)
        say("  T1 scope: in {} out {}  {}".format(ins, outs, "PASS" if t1 else "FAIL"))
        say("  T1 reasons: e.log ({}), f.log ({})".format(why.get("logs/e.log"), why.get("logs/f.log")))
        # T2
        got = {}
        for r in res:
            got.setdefault((r["log"], r["line"]), []).append(r["cls"])
        errs = []
        for k, v in sorted(expected.items()):
            if got.get(k, []) != v:
                errs.append("{}:{} expected {} got {}".format(k[0], k[1], v, got.get(k, [])))
        for k in sorted(got):
            if k not in expected:
                errs.append("{}:{} unexpected citation(s) {}".format(k[0], k[1], got[k]))
        # per citation: (log, line, position among that line's citations in column order)
        bypos = {}
        for r in res:  # res is sorted by (log, line, col)
            k = (r["log"], r["line"])
            bypos[k + (sum(1 for kk in bypos if kk[:2] == k),)] = r
        wq_res = [bypos.get(k) for k in wrong_quoted]
        wq_ext = sum(1 for r in wq_res if r is not None)
        wm = sum(1 for r in wq_res if r is not None and r["cls"] == "MATCH")
        wmis = sum(1 for r in wq_res if r is not None and r["cls"] == "MISMATCH")
        for k, r in zip(wrong_quoted, wq_res):
            if r is None or r["cls"] != "MISMATCH":
                errs.append("{}:{} position {} planted wrong-but-quoted, got {}".format(
                    k[0], k[1], k[2], r["cls"] if r is not None else "NOT EXTRACTED"))
        for k, fe in found_expect.items():
            fr = [r for r in res if (r["log"], r["line"]) == k and r["cls"] == "MISMATCH"]
            if not fr or fr[0]["found"][:len(fe)] != fe:
                errs.append("{}:{} found-at expected {} got {}".format(k[0], k[1], fe, fr[0]["found"] if fr else None))
        t2 = not errs and wm == 0 and wq_ext == len(wrong_quoted) and wmis == len(wrong_quoted)
        say("  T2 classification at --commit added: {} citations on {} keyed lines ({} keyed to yield none, {} to yield"
            " two); planted wrong-but-quoted citations {}: extracted {}, MISMATCH {}, MATCH {}  {}".format(
                len(res), len(expected), sum(1 for v in expected.values() if not v),
                sum(1 for v in expected.values() if len(v) == 2), len(wrong_quoted), wq_ext, wmis, wm,
                "PASS" if t2 else "FAIL"))
        for e in errs:
            say("     " + e)
        # T3
        code3, res3, _, _, _ = run_check(root, "logs", c2, workers, quiet=True, only_logs=["a.log"])
        k1 = ("logs/a.log", hl + 1)
        r1 = [r for r in res3 if (r["log"], r["line"]) == k1]
        t3 = bool(r1) and r1[0]["cls"] == "MISMATCH" and r1[0]["found"][:1] == [6]
        say("  T3 named commit {}: T01 at the second commit -> {} found at {}  {}".format(
            c2[:12], r1[0]["cls"] if r1 else None, r1[0]["found"] if r1 else None, "PASS" if t3 else "FAIL"))
        # T4
        _, res_s, _, _, info_s = run_check(root, "logs", "added", workers, serial=True, quiet=True)
        key = lambda r: (r["log"], r["line"], r["col"], r["cls"], r.get("path"), tuple(r["found"]), tuple(r["show"]))
        t4 = [key(r) for r in res] == [key(r) for r in res_s] and info["unext"] == info_s["unext"]
        say("  T4 worker invariance: pool of {} against serial, {} results and {} NOT EXTRACTED lines equal {}  {}".format(
            workers, len(res), len(info["unext"]), t4, "PASS" if t4 else "FAIL"))
        # T5
        say("  T5: a full report on the fixture follows (expected NOT CLEAN, exit 1)")
        code5, _, _, _, _ = run_check(root, "logs", "added", workers)
        good = os.path.join(root, "goodlogs")
        _w(os.path.join(good, "g.log"), HEAD5.format(tag="(N47)") + '  src/alpha.py 6: "def sigma_of(d, lam):"\n'
           '  tex 3: "The quantitative theory has moved."\n')
        code5b, _, _, _, info5b = run_check(root, "goodlogs", c2, workers, quiet=True)
        t5 = code5 == 1 and code5b == 0 and code == 1
        say("  T5 exit codes: fixture {} (expected 1), clean fixture {} (expected 0)  {}".format(
            code5, code5b, "PASS" if t5 else "FAIL"))
        # T6
        got6 = {(u["log"], u["line"]): len(u["tokens"]) for u in info["unext"]}
        t6 = got6 == unext_expect and info5b.get("unext") == []
        say("  T6 NOT EXTRACTED: {} lines listed ({} planted), candidates per line equal {}, clean fixture lists {}  {}".format(
            len(got6), len(unext_expect), got6 == unext_expect, len(info5b.get("unext", [])), "PASS" if t6 else "FAIL"))
        for k in sorted(set(got6) | set(unext_expect)):
            if got6.get(k) != unext_expect.get(k):
                say("     {}:{} NOT EXTRACTED candidates expected {} got {}".format(k[0], k[1], unext_expect.get(k, 0),
                                                                                  got6.get(k, 0)))
        allpass = t1 and t2 and t3 and t4 and t5 and t6
    finally:
        shutil.rmtree(root, ignore_errors=True)
    say("")
    say("  SELFTEST {}".format("PASS" if allpass else "FAIL"))
    return 0 if allpass else 1


# ----------------------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description="Check file-and-line citations in the N46/N47 logs.")
    ap.add_argument("--commit", help="git revision to resolve against, or 'added' (each log's adding commit)")
    ap.add_argument("--logs-dir", default="logs")
    ap.add_argument("--repo", default=None, help="repository root (default: the one holding this script)")
    ap.add_argument("--workers", type=int, default=max(1, min(4, os.cpu_count() or 1)))
    ap.add_argument("--selftest", action="store_true")
    a = ap.parse_args()
    if a.workers < 1:
        say("STOP: --workers must be >= 1")
        return 2
    try:
        import numpy
        npv = numpy.__version__
    except Exception:
        npv = "not installed (not used)"
    with open(os.path.abspath(__file__), "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    say("=" * 100)
    say("CBO-GAP refcheck -- file-and-line citations in the N46 and N47 logs (N47 REFERENCE VERIFICATION){}".format(
        "  SELFTEST" if a.selftest else ""))
    say("=" * 100)
    say("  refcheck sha256 {}".format(sha))
    say("  python {}   numpy {}   platform {}   workers {}".format(
        platform.python_version(), npv, platform.platform(), a.workers))
    say("  scope: first {} lines contain python, numpy, platform, worker (case ignored) and N46 or N47".format(HEADER_LINES))
    say("  excluded by header marker: '{}' (triage log), then '{}' (own output)".format(TRIAGE_MARK, SELF_MARK))
    say("  default aliases: {}".format(", ".join("{} = {}".format(k, v) for k, v in DEFAULT_ALIASES)))
    say("  extraction: PATH:N, PATH N, PATH line(s) N, lists, ALIAS N, and PATH W1..W3 (N (1 to 3 words, no file or alias word)")
    say("  NOT EXTRACTED: file token with a number on its line (or the adjacent line at a line edge), alias with a"
        " number after it; listed, outside the verdict")
    say("  quotes: fragments >= {} chars; quoted span <= {} log lines and {} chars; table form >= 3 spaces".format(
        MIN_FRAG, MAX_QUOTE_LINES, MAX_QUOTE_CHARS))
    say("  classes: MATCH, MISMATCH, UNRESOLVABLE, NOQUOTE; CLEAN iff MISMATCH = 0 and UNRESOLVABLE = 0")
    say("  seeds: none (deterministic)   writes nothing; this console output is the record")
    if a.selftest:
        say("  mode selftest (synthetic repository; no project file read)")
        say("")
        return selftest(a.workers)
    if not a.commit:
        say("STOP: --commit REV or --commit added is required")
        return 2
    repo = a.repo or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    try:
        top = git(repo, ["rev-parse", "--show-toplevel"]).strip()
        head = rev_hash(top, "HEAD")
        if a.commit != "added":
            ch = rev_hash(top, a.commit)
    except RuntimeError as ex:
        say("STOP: {}".format(ex))
        return 2
    say("  repository {}   HEAD {}".format(top, head))
    say("  commit {}".format("added (each log's adding commit, listed under SCOPE)" if a.commit == "added"
                             else "{} = {}".format(a.commit, ch)))
    say("  logs-dir {}".format(a.logs_dir))
    say("")
    code, _, _, _, _ = run_check(top, a.logs_dir, a.commit, a.workers)
    say("refcheck exit {}".format(code))
    return code


if __name__ == "__main__":
    sys.exit(main())
