"""Made-up files shaped like the four sources the paper describes (Annex A). Made-up data never count.
python3 test/make_fixtures.py <folder>"""
import csv
import os
import random
import sys

out = sys.argv[1]
os.makedirs(out, exist_ok=True)
rnd = random.Random(3485)


def write(name, cols, rows):
    with open(os.path.join(out, name), "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(cols)
        w.writerows(rows)


# A made-up keyword list with groups (the real one is Annex Table C.1 of Baruffaldi et al. 2020, read from their PDF;
# the tests pass this list to pipeline.run so that they need no file of the authors).
write("keywords_madeup.csv", ["keyword", "group"], [
    ["machine learning", "g01"], ["neural network", "g02"], ["convolutional neural network", "g02"],
    ["natural language processing", "g03"], ["computer vision", "g04"]])

# Orbis: id, name, number, postcode, NACE 4-digit, consolidation code, year, employees, turnover, incorporation date.
O = [("O01", "Alpha Analytics Ltd", "0001", "EC1A 1BB", "6201"),
     ("O02", "Beta Robotics PLC", "0002", "M1 1AE", "2829"),
     ("O03", "Gamma Consulting LLP", "0003", "LS1 4AP", "7022"),
     ("O04", "Delta Bank Ltd", "0004", "E14 5AB", "6419"),
     ("O05", "Epsilon Retail Ltd", "0005", "B1 1AA", "4791"),
     ("O06", "Zeta Property Ltd", "0006", "SW1A 1AA", "6820"),
     ("O07", "Eta Farms Ltd", "0007", "NR1 1AA", "0111"),
     ("O08", "Theta Health Ltd", "0008", "CB2 1TN", "8610"),
     ("O09", "Iota Systems Ltd", "0009", "G1 1AA", "6201"),
     ("O10", "Iota Systems Ltd", "0010", "G2 2BB", "6201"),
     ("O12", "Lambda Transport Ltd", "0012", "L1 1AA", "4941"),
     ("O13", "Mu Staffing Ltd", "0013", "S1 1AA", "7810"),
     ("O14", "Nu Software Ltd", "0014", "OX1 1AA", "6201"),
     ("O15", "Xi Labs Ltd", "0015", "EH1 1AA", "7211"),
     # added by the second check (28 Dec):
     ("O16", "Omicron Media Ltd", "0016", "W1 1AA", "5911"),     # two postings with one AI skill each: no adopter
     ("O17", "Pi Insurance Ltd", "0017", "EC3 1AA", "6511"),     # one posting, two AI skills of one group: no adopter
     ("O18", "Sigma Insight Ltd", "0018", "BN1 1AA", "7112"),    # AI keyword inside a longer skill name: adopter
     ("O19", "Rhox Robotica Ltd", "0019", "CF1 1AA", "4120"),    # name 0.945 from an IPR applicant: no match at 0.95
     ("O20", "Smith Jane Ltd", "0020", "NE1 1AA", "6920")]       # an individual "Smith, Jane" must not match it
rows = []
for bid, name, cn, pc, nace in O:
    for year in (2018, 2019):
        rows.append([bid, name, cn, pc, nace, "U1", year, rnd.randint(2, 500), rnd.choice(["", rnd.randint(100, 90000)]), "2010-05-01"])
# a consolidated account of Alpha with another code: must lose to the unconsolidated one
rows.append(["O01", "Alpha Analytics Ltd", "0001", "EC1A 1BB", "1011", "C1", 2019, 900, 120000, "2010-05-01"])
# Kappa: only a 2018 account
rows.append(["O11", "Kappa Data Ltd", "0011", "BS1 1AA", "6311", "U1", 2018, 12, "", "2016-02-02"])
# 300 other firms, never adopters
for k in range(300):
    nace = rnd.choice(["1011", "2511", "4110", "4711", "4941", "5610", "6201", "6820", "6920", "7810", "8610"])
    rows.append([f"F{k:04d}", f"Firm{k:04d} Trading Ltd", f"9{k:04d}", f"ZZ{k % 9} 1AA", nace,
                 rnd.choice(["U1", "U2"]), 2019, rnd.choice(["", rnd.randint(1, 300)]), "", "2005-01-01"])
rnd.shuffle(rows)
write("orbis.csv", ["bvd_id", "name", "company_number", "postcode", "nace4", "consolidation_code", "year",
                    "employees", "turnover", "incorporation_date"], rows)

write("ipr.csv", ["applicant_name", "applicant_type", "ip_type", "office", "year"], [
    ["Beta Robotics plc", "firm", "patent", "IP5", 2016],
    ["Alpha Analytics Holdings Limited", "firm", "trademark", "EUIPO", 2018],
    ["University of Somewhere", "university", "patent", "IP5", 2015],
    ["John Smith", "individual", "patent", "IP5", 2014],
    ["Iota Systems Ltd", "firm", "trademark", "USPTO", 2017],
    ["Rho Robotics Ltd", "firm", "patent", "IP5", 2017],
    ["Smith, Jane", "", "patent", "IP5", 2016],
])

write("glassai.csv", ["name", "website", "company_number", "postcode", "nace", "entity_type"], [
    ["Nu Software", "nusoftware.example", "0014", "OX1 1AA", "6201", "company"],
    ["Alpha Analytics", "alpha.example", "0001", "EC1A 1BB", "6201", "company"],
    ["Xi Lab", "xilab.example", "", "", "7211", "company"],
    ["Kappa Data", "kappa.example", "0011", "BS1 1AA", "6311", "company"],
    ["Eta Farms", "eta.example", "0007", "", "0111", "company"],
    ["Imperial College", "college.example", "", "SW7 2AZ", "8542", "university"],
])

AI2 = "machine learning; neural network; python"
AI1 = "machine learning; sales; excel"
NO = "excel; customer service"
P = [("Gamma Consulting LLP", "2019-03-01", AI2, "LS1 4AP", "7022"),
     ("Gamma Consulting", "2020-06-01", AI2, "LS1 4AP", "7022"),
     ("Delta Bank", "2015-01-10", AI2, "E14 5AB", "6419"),
     ("Epsilon Retail", "2018-05-05", AI1, "B1 1AA", "4791"),
     ("Zeta Property", "2019-07-07", AI2, "", ""),
     ("Lambda Transport", "2021-02-02", AI2, "L1 1AA", "4941"),
     ("Mu Staffing Ltd", "2013-04-04", AI2, "S1 1AA", "7810"),
     ("Iota Systems", "2017-09-09", AI2, "G1 1AA", "6201"),
     ("Theta Health", "2016-01-01", AI2, "CB2 1TN", "8610"),
     ("Nu Software", "2020-11-11", AI2, "OX1 1AA", "6201"),
     ("Beta Robotics", "2012-12-12", AI2, "M1 1AE", "2829"),
     ("", "2019-01-01", AI2, "", ""), ("", "2019-02-01", AI2, "", ""), ("", "2020-03-01", AI2, "", ""),
     ("Oxford University", "2019-01-01", AI2, "OX1 2JD", "8542"),
     ("Omicron Media", "2018-03-03", "machine learning; sales", "W1 1AA", "5911"),
     ("Omicron Media", "2019-03-03", "computer vision; excel", "W1 1AA", "5911"),
     ("Pi Insurance", "2019-04-04", "neural network; convolutional neural network; excel", "EC3 1AA", "6511"),
     ("Sigma Insight", "2020-05-05", "machine learning engineering; computer vision; excel", "BN1 1AA", "7112")]
P += [(f"Firm{k:04d} Trading", "2018-01-01", NO, "", "") for k in range(40)]
write("postings.csv", ["job_id", "employer_name", "posting_date", "skills", "postcode", "nace"],
      [[f"J{i:05d}", *p] for i, p in enumerate(P)])
print("made-up files in", out)
