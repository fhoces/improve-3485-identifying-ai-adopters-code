"""From the four record files the paper describes to Figure 4.1 (AI adopters by broad sector, UK, 2019).
Written from the paper only. Never run on the authors' data."""
import csv
import re
from collections import Counter, defaultdict

import settings as S

# NACE Rev.2 divisions to sections (the public classification).
SECTION_RANGES = [("A", 1, 3), ("B", 5, 9), ("C", 10, 33), ("D", 35, 35), ("E", 36, 39), ("F", 41, 43),
                  ("G", 45, 47), ("H", 49, 53), ("I", 55, 56), ("J", 58, 63), ("K", 64, 66), ("L", 68, 68),
                  ("M", 69, 75), ("N", 77, 82), ("O", 84, 84), ("P", 85, 85), ("Q", 86, 88), ("R", 90, 93),
                  ("S", 94, 96), ("T", 97, 98), ("U", 99, 99)]

REQUIRED = {
    "ipr.csv": ["applicant_name", "applicant_type", "ip_type", "office", "year"],
    "glassai.csv": ["name", "website", "company_number", "postcode", "nace", "entity_type"],
    "postings.csv": ["job_id", "employer_name", "posting_date", "skills", "postcode", "nace"],
    "orbis.csv": ["bvd_id", "name", "company_number", "postcode", "nace4", "consolidation_code", "year",
                  "employees", "turnover", "incorporation_date"],
}


