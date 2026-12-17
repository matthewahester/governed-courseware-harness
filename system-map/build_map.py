# -*- coding: utf-8 -*-
"""build_map.py: check the GCH architecture map against the repository, and generate its two LaTeX files.

Reads map-data.yml and module-flow.yml, in this folder.

  python system-map/build_map.py            check only; writes nothing
  python system-map/build_map.py --write    write system-map.tex and course-production-map.tex, then check

The check fails when a named path is missing, a count or a version no longer recounts to the value the map states, a
module list or a command is out of date, a .tex file is not what this script generates, or a PDF was not compiled from
the .tex beside it. It reads files under the repository and starts no program.

EXPLANATORY, NEVER AUTHORITY (OPERATING_RULES.md sections 4 and 9): no workflow uses this folder, and a passing
check says the map is current, not that the harness is correct.
"""
import ast
import glob
import hashlib
import os
import re
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
KINDS = {"governs", "forwards_to", "runs", "imports", "resolves_against", "produces_through", "checks", "explains",
         "reads", "stops_at"}
WHO = {"instructor", "harness", "outside"}
PROBLEMS = []


def problem(message):
    PROBLEMS.append(message)


def read(relative):
    with open(os.path.join(ROOT, relative), encoding="utf-8") as handle:
        return handle.read().replace("\r\n", "\n")


def load(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as handle:
        return yaml.safe_load(handle)


# ------------------------------------------------------------------------------------------------ checks
def matches(pattern, leave_out=()):
    found = glob.glob(os.path.join(ROOT, pattern))
    return sorted(os.path.relpath(p, ROOT).replace(os.sep, "/") for p in found
                  if os.path.isfile(p) and os.path.basename(p) not in leave_out)


def imported_modules(text):
    names = set()
    for node in ast.walk(ast.parse(text)):
        if isinstance(node, ast.Import):
            names |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            names.add(node.module.split(".")[0])
    return names


def importer_counts(wanted):
    counts = dict.fromkeys(wanted, 0)
    for path in glob.glob(os.path.join(ROOT, "scripts", "**", "*.py"), recursive=True):
        names = imported_modules(read(os.path.relpath(path, ROOT)))
        for module in wanted:
            if module in names and os.path.basename(path) != module + ".py":
                counts[module] += 1
    return counts


def recount(fact, importers):
    if "files" in fact:
        return len(matches(fact["files"], fact.get("except", ())))
    if "files_with" in fact:
        rule = fact["files_with"]
        return sum(1 for p in matches(rule["glob"]) if re.search(rule["regex"], read(p), re.M))
    if "list_length" in fact:
        rule = fact["list_length"]
        return len(yaml.safe_load(read(rule["file"]))[rule["key"]])
    if "importers_of" in fact:
        return importers[fact["importers_of"]]
    rule = fact["match"]
    found = re.search(rule["regex"], read(rule["file"]), re.M)
    return found.group(1) if found else None


def check_facts(facts):
    importers = importer_counts([f["importers_of"] for f in facts.values() if "importers_of" in f])
    for name, fact in facts.items():
        try:
            now = recount(fact, importers)
        except (OSError, KeyError, TypeError) as error:
            problem("fact %s cannot be recounted: %s" % (name, error))
            continue
        if now != fact["value"]:
            problem("fact %s: the map says %r, the repository says %r" % (name, fact["value"], now))


def check_path(path, where):
    if not os.path.exists(os.path.join(ROOT, path)):
        problem("%s names %s, which does not exist" % (where, path))


def check_map(data):
    ids = [c["id"] for c in data["components"]]
    layers = {layer["id"] for layer in data["layers"]}
    if len(ids) != len(set(ids)):
        problem("a component id is used twice")
    for c in data["components"]:
        if c["layer"] not in layers or c["role"] not in data["roles"]:
            problem("component %s has an unknown layer or role" % c["id"])
        for path in c["paths"]:
            check_path(path, "component " + c["id"])
        if "modules" in c:
            folder = os.path.dirname(c["paths"][0])
            now = [os.path.basename(p)[:-3] for p in matches(folder + "/*.py", ("__init__.py",))]
            if now != sorted(c["modules"]):
                problem("component %s lists modules that differ from %s" % (c["id"], folder))
            check_path(c["facade"], "component " + c["id"])
    for r in data["relations"]:
        if r["from"] not in ids or r["to"] not in ids or r["kind"] not in KINDS:
            problem("relation %s to %s is not between known components, or its kind is unknown" % (r["from"], r["to"]))
    folders = [os.path.dirname(p) for p in matches("examples/exemplars/*/README.md")]
    if sorted(e["folder"] for e in data["exemplars"]) != folders:
        problem("the exemplars listed differ from examples/exemplars/")
    for e in data["exemplars"]:
        if e["folder"] in folders and e["code"] not in read(e["folder"] + "/README.md"):
            problem("%s: its README does not name %s" % (e["folder"], e["code"]))
        for key, sub in (("assessment", "assessment-draft"), ("guide", "weekly-guide")):
            if (e[key] != "None") != os.path.isdir(os.path.join(ROOT, e["folder"], sub)):
                problem("%s: the map and the %s folder disagree" % (e["folder"], sub))


def check_flow(flow, ids):
    stages = {s["id"] for s in flow["stages"]}
    if any(s["who"] not in WHO for s in flow["stages"]):
        problem("a stage has an unknown `who`")
    for w in flow["workflows"]:
        if w["id"] not in ids:
            problem("workflow %s is not a component of map-data.yml" % w["id"])
        for path in [w["cli"], w["skill"], w["runbook"], w["model"]] + w["contracts"]:
            check_path(path, "workflow " + w["id"])
        source = read(w["cli"])
        for verb in (v for verbs in w["commands"].values() for v in verbs):
            if not re.search(r"""["']%s["']""" % re.escape(verb), source):
                problem("workflow %s names %s, which %s does not define" % (w["id"], verb, w["cli"]))
        if not set(w["stages"]) <= stages:
            problem("workflow %s describes an unknown stage" % w["id"])
    for h in flow["handoffs"]:
        check_path(h["evidence"], "hand-off")
        if h["from"] not in ids or h["to"] not in ids:
            problem("hand-off %s to %s is not between known components" % (h["from"], h["to"]))
    for extra in (flow["polish"], flow["technical_review"]):
        check_path(extra["cli"], extra["name"])
        check_path(extra["evidence"], extra["name"])
    for step in flow["polish"]["steps"]:
        if '"%s"' % step not in read(flow["polish"]["cli"]):
            problem("the Polish step %s is not a verb of %s" % (step, flow["polish"]["cli"]))


# ------------------------------------------------------------------------------------------------ LaTeX helpers
SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "#": r"\#", "$": r"\$", "~": r"\textasciitilde{}",
           "_": r"\_\penalty5000{}", "/": r"/\penalty5000{}", "-": "-{}"}


