"""Erzeugt docs/FJG_Backlog.xlsx aus den GitHub-Issues von DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft.

GitHub ist die einzige Quelle: Status, Verantwortliche, Milestones, Labels, Unter-Issues und Abhängigkeiten
kommen aus den Issues. Die Excel-Datei nie händisch ändern, sondern neu erzeugen:

    gh auth login            # einmalig
    pip install openpyxl     # einmalig
    python tools/backlog/export_backlog.py

Optional: --out <pfad>, --repo <owner/name>
"""
import argparse
import datetime as dt
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

from openpyxl import Workbook
from openpyxl.chart import BarChart, DoughnutChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.chart.series import DataPoint, SeriesLabel
from openpyxl.chart.shapes import GraphicalProperties
from openpyxl.formatting.rule import CellIsRule, DataBarRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as CL

# ---------------------------------------------------------------- Konfiguration
PRIO = ["Muss", "Kann"]
STATUS = ["Offen", "In Arbeit", "In Prüfung", "Erledigt", "Verworfen"]
TEAM = [("Magdalena Stangl", "magdalenastangl"), ("Thomas Gobly-Heigl", "ThomasGobly"), ("Lukas Bsteh", "LukasBst07"),
        ("Dominik Teufl", "dteufl"), ("Dion Kerschbaumer", None)]
ALIAS = {"Thomas Gobly": "ThomasGobly"}  # Git-Name ohne verknüpften GitHub-Account -> Login
START, ENDE = dt.date(2026, 11, 30), dt.date(2027, 3, 26)
FERIEN = [("Weihnachtsferien", dt.date(2026, 12, 24), dt.date(2027, 1, 6)),
          ("Semesterferien", dt.date(2027, 2, 1), dt.date(2027, 2, 6)),
          ("Osterferien", dt.date(2027, 3, 20), dt.date(2027, 3, 29))]


# ---------------------------------------------------------------- GitHub lesen
def gh(*args):
    p = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    if p.returncode:
        raise SystemExit(f"gh {' '.join(args)} fehlgeschlagen:\n{p.stderr}")
    return json.loads(p.stdout) if p.stdout.strip() else None


def gh_pages(path):
    out, page = [], 1
    while True:
        chunk = gh("api", f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}")
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


ISSUE_Q = """query($o:String!,$n:String!,$c:String){repository(owner:$o,name:$n){issues(first:100,after:$c){
 pageInfo{hasNextPage endCursor} nodes{number title state stateReason body url createdAt closedAt
 labels(first:20){nodes{name}} milestone{title dueOn} assignees(first:10){nodes{login}}
 parent{number} subIssuesSummary{total completed} blockedBy(first:30){nodes{number state}}
 closedByPullRequestsReferences(first:10,includeClosedPrs:true){nodes{number}}}}}}"""


def load(repo):
    owner, name = repo.split("/")
    issues, cur = [], None
    while True:
        args = ["api", "graphql", "-f", f"query={ISSUE_Q}", "-f", f"o={owner}", "-f", f"n={name}"]
        if cur:
            args += ["-f", f"c={cur}"]
        r = gh(*args)["data"]["repository"]["issues"]
        issues += r["nodes"]
        if not r["pageInfo"]["hasNextPage"]:
            break
        cur = r["pageInfo"]["endCursor"]
    prs = gh("pr", "list", "-R", repo, "--state", "all", "-L", "500", "--json",
             "number,title,state,author,reviewDecision,createdAt,mergedAt,headRefName,additions,deletions,url,body")
    milestones = gh_pages(f"repos/{repo}/milestones?state=all")
    runs = gh("api", f"repos/{repo}/actions/runs?per_page=100")["workflow_runs"]
    pr_author = {}
    for p in prs:
        for c in gh_pages(f"repos/{repo}/pulls/{p['number']}/commits"):
            pr_author[c["sha"]] = p["author"]["login"]
    commits = {}
    for b in gh_pages(f"repos/{repo}/branches"):
        for c in gh_pages(f"repos/{repo}/commits?sha={b['name']}"):
            if c["sha"] in commits or len(c["parents"]) > 1:
                continue
            git_name = c["commit"]["author"]["name"]
            login = pr_author.get(c["sha"]) or (c["author"] or {}).get("login") or ALIAS.get(git_name, git_name)
            commits[c["sha"]] = dict(sha=c["sha"][:7], msg=c["commit"]["message"].split("\n")[0],
                                     git=git_name, login=login, date=c["commit"]["author"]["date"][:10])
    return issues, prs, milestones, runs, sorted(commits.values(), key=lambda x: x["date"], reverse=True)


# ---------------------------------------------------------------- Issues auswerten
def field(body, name):
    m = re.search(rf"\*\*{name}:\*\*\s*([^\n·]*)", body or "")
    return m.group(1).strip().strip("`").strip() if m else ""


def section(body, name):
    m = re.search(rf"## {name}\n(.*?)(?=\n## |\n---|\Z)", body or "", re.S)
    return m.group(1).strip() if m else ""


def ddate(s, year=None):
    m = re.match(r"(\d{1,2})\.(\d{1,2})\.(\d{4})?", s.strip())
    return dt.date(int(m.group(3) or year), int(m.group(2)), int(m.group(1))) if m else None


def zeitraum(s):
    """'18.1.–12.2.2027' -> (date, date); Start ohne Jahr bekommt das Jahr des Endes."""
    if "–" not in s:
        return None, None
    a, b = s.split("–", 1)
    end = ddate(b)
    start = ddate(a, end.year) if end else None
    if start and end and start > end:
        start = start.replace(year=end.year - 1)
    return start, end


def ident(title):
    m = re.match(r"^((?:AP|O)-\d\d(?:\.\d+)?):\s*(.*)$", title)
    return (m.group(1), m.group(2)) if m else ("", title)


