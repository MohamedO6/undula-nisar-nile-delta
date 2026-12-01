#!/usr/bin/env python
"""Render manuscript-esin/cover_letter_esin.md as a Word document with
the ESIN layout (Times New Roman, 2.54 cm margins, black text).

The Markdown file remains the source of truth; this script is a
faithful renderer only — no wording is changed. The "DRAFT — not sent"
marking and the bracketed team-confirmation statements are carried
over verbatim (and asserted in the verification below). Hard-wrapped
Markdown lines are re-joined into prose paragraphs; address and
signature blocks (several short lines) keep one line per paragraph.
"""
import importlib.util
import re
import shutil
import statistics
import tempfile
import zipfile
from pathlib import Path

import docx
from docx.shared import Pt
from lxml import etree as _etree

ROOT = Path(__file__).resolve().parent.parent
ESIN = ROOT / "manuscript-esin"

_spec = importlib.util.spec_from_file_location(
    "esin_build", ESIN / "build_manuscript_esin.py")
be = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(be)

MD_PATH = ESIN / "cover_letter_esin.md"
DOCX_PATH = ESIN / "cover_letter_esin.docx"

BRACKETED = [
    "[All authors have read and approved the submitted version — "
    "to be confirmed by the full author team.]",
    "[The authors declare no competing interests and received no "
    "funding for this work — to be confirmed by all authors.]",
]


def add_inline(p, text):
    """Render **bold** and *italic* inline spans of one logical line."""
    for tok in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*)", text):
        if not tok:
            continue
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            r = p.add_run(tok[2:-2])
            r.bold = True
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            r = p.add_run(tok[1:-1])
            r.italic = True
        else:
            p.add_run(tok)
    return p


def blocks(md_text):
    out, cur = [], []
    for line in md_text.splitlines():
        if line.strip():
            cur.append(line.rstrip())
        elif cur:
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out


def build():
    doc = docx.Document()
    be._setup_styles(doc)
    for blk in blocks(MD_PATH.read_text(encoding="utf-8")):
        first = blk[0]
        if first.strip() == "---":
            continue
        if first.startswith("# "):
            p = doc.add_paragraph()
            r = p.add_run(first[2:].strip())
            r.bold = True
            r.font.size = Pt(14)
            continue
        joined = " ".join(l.strip() for l in blk)
        if joined.startswith("*") and joined.endswith("*") \
                and joined.count("*") == 2:
            # The italic draft note under the heading.
            p = doc.add_paragraph()
            r = p.add_run(joined[1:-1])
            r.italic = True
            continue
        if len(blk) >= 2 \
                and statistics.median(len(l) for l in blk) < 60:
            # Address / signature block: one line per paragraph.
            # (Median, not mean: a wrapped prose paragraph's short
            # final line must not drag it into this branch.)
            for l in blk:
                p = doc.add_paragraph()
                add_inline(p, l.strip())
                p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.space_after = Pt(6)
            continue
        p = doc.add_paragraph()
        add_inline(p, joined)
    cp = doc.core_properties
    cp.title = "Cover letter — Earth Science Informatics (DRAFT, not sent)"
    cp.author = "Mohamed Tamer Mohamed"
    doc.save(str(DOCX_PATH))
    be._apply_layout_fix(DOCX_PATH)


def _force_style_colors_black(docx_path):
    """Blacken style-part colours too: this letter contains no
    w:hyperlink elements (the repository URL is plain text), so the
    Hyperlink-style exemption of the ESIN layout fix is not needed and
    every text colour ends up 000000."""
    docx_path = Path(docx_path)
    src = zipfile.ZipFile(docx_path)
    tmp = tempfile.NamedTemporaryFile(suffix=".docx", delete=False,
                                      dir=str(docx_path.parent))
    tmp_path = Path(tmp.name)
    tmp.close()
    with zipfile.ZipFile(tmp_path, "w", zipfile.ZIP_DEFLATED) as out:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename in ("word/styles.xml",
                                 "word/stylesWithEffects.xml"):
                root = _etree.fromstring(data)
                for c in root.iter(be._wq("color")):
                    be._blacken_color_el(c)
                data = _etree.tostring(root, xml_declaration=True,
                                       encoding="UTF-8", standalone=True)
            out.writestr(item, data)
    src.close()
    shutil.move(str(tmp_path), str(docx_path))


def verify():
    issues = []
    z = zipfile.ZipFile(DOCX_PATH)
    xml = z.read("word/document.xml").decode("utf-8")
    if "<w:hyperlink" in xml:
        issues.append("unexpected w:hyperlink in cover letter docx")
    issues.extend(be._layout_issues(z))
    colors = set()
    for part in ("word/document.xml", "word/styles.xml",
                 "word/stylesWithEffects.xml"):
        if part in z.namelist():
            root = _etree.fromstring(z.read(part))
            for c in root.iter(be._wq("color")):
                colors.add(c.get(be._wq("val")))
    if colors - {"000000", "auto"}:
        issues.append(f"non-black colours present: {sorted(colors)}")
    d = docx.Document(str(DOCX_PATH))
    text = "\n".join(p.text for p in d.paragraphs)
    if "DRAFT — not sent" not in text:
        issues.append("DRAFT marking missing")
    for b in BRACKETED:
        if b not in text:
            issues.append(f"bracketed statement altered: {b[:50]}...")
    for needle in ("Earth Science Informatics",
                   "Hassan A. Babaie",
                   "Mohamed Tamer Mohamed",
                   "https://github.com/MohamedO6/undula-nisar-nile-delta"):
        if needle not in text:
            issues.append(f"missing text: {needle}")
    # Wrapped prose must be re-joined into single paragraphs, not
    # left as one paragraph per Markdown line.
    paras = [p.text for p in d.paragraphs]
    if not any("We submit our manuscript" in t
               and "methodology article" in t for t in paras):
        issues.append("submission paragraph not re-joined")
    if not any("We believe the manuscript fits" in t
               and "agricultural systems" in t for t in paras):
        issues.append("fit paragraph not re-joined")
    print(f"cover letter colours: {sorted(colors)}")
    print("issues:", issues if issues else "none")
    return issues


if __name__ == "__main__":
    build()
    _force_style_colors_black(DOCX_PATH)
    _issues = verify()
    if _issues:
        raise SystemExit(f"Verification failed: {_issues}")
    print("cover_letter_esin.docx written and verified")
