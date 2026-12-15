"""Check a BOD/EOD/OFF comment the way the daily-log parser reads it.

Usage:
  python3 check_log.py <comment URL>   # e.g. https://github.com/TechOptionsBD/dhee-deployment/issues/358#issuecomment-123
  python3 check_log.py notes.md        # a file with the comment text
  python3 check_log.py -               # paste the text, then Ctrl-D
  python3 check_log.py --selftest
A URL needs the GitHub CLI (`gh auth login`). Nothing is posted or changed.
"""
import json, re, subprocess, sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

BD = timezone(timedelta(hours=6))  # office hours 09:00-18:00 Dhaka
KIND = re.compile(r"^\W*(BOD|EOD|OFF)\b", re.I)
MONTHS = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
CATS = {"plan": "plan", "build": "build", "test": "test", "review": "review", "other": "other",
        "meeting": "other", "meetings": "other", "support": "other", "deploy": "other", "deploys": "other"}
HRS = re.compile(r"\b(" + "|".join(CATS) + r")\s+(\d+(?:\.\d+)?)\s*h\b", re.I)
EST = re.compile(r"\best\.?\s+(\d+(?:\.\d+)?)\s*h\b", re.I)
ANY_HRS = re.compile(r"\b([a-z]+)\s+(\d+(?:\.\d+)?)\s*h\b", re.I)
SHORT_REF = re.compile(r"(?<![\w/.-])([A-Za-z][\w-]*#\d+)")


def stated_date(body, fallback):
    """Date written in the comment ('08-11-2026', '9 November 2026', '2026-11-09'); else posting date."""
    head = body[:80]
    if m := re.search(r"(\d{4})-(\d{1,2})-(\d{1,2})", head):
        return date(int(m[1]), int(m[2]), int(m[3]))
    if m := re.search(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{4})", head):  # dd-mm-yyyy
        return date(int(m[3]), int(m[2]), int(m[1]))
    if m := re.search(r"(\d{1,2})(?:st|nd|rd|th)?\s+([A-Za-z]{3})[a-z]*,?\s+(\d{4})", head):
        if m[2].lower() in MONTHS:
            return date(int(m[3]), MONTHS[m[2].lower()], int(m[1]))
    return fallback


def hours(body):
    """EOD hours per category, plus (est, actual) summed over lines that carry an estimate.
    Line format: '1. done: ... | plan 0.5h · build 2h · test 1h (est 3h)'. Hours are for planning, never scored."""
    cat, est, act = defaultdict(float), 0.0, 0.0
    for line in body.splitlines():
        found = [(CATS[c.lower()], float(h)) for c, h in HRS.findall(line)]
        for c, h in found:
            cat[c] += h
        if (e := EST.search(line)) and found:
            est += float(e[1])
            act += sum(h for _, h in found)
    return cat, est, act


def off_days(body, fallback):
    """'OFF: 2026-11-24' or 'OFF: 2026-11-24 to 2026-11-26' -> list of dates."""
    ds = [date.fromisoformat(x) for x in re.findall(r"\d{4}-\d{2}-\d{2}", body[:80])]
    if len(ds) >= 2:
        return [ds[0] + timedelta(i) for i in range((ds[1] - ds[0]).days + 1)]
    return [ds[0] if ds else stated_date(body, fallback)]