class Text:
    """Fills {fact} placeholders and escapes the result for LaTeX."""

    def __init__(self, facts):
        self.values = {name: fact["value"] for name, fact in facts.items()}

    def __call__(self, text):
        return "".join(SPECIAL.get(ch, ch) for ch in str(text).format_map(self.values))

    def path(self, path):
        """A file path: a line may break after a slash, never inside a name."""
        return "".join(r"\_" if ch == "_" else SPECIAL.get(ch, ch) for ch in path)


ROLE_COLOR = {"authority": "cAuthority", "entry": "cEntry", "code": "cCode", "record": "cRecord",
              "verification": "cVerify", "human": "cHuman", "inactive": "cInactive", "explanatory": "cExplain"}
WHO_COLOR = {"instructor": "cHuman", "harness": "cCode", "outside": "cEntry"}
WHO_LABEL = {"instructor": "Instructor", "harness": "Harness", "outside": "Person or assistant"}

PREAMBLE = r"""% GENERATED by build_map.py from map-data.yml and module-flow.yml. Do not edit: change the data, then run
%   python system-map/build_map.py --write
% and compile twice with pdflatex (README.md in this folder gives the commands).
\pdfinfoomitdate=1
\pdftrailerid{}
\pdfsuppressptexinfo=-1
\pdfobjcompresslevel=0
\documentclass[12pt]{article}
\usepackage[a3paper,landscape,left=1.5cm,right=1.5cm,top=1.2cm,bottom=1.7cm,footskip=0.9cm]{geometry}
\usepackage[T1]{fontenc}
\usepackage[utf8]{inputenc}
\usepackage{lmodern}
\renewcommand{\familydefault}{\sfdefault}
\usepackage{array}
\usepackage{colortbl}
\usepackage[most]{tcolorbox}
\usetikzlibrary{arrows.meta}
\usepackage[hidelinks,pdfencoding=auto,pdflang=en-US,pdftitle={@TITLE@},pdfsubject={@SUBJECT@},pdfkeywords={source-@TAG@}]{hyperref}
\definecolor{cInk}{HTML}{1F2933}
\definecolor{cAuthority}{HTML}{0B1F33}
\definecolor{cEntry}{HTML}{475569}
\definecolor{cCode}{HTML}{0F766E}
\definecolor{cRecord}{HTML}{1D4E89}
\definecolor{cVerify}{HTML}{6B4E9B}
\definecolor{cHuman}{HTML}{B45309}
\definecolor{cInactive}{HTML}{64748B}
\definecolor{cExplain}{HTML}{7C6F57}
\definecolor{cBand}{HTML}{F1F4F7}
\definecolor{cIvory}{HTML}{F8F4E9}
\color{cInk}
\setlength{\parindent}{0pt}
\hyphenpenalty=10000
\exhyphenpenalty=10000
\raggedright
\raggedbottom
\frenchspacing
\makeatletter
\def\ps@gchmap{\let\@oddhead\@empty\let\@evenhead\@empty
  \def\@oddfoot{\footnotesize\color{cEntry}@FOOT@\hfill Page \thepage\ of @PAGES@}\let\@evenfoot\@oddfoot}
\makeatother
\pagestyle{gchmap}
\tcbset{
  card/.style={enhanced,sharp corners,colback=white,frame hidden,boxrule=0pt,borderline={0.6pt}{0pt}{#1!45},
    borderline west={1.4mm}{0pt}{#1},
    left=3.6mm,right=2.2mm,top=1.8mm,bottom=1.8mm,fontupper=\raggedright\normalsize,valign=top},
  block/.style={enhanced,sharp corners,colback=#1!7,frame hidden,boxrule=0pt,borderline={0.6pt}{0pt}{#1!45},
    left=3mm,right=3mm,top=2mm,bottom=2mm,fontupper=\raggedright\normalsize,valign=top},
}
\newcommand{\pagetitle}[2]{{\LARGE\bfseries\color{cAuthority}#1\par}\vspace{1mm}{\raggedright\large #2\par}\vspace{4mm}}
\newcommand{\layerbar}[2]{\begin{tcolorbox}[enhanced,sharp corners,colback=cBand,colframe=cBand,boxrule=0pt,
  left=3mm,right=3mm,top=1.3mm,bottom=1.3mm,before skip=0pt,after skip=3mm]
  {\large\bfseries\color{cAuthority}#1}\quad{\normalsize #2}\end{tcolorbox}}
\newcommand{\cardhead}[3]{{\large\bfseries\color{#1}#2}\par{\small\color{cEntry}#3}\par\vspace{0.9mm}}
\newcommand{\cardnote}[1]{\par\vspace{1.1mm}{\small\color{cEntry}#1\par}}
\newcommand{\cmd}[1]{{\fontseries{sbc}\selectfont\mbox{#1}}}
\begin{document}
"""