def split_req(title):
    m = re.match(r"^(.*?)\s*\(([^()]*(?:F|N|S)-\d\d[^()]*)\)\s*$", title)
    return (m.group(1), m.group(2)) if m else (title, "")


def status_of(i, prmap, linked):
    if i["state"] == "CLOSED":
        return "Verworfen" if i["stateReason"] == "NOT_PLANNED" else "Erledigt"
    if any(prmap[n]["state"] == "OPEN" for n in linked):
        return "In Prüfung"
    return "In Arbeit" if i["assignees"]["nodes"] else "Offen"


def parse(issues, prs):
    prmap = {p["number"]: p for p in prs}
    # PRs, die ein Issue mit "Closes #n" nennen (auch solange sie offen sind)
    pr_refs = defaultdict(set)
    for p in prs:
        for n in re.findall(r"(?:close[sd]?|fix(?:e[sd])?|resolve[sd]?)\s+#(\d+)", p.get("body") or "", re.I):
            pr_refs[int(n)].add(p["number"])
    by_num = {i["number"]: i for i in issues}
    id_of = {i["number"]: ident(i["title"])[0] or f"#{i['number']}" for i in issues}
    blocks = defaultdict(list)
    for i in issues:
        for b in i["blockedBy"]["nodes"]:
            blocks[b["number"]].append(id_of[i["number"]])

    aps, items, ops = [], [], []
    for i in issues:
        labels = [l["name"] for l in i["labels"]["nodes"]]
        bid, rest = ident(i["title"])
        titel, req = split_req(rest)
        ap = next((f"AP-{l.split(':')[1]}" for l in labels if l.startswith("ap:")), "")
        prio = "Muss" if "prio:muss" in labels else ("Kann" if "prio:kann" in labels else "")
        linked = sorted(({n["number"] for n in i["closedByPullRequestsReferences"]["nodes"]} | pr_refs[i["number"]]) & prmap.keys())
        status = status_of(i, prmap, linked)
        assignees = [a["login"] for a in i["assignees"]["nodes"]]
        owner = ", ".join(assignees) or ", ".join(sorted({prmap[n]["author"]["login"] for n in linked if prmap[n]["state"] == "OPEN"}))
        # offene Blocker: eigene und die des Arbeitspakets
        blk = [b for b in i["blockedBy"]["nodes"] if b["state"] == "OPEN"]
        if i["parent"]:
            blk += [b for b in by_num[i["parent"]["number"]]["blockedBy"]["nodes"] if b["state"] == "OPEN"]
        blk = sorted({id_of[b["number"]] for b in blk})
        base = dict(id=bid or f"#{i['number']}", num=i["number"], url=i["url"], ap=ap, titel=titel, req=req, prio=prio,
                    status=status, owner=owner, milestone=(i["milestone"] or {}).get("title", ""), prs=linked,
                    blocked=", ".join(blk), closed=(i["closedAt"] or "")[:10], labels=labels)

        if "typ:offener-punkt" in labels:
            klaert = ", ".join(l.split(":")[1].capitalize().replace("Schul-it", "Schul-IT") for l in labels if l.startswith("klärt:"))
            frage = section(i["body"], "Frage").split("\n\n")[0]
            antwort = section(i["body"], "Antwort")
            ops.append(dict(base, status="Geklärt" if i["state"] == "CLOSED" else "Offen", klaert=klaert,
                            frist=ddate(field(i["body"], "Frist")) if field(i["body"], "Frist") else None,
                            betrifft=field(i["body"], "Betrifft"), frage=frage,
                            antwort="" if antwort.startswith("_Hier eintragen") else antwort,
                            blocks=", ".join(sorted(blocks[i["number"]]))))
            continue
        if "typ:arbeitspaket" in labels:
            s, e = zeitraum(field(i["body"], "Zeitraum"))
            aps.append(dict(base, start=s, end=e, subs=i["subIssuesSummary"]["total"]))
            if i["subIssuesSummary"]["total"]:
                continue  # Pakete mit Unter-Issues stehen über ihre Aufgaben im Backlog
            art = "Arbeitspaket"
        elif "typ:aufgabe" in labels:
            art = "Aufgabe"
        elif "Fehler" in labels:
            art = "Fehler"
        elif "rückmeldung" in labels:
            art = "Rückmeldung"
        else:
            continue
        ak = re.findall(r"^- \[( |x|X)\]", section(i["body"], "Akzeptanzkriterien") or section(i["body"], "Fertig, wenn"), re.M)
        items.append(dict(base, art=art, branch=field(i["body"], "Branch"), ak_done=sum(a != " " for a in ak), ak_all=len(ak)))

    def order(it):
        m = re.match(r"AP-(\d\d)(?:\.(\d+))?", it["id"])
        return (it["status"] in ("Erledigt", "Verworfen"), (int(m.group(1)), int(m.group(2) or 0)) if m else (99, it["num"]))
    items.sort(key=order)
    for k, it in enumerate(items, 1):
        it["rang"] = k
    aps.sort(key=lambda a: a["id"])
    ops.sort(key=lambda o: o["id"])
    return aps, items, ops


# ---------------------------------------------------------------- Excel
F = "Arial"
NAVY, TEAL, GREEN = "17324D", "0F9D8A", "548235"
C_STAT = dict(zip(STATUS, ["D9E1F2", "9DC3E6", "FFD966", "A9D18E", "D9D9D9"]))
C_PRIO = {"Muss": "F4B183", "Kann": "C5E0B4"}
STAT_CHART = ["8EA9DB", "5B9BD5", "FFC000", "70AD47", "A5A5A5"]
thin = Side(style="thin", color="D0D7E1")
BORDER = Border(left=thin, right=thin, top=thin, bottom=thin)
BASE = Font(name=F, size=10)
LINK = Font(name=F, size=10, color="0563C1", underline="single")
WRAP = Alignment(wrap_text=True, vertical="top")
CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)