def check(body, posted=None):
    """Return (summary lines, warnings) for one comment. posted = creation time, if known."""
    if not (m := KIND.match(body)):
        return [], ["Not counted: the comment must START with BOD:, EOD: or OFF:"]
    kind, out, warn = m[1].upper(), [], []
    d = stated_date(body, None)
    if d is None:
        d = posted.astimezone(BD).date() if posted else None
        warn.append("No date in the first line; the posting date is used. Write e.g. 'EOD: 2026-11-17'.")
    if kind == "OFF":
        return [f"OFF days: {', '.join(x.isoformat() for x in off_days(body, d))}"], warn
    out.append(f"{kind} for {d}")
    if posted:
        t = posted.astimezone(BD)
        out.append(f"Posted {t:%Y-%m-%d %H:%M} Dhaka (editing later does not change this time)")
        if d and t.date() > d:
            warn.append(f"Posted on a later day than the {kind} date.")
        elif kind == "BOD" and t.hour * 60 + t.minute > 10 * 60:
            warn.append("BOD posted after 10:00.")
    for n, line in enumerate(body.splitlines(), 1):
        for word, _ in ANY_HRS.findall(line):
            if word.lower() not in CATS and word.lower() != "est":
                warn.append(f"line {n}: '{word} ...h' is not counted. Use plan, build, test, review, other, "
                            f"meeting(s), support or deploy(s), e.g. 'other 2h ({word})'.")
        if kind == "EOD" and re.match(r"\s*\d+[.)]\s*done\b", line, re.I) and not HRS.search(line):
            warn.append(f"line {n}: done item without hours, e.g. '| build 2h'.")
        if EST.search(line) and not HRS.search(line) and kind == "EOD" and not re.search(r"\bpending\b", line, re.I):
            warn.append(f"line {n}: (est ..h) without actual hours on the same line; it is left out of est vs actual.")
        for ref in SHORT_REF.findall(line):
            warn.append(f"line {n}: '{ref}' will not link. Write TechOptionsBD/<repo>#N or the full URL.")
    if kind == "EOD":
        cat, est, act = hours(body)
        if not cat:
            warn.append("No hours found. Add e.g. '| build 2h' per item and 'OTHER: meetings 1h'.")
        else:
            out.append("Hours: " + ", ".join(f"{c} {v:g}h" for c, v in cat.items()) + f" (total {sum(cat.values()):g}h)")
            if est:
                out.append(f"Estimate vs actual (lines with est only): est {est:g}h, actual {act:g}h")
    return out, warn


def load(arg):
    if arg == "-":
        return sys.stdin.read(), None
    if m := re.search(r"github\.com/([\w.-]+)/([\w.-]+)/(?:issues|pull)/\d+#issuecomment-(\d+)", arg):
        r = subprocess.run(["gh", "api", f"repos/{m[1]}/{m[2]}/issues/comments/{m[3]}"], capture_output=True, text=True)
        if r.returncode:
            sys.exit(f"gh api failed: {r.stderr.strip()}")
        c = json.loads(r.stdout)
        return c["body"], datetime.fromisoformat(c["created_at"].replace("Z", "+00:00"))
    return open(arg, encoding="utf-8").read(), None


def selftest():
    cat, est, act = hours("EOD: 2026-11-22\n1. done: dhee-app#676 | plan 0.5h · build 2h · test 1h (est 3h)\n"
                          "2. done: gw#254 | review 1h (est 1h)\nOTHER: meetings 1h · support 0.5h\nBLOCKED: none")
    assert dict(cat) == {"plan": 0.5, "build": 2.0, "test": 1.0, "review": 1.0, "other": 1.5}, cat
    assert (est, act) == (4.0, 4.5), (est, act)
    assert hours("EOD: fixed the testing 2 hours later")[0] == {}  # prose without 'Nh' is ignored
    assert off_days("OFF: 2026-11-24 to 2026-11-26", None) == [date(2026, 11, 24), date(2026, 11, 25), date(2026, 11, 26)]
    assert off_days("OFF: 2026-11-24", None) == [date(2026, 11, 24)]
    assert stated_date("EOD: 08-11-2026 ...", None) == date(2026, 11, 8)
    assert stated_date("EOD: 9 November, 2026", None) == date(2026, 11, 9)
    out, warn = check("EOD: 2026-11-17\n1. done: fix gw#254 | planning 2h\n2. done: TechOptionsBD/dhee-app#676 | build 1h")
    assert any("'planning ...h'" in w for w in warn) and any("'gw#254'" in w for w in warn), warn
    assert any("line 2: done item without hours" in w for w in warn), warn
    assert not any("dhee-app#676" in w for w in warn), warn
    assert check("Today I did: EOD")[1][0].startswith("Not counted"), "kind must be first"
    late = datetime(2026, 11, 18, 3, 0, tzinfo=timezone.utc)  # 09:00 Dhaka next day
    assert any("later day" in w for w in check("EOD: 2026-11-17\n1. done: x | build 1h", late)[1])
    print("selftest ok")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    if sys.argv[1] == "--selftest":
        sys.exit(selftest())
    out, warn = check(*load(sys.argv[1]))
    print("\n".join(out))
    print("\n".join(["", "Fix these:"] + [f"- {w}" for w in warn]) if warn else "\nOK: no problems found.")
    sys.exit(1 if warn else 0)