def document(title, subject, foot, pages):
    """One complete .tex file. The tag names the content the PDF was compiled from (see compiled_from)."""
    body = "\\clearpage\n".join(pages)
    head = (PREAMBLE.replace("@TITLE@", title).replace("@SUBJECT@", subject).replace("@FOOT@", foot)
            .replace("@PAGES@", str(len(pages))))
    tag = hashlib.sha256((head + body).encode("utf-8")).hexdigest()[:16]
    return head.replace("@TAG@", tag) + body + "\\end{document}\n"


def raster(columns, boxes):
    return ("\\begin{tcbraster}[raster columns=%d,raster equal height=rows,raster column skip=4mm,raster row skip=3.5mm,"
            "raster before skip=0pt,raster after skip=5mm]\n%s\\end{tcbraster}\n" % (columns, "".join(boxes)))


def box(style, color, content):
    return "\\begin{tcolorbox}[%s=%s]%s\\end{tcolorbox}\n" % (style, color, content)


# ------------------------------------------------------------------------------------------------ architecture map
VERB = {"imports": "Imports", "resolves_against": "Resolves against", "produces_through": "Makes each one with",
        "runs": "Runs", "reads": "Reads", "checks": "Checks", "forwards_to": "Forwards to"}


class Atlas:
    def __init__(self, data, text):
        self.data, self.t = data, text
        self.by_id = {c["id"]: c for c in data["components"]}
        self.layer = {layer["id"]: layer for layer in data["layers"]}

    def of(self, layer):
        return [c for c in self.data["components"] if c["layer"] == layer]

    def links(self, component):
        lines = []
        for kind, verb in VERB.items():
            names = [self.t(self.by_id[r["to"]].get("short", self.by_id[r["to"]]["name"]))
                     + (" (%s)" % self.t(r["note"]) if "note" in r else "")
                     for r in self.data["relations"] if r["from"] == component["id"] and r["kind"] == kind]
            if names:
                lines.append("%s: %s." % (verb, ", ".join(names)))
        return " ".join(lines)

    def card(self, c, links=True, paths=True):
        color, label = ROLE_COLOR[c["role"]], self.data["roles"][c["role"]]["label"]
        content = "\\cardhead{%s}{%s}{%s}%s" % (color, self.t(c["name"]), self.t(label), self.t(c["text"]))
        linked = self.links(c) if links else ""
        if linked:
            content += "\\cardnote{%s}" % linked
        if paths:
            content += "\\cardnote{%s}" % ", ".join(self.t.path(p) for p in c["paths"])
        return box("card", color, content)

    def bar(self, layer):
        entry = self.layer[layer]
        return "\\layerbar{%s}{%s}\n" % (self.t(entry["name"]), self.t(entry["summary"]))

    def section(self, layer, columns, **options):
        return self.bar(layer) + raster(columns, [self.card(c, **options) for c in self.of(layer)])

    def overview(self):
        t, d = self.t, self.data
        out = ["\\pagetitle{governed-courseware-harness (GCH 1.0): architecture map}{%s}\n" % t(
            "GCH turns a syllabus into local drafts: a course website, assessment PDFs and weekly teaching guides. The "
            "instructor approves each plan, a person or an AI assistant writes the content, and the harness checks it "
            "and builds the draft. This map describes commit %s (%s), package version {package_version}. It explains "
            "the harness and governs nothing." % (d["basis"]["commit"], d["basis"]["date"]))]
        out.append("\\begin{tikzpicture}[pill/.style={draw=#1,fill=#1!9,line width=0.8pt,rounded corners=1.2mm,"
                   "align=center,inner sep=1mm,font=\\small,text=cInk}]\n")
        width, title, height, step = 38.95, 10.6, 2.1, 2.28
        for row, layer in enumerate(d["layers"]):
            top = -row * step
            members = self.of(layer["id"])
            out.append("\\fill[cBand] (0,%.2f) rectangle (%.2f,%.2f);\n" % (top, width, top - height))
            out.append("\\node[anchor=west,text width=%.2fcm,align=left,font=\\small] at (0.2,%.2f) "
                       "{{\\large\\bfseries\\color{cAuthority}%s}\\\\[0.6mm]%s};\n"
                       % (title - 0.7, top - height / 2, t(layer["name"]), t(layer["summary"])))
            gap = 0.2
            each = (width - title - 0.25 - gap * (len(members) - 1)) / len(members)
            each = min(each, 5.4)
            for i, c in enumerate(members):
                extra = ",dashed" if c["role"] == "inactive" else ""
                out.append("\\node[pill=%s%s,minimum height=%.2fcm,text width=%.2fcm] at (%.2f,%.2f) {%s};\n"
                           % (ROLE_COLOR[c["role"]], extra, height - 0.4, each - 0.3,
                              title + i * (each + gap) + each / 2, top - height / 2, t(c["name"])))
        out.append("\\end{tikzpicture}\\par\\vspace{4mm}\n")
        out.append("{\\normalsize\\bfseries\\color{cAuthority}Key}\\par\\vspace{1mm}\n")
        keys = ["\\leavevmode{\\color{%s}\\rule[-0.3mm]{4mm}{3mm}} \\textbf{%s} %s" % (ROLE_COLOR[r], t(v["label"]), t(v["meaning"]))
                for r, v in d["roles"].items()]
        out.append("{\\small\\renewcommand{\\arraystretch}{1.1}\\begin{tabular}{@{}p{19cm}@{\\hspace{1cm}}p{19cm}@{}}\n")
        for i in range(0, len(keys), 2):
            out.append("%s & %s\\\\\n" % (keys[i], keys[i + 1] if i + 1 < len(keys) else ""))
        out.append("\\end{tabular}\\par}\n")
        return "".join(out)

    def shared_code(self):
        t = self.t
        out = ["\\pagetitle{Shared code and guards}{%s}\n" % t(
            "{domain_modules} domain modules and {shared_helpers} shared helpers live in scripts/_gch/, and each guard below is "
            "one module in scripts/. Code that calls a kernel still imports the kernel file.")]
        out.append(self.bar("shared_code"))
        columns = []
        for c in self.of("shared_code"):
            if "modules" not in c:
                continue
            content = "\\cardhead{cCode}{%s}{Kernel file}" % t(os.path.basename(c["facade"]))
            content += "{\\color{cCode}$\\downarrow$} imports\\par\\vspace{1.4mm}"
            content += "{\\bfseries\\color{cCode}%s}\\enspace{\\small\\color{cEntry}%d modules}\\par\\vspace{0.6mm}" % (
                t(c["name"]), len(c["modules"]))
            content += "%s\\par\\vspace{1.6mm}" % t(c["text"])
            content += "\\par ".join("\\textbullet\\enspace %s" % t(m + ".py") for m in c["modules"])
            columns.append(box("card", "cCode", content))
        out.append(raster(4, columns))
        helpers = self.by_id["gch_helpers"]
        out.append(raster(1, [box("card", "cCode", "\\cardhead{cCode}{%s}{Shared helpers}%s" % (
            t(helpers["name"]), t(helpers["text"])))]))
        out.append(self.section("guards", 3))
        return "".join(out)

    def seams(self):
        t = self.t
        out = ["\\pagetitle{Seams, the human ceiling and the examples}{%s}\n" % t(
            "An outside client can drive the harness, and a person decides everything after a draft is ready for review.")]
        out.append(self.section("seams", 4, links=False))
        out.append(self.section("ceiling", 4, paths=False))
        out.append(self.section("evidence", 4, links=False))
        out.append("{\\normalsize\\renewcommand{\\arraystretch}{1.25}\\arrayrulecolor{cEntry!40}\n"
                   "\\begin{tabular}{@{}p{9.6cm}p{4.4cm}p{9.6cm}p{10.2cm}p{3.4cm}@{}}\n"
                   "\\textbf{Exemplar course} & \\textbf{Code} & \\textbf{Course Draft} & \\textbf{Assessment Draft} & "
                   "\\textbf{Weekly guide}\\\\\\hline\n")
        for e in self.data["exemplars"]:
            out.append(" & ".join(t(e[k]) for k in ("course", "code", "course_draft", "assessment", "guide")) + "\\\\\\hline\n")
        out.append("\\end{tabular}\\par}\n")
        return "".join(out)

    def tex(self):
        t = self.t
        pages = [
            self.overview(),
            "\\pagetitle{Entry and workflows}{%s}\n" % t(
                "Every path leads to the same commands, and every drafting workflow asks for one approval before it builds anything.")
            + self.section("entry", 3, paths=False) + self.section("workflows", 4),
            self.shared_code(),
            "\\pagetitle{Governance records and verification}{%s}\n" % t(
                "The records say what a plan may be. The checks say whether the records, the code and the products agree. "
                "Neither certifies that a course is correct.")
            + self.section("governance", 3) + self.section("verification", 3),
            self.seams(),
        ]
        foot = t("governed-courseware-harness (GCH 1.0), architecture map at commit %s. Explanatory, never authority "
                 "(OPERATING_RULES.md, sections 4 and 9)." % self.data["basis"]["commit"])
        return document("GCH 1.0 architecture map", "Explanatory map of governed-courseware-harness", foot, pages)


