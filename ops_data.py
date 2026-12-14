"""Practice data of the AIOps & SRE internship (CareerByteCode). Plain Python 3, nothing to install.
Every set (1-20) is the online ordering service of another small business, with one day of logs (1 Dec 2026):
access log, error log and deploys, and ONE incident hidden in it. Made from the set number, so you, your trainer
and Colab always get exactly the same lines."""
import os, random

SHOPS = ["Anna Bakery", "Kumar Mobiles", "Green Leaf Cafe", "Sri Textiles", "Book Nook", "Fresh Mart", "Spark Electricals",
         "Glow Salon", "Fit Zone", "Paws Pet Store", "Toy Planet", "Sweet Spot", "Print Hub", "Cycle World", "Herbal Care",
         "Pizza Corner", "Shoe Box", "Craft Studio", "Tech Fix", "Flower Bay"]
CITIES = ["Chennai", "Madurai", "Bengaluru", "Coimbatore", "Pune", "Hyderabad", "Kochi", "Mumbai", "Delhi", "Jaipur",
          "Lucknow", "Kolkata", "Ahmedabad", "Mysuru", "Trichy", "Chandigarh", "Indore", "Goa", "Vizag", "Puducherry"]
CAUSES = ["database", "memory", "deploy"]          # logs(s, cause="none") gives a calm day with no incident
PATHS = ["/", "/menu", "/cart", "/checkout", "/order", "/health"]
DAY = "2026-12-01"


def service(s):
    s = max(1, min(20, int(s))); r = random.Random(300 + s)
    return {"set": s, "biz": SHOPS[s - 1], "city": CITIES[s - 1], "name": SHOPS[s - 1].lower().replace(" ", "-") + "-orders",
            "cause": CAUSES[(s - 1) % 3], "start": r.randint(9 * 60, 19 * 60), "dur": r.randint(20, 40), "slo": 99.5}


def hhmm(m):
    return f"{DAY} {m // 60:02d}:{m % 60:02d}"


def logs(s, cause=None, start=None, dur=None, seed=0):
    """(access lines, error lines, deploys) for one day. The incident: cause, start minute, length in minutes."""
    sv = service(s); cause = cause or sv["cause"]; start = sv["start"] if start is None else start; dur = dur or sv["dur"]
    r = random.Random(7000 + 31 * sv["set"] + seed)
    acc, err, dep = [], [], [(hhmm(8 * 60 + 5), "v1.4.0")]
    if cause == "deploy":
        dep.append((hhmm(start), "v1.5.0")); dep.append((hhmm(start + dur), "v1.4.0 (rolled back)"))
    else:
        dep.append((hhmm(max(0, start - 150)), "v1.4.1"))
    for m in range(24 * 60):
        busy = 1 + (1 if 11 * 60 <= m <= 14 * 60 or 18 * 60 <= m <= 21 * 60 else 0)
        inc = cause != "none" and start <= m < start + dur      # cause "none" = a calm day
        for _ in range(2 + busy + r.randint(0, 2)):
            path = PATHS[r.randint(0, 5)]; ms = r.randint(40, 160); st = 200
            if r.random() < 0.0005: st = 500
            if inc and path != "/health":
                k = (m - start + 1) / dur
                if cause == "database":
                    ms += r.randint(800, 2500)
                    if r.random() < 0.35: st = 504
                elif cause == "memory":
                    ms += int(1800 * k) + r.randint(0, 300)
                    if r.random() < 0.2 * k: st = 503
                else:
                    if path in ("/checkout", "/order") or r.random() < 0.3: st = 500
            acc.append(f"{hhmm(m)}:{r.randint(0, 59):02d} GET {path} {st} {ms}ms")
        if inc:
            msg = {"database": "DB timeout after 2000 ms (pool 20/20 busy)", "memory": "Worker restarted: OutOfMemory (heap 98%)",
                   "deploy": "KeyError: 'coupon' in checkout (v1.5.0)"}[cause]
            if r.random() < 0.6:
                err.append(f"{hhmm(m)}:{r.randint(0, 59):02d} ERROR {msg}")
        elif r.random() < 0.01:
            err.append(f"{hhmm(m)}:{r.randint(0, 59):02d} WARN slow request on /menu")
    return acc, err, dep


def write(s, folder="data"):
    acc, err, dep = logs(s)
    os.makedirs(folder, exist_ok=True)
    for name, lines in (("access.log", acc), ("error.log", err), ("deploys.txt", [f"{t} {v}" for t, v in dep])):
        with open(os.path.join(folder, name), "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
    return folder


def trouble(acc):
    """(start, end) minute of the longest run of bad minutes (5xx or slower than 1000 ms), gaps up to 5 minutes."""
    bad = sorted({p["minute"] for p in map(parse, acc) if p["status"] >= 500 or p["ms"] > 1000})
    runs = []
    for m in bad:
        if runs and m - runs[-1][1] <= 5:
            runs[-1][1] = m
        else:
            runs.append([m, m])
    a, b = max(runs, key=lambda x: x[1] - x[0]) if runs else (0, 0)
    return a, b


def parse(line):
    """'2026-12-01 13:05:22 GET /cart 200 87ms' -> dict"""
    d, t, meth, path, st, ms = line.split()
    return {"time": t, "minute": int(t[:2]) * 60 + int(t[3:5]), "path": path, "status": int(st), "ms": int(ms[:-2])}


def shop(s):
    """The business behind the service (same shape as the other internships)."""
    sv = service(s)
    return {"set": sv["set"], "biz": sv["biz"], "city": sv["city"], "kind": "online ordering service"}