def fill(c):
    return PatternFill(fill_type="solid", start_color=c, end_color=c)


def header(ws, row, names, widths=None, col=1):
    for c, v in enumerate(names, col):
        cell = ws.cell(row=row, column=c, value=v)
        cell.font, cell.fill, cell.border, cell.alignment = Font(name=F, bold=True, color="FFFFFF", size=10), fill(NAVY), BORDER, CENTER
    for c, w in enumerate(widths or [], col):
        ws.column_dimensions[CL(c)].width = w


def banner(ws, title, sub, cols):
    for r, (txt, col, size) in enumerate([(title, NAVY, 18), (sub, TEAL, 10)], 1):
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=cols)
        ws.cell(row=r, column=1, value=txt).font = Font(name=F, size=size, bold=r == 1, italic=r == 2, color="FFFFFF")
        ws.cell(row=r, column=1).alignment = Alignment(vertical="center", indent=1)
        for c in range(1, cols + 1):
            ws.cell(row=r, column=c).fill = fill(col)
    ws.row_dimensions[1].height, ws.row_dimensions[2].height = 34, 20


def put(ws, r, values, col=1, center_from=None):
    for c, v in enumerate(values, col):
        cell = ws.cell(row=r, column=c, value=v)
        cell.font, cell.border = BASE, BORDER
        if center_from and c >= center_from:
            cell.alignment = Alignment(horizontal="center", vertical="center")
        if isinstance(v, (dt.date, dt.datetime)):
            cell.number_format = "dd.mm.yyyy"
    return ws


def chart_common(ch, title):
    ch.title, ch.roundedCorners, ch.style = title, False, 10
    if ch.legend is not None:
        ch.legend.position, ch.legend.overlay = "b", False
    return ch