# ------------------------------------------------------------------------------------------------ production map
def flow_page(flow, text):
    t, out = text, []
    out.append("\\pagetitle{Course production map (GCH 1.0)}{%s}\n" % t(
        "Five paths, one shape. Read each row from left to right. The commands are the ones a person or an assistant "
        "types after %s or %s." % ("gch authoring", "gch assessment")))
    label, gap, width = 5.8, 0.3, 38.95
    cell = (width - label - gap * len(flow["stages"])) / len(flow["stages"])
    head, height, step = 2.5, 2.75, 2.95
    out.append("\\begin{tikzpicture}[cell/.style={draw=#1!55,fill=#1!7,line width=0.6pt,align=left,inner sep=1.6mm,"
               "font=\\small,text=cInk}]\n")
    for i, s in enumerate(flow["stages"]):
        x, color = label + gap + i * (cell + gap), WHO_COLOR[s["who"]]
        out.append("\\fill[%s] (%.2f,0) rectangle (%.2f,%.2f);\n" % (color, x, x + cell, -head))
        out.append("\\node[anchor=west,text width=%.2fcm,align=left,text=white,font=\\small] at (%.2f,%.2f) "
                   "{{\\large\\bfseries %s}\\\\[0.4mm]\\textbf{%s} %s};\n"
                   % (cell - 0.45, x + 0.08, -head / 2, t(s["name"]), WHO_LABEL[s["who"]], t(s["text"])))
    for row, w in enumerate(flow["workflows"]):
        top = -head - 0.25 - row * step
        middle = top - height / 2
        out.append("\\fill[cBand] (0,%.2f) rectangle (%.2f,%.2f);\n" % (top, label, top - height))
        out.append("\\node[anchor=west,text width=%.2fcm,align=left,font=\\small] at (0.1,%.2f) "
                   "{{\\large\\bfseries\\color{cAuthority}%s}\\\\[0.6mm]%s\\\\%s};\n"
                   % (label - 0.5, middle, t(w["name"]), t(w["surface"]), t(w["gch"])))
        for i, s in enumerate(flow["stages"]):
            x = label + gap + i * (cell + gap)
            verbs = w["commands"].get(s["id"], [])
            parts = [t(w["stages"][s["id"]])] if s["id"] in w["stages"] else []
            parts += ["\\cmd{%s}" % t(v) for v in verbs]
            out.append("\\node[cell=%s,anchor=north west,minimum width=%.2fcm,minimum height=%.2fcm,text width=%.2fcm] "
                       "(r%dc%d) at (%.2f,%.2f) {%s};\n"
                       % (WHO_COLOR[s["who"]], cell, height, cell - 0.4, row, i, x, top, "\\\\[0.5mm]".join(parts)))
        for i in range(len(flow["stages"]) - 1):
            out.append("\\draw[-{Latex[length=2mm]},cEntry,line width=0.9pt] (r%dc%d.east) -- (r%dc%d.west);\n"
                       % (row, i, row, i + 1))
    out.append("\\end{tikzpicture}\\par\\vspace{5mm}\n")
    p = flow["polish"]
    hand = "\\par ".join("\\textbullet\\enspace %s" % t(h["what"]) for h in flow["handoffs"])
    out.append(raster(3, [
        box("block", "cEntry", "{\\large\\bfseries\\color{cEntry}Between the paths}\\par\\vspace{1mm}" + hand),
        box("block", "cCode", "{\\large\\bfseries\\color{cCode}%s (%s)}\\par\\vspace{1mm}%s\\par\\vspace{1mm}{\\bfseries %s}"
            % (t(p["name"]), t(p["gch"]), t(p["text"]), " $\\rightarrow$ ".join(t(s) for s in p["steps"]))),
        box("block", "cHuman", "{\\large\\bfseries\\color{cHuman}After the drafts: only a person}\\par\\vspace{1mm}%s"
            "\\par\\vspace{1mm}%s" % ("\\par ".join("\\textbullet\\enspace %s." % t(a) for a in flow["after_the_ceiling"]),
                                      t(flow["no_code_for"]))),
    ]))
    return "".join(out)


