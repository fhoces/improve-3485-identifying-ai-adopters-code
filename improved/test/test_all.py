"""Tests on made-up files. The expected values follow from how the made-up files were built (see make_fixtures.py),
never from the paper. python3 test/test_all.py [<output file for checks>]"""
import importlib
import os
import shutil
import subprocess
import sys
import tempfile

sys.dont_write_bytecode = True

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(os.path.dirname(HERE), "code")
CHECKS = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(HERE), "out", "checks.txt")

EXPECTED_SECTORS = {"Information & Communication": 3, "Professional & Scientific": 3,
                    "Administrative & Real Estate": 2, "Manufacturing": 1, "Finance & Insurance": 1,
                    "Wholesale & Retail": 0, "Other industries": 0}
EXPECTED_GROUPS = {"innovation": 2, "core": 2, "talent": 6}
EXPECTED_TALENT_ENTITIES = 9


def load(code_dir):
    for m in ("settings", "pipeline"):
        sys.modules.pop(m, None)
    sys.path.insert(0, code_dir)
    try:
        S = importlib.import_module("settings")
        P = importlib.import_module("pipeline")
    finally:
        sys.path.pop(0)
    return S, P


def outcome(code_dir, fx, **switches):
    S, P = load(code_dir)
    for k, v in switches.items():
        setattr(S, k, v)
    try:
        with open(os.path.join(fx, "keywords_madeup.csv")) as f:
            pairs = [tuple(line.rstrip("\n").split(",")) for line in f][1:]
        r = P.run(fx, pairs)
    except Exception as e:  # a crash is a failed check
        return {"error": f"{type(e).__name__}: {e}"}
    return {"sectors": {lab: k for lab, k, _ in r["figure_4_1"]}, "groups": r["by_group"],
            "talent_entities": r["match_rates"]["talent"]["entities"], "n": r["n"],
            "adopters": r["adopters"]}


def passes(o):
    return ("error" not in o and o["sectors"] == EXPECTED_SECTORS and o["groups"] == EXPECTED_GROUPS
            and o["talent_entities"] == EXPECTED_TALENT_ENTITIES and o["n"] == sum(EXPECTED_SECTORS.values()))


def planted(fx, old, new, label):
    tmp = tempfile.mkdtemp()
    # no __pycache__: a same-size edit made in the same second would otherwise run the stale bytecode (second check, 28 Dec)
    shutil.copytree(CODE, os.path.join(tmp, "code"), ignore=shutil.ignore_patterns("__pycache__"))
    p = os.path.join(tmp, "code", "pipeline.py")
    src = open(p).read()
    assert src.count(old) == 1, f"plant text not found once: {label}"
    open(p, "w").write(src.replace(old, new))
    o = outcome(os.path.join(tmp, "code"), fx)
    shutil.rmtree(tmp)
    return o


def main():
    fx = tempfile.mkdtemp()
    subprocess.run([sys.executable, os.path.join(HERE, "make_fixtures.py"), fx], check=True, capture_output=True)
    lines, ok_all = [], True

    def check(name, got, want, ok):
        nonlocal ok_all
        ok_all &= ok
        lines.append(f"{'PASSED' if ok else 'FAILED'}\t{name}\tgot {got}\twant {want}")

    base = outcome(CODE, fx)
    check("default run: adopters by broad sector", base.get("sectors", base.get("error")), EXPECTED_SECTORS, passes(base))
    check("default run: adopters by group", base.get("groups"), EXPECTED_GROUPS, base.get("groups") == EXPECTED_GROUPS)
    check("default run: AI employers in postings", base.get("talent_entities"), EXPECTED_TALENT_ENTITIES,
          base.get("talent_entities") == EXPECTED_TALENT_ENTITIES)
    check("Alpha keeps its unconsolidated sector", base["adopters"].get("O01"), ("innovation", "Information & Communication"),
          base["adopters"].get("O01") == ("innovation", "Information & Communication"))
    check("Iota resolved to the postcode match", "O09" in base["adopters"] and "O10" not in base["adopters"], True,
          "O09" in base["adopters"] and "O10" not in base["adopters"])

    # switches move the result as they should
    s1 = outcome(CODE, fx, POSTING_RULE="one_skill")
    check("switch: one AI skill a posting adds the retailer, the media firm and the insurer", s1["n"], 13,
          s1["n"] == 13 and s1["sectors"]["Wholesale & Retail"] == 1)
    s3 = outcome(CODE, fx, POSTING_RULE="two_skills")
    check("switch: two AI skills of one group add the insurer", s3["n"], 11, s3["n"] == 11 and s3["sectors"]["Finance & Insurance"] == 2)
    s4 = outcome(CODE, fx, KEYWORD_MATCH="exact")
    check("switch: exact skill names lose the keyword inside a longer skill", s4["n"], 9, s4["n"] == 9)
    s5 = outcome(CODE, fx, INDIVIDUAL_COMMA_PATTERN=False)
    check("switch: without the 'surname, first name' rule the individual matches a firm", s5["n"], 11, s5["n"] == 11)
    s2 = outcome(CODE, fx, USE_FUZZY=False)
    check("switch: no fuzzy matching loses the misspelt lab", s2["n"], 9, s2["n"] == 9)

    # planted errors: each must make the default check fail
    plants = [
        ("multiple matches kept", "if not S.DROP_REMAINING_MULTIPLE:", "if True:"),
        ("NACE filter left out", "if d is None or not S.NACE_DIVISIONS[0] <= d <= S.NACE_DIVISIONS[1]:", "if d is None:"),
        ("legal forms kept in names (wrong merge key)", "if w not in S.LEGAL_FORMS]", "]"),
        ("consolidated account kept first", "rank.get(r[\"consolidation_code\"], 99) < rank", "rank.get(r[\"consolidation_code\"], 99) > rank"),
        ("blank employer names kept", "if not emp or is_university(emp):", "if is_university(emp):"),
        ("firm in two sources counted twice", "n = len(kept)", "n = len(kept) + sum(len(fl) - 1 for fl in flags.values())"),
        # added by the second check (28 Dec)
        ("AI skills summed over an employer's postings, not per posting", "        if not posting_is_ai(r[\"skills\"], keywords):\n            continue\n",
         "        per[harmonise(emp)].setdefault(\"sk\", []).append(r[\"skills\"])\n        if not posting_is_ai(\";\".join(per[harmonise(emp)][\"sk\"]), keywords):\n            continue\n"),
        ("Jaro-Winkler threshold lowered to 0.90", "jaro_winkler(e[\"hname\"], f[\"hname\"]) >= S.JW_THRESHOLD", "jaro_winkler(e[\"hname\"], f[\"hname\"]) >= 0.90"),
        ("2019 record replaced by the latest year", "y = firms[bid][\"years\"].get(S.YEAR)", "y = firms[bid][\"years\"][max(firms[bid][\"years\"])]"),
    ]
    for label, old, new in plants:
        o = planted(fx, old, new, label)
        caught = not passes(o)
        check(f"planted error caught: {label}", "caught" if caught else "missed", "caught", caught)

    shutil.rmtree(fx)
    os.makedirs(os.path.dirname(CHECKS), exist_ok=True)
    with open(CHECKS, "w") as f:
        f.write("Checks on made-up files only (no data of the authors).\n" + "\n".join(lines) + "\n")
    print("\n".join(lines))
    print("ALL PASSED" if ok_all else "SOME FAILED")
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
