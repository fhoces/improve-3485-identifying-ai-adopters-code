"""Every choice the paper leaves open, as a named switch, with its place in the paper
(Calvino, Samek, Squicciarini and Morris, OECD STI Working Paper 2022/06)."""

# Adopter rule, p.21 (printed): at least one AI-related job posting in 2012-20.
MIN_AI_POSTINGS = 1
POSTING_YEARS = (2012, 2020)

# AI keywords, footnote 9 and p.50: Annex Table C.1 of Baruffaldi et al. (2020), read from their PDF, one group per cell.
KEYWORDS_PDF = "baruffaldi2020.pdf"
C1_PAGES = (66, 67)
C1_TITLE = "Annex Table C.1. List of AI-related keywords"

# AI-related posting, p.50 and footnote 47: the "conservative approach" of Squicciarini and Nachtigall (2021),
# not printed in this paper. That paper (pages 16-17): at least two AI-related skills of different groups, at most
# one of them software. The software list (UK BEIS) is not public, so the software cap cannot be applied.
# "two_groups" = that rule (two different skills whose keywords fall in two different groups of Table C.1);
# "two_skills" = any two AI skills; "one_skill" = the plain reading of p.50.
POSTING_RULE = "two_groups"
# A keyword counts when it is a whole-word phrase of the cleaned skill name ("phrase"), as in Squicciarini and
# Nachtigall (2021, p.26), or only when the skill name equals the keyword ("exact").
KEYWORD_MATCH = "phrase"

# Universities and individuals dropped "as much as possible", p.24, p.49, p.51; word list p.53 ("university",
# "college" and "school", "such as"), plus "institute of technology" (ours).
UNIVERSITY_WORDS = ("university", "college", "school", "institute of technology")
# Individuals among IPR applicants, p.53: names of the form "surname, first name"; also the applicant type when given.
INDIVIDUAL_COMMA_PATTERN = True

# Name harmonisation, p.52-53. The Imalinker dictionaries are not public. Our list of legal forms.
LEGAL_FORMS = ("ltd", "limited", "plc", "llp", "inc", "co", "company", "group", "holdings", "uk")

# Orbis duplicate accounts, p.52: unconsolidated first (following Bajgar et al. 2020).
CONSOLIDATION_PRIORITY = ("U1", "U2", "C1", "C2")

# Name matching, p.52-53: "high score thresholds", value not printed.
USE_FUZZY = True
JW_THRESHOLD = 0.95

# Multiple matches, p.53: postcode and sector agreement. Levels not printed.
POSTCODE_LEVEL = "full"      # "full" or "outward" (the part before the space)
SECTOR_LEVEL = "section"     # "section" (NACE letter) or "division" (two digits)
DROP_REMAINING_MULTIPLE = True   # p.24, printed

# Groups, p.21 (printed): mutually exclusive, in this order.
GROUP_ORDER = ("innovation", "core", "talent")

# Filters, p.24-25 (printed).
NACE_DIVISIONS = (5, 82)
YEAR = 2019

# Broad sectors of Figure 4.1 (legend and note), by NACE Rev.2 section.
BROAD_SECTOR = {
    "C": "Manufacturing",
    "G": "Wholesale & Retail",
    "J": "Information & Communication",
    "K": "Finance & Insurance",
    "M": "Professional & Scientific",
    "L": "Administrative & Real Estate",
    "N": "Administrative & Real Estate",
    "B": "Other industries", "D": "Other industries", "E": "Other industries",
    "F": "Other industries", "H": "Other industries", "I": "Other industries",
}