def reference_page(flow, text):
    t = text
    out = ["\\pagetitle{The five paths: versions, defaults and files}{%s}\n" % t(
        "A new plan takes the defaults below from the current owner epoch. A plan already made keeps the epoch it recorded.")]
    widths = (6.2, 2.0, 3.0, 8.0, 6.6, 11.6)
    out.append("{\\normalsize\\renewcommand{\\arraystretch}{1.3}\\arrayrulecolor{cEntry!40}\\setlength{\\tabcolsep}{1.6mm}\n"
               "\\begin{tabular}{@{}%s@{}}\n" % "".join(">{\\raggedright\\arraybackslash}p{%.1fcm}" % w for w in widths))
    out.append(" & ".join("\\textbf{%s}" % h for h in (
        "Path", "Kernel", "Default epoch", "Standing defaults", "Programs it needs", "Skill, runbook and model document"))
        + "\\\\\\hline\n")
    for w in flow["workflows"]:
        later = w["commands"]["later"]
        name = "\\textbf{%s}" % t(w["name"])
        if later:
            name += "\\par{\\small Afterwards: %s}" % ", ".join(t(v) for v in later)
        files = "\\par ".join("{\\small %s}" % t.path(w[k]) for k in ("skill", "runbook", "model"))
        out.append(" & ".join((name, t(w["kernel"]), t(w["epoch"]), t(w["defaults"]), t(w["programs"]), files))
                   + "\\\\\\hline\n")
    out.append("\\end{tabular}\\par}\\vspace{6mm}\n")
    contracts = "\\par ".join("\\textbf{%s:} %s" % (t(w["name"]), ", ".join(t.path(os.path.basename(c)) for c in w["contracts"]))
                              for w in flow["workflows"])
    r = flow["technical_review"]
    who = "\\par ".join("{\\color{%s}\\rule[-0.3mm]{4mm}{3mm}} %s" % (WHO_COLOR[k], m) for k, m in (
        ("instructor", "The instructor, or another named person, decides."),
        ("harness", "The harness does the work."),
        ("outside", "A person or an AI assistant does the work, outside the harness.")))
    out.append(raster(2, [
        box("block", "cRecord", "{\\large\\bfseries\\color{cRecord}Contracts of each path: plan, approval, content or package}"
            "\\par\\vspace{1mm}" + contracts),
        box("block", "cEntry", "{\\large\\bfseries\\color{cEntry}Colors on the first page}\\par\\vspace{1mm}" + who),
        box("block", "cInactive", "{\\large\\bfseries\\color{cInactive}%s}\\par\\vspace{1mm}%s" % (t(r["name"]), t(r["text"]))),
        box("block", "cEntry", "{\\large\\bfseries\\color{cEntry}Other operations}\\par\\vspace{1mm}%s"
            % t(flow["other_operations"].strip())),
    ]))
    return "".join(out)


