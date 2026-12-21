r"""
courseware.spec -- read a page spec (assignments/<name>/page.md; format in
3_support/docs/PRACTICE_PAGES.md) into plain data: the learning outcomes by Bloom level and the
figures (id, title, drawn for, shows, look for).

Format (Markdown with fixed headings):
    # <page title>
    ## Learning outcomes
    ### Remember | Understand | Apply | Analyze | Evaluate | Create   (all six, in order)
    - one outcome per bullet (continuation lines indented)
    - [claude] an outcome written by Claude, not yet rewritten or approved by the author:
      the homework PDF shows it in \claudecolor (\claude{...}); the page drops the marker
    ## Figures
    ### <figure_id> -- <title>
    Drawn for: ...      Shows: ...      Look for: ...   (each may run over several lines)
    Follow-up questions:
    - one deeper question per bullet about what the figure shows and why (why a line is
      straight or a curve curved, why something is constant or not, why a peak sits
      where it does); continuation lines indented; required: at least one per figure
HTML comments are ignored.  Levels: Anderson & Krathwohl 2001, A Taxonomy for Learning,
Teaching, and Assessing (the revised Bloom's taxonomy).
Packages: standard library.
"""

import re
import textwrap

LEVELS = ["Remember", "Understand", "Apply", "Analyze", "Evaluate", "Create"]
FIELDS = {"drawn for": "drawn_for", "shows": "shows", "look for": "look_for",
          "follow-up questions": "follow_up"}
CLAUDE_MARK = "[claude]"


def split_mark(text):
    """(text without the [claude] marker, True when it had one)."""
    t = text.strip()
    if t.startswith(CLAUDE_MARK):
        return t[len(CLAUDE_MARK):].strip(), True
    return t, False


def parse_spec(text):
    """dict title, outcomes {level: [text, ...]}, figures [{id, title, drawn_for, shows,
    look_for, follow_up: [question, ...]}] from the spec text (module header).  Raises
    ValueError on a bad layout."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    title, section, level, outcomes, figures = "", None, None, {}, []
    field = None
    for raw in text.splitlines():
        line = raw.rstrip()
        if line.startswith("# "):
            title = line[2:].strip()
        elif line.startswith("## "):
            section, level, field = line[3:].strip().lower(), None, None
        elif line.startswith("### "):
            head = line[4:].strip()
            if section == "learning outcomes":
                if head not in LEVELS:
                    raise ValueError("unknown level %r (use %s)" % (head, ", ".join(LEVELS)))
                level = head
                outcomes[level] = []
            elif section == "figures":
                fid, _, ftitle = head.partition("--")
                figures.append({"id": fid.strip(), "title": ftitle.strip(), "drawn_for": "",
                                "shows": "", "look_for": "", "follow_up": []})
                field = None
        elif section == "learning outcomes" and level:
            if line.lstrip().startswith("- "):
                outcomes[level].append(line.lstrip()[2:].strip())
            elif line.strip() and outcomes[level]:
                outcomes[level][-1] += " " + line.strip()
        elif section == "figures" and figures:
            m = re.match(r"\s*(Drawn for|Shows|Look for|Follow-up questions):\s*(.*)",
                         line, flags=re.I)
            if m:
                field = FIELDS[m.group(1).lower()]
                if field != "follow_up":
                    figures[-1][field] = m.group(2).strip()
            elif field == "follow_up":            # a list: one question per bullet
                if line.lstrip().startswith("- "):
                    figures[-1]["follow_up"].append(line.lstrip()[2:].strip())
                elif line.strip() and figures[-1]["follow_up"]:
                    figures[-1]["follow_up"][-1] += " " + line.strip()
            elif line.strip() and field:
                figures[-1][field] += " " + line.strip()
    missing = [lv for lv in LEVELS if not outcomes.get(lv)]
    if missing:
        raise ValueError("learning outcomes missing for: %s" % ", ".join(missing))
    for f in figures:
        if not (f["id"] and f["title"] and f["shows"] and f["look_for"]):
            raise ValueError("figure %r needs an id, a title, Shows and Look for" % f["id"])
        if not f["follow_up"]:
            raise ValueError("figure %r needs at least one follow-up question "
                             "(\"Follow-up questions:\" with - bullets)" % f["id"])
    return {"title": title, "outcomes": {lv: outcomes[lv] for lv in LEVELS},
            "figures": figures}


# ---------------------------------------------------------------------------
# LaTeX output (the homework PDF; 2_run/build_latex.py)
# ---------------------------------------------------------------------------
_TEX_SPECIAL = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "#": r"\#", "_": r"\_",
                "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\^{}"}


def text_to_latex(text):
    """Spec text as LaTeX: math between $...$ kept as written; everything else escaped."""
    parts = re.split(r"(\$[^$]+\$)", text)
    out = []
    for p in parts:
        if p.startswith("$") and p.endswith("$") and len(p) > 1:
            out.append(p)
        else:
            out.append("".join(_TEX_SPECIAL.get(ch, ch) for ch in p))
    return "".join(out)


def outcomes_latex(spec, heading="section"):
    """The learning outcomes as a LaTeX block for the problem text: a heading and one item
    per level, its outcomes as short sentences; lines wrapped at 90 columns (the course's
    source width; a line break inside $...$ does not change the output).  heading:
    "section" (\\section{Learning Outcomes}, the default: the problem reads Background,
    Assignment, Learning Outcomes) or "paragraph" (a bold run-in heading); an assignment
    may set outcomes_heading in the latex block of its yaml."""
    head = {"paragraph": r"\par\smallskip\noindent\textbf{Learning outcomes.}",
            "section": r"\section{Learning Outcomes}"}[heading]
    lines = [head, r"\begin{itemize}"]
    for lv in LEVELS:
        items = []
        for t in spec["outcomes"][lv]:
            body, by_claude = split_mark(t)
            s = text_to_latex(body).rstrip(".") + "."
            items.append(r"\claude{%s}" % s if by_claude else s)
        lines += textwrap.wrap(r"\item \textbf{%s:} %s" % (lv, "  ".join(items)), 90,
                               subsequent_indent="   ", break_long_words=False,
                               break_on_hyphens=False)
    lines.append(r"\end{itemize}")
    return "\n".join(lines)