def read_csv(path, name):
    with open(path, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    missing = [c for c in REQUIRED[name] if rows and c not in rows[0]]
    if missing:
        raise SystemExit(f"{name}: missing columns {missing}")
    return rows


def division(nace):
    digits = re.sub(r"\D", "", nace or "")
    return int(digits[:2]) if len(digits) >= 2 else None


def section(nace):
    d = division(nace)
    if d is None:
        return None
    for letter, lo, hi in SECTION_RANGES:
        if lo <= d <= hi:
            return letter
    return None


def sector_key(nace):
    return section(nace) if S.SECTOR_LEVEL == "section" else division(nace)


def postcode_key(pc):
    pc = (pc or "").strip().upper()
    if not pc:
        return None
    return pc.split()[0] if S.POSTCODE_LEVEL == "outward" else pc.replace(" ", "")


def harmonise(name):
    s = (name or "").lower().replace("&", " and ")
    s = re.sub(r"[^\w\s]", " ", s)
    words = [w for w in s.split() if w not in S.LEGAL_FORMS]
    return " ".join(words)


def is_university(name):
    low = (name or "").lower()
    return any(w in low for w in S.UNIVERSITY_WORDS)


def jaro_winkler(a, b, p=0.1):
    if a == b:
        return 1.0
    la, lb = len(a), len(b)
    if not la or not lb:
        return 0.0
    win = max(la, lb) // 2 - 1
    ma, mb = [False] * la, [False] * lb
    m = 0
    for i, ch in enumerate(a):
        for j in range(max(0, i - win), min(lb, i + win + 1)):
            if not mb[j] and b[j] == ch:
                ma[i] = mb[j] = True
                m += 1
                break
    if not m:
        return 0.0
    t, k = 0, 0
    for i in range(la):
        if ma[i]:
            while not mb[k]:
                k += 1
            t += a[i] != b[k]
            k += 1
    jaro = (m / la + m / lb + (m - t / 2) / m) / 3
    pre = 0
    for x, y in zip(a[:4], b[:4]):
        if x != y:
            break
        pre += 1
    return jaro + pre * p * (1 - jaro)


# ---------- sources to entities ----------

def is_individual(name):
    """p.53: the typical naming pattern "surname comma first name"."""
    parts = (name or "").split(",")
    return S.INDIVIDUAL_COMMA_PATTERN and len(parts) == 2 and all(re.fullmatch(r"[A-Za-z'\- .]+", p.strip() or "0") for p in parts)


def ipr_entities(rows):
    ents = {}
    for r in rows:
        if ((r["applicant_type"] or "").lower() in ("individual", "university") or is_university(r["applicant_name"])
                or is_individual(r["applicant_name"])):
            continue
        h = harmonise(r["applicant_name"])
        if h:
            ents.setdefault(h, {"hname": h, "company_number": "", "postcode": None, "sector": None})
    return list(ents.values())


def glassai_entities(rows):
    out = []
    for r in rows:
        if (r["entity_type"] or "").lower() == "university" or is_university(r["name"]):
            continue
        out.append({"hname": harmonise(r["name"]), "company_number": (r["company_number"] or "").strip(),
                    "postcode": postcode_key(r["postcode"]), "sector": sector_key(r["nace"])})
    return out


def clean_text(s):
    return " ".join(re.sub(r"[^a-z0-9+#]+", " ", (s or "").lower()).split())


def prepare_keywords(pairs):
    """[(keyword, group)] -> {cleaned keyword: set of groups}."""
    kw = defaultdict(set)
    for k, g in pairs:
        if clean_text(k):
            kw[clean_text(k)].add(g)
    if not kw:
        raise SystemExit("keyword list is empty")
    return kw


def skill_groups(skill, keywords):
    s = clean_text(skill)
    if S.KEYWORD_MATCH == "exact":
        return set(keywords.get(s, ()))
    padded = f" {s} "
    return {g for k, gs in keywords.items() if f" {k} " in padded for g in gs}


def posting_is_ai(skills, keywords):
    """One posting. Rule of footnote 47 (Squicciarini and Nachtigall 2021), see settings.POSTING_RULE."""
    per_skill = [g for g in (skill_groups(s, keywords) for s in skills.split(";")) if g]
    if S.POSTING_RULE == "one_skill":
        return len(per_skill) >= 1
    if S.POSTING_RULE == "two_skills":
        return len(per_skill) >= 2
    if S.POSTING_RULE != "two_groups":
        raise SystemExit("POSTING_RULE must be two_groups, two_skills or one_skill")
    return any(g1 != g2 for i, a in enumerate(per_skill) for b in per_skill[i + 1:] for g1 in a for g2 in b)


def lightcast_entities(rows, keywords):
    per = defaultdict(lambda: {"n": 0, "postcodes": Counter(), "sectors": Counter()})
    for r in rows:
        emp = (r["employer_name"] or "").strip()
        if not emp or is_university(emp):          # blank employer names dropped, p.52
            continue
        year = int(r["posting_date"][:4])
        if not S.POSTING_YEARS[0] <= year <= S.POSTING_YEARS[1]:
            continue
        if not posting_is_ai(r["skills"], keywords):
            continue
        h = harmonise(emp)
        per[h]["n"] += 1
        if postcode_key(r["postcode"]):
            per[h]["postcodes"][postcode_key(r["postcode"])] += 1
        if sector_key(r["nace"]) is not None:
            per[h]["sectors"][sector_key(r["nace"])] += 1
    out = []
    for h, v in per.items():
        if v["n"] >= S.MIN_AI_POSTINGS:
            out.append({"hname": h, "company_number": "",
                        "postcodes": set(v["postcodes"]), "sectors": set(v["sectors"])})
    return out


# ---------- Orbis ----------

def orbis_firms(rows):
    """One account per firm and year, unconsolidated first (p.52); firm identity from its latest year."""
    rank = {c: i for i, c in enumerate(S.CONSOLIDATION_PRIORITY)}
    best = {}
    for r in rows:
        key = (r["bvd_id"], int(r["year"]))
        cur = best.get(key)
        if cur is None or rank.get(r["consolidation_code"], 99) < rank.get(cur["consolidation_code"], 99):
            best[key] = r
    firms = {}
    for (bid, year), r in sorted(best.items(), key=lambda kv: kv[0][1]):
        f = firms.setdefault(bid, {"bvd_id": bid, "years": {}})
        f["years"][year] = r
        f.update(hname=harmonise(r["name"]), company_number=(r["company_number"] or "").strip(),
                 postcode=postcode_key(r["postcode"]), sector=sector_key(r["nace4"]))
    for f in firms.values():
        f["has_info"] = any(y["employees"] or y["turnover"] or y["incorporation_date"] for y in f["years"].values())
    return firms


def match(entities, firms):
    """Return {entity index: bvd_id}, and counts of unique, multiple and unmatched (Figure 3.3)."""
    by_number = defaultdict(list)
    by_name = defaultdict(list)
    by_block = defaultdict(list)
    for f in firms.values():
        if f["company_number"]:
            by_number[f["company_number"]].append(f)
        by_name[f["hname"]].append(f)
        by_block[f["hname"][:2]].append(f)
    result, counts = {}, Counter()
    for i, e in enumerate(entities):
        cands = by_number.get(e["company_number"], []) if e["company_number"] else []
        if not cands:
            cands = by_name.get(e["hname"], [])
        if not cands and S.USE_FUZZY and e["hname"]:
            cands = [f for f in by_block[e["hname"][:2]] if jaro_winkler(e["hname"], f["hname"]) >= S.JW_THRESHOLD]
        if len(cands) > 1:
            pcs = e.get("postcodes") or ({e["postcode"]} if e.get("postcode") else set())
            secs = e.get("sectors") or ({e["sector"]} if e.get("sector") is not None else set())
            pc_ok = lambda f: f["postcode"] in pcs
            sec_ok = lambda f: f["sector"] in secs
            tier1 = [f for f in cands if pc_ok(f) and sec_ok(f) and f["has_info"]]
            tier2 = [f for f in cands if (pc_ok(f) or sec_ok(f)) and f["has_info"]]
            cands = tier1 or tier2 or cands
        if len(cands) == 1:
            result[i] = cands[0]["bvd_id"]
            counts["unique"] += 1
        elif len(cands) > 1:
            counts["multiple"] += 1
            if not S.DROP_REMAINING_MULTIPLE:
                result[i] = sorted(c["bvd_id"] for c in cands)[0]
        else:
            counts["unmatched"] += 1
    return result, counts


# ---------- adopters to Figure 4.1 ----------

def run(inputs, keyword_pairs=None):
    """keyword_pairs: [(keyword, group)]. None (a real run): read Annex Table C.1 from the Baruffaldi et al. (2020) PDF
    in the inputs folder. The tests pass a made-up list instead, so that they need no file of the authors."""
    if keyword_pairs is None:
        import keywords as K
        keyword_pairs = K.read_c1(f"{inputs}/{S.KEYWORDS_PDF}")
    keywords = prepare_keywords(keyword_pairs)
    firms = orbis_firms(read_csv(f"{inputs}/orbis.csv", "orbis.csv"))
    sources = {
        "innovation": ipr_entities(read_csv(f"{inputs}/ipr.csv", "ipr.csv")),
        "core": glassai_entities(read_csv(f"{inputs}/glassai.csv", "glassai.csv")),
        "talent": lightcast_entities(read_csv(f"{inputs}/postings.csv", "postings.csv"), keywords),
    }
    flags = defaultdict(set)
    match_rates = {}
    for grp, ents in sources.items():
        m, c = match(ents, firms)
        match_rates[grp] = {"entities": len(ents), **{k: c.get(k, 0) for k in ("unique", "multiple", "unmatched")}}
        for bid in m.values():
            flags[bid].add(grp)
    group = {bid: next(g for g in S.GROUP_ORDER if g in fl) for bid, fl in flags.items()}
    kept = {}
    for bid, g in group.items():
        y = firms[bid]["years"].get(S.YEAR)
        if y is None:
            continue
        d = division(y["nace4"])
        if d is None or not S.NACE_DIVISIONS[0] <= d <= S.NACE_DIVISIONS[1]:
            continue
        kept[bid] = (g, S.BROAD_SECTOR[section(y["nace4"])])
    n = len(kept)
    if n == 0:
        raise SystemExit("no AI adopter left after the filters")
    by_sector = Counter(s for _, s in kept.values())
    by_group = Counter(g for g, _ in kept.values())
    labels = list(dict.fromkeys(S.BROAD_SECTOR.values()))
    fig = [(lab, by_sector.get(lab, 0), by_sector.get(lab, 0) / n) for lab in labels]
    return {"figure_4_1": fig, "n": n, "by_group": dict(by_group), "match_rates": match_rates,
            "adopters": kept}