def flow_tex(flow, data, text):
    foot = text("governed-courseware-harness (GCH 1.0), course production map at commit %s. Explanatory, never authority "
                "(OPERATING_RULES.md, sections 4 and 9)." % data["basis"]["commit"])
    return document("GCH 1.0 course production map", "Explanatory map of the GCH workflows", foot,
                    [flow_page(flow, text), reference_page(flow, text)])


# ------------------------------------------------------------------------------------------------ outputs
def compiled_from(pdf_name, tex):
    """True when the PDF carries the tag of this .tex (its Keywords entry, written uncompressed)."""
    tag = re.search(r"pdfkeywords=\{source-([0-9a-f]{16})\}", tex).group(1)
    path = os.path.join(HERE, pdf_name)
    if not os.path.isfile(path):
        return False
    with open(path, "rb") as handle:
        return ("source-" + tag).encode("ascii") in handle.read()


def main(argv):
    if argv not in ([], ["--write"]):
        print(__doc__)
        return 2
    data, flow = load("map-data.yml"), load("module-flow.yml")
    check_facts(data["facts"])
    check_map(data)
    check_flow(flow, {c["id"] for c in data["components"]})
    text = Text(data["facts"])
    outputs = {"system-map": Atlas(data, text).tex(), "course-production-map": flow_tex(flow, data, text)}
    for name, tex in outputs.items():
        path = os.path.join(HERE, name + ".tex")
        if argv:
            with open(path, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(tex)
            print("wrote system-map/%s.tex" % name)
        elif not os.path.isfile(path) or read("system-map/%s.tex" % name) != tex:
            problem("system-map/%s.tex is not what the data generates; run with --write" % name)
        if not compiled_from(name + ".pdf", tex):
            problem("system-map/%s.pdf was not compiled from the current %s.tex" % (name, name))
    for message in PROBLEMS:
        print("ERROR " + message)
    print("%d components, %d relations, %d facts recounted, %d workflow paths: %s"
          % (len(data["components"]), len(data["relations"]), len(data["facts"]), len(flow["workflows"]),
             "%d ERROR" % len(PROBLEMS) if PROBLEMS else "MAP CURRENT"))
    return 1 if PROBLEMS else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