def build(out, repo, issues, prs, milestones, runs, commits, now):
    aps, items, ops = parse(issues, prs)
    base = f"https://github.com/{repo}"
    person = {login: name for name, login in TEAM if login}
    name_of = lambda login: person.get(login, login)
    d = lambda s: dt.datetime.strptime(s[:10], "%Y-%m-%d") if s else None

    wb = Workbook()
    dash = wb.active
    dash.title = "Dashboard"
    zp, bl, op = wb.create_sheet("Zeitplan"), wb.create_sheet("Backlog"), wb.create_sheet("Offene Punkte")
    ghs, lg = wb.create_sheet("GitHub-Stand"), wb.create_sheet("Legende")

    # ---------------- Backlog
    cols = ["Rang", "ID", "Issue", "Paket", "Titel", "Prio", "Art", "Status", "Verantwortlich", "Milestone",
            "Anforderungen", "Blockiert durch", "PRs", "Kriterien erfüllt", "Branch", "Geschlossen am"]
    header(bl, 1, cols, [6, 9, 7, 8, 46, 7, 12, 11, 15, 22, 20, 18, 9, 11, 42, 12])
    bl.row_dimensions[1].height = 30
    for r, it in enumerate(items, 2):
        put(bl, r, [it["rang"], it["id"], f"#{it['num']}", it["ap"], it["titel"], it["prio"] or None, it["art"], it["status"],
                    it["owner"] or None, it["milestone"] or None, it["req"] or None, it["blocked"] or None,
                    ", ".join(f"#{n}" for n in it["prs"]) or None,
                    it["ak_done"] / it["ak_all"] if it["ak_all"] else None, it["branch"] or None, d(it["closed"])])
        for c in range(1, 17):
            bl.cell(row=r, column=c).alignment = CENTER if c in (1, 2, 3, 4, 6, 7, 8, 13, 14, 16) else WRAP
        bl.cell(row=r, column=2).font = Font(name=F, size=10, bold=True, color=NAVY)
        bl.cell(row=r, column=3).hyperlink, bl.cell(row=r, column=3).font = it["url"], LINK
        if it["prs"]:
            bl.cell(row=r, column=13).hyperlink, bl.cell(row=r, column=13).font = f"{base}/pull/{it['prs'][0]}", LINK
        bl.cell(row=r, column=14).number_format = "0%"
        bl.cell(row=r, column=16).number_format = "dd.mm.yyyy"
    n = len(items) + 1
    bl.freeze_panes, bl.auto_filter.ref = "F2", f"A1:P{n}"
    for s, c in C_STAT.items():
        bl.conditional_formatting.add(f"H2:H{n}", CellIsRule(operator="equal", formula=[f'"{s}"'], fill=fill(c), font=Font(name=F, bold=True)))
    for s, c in C_PRIO.items():
        bl.conditional_formatting.add(f"F2:F{n}", CellIsRule(operator="equal", formula=[f'"{s}"'], fill=fill(c), font=Font(name=F, bold=True)))
    bl.conditional_formatting.add(f"A2:E{n}", FormulaRule(formula=['OR($H2="Erledigt",$H2="Verworfen")'], font=Font(name=F, color="8C8C8C")))
    bl.conditional_formatting.add(f"L2:L{n}", FormulaRule(formula=['LEN($L2)>0'], fill=fill("FCE4D6")))
    bl.conditional_formatting.add(f"N2:N{n}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color="70AD47", showValue=True))

    # ---------------- Offene Punkte
    header(op, 1, ["Nr.", "Issue", "Frage", "Klärt", "Frist", "Tage bis Frist", "Betrifft", "Blockiert", "Status", "Antwort"],
           [7, 7, 60, 18, 11, 10, 22, 22, 10, 50])
    op.row_dimensions[1].height = 30
    for r, o in enumerate(ops, 2):
        put(op, r, [o["id"], f"#{o['num']}", o["frage"], o["klaert"], o["frist"],
                    f'=IF(OR(I{r}="Geklärt",E{r}=""),"",E{r}-TODAY())', o["betrifft"], o["blocks"] or None, o["status"], o["antwort"] or None])
        for c in range(1, 11):
            op.cell(row=r, column=c).alignment = CENTER if c in (1, 2, 5, 6, 9) else WRAP
        op.cell(row=r, column=1).font = Font(name=F, size=10, bold=True, color=NAVY)
        op.cell(row=r, column=2).hyperlink, op.cell(row=r, column=2).font = o["url"], LINK
        op.cell(row=r, column=6).number_format = "0"
    on = len(ops) + 1
    op.freeze_panes, op.auto_filter.ref = "C2", f"A1:J{on}"
    op.conditional_formatting.add(f"I2:I{on}", CellIsRule(operator="equal", formula=['"Geklärt"'], fill=fill("A9D18E"), font=Font(name=F, bold=True)))
    op.conditional_formatting.add(f"I2:I{on}", CellIsRule(operator="equal", formula=['"Offen"'], fill=fill("FFD966"), font=Font(name=F, bold=True)))
    op.conditional_formatting.add(f"F2:F{on}", FormulaRule(formula=['AND(ISNUMBER($F2),$F2<0)'], fill=fill("F4B183"), font=Font(name=F, bold=True, color="C00000")))
    op.conditional_formatting.add(f"F2:F{on}", FormulaRule(formula=['AND(ISNUMBER($F2),$F2>=0,$F2<=7)'], fill=fill("FFE699")))
    op.conditional_formatting.add(f"A2:H{on}", FormulaRule(formula=['$I2="Geklärt"'], font=Font(name=F, color="8C8C8C")))

    # ---------------- Zeitplan (Gantt nach Wochen)
    weeks = []
    w = START - dt.timedelta(days=START.weekday())
    while w <= ENDE:
        weeks.append(w)
        w += dt.timedelta(days=7)
    W0 = 5  # erste Wochenspalte
    banner(zp, "Zeitplan  ·  30.11.2026 bis 26.3.2027",
           "Balken = geplanter Zeitraum des Arbeitspakets (grün = erledigt) · grau = Ferien · ◆ = Termin · rot umrandet = aktuelle Woche", W0 + len(weeks) - 1)
    header(zp, 4, ["Paket", "Titel", "Zeitraum", "Fortschritt"], [8, 38, 18, 11])
    for k, wk in enumerate(weeks):
        c = zp.cell(row=4, column=W0 + k, value=wk)
        c.number_format, c.font, c.fill, c.border = "dd.mm.", Font(name=F, bold=True, color="FFFFFF", size=8), fill(NAVY), BORDER
        c.alignment = Alignment(horizontal="center", vertical="center", text_rotation=90)
        zp.column_dimensions[CL(W0 + k)].width = 4.2
    zp.row_dimensions[4].height = 42
    ferien = lambda wk: any(a <= wk + dt.timedelta(days=4) and wk <= b for _, a, b in FERIEN)
    sub_total = defaultdict(int)
    sub_done = defaultdict(int)
    for it in items:
        if it["art"] in ("Aufgabe", "Arbeitspaket") and it["status"] != "Verworfen":
            sub_total[it["ap"]] += 1
            sub_done[it["ap"]] += it["status"] == "Erledigt"
    for r, a in enumerate(aps, 5):
        prog = sub_done[a["id"]] / sub_total[a["id"]] if sub_total[a["id"]] else (1.0 if a["status"] == "Erledigt" else 0.0)
        put(zp, r, [a["id"], a["titel"], f"{a['start']:%d.%m.} – {a['end']:%d.%m.%Y}" if a["start"] else "", prog])
        zp.cell(row=r, column=1).hyperlink, zp.cell(row=r, column=1).font = a["url"], LINK
        zp.cell(row=r, column=4).number_format = "0%"
        for k, wk in enumerate(weeks):
            c = zp.cell(row=r, column=W0 + k)
            c.border = BORDER
            active = a["start"] and a["start"] <= wk + dt.timedelta(days=6) and wk <= a["end"]
            if active:
                c.fill = fill("70AD47" if a["status"] == "Erledigt" else TEAL)
            elif ferien(wk):
                c.fill = fill("E7E6E6")
    AP1, AP2 = 5, 4 + len(aps)
    zp.conditional_formatting.add(f"D{AP1}:D{AP2}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color="70AD47", showValue=True))
    mr = AP2 + 1
    put(zp, mr, ["Termine", None, None, None])
    zp.cell(row=mr, column=1).font = Font(name=F, size=10, bold=True, color=NAVY)
    ms_open = sorted([m for m in milestones if m.get("due_on")], key=lambda m: m["due_on"])
    for k, wk in enumerate(weeks):
        c = zp.cell(row=mr, column=W0 + k)
        c.border, c.alignment = BORDER, Alignment(horizontal="center")
        hits = [m["title"] for m in ms_open if wk <= ddate_iso(m["due_on"]) <= wk + dt.timedelta(days=6)]
        if hits:
            c.value, c.font = "◆", Font(name=F, size=12, bold=True, color="C00000")
    for k, m in enumerate(ms_open):
        rr = mr + 2 + k
        zp.cell(row=rr, column=1, value="◆").font = Font(name=F, size=12, bold=True, color="C00000")
        zp.cell(row=rr, column=2, value=m["title"]).font = BASE
        zp.cell(row=rr, column=3, value=ddate_iso(m["due_on"])).number_format = "dd.mm.yyyy"
        zp.cell(row=rr, column=4, value=f'=C{rr}-TODAY()').number_format = '0" Tage";"vorbei";"heute"'
    fr = mr + 3 + len(ms_open)
    for k, (t, a, b) in enumerate(FERIEN):
        zp.cell(row=fr + k, column=1).fill = fill("E7E6E6")
        zp.cell(row=fr + k, column=2, value=f"{t} {a:%d.%m.} – {b:%d.%m.%Y}").font = BASE
    first_wk, last_wk = CL(W0), CL(W0 + len(weeks) - 1)
    zp.conditional_formatting.add(f"{first_wk}4:{last_wk}{mr}", FormulaRule(
        formula=[f"AND(TODAY()>={first_wk}$4,TODAY()<{first_wk}$4+7)"], border=Border(left=Side(style="medium", color="C00000"), right=Side(style="medium", color="C00000"))))
    zp.freeze_panes = "E5"
    zp.sheet_view.showGridLines = False

    # ---------------- GitHub-Stand
    banner(ghs, f"GitHub-Stand  ·  {repo}", f"Abgerufen am {now:%d.%m.%Y %H:%M} mit tools/backlog/export_backlog.py", 10)
    for c, w in enumerate([26, 50, 16, 22, 13, 18, 12, 12, 30, 14], 1):
        ghs.column_dimensions[CL(c)].width = w
    r = 4
    open_i = sum(i["state"] == "OPEN" for i in issues)
    facts = [("Abgerufen", now.strftime("%d.%m.%Y %H:%M")),
             ("Issues offen / geschlossen", f"{open_i} / {len(issues) - open_i}"),
             ("Pull Requests offen / gesamt", f"{sum(p['state'] == 'OPEN' for p in prs)} / {len(prs)}"),
             ("CI-Läufe (letzte 100)", f"{sum(x['conclusion'] == 'success' for x in runs)} grün, {sum(x['conclusion'] == 'failure' for x in runs)} rot")]
    for k, v in facts:
        ghs.cell(row=r, column=1, value=k).font = Font(name=F, bold=True, size=10)
        ghs.cell(row=r, column=2, value=v).font = BASE
        r += 1

    def table(title, cols, rows, links=None):
        nonlocal r
        r += 1
        ghs.cell(row=r, column=1, value=title).font = Font(name=F, bold=True, size=12, color=NAVY)
        header(ghs, r + 1, cols)
        first = r + 2
        for k, row in enumerate(rows):
            put(ghs, first + k, row)
            if links:
                ghs.cell(row=first + k, column=1).hyperlink = links[k]
                ghs.cell(row=first + k, column=1).font = LINK
        r = first + len(rows) + 1
        return first, first + max(len(rows), 1) - 1

    ms_rows = sorted(milestones, key=lambda m: m.get("due_on") or "9")
    MS = table("Milestones", ["Milestone", "Beschreibung", "Fällig", "Issues offen", "Issues zu", "Fortschritt"],
               [[m["title"], m["description"], ddate_iso(m["due_on"]) if m.get("due_on") else None, m["open_issues"], m["closed_issues"],
                 m["closed_issues"] / max(m["open_issues"] + m["closed_issues"], 1)] for m in ms_rows],
               [m["html_url"] for m in ms_rows])
    for k in range(MS[0], MS[1] + 1):
        ghs.cell(row=k, column=6).number_format = "0%"
    ghs.conditional_formatting.add(f"F{MS[0]}:F{MS[1]}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=TEAL, showValue=True))
    pr_status = lambda p: {"MERGED": "Erledigt", "CLOSED": "Verworfen"}.get(p["state"], "In Prüfung")
    PR = table("Pull Requests", ["PR", "Titel", "Autor", "Person", "Status", "Review", "Erstellt", "Gemergt", "Branch", "+ / −"],
               [[f"#{p['number']}", p["title"], p["author"]["login"], name_of(p["author"]["login"]), pr_status(p),
                 "genehmigt" if p["reviewDecision"] == "APPROVED" else ("wartet" if p["state"] == "OPEN" else "—"),
                 d(p["createdAt"]), d(p["mergedAt"]), p["headRefName"], f"+{p['additions']} / −{p['deletions']}"] for p in prs],
               [p["url"] for p in prs])
    for s, c in C_STAT.items():
        ghs.conditional_formatting.add(f"E{PR[0]}:E{PR[1]}", CellIsRule(operator="equal", formula=[f'"{s}"'], fill=fill(c)))
    CM = table("Commits (alle Branches, ohne Merges; Commits aus einem PR zählen für den PR-Autor)",
               ["Commit", "Nachricht", "Git-Autor", "Person", "Datum"],
               [[c["sha"], c["msg"], c["git"], name_of(c["login"]), d(c["date"])] for c in commits],
               [f"{base}/commit/{c['sha']}" for c in commits])
    CI = table("CI-Läufe (GitHub Actions)", ["Workflow", "Branch", "Auslöser", "Ergebnis", "Gestartet von", "Datum"],
               [[x["name"], x["head_branch"], x["event"], x["conclusion"], x["actor"]["login"], d(x["created_at"])] for x in runs])
    ghs.conditional_formatting.add(f"D{CI[0]}:D{CI[1]}", CellIsRule(operator="equal", formula=['"success"'], fill=fill("A9D18E")))
    ghs.conditional_formatting.add(f"D{CI[0]}:D{CI[1]}", CellIsRule(operator="equal", formula=['"failure"'], fill=fill("F4B183")))
    ghs.freeze_panes = "A4"

    # ---------------- Dashboard
    banner(dash, "Mitgliederverwaltung FJ Genossenschaft  ·  Backlog-Dashboard",
           f"Schulprojekt DAPM · erzeugt aus GitHub am {now:%d.%m.%Y %H:%M} · nicht händisch ändern, neu erzeugen", 21)
    for c in range(1, 22):
        dash.column_dimensions[CL(c)].width = 10
    dash.column_dimensions["B"].width = 34
    N, B = 400, "Backlog!"
    rng = lambda col: f"{B}${col}$2:${col}${N}"
    orng = lambda col: f"'Offene Punkte'!${col}$2:${col}${N}"
    open_ = f'{rng("H")},"<>Erledigt",{rng("H")},"<>Verworfen"'
    kpis = [("Aufgaben gesamt", f'=COUNTA({rng("B")})', "0", NAVY),
            ("Erledigt", f'=COUNTIF({rng("H")},"Erledigt")', "0", GREEN),
            ("Muss offen", f'=COUNTIFS({open_},{rng("F")},"Muss")', "0", "C00000"),
            ("In Prüfung", f'=COUNTIF({rng("H")},"In Prüfung")', "0", "BF9000"),
            ("Fragen offen", f'=COUNTIF({orng("I")},"Offen")', "0", "7030A0"),
            ("Fortschritt", f'=IFERROR(COUNTIF({rng("H")},"Erledigt")/COUNTIF({rng("H")},"<>Verworfen"),0)', "0%", TEAL),
            ("Tage bis Abnahme", "=MAX(0,DATE(2027,3,19)-TODAY())", "0", "2E75B6")]
    groups = [(1, 2), (3, 5), (6, 8), (9, 11), (12, 14), (15, 17), (18, 21)]
    for k, (label, f, fmt, col) in enumerate(kpis):
        c1, c2 = groups[k]
        dash.merge_cells(start_row=4, start_column=c1, end_row=4, end_column=c2)
        dash.merge_cells(start_row=5, start_column=c1, end_row=6, end_column=c2)
        dash.cell(row=4, column=c1, value=label).font = Font(name=F, size=9, bold=True, color="FFFFFF")
        dash.cell(row=5, column=c1, value=f).font = Font(name=F, size=22, bold=True, color="FFFFFF")
        dash.cell(row=5, column=c1).number_format = fmt
        for rr in (4, 5, 6):
            for cc in range(c1, c2 + 1):
                dash.cell(row=rr, column=cc).fill = fill(col)
        for rr in (4, 5):
            dash.cell(row=rr, column=c1).alignment = Alignment(horizontal="center", vertical="center")
    dash.row_dimensions[5].height = dash.row_dimensions[6].height = 22

    def dtitle(row, text):
        dash.cell(row=row, column=1, value=text).font = Font(name=F, bold=True, size=12, color=NAVY)

    # Arbeitspakete
    T = 8
    dtitle(T, "Fortschritt pro Arbeitspaket")
    header(dash, T + 1, ["Paket", "Titel", "Aufgaben", *STATUS, "Muss offen", "Fortschritt"])
    for k, s in enumerate(STATUS):
        dash.cell(row=T + 1, column=4 + k).fill = fill(C_STAT[s])
        dash.cell(row=T + 1, column=4 + k).font = Font(name=F, bold=True, size=10)
    for k, a in enumerate(aps):
        rr = T + 2 + k
        key = f"$A{rr}"
        row = [a["id"], a["titel"], f'=COUNTIF({rng("D")},{key})']
        row += [f'=COUNTIFS({rng("D")},{key},{rng("H")},"{s}")' for s in STATUS]
        row += [f'=COUNTIFS({rng("D")},{key},{open_},{rng("F")},"Muss")', f"=IF(C{rr}-H{rr}=0,0,G{rr}/(C{rr}-H{rr}))"]
        put(dash, rr, row, center_from=3)
        dash.cell(row=rr, column=1).hyperlink, dash.cell(row=rr, column=1).font = a["url"], Font(name=F, size=10, bold=True, color="0563C1")
    E1, E2 = T + 2, T + 1 + len(aps)
    tot = E2 + 1
    put(dash, tot, ["Summe", None] + [f"=SUM({CL(c)}{E1}:{CL(c)}{E2})" for c in range(3, 10)] + [f"=IF(C{tot}-H{tot}=0,0,G{tot}/(C{tot}-H{tot}))"], center_from=3)
    for rr in range(E1, tot + 1):
        dash.cell(row=rr, column=10).number_format = "0%"
    for cc in range(1, 11):
        dash.cell(row=tot, column=cc).font = Font(name=F, size=10, bold=True)
    dash.conditional_formatting.add(f"J{E1}:J{tot}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=TEAL, showValue=True))
    dash.conditional_formatting.add(f"I{E1}:I{E2}", CellIsRule(operator="greaterThan", formula=["0"], fill=fill("F4B183")))

    # Prio (nur offene)
    M = tot + 3
    dtitle(M - 1, "Offene Aufgaben nach Priorität")
    header(dash, M, ["", "Priorität", "Aufgaben"])
    dash.cell(row=M, column=1).fill = PatternFill()
    for k, pr in enumerate(PRIO):
        rr = M + 1 + k
        put(dash, rr, [None, pr, f'=COUNTIFS({open_},{rng("F")},B{rr})'], center_from=3)
        dash.cell(row=rr, column=1).border = Border()
        dash.cell(row=rr, column=2).fill = fill(C_PRIO[pr])
    MO1, MO2 = M + 1, M + len(PRIO)

    # Offene Punkte nach "Klärt"
    K = MO2 + 3
    dtitle(K - 1, "Offene Fragen: wer klärt?")
    header(dash, K, ["", "Klärt", "Offen", "Geklärt", "Frist vorbei"])
    dash.cell(row=K, column=1).fill = PatternFill()
    who = sorted({w.strip() for o in ops for w in o["klaert"].split(",") if w.strip()})
    for k, wname in enumerate(who):
        rr = K + 1 + k
        put(dash, rr, [None, wname, f'=COUNTIFS({orng("D")},"*"&B{rr}&"*",{orng("I")},"Offen")',
                       f'=COUNTIFS({orng("D")},"*"&B{rr}&"*",{orng("I")},"Geklärt")',
                       f'=COUNTIFS({orng("D")},"*"&B{rr}&"*",{orng("I")},"Offen",{orng("E")},"<"&TODAY())'], center_from=3)
        dash.cell(row=rr, column=1).border = Border()
    K1, K2 = K + 1, K + max(len(who), 1)
    dash.conditional_formatting.add(f"E{K1}:E{K2}", CellIsRule(operator="greaterThan", formula=["0"], fill=fill("F4B183"), font=Font(name=F, bold=True, color="C00000")))

    # Milestones
    S = K2 + 3
    dtitle(S - 1, "Termine (Milestones)")
    header(dash, S, ["", "Milestone", "Fällig", "Tage", "Aufgaben", "Erledigt", "Fortschritt"])
    dash.cell(row=S, column=1).fill = PatternFill()
    for k, m in enumerate(ms_rows):
        rr = S + 1 + k
        put(dash, rr, [None, m["title"], ddate_iso(m["due_on"]) if m.get("due_on") else None, f"=IF(C{rr}=\"\",\"\",C{rr}-TODAY())",
                       f'=COUNTIF({rng("J")},B{rr})', f'=COUNTIFS({rng("J")},B{rr},{rng("H")},"Erledigt")', f"=IF(E{rr}=0,0,F{rr}/E{rr})"], center_from=3)
        dash.cell(row=rr, column=1).border = Border()
        dash.cell(row=rr, column=4).number_format = '0;"vorbei";"heute"'
        dash.cell(row=rr, column=7).number_format = "0%"
    S1, S2 = S + 1, S + max(len(ms_rows), 1)
    dash.conditional_formatting.add(f"G{S1}:G{S2}", DataBarRule(start_type="num", start_value=0, end_type="num", end_value=1, color=TEAL, showValue=True))

    # Personen
    P = S2 + 3
    dtitle(P - 1, "Beiträge pro Person (GitHub)")
    header(dash, P, ["", "Person", "Commits", "PRs", "PRs gemergt", "Aufgaben verantw."])
    dash.cell(row=P, column=1).fill = PatternFill()
    people = [nm for nm, _ in TEAM] + sorted({name_of(c["login"]) for c in commits} - {nm for nm, _ in TEAM})
    login_of = dict(TEAM)
    for k, pn in enumerate(people):
        rr = P + 1 + k
        lgn = login_of.get(pn) or pn
        put(dash, rr, [None, pn, f"=COUNTIF('GitHub-Stand'!$D${CM[0]}:$D${CM[1]},B{rr})",
                       f"=COUNTIF('GitHub-Stand'!$D${PR[0]}:$D${PR[1]},B{rr})",
                       f"=COUNTIFS('GitHub-Stand'!$D${PR[0]}:$D${PR[1]},B{rr},'GitHub-Stand'!$E${PR[0]}:$E${PR[1]},\"Erledigt\")",
                       f'=COUNTIF({rng("I")},"*{lgn}*")'], center_from=3)
        dash.cell(row=rr, column=1).border = Border()
    P1, P2 = P + 1, P + len(people)

    # Aktivität pro Woche im Projektzeitraum
    A = P2 + 3
    dtitle(A - 1, "Aktivität pro Woche")
    header(dash, A, ["", "Woche ab", "Commits", "PRs eröffnet", "Aufgaben erledigt"])
    dash.cell(row=A, column=1).fill = PatternFill()
    today = now.date()
    act_weeks = [wk for wk in weeks if wk <= today] or weeks[:1]
    cnt = lambda R, wk: (f'=COUNTIFS({R},">="&DATE({wk.year},{wk.month},{wk.day}),'
                         f'{R},"<"&(DATE({wk.year},{wk.month},{wk.day})+7))')
    gs = lambda col, a: f"'GitHub-Stand'!${col}${a[0]}:${col}${a[1]}"
    for k, wk in enumerate(act_weeks):
        rr = A + 1 + k
        put(dash, rr, [None, f"{wk:%d.%m.}", cnt(gs("E", CM), wk), cnt(gs("G", PR), wk), cnt(rng("P"), wk)], center_from=3)
        dash.cell(row=rr, column=1).border = Border()
        dash.cell(row=rr, column=2).alignment = Alignment(horizontal="right")
    A1, A2 = A + 1, A + len(act_weeks)

    # Diagramme
    c1 = BarChart(); c1.type, c1.grouping, c1.overlap = "bar", "stacked", 100
    c1.add_data(Reference(dash, min_col=4, max_col=8, min_row=T + 1, max_row=E2), titles_from_data=True)
    c1.set_categories(Reference(dash, min_col=1, min_row=E1, max_row=E2))
    for s, col in zip(c1.series, STAT_CHART):
        s.graphicalProperties = GraphicalProperties(solidFill=col)
    chart_common(c1, "Aufgaben pro Arbeitspaket nach Status"); c1.x_axis.delete = c1.y_axis.delete = False
    c1.x_axis.scaling.orientation = "maxMin"
    c1.gapWidth = 40
    c1.height, c1.width = 10, 16
    dash.add_chart(c1, "L8")

    c2 = DoughnutChart(holeSize=55)
    c2.add_data(Reference(dash, min_col=3, min_row=MO1, max_row=MO2), titles_from_data=False)
    c2.set_categories(Reference(dash, min_col=2, min_row=MO1, max_row=MO2))
    c2.series[0].tx = SeriesLabel(v="Offene Aufgaben")
    for k, col in enumerate(["C00000", "70AD47"]):
        pt = DataPoint(idx=k); pt.graphicalProperties = GraphicalProperties(solidFill=col); c2.series[0].dPt.append(pt)
    c2.dataLabels = DataLabelList(); c2.dataLabels.showVal = True
    c2.dataLabels.showPercent = c2.dataLabels.showSerName = c2.dataLabels.showCatName = c2.dataLabels.showLegendKey = False
    chart_common(c2, "Offene Aufgaben: Muss / Kann"); c2.height, c2.width = 7.5, 9
    dash.add_chart(c2, "L29")

    c3 = BarChart(); c3.type, c3.grouping, c3.overlap = "bar", "stacked", 100
    c3.add_data(Reference(dash, min_col=3, max_col=4, min_row=K, max_row=K2), titles_from_data=True)
    c3.set_categories(Reference(dash, min_col=2, min_row=K1, max_row=K2))
    for s, col in zip(c3.series, ["FFC000", "70AD47"]):
        s.graphicalProperties = GraphicalProperties(solidFill=col)
    c3.gapWidth = 40
    chart_common(c3, "Offene Fragen nach Ansprechperson"); c3.x_axis.delete = c3.y_axis.delete = False
    c3.height, c3.width = 7.5, 11
    dash.add_chart(c3, "Q29")

    c4 = BarChart(); c4.type = "col"
    c4.add_data(Reference(dash, min_col=3, max_col=5, min_row=A, max_row=A2), titles_from_data=True)
    c4.set_categories(Reference(dash, min_col=2, min_row=A1, max_row=A2))
    for s, col in zip(c4.series, ["2E75B6", TEAL, "70AD47"]):
        s.graphicalProperties = GraphicalProperties(solidFill=col)
    chart_common(c4, "Aktivität pro Woche"); c4.x_axis.delete = c4.y_axis.delete = False
    c4.height, c4.width = 7.5, 20
    dash.add_chart(c4, "L45")
    dash.sheet_view.showGridLines, dash.sheet_view.zoomScale = False, 90

    # ---------------- Legende
    rows = [
        ("So funktioniert das Backlog", None),
        ("Anleitung", "Gesamtsicht und Arbeitsweise: docs/BACKLOG.md und docs/ARBEITSWEISE.md im Repo."),
        ("Quelle", f"Das Backlog lebt in den GitHub-Issues von {repo}. Diese Datei wird mit `python tools/backlog/export_backlog.py` erzeugt – nicht händisch ändern, Änderungen gehen beim nächsten Export verloren."),
        ("ID", "AP-03.2 = Arbeitspaket 3, Pull Request 2. O-05 = offener Punkt 5. Die ID steht im Issue-Titel und im Branch-Namen (z. B. ap03-2-import-logik-mit-tests); im PR „Closes #<Issue>“ schreiben."),
        ("Prio", "Label prio:muss / prio:kann. Wenn es eng wird, fallen zuerst die Kann-Aufgaben weg (Projektplan Kapitel 11)."),
        ("Art", "Aufgabe = ein Pull Request aus einem Arbeitspaket · Arbeitspaket = Paket ohne Unter-Issues (AP-00, AP-14) · Fehler / Rückmeldung = aus Tests oder von Gabriele Hofmarcher."),
        ("Status", "Wird aus GitHub abgeleitet: Offen = niemand zugewiesen · In Arbeit = Issue hat Assignee · In Prüfung = verknüpfter PR offen · Erledigt = Issue geschlossen · Verworfen = als „not planned“ geschlossen."),
        ("Blockiert durch", "Offene Abhängigkeiten (blocked by) der Aufgabe oder ihres Arbeitspakets, z. B. ein Paket, das vorher fertig sein muss, oder eine noch offene Frage."),
        ("Kriterien erfüllt", "Anteil abgehakter Akzeptanzkriterien im Issue. Eine Aufgabe ist fertig, wenn alle Kriterien erfüllt sind."),
        ("Offene Punkte", "Fragen aus Kapitel 14 des Projektplans. „Tage bis Frist“ wird beim Öffnen neu berechnet; rot = Frist vorbei."),
        ("Zeitplan", "Geplante Zeiträume aus den Arbeitspaket-Issues, Ferien in Niederösterreich, Termine aus den Milestones. Die aktuelle Woche ist rot umrandet."),
    ]
    for k, (a, b) in enumerate(rows, 1):
        lg.cell(row=k, column=1, value=a or None).font = Font(name=F, size=14 if k == 1 else 10, bold=True, color=NAVY)
        lg.cell(row=k, column=1).alignment = Alignment(vertical="top")
        if b:
            lg.cell(row=k, column=2, value=b).font = BASE
            lg.cell(row=k, column=2).alignment = WRAP
    lg.column_dimensions["A"].width, lg.column_dimensions["B"].width = 20, 110

    for w, col in ((dash, NAVY), (zp, TEAL), (bl, "2E75B6"), (op, "7030A0"), (ghs, "70AD47"), (lg, "A5A5A5")):
        w.sheet_properties.tabColor = col
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)
    return aps, items, ops


def ddate_iso(s):
    return dt.date.fromisoformat(s[:10])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--repo", default="DAPM-josephinum/mitgliederverwaltung_fjgenossenschaft")
    ap.add_argument("--out", default=str(Path(__file__).resolve().parents[2] / "docs" / "FJG_Backlog.xlsx"))
    a = ap.parse_args()
    now = dt.datetime.now().replace(second=0, microsecond=0)
    aps, items, ops = build(Path(a.out), a.repo, *load(a.repo), now)
    by = defaultdict(int)
    for it in items:
        by[it["status"]] += 1
    print(f"{len(aps)} Arbeitspakete, {len(items)} Aufgaben, {len(ops)} offene Punkte exportiert nach {a.out}: "
          + ", ".join(f"{k} {v}" for k, v in by.items()))


if __name__ == "__main__":
    main()
