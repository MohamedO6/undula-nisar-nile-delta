#!/usr/bin/env python
"""Build manuscript.docx (Elsevier style, from the GeoTokNet reference
template) and manuscript.md (Markdown mirror) for the Undula NISAR paper.

All equations are real OMML (m:oMath) objects produced by a small
LaTeX-subset -> OMML converter.  All numbers come from results/tables/.
"""
import csv
import re
import copy
from pathlib import Path

import docx
from docx.shared import Pt, Inches, Emu
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

ROOT = Path(__file__).resolve().parent.parent
MANU = ROOT / "manuscript"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"


from lxml import etree


def M(tag):
    return etree.SubElement(etree.Element("x"), f"{{{M_NS}}}{tag}") if False else etree.Element(f"{{{M_NS}}}{tag}")


def _w_rpr_cambria():
    rpr = etree.Element(f"{{{W_NS}}}rPr")
    rf = etree.SubElement(rpr, f"{{{W_NS}}}rFonts")
    rf.set(f"{{{W_NS}}}ascii", "Cambria Math")
    rf.set(f"{{{W_NS}}}hAnsi", "Cambria Math")
    return rpr


def _ctrlpr():
    cp = M("ctrlPr")
    cp.append(_w_rpr_cambria())
    return cp


def mr(text, sty=None):
    """A math run."""
    r = M("r")
    if sty:
        rpr = M("rPr")
        s = M("sty")
        s.set(f"{{{M_NS}}}val", sty)
        rpr.append(s)
        r.append(rpr)
    r.append(_w_rpr_cambria())
    t = M("t")
    t.text = text
    if text != text.strip():
        t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    r.append(t)
    return r


def _box(tag, children):
    el = M(tag)
    for c in children:
        el.append(c)
    return el


def mfrac(num, den):
    f = M("f")
    fpr = M("fPr")
    fpr.append(_ctrlpr())
    f.append(fpr)
    f.append(_box("num", num))
    f.append(_box("den", den))
    return f


def msub(base, sub):
    el = M("sSub")
    pr = M("sSubPr")
    pr.append(_ctrlpr())
    el.append(pr)
    el.append(_box("e", base))
    el.append(_box("sub", sub))
    return el


def msup(base, sup):
    el = M("sSup")
    pr = M("sSupPr")
    pr.append(_ctrlpr())
    el.append(pr)
    el.append(_box("e", base))
    el.append(_box("sup", sup))
    return el


def msubsup(base, sub, sup):
    el = M("sSubSup")
    pr = M("sSubSupPr")
    pr.append(_ctrlpr())
    el.append(pr)
    el.append(_box("e", base))
    el.append(_box("sub", sub))
    el.append(_box("sup", sup))
    return el


def mrad(body):
    el = M("rad")
    pr = M("radPr")
    dh = M("degHide")
    dh.set(f"{{{M_NS}}}val", "1")
    pr.append(dh)
    pr.append(_ctrlpr())
    el.append(pr)
    el.append(_box("deg", []))
    el.append(_box("e", body))
    return el


def macc(body, chr_hex):
    el = M("acc")
    pr = M("accPr")
    ch = M("chr")
    ch.set(f"{{{M_NS}}}val", chr_hex)
    pr.append(ch)
    pr.append(_ctrlpr())
    el.append(pr)
    el.append(_box("e", body))
    return el


def mnary(chr_, sub, sup, body):
    el = M("nary")
    pr = M("naryPr")
    ch = M("chr")
    ch.set(f"{{{M_NS}}}val", chr_)
    pr.append(ch)
    # Display-style limits above/below the operator (LaTeX \sum semantics).
    # Without limLoc, Word falls back to side-set limits that render as
    # cramped side scripts and are easy to miss (author report, 2026-12-01).
    lim = M("limLoc")
    lim.set(f"{{{M_NS}}}val", "undOvr")
    pr.append(lim)
    pr.append(_ctrlpr())
    el.append(pr)
    el.append(_box("sub", sub or []))
    el.append(_box("sup", sup or []))
    el.append(_box("e", body))
    return el


def mfunc(name, body):
    el = M("func")
    pr = M("funcPr")
    pr.append(_ctrlpr())
    el.append(pr)
    fn = M("fName")
    fn.append(mr(name, sty="p"))
    el.append(fn)
    el.append(_box("e", body))
    return el


def mdelim(body, beg="(", end=")"):
    el = M("d")
    pr = M("dPr")
    b = M("begChr")
    b.set(f"{{{M_NS}}}val", beg)
    pr.append(b)
    e = M("endChr")
    e.set(f"{{{M_NS}}}val", end)
    pr.append(e)
    pr.append(_ctrlpr())
    el.append(pr)
    el.append(_box("e", body))
    return el


GREEK = {
    "alpha": "α", "beta": "β", "gamma": "γ", "delta": "δ", "epsilon": "ε",
    "zeta": "ζ", "eta": "η", "theta": "θ", "iota": "ι", "kappa": "κ",
    "lambda": "λ", "mu": "μ", "nu": "ν", "xi": "ξ", "pi": "π", "rho": "ρ",
    "sigma": "σ", "tau": "τ", "upsilon": "υ", "phi": "φ", "chi": "χ",
    "psi": "ψ", "omega": "ω", "Gamma": "Γ", "Delta": "Δ", "Theta": "Θ",
    "Lambda": "Λ", "Xi": "Ξ", "Pi": "Π", "Sigma": "Σ", "Phi": "Φ",
    "Psi": "Ψ", "Omega": "Ω", "infty": "∞", "partial": "∂", "cdot": "·",
    "times": "×", "pm": "±", "leq": "≤", "geq": "≥", "neq": "≠",
    "approx": "≈", "in": "∈", "propto": "∝", "ldots": "…", "cdots": "⋯",
    "circ": "°", "to": "→", "sum": "∑", "prod": "∏", "int": "∫",
    "exp": "exp", "ln": "ln", "log": "log", "max": "max", "min": "min",
    "median": "median", "tanh": "tanh", "arctanh": "arctanh",
    "cos": "cos", "sin": "sin",
}
FUNC_CMDS = {"exp", "ln", "log", "max", "min", "median", "tanh", "arctanh", "cos", "sin"}
ACC_CMDS = {"bar": "0305", "tilde": "0303", "hat": "0302", "dot": "0307"}


class LatexParser:
    """Recursive-descent parser for the small LaTeX subset used here."""

    def __init__(self, s):
        self.s = s
        self.i = 0

    def peek(self):
        return self.s[self.i] if self.i < len(self.s) else ""

    def next(self):
        c = self.s[self.i]
        self.i += 1
        return c

    def parse(self):
        out = self.parse_expr(stop=None)
        return out

    def parse_expr(self, stop=None):
        out = []
        while self.i < len(self.s):
            c = self.peek()
            if stop and c == stop:
                self.i += 1
                break
            if c == "}":
                break
            if c in "_^":
                self.i += 1
                arg = self.parse_atom()
                if not out:
                    out.append(mr(""))
                base = out.pop()
                if c == "_":
                    if base.tag == f"{{{M_NS}}}sSup":
                        e = base.find(f"{{{M_NS}}}e")
                        sup = base.find(f"{{{M_NS}}}sup")
                        out.append(msubsup(list(e), arg, list(sup)))
                    elif base.tag == f"{{{M_NS}}}nary":
                        sub = base.find(f"{{{M_NS}}}sub")
                        for ch in list(sub):
                            sub.remove(ch)
                        for a in arg:
                            sub.append(a)
                        out.append(base)
                    else:
                        out.append(msub([base] if not isinstance(base, list) else base, arg))
                else:
                    if base.tag == f"{{{M_NS}}}sSub":
                        e = base.find(f"{{{M_NS}}}e")
                        sub = base.find(f"{{{M_NS}}}sub")
                        out.append(msubsup(list(e), list(sub), arg))
                    elif base.tag == f"{{{M_NS}}}nary":
                        sup = base.find(f"{{{M_NS}}}sup")
                        for ch in list(sup):
                            sup.remove(ch)
                        for a in arg:
                            sup.append(a)
                        out.append(base)
                    else:
                        out.append(msup([base], arg))
                continue
            atom = self.parse_atom()
            out.extend(atom)
        return out

    def parse_group(self):
        # current char must be '{'
        assert self.peek() == "{"
        self.i += 1
        return self.parse_expr(stop="}")

    def parse_atom(self):
        c = self.peek()
        if c == "{":
            return self.parse_group()
        if c == "\\":
            self.i += 1
            m = re.match(r"[a-zA-Z]+", self.s[self.i:])
            if m:
                cmd = m.group(0)
                self.i += len(cmd)
            else:
                cmd = self.next()  # single-char command like \, or \ 
                if cmd == " ":
                    return [mr(" ", sty="p")]
                if cmd in "{}":
                    return [mr(cmd, sty="p")]
                return []
            if cmd in ("qquad", "quad", "displaystyle", "limits"):
                return [mr(" ", sty="p")] if cmd == "qquad" else []
            if cmd == "frac":
                num = self.parse_group()
                den = self.parse_group()
                return [mfrac(num, den)]
            if cmd == "sqrt":
                return [mrad(self.parse_group())]
            if cmd in ACC_CMDS:
                body = self.parse_atom()
                return [macc(body, ACC_CMDS[cmd])]
            if cmd in ("mathrm", "operatorname"):
                body = self.parse_group()
                _restyle(body, "p")
                return body
            if cmd == "mathbf":
                body = self.parse_group()
                _restyle(body, "b")
                return body
            if cmd == "mathcal":
                body = self.parse_group()
                _restyle(body, None, scr="script")
                return body
            if cmd in ("sum", "prod", "int"):
                chr_ = {"sum": "∑", "prod": "∏", "int": "∫"}[cmd]
                return [mnary(chr_, None, None, [])]
            if cmd in ("left", "right"):
                return []
            if cmd in FUNC_CMDS:
                return [mr(GREEK[cmd], sty="p")]
            if cmd in GREEK:
                return [mr(GREEK[cmd])]
            return [mr(cmd)]  # unknown command: literal
        if c == "~":
            self.i += 1
            return [mr(" ", sty="p")]
        if c == " ":
            self.i += 1
            return []
        ch = self.next()
        if ch == "-":
            ch = "−"
        if ch.isalpha():
            return [mr(ch)]
        return [mr(ch, sty="p")]


def _restyle(elements, sty, scr=None):
    for el in elements:
        if el.tag == f"{{{M_NS}}}r":
            rpr = el.find(f"{{{M_NS}}}rPr")
            if rpr is None:
                rpr = M("rPr")
                el.insert(0, rpr)
            for old in rpr.findall(f"{{{M_NS}}}sty"):
                rpr.remove(old)
            if sty:
                s = M("sty")
                s.set(f"{{{M_NS}}}val", sty)
                rpr.append(s)
            if scr:
                s = M("scr")
                s.set(f"{{{M_NS}}}val", scr)
                rpr.append(s)
        else:
            for child in el:
                _restyle([child], sty, scr)


def _fix_nary(container):
    """Move siblings following an empty-bodied nary into its m:e."""
    for child in list(container):
        _fix_nary(child)
    kids = list(container)
    for idx, child in enumerate(kids):
        if child.tag == f"{{{M_NS}}}nary":
            e = child.find(f"{{{M_NS}}}e")
            if e is not None and len(e) == 0 and idx < len(kids) - 1:
                for sib in kids[idx + 1:]:
                    container.remove(sib)
                    e.append(sib)
                break


def latex_omml(latex):
    """Return an m:oMath element for the given LaTeX-subset string."""
    om = M("oMath")
    for el in LatexParser(latex).parse():
        om.append(el)
    _fix_nary(om)
    return om


# ---------------------------------------------------------------------------
# Document scaffolding
# ---------------------------------------------------------------------------

CITE_RE = re.compile(r"⟦([a-z0-9,]+)⟧")
MATH_RE = re.compile(r"§(.*?)§", re.S)

CITENUM = {}  # key -> number, filled by first pass


def collect_citations(blocks):
    order = []

    def scan(text):
        if isinstance(text, str):
            for m in CITE_RE.finditer(text):
                for k in m.group(1).split(","):
                    if k not in order:
                        order.append(k)

    for b in blocks:
        for part in b[1:]:
            if isinstance(part, str):
                scan(part)
            elif isinstance(part, list):
                for item in part:
                    scan(item)
    for i, k in enumerate(order, 1):
        CITENUM[k] = i
    return order


def cite_str(keys):
    nums = sorted(CITENUM[k] for k in keys.split(","))
    # compress consecutive runs
    parts = []
    start = prev = None
    for n in nums:
        if start is None:
            start = prev = n
        elif n == prev + 1:
            prev = n
        else:
            parts.append((start, prev))
            start = prev = n
    if start is not None:
        parts.append((start, prev))
    out = []
    for a, b in parts:
        out.append(str(a) if a == b else (f"{a},{b}" if b == a + 1 else f"{a}–{b}"))
    return "[" + ", ".join(out) + "]"


def fill_para(p, text, bold_prefix=None):
    """Fill paragraph p; text may contain ⟦cite⟧ and §latex§ spans."""
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.bold = True
    pieces = re.split(r"(⟦[a-z0-9,]+⟧|§.*?§)", text, flags=re.S)
    for piece in pieces:
        if not piece:
            continue
        if piece.startswith("⟦"):
            p.add_run(cite_str(piece[1:-1]))
        elif piece.startswith("§"):
            p._p.append(latex_omml(piece[1:-1]))
        else:
            p.add_run(piece)
    return p


def add_rich_para(doc, style, text, bold_prefix=None):
    p = doc.add_paragraph(style=style)
    return fill_para(p, text, bold_prefix)


def add_display_equation(doc, latex, number):
    """Elsevier-style display equation: borderless 1x2 table."""
    tbl = doc.add_table(rows=1, cols=2)
    tbl.style = doc.styles["Normal Table"]
    tbl.autofit = False
    c0, c1 = tbl.rows[0].cells
    c0.width = Emu(5401310)
    c1.width = Emu(330200)
    p0 = c0.paragraphs[0]
    p0.style = doc.styles["Equation"]
    omp = M("oMathPara")
    pr = M("oMathParaPr")
    jc = M("jc")
    jc.set(f"{{{M_NS}}}val", "center")
    pr.append(jc)
    omp.append(pr)
    om = M("oMath")
    for el in LatexParser(latex).parse():
        om.append(el)
    _fix_nary(om)
    omp.append(om)
    p0._p.append(omp)
    p1 = c1.paragraphs[0]
    p1.style = doc.styles["Equation Number"]
    p1.add_run(f"({number})")
    # remove borders
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        '<w:tblBorders %s><w:top w:val="nil"/><w:left w:val="nil"/>'
        '<w:bottom w:val="nil"/><w:right w:val="nil"/>'
        '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
        % nsdecls("w")
    )
    tblPr.append(borders)
    return tbl


def add_figure(doc, png_path, caption_text):
    p = doc.add_paragraph(style="Captioned Figure")
    run = p.add_run()
    run.add_picture(str(png_path), width=Inches(5.83))
    cap = doc.add_paragraph(style="Image Caption")
    fill_para(cap, caption_text)
    return cap


def add_table_from_csv(doc, csv_path, caption_text):
    cap = doc.add_paragraph(style="Table Caption")
    fill_para(cap, caption_text)
    with open(csv_path, newline="", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    tbl = doc.add_table(rows=len(rows), cols=len(rows[0]))
    tbl.style = doc.styles["Table"]
    tbl.autofit = False
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.rows[ri].cells[ci]
            cell.text = ""
            p = cell.paragraphs[0]
            p.style = doc.styles["Compact"]
            r = p.add_run(val)
            if ri == 0:
                r.bold = True
    # Proportional fixed column widths (total text width 6.27 in)
    import math as _math
    weights = []
    for ci in range(len(rows[0])):
        w = max(len(r[ci]) for r in rows)
        weights.append(_math.sqrt(min(max(w, 4), 64)))
    total = sum(weights)
    widths = [max(0.40, 6.27 * w / total) for w in weights]
    scale = 6.27 / sum(widths)
    widths = [w * scale for w in widths]
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml('<w:tblLayout %s w:type="fixed"/>'
                           % nsdecls("w")))
    grid = tbl._tbl.find(qn("w:tblGrid"))
    if grid is not None:
        for gc, w in zip(grid.findall(qn("w:gridCol")), widths):
            gc.set(qn("w:w"), str(int(w * 1440)))
    for ci, w in enumerate(widths):
        for cell in tbl.columns[ci].cells:
            cell.width = Inches(w)
    return tbl


# ---------------------------------------------------------------------------
# References (keys cited as ⟦key⟧ in the text; numbered by first appearance)
# ---------------------------------------------------------------------------

REFERENCES = {
    "rosen2025": "P.A. Rosen, G.W. Bawden, P. Barela, et al., The NASA-ISRO SAR mission: a summary, IEEE Geosci. Remote Sens. Mag. 13 (2) (2025) 8–34. https://doi.org/10.1109/MGRS.2025.3578258",
    "chapman2024": "B. Chapman, et al., The NASA-ISRO SAR (NISAR) mission — validation of science measurement requirements, in: Proc. IEEE Int. Geosci. Remote Sens. Symp. (IGARSS) 2024, pp. 6623–6627. https://doi.org/10.1109/IGARSS53475.2024.10640858",
    "shi2026": "C. Shi, C. Zhou, C. Liu, et al., Preliminary overpass level assessment of early NISAR 200 m L-band soil moisture: effects of quality control and sensor depth, Remote Sens. 18 (21) (2026) 3777. https://doi.org/10.3390/rs18213777",
    "alkhawaga2025": "A. Alkhawaga, M. Mohamed, B. Zeidan, et al., Assessment of land use/land cover changes for Kafr El-Sheikh governorate, Egypt, utilizing remote sensing, Sci. Rep. 15 (2025) 12600. https://doi.org/10.1038/s41598-025-96601-7",
    "lal2025": "P. Lal, G. Singh, N.N. Das, R.B. Lohman, Validation of the NISAR multi-scale soil moisture retrieval algorithm across various spatial resolutions and landcovers using the ALOS-2 SAR data, J. Remote Sens. 5 (2025). https://doi.org/10.34133/remotesensing.0729",
    "letoan1997": "T. Le Toan, F. Ribbes, L.-F. Wang, N. Floury, K.-H. Ding, J.A. Kong, M. Fujita, T. Kurosu, Rice crop mapping and monitoring using ERS-1 data based on experiment and modeling results, IEEE Trans. Geosci. Remote Sens. 35 (1) (1997) 41–56. https://doi.org/10.1109/36.551933",
    "ribes1999": "F. Ribbes, T. Le Toan, Rice field mapping and monitoring with RADARSAT data, Int. J. Remote Sens. 20 (4) (1999) 745–765. https://doi.org/10.1080/014311699213172",
    "inoue2002": "Y. Inoue, T. Kurosu, H. Maeno, S. Uratsuka, T. Kozu, K. Dabrowska-Zielinska, J. Qi, Season-long daily measurements of multifrequency (Ka, Ku, X, C, and L) and full-polarization backscatter signatures over paddy rice field and their relationship with biological variables, Remote Sens. Environ. 81 (2–3) (2002) 194–204. https://doi.org/10.1016/S0034-4257(01)00343-1",
    "huang2021uavsar": "X. Huang, M. Reba, A. Coffin, B.R.K. Runkle, Y. Huang, B. Chapman, et al., Cropland mapping with L-band UAVSAR and development of NISAR products, Remote Sens. Environ. 253 (2021) 112180. https://doi.org/10.1016/j.rse.2020.112180",
    "anconitano2024": "G. Anconitano, S.-B. Kim, B. Chapman, J. Martinez, P. Siqueira, N. Pierdicca, Classification of crop area using PALSAR, Sentinel-1, and Planet data for the NISAR mission, Remote Sens. 16 (11) (2024) 1975. https://doi.org/10.3390/rs16111975",
    "kraatz2021": "S. Kraatz, S. Rose, M.H. Cosh, N. Torbick, X. Huang, P. Siqueira, Performance evaluation of UAVSAR and simulated NISAR data for crop/noncrop classification over Stoneville, MS, Earth Space Sci. 8 (1) (2021). https://doi.org/10.1029/2020EA001363",
    "nihar2026": "A. Nihar, A. Verma, D. Mandal, F. Dell'Acqua, A. Bhattacharya, Crop classification using dual-pol scattering powers from simulated NISAR L-band SAR data, IEEE J. Sel. Top. Appl. Earth Obs. Remote Sens. 19 (2026) 9998–10012. https://doi.org/10.1109/JSTARS.2026.3672479",
    "nakamura2017": "K. Nakamura, T. Moriyama, Feasibility study of paddy rice monitoring using dual polarization PALSAR data, J. Remote Sens. Soc. Japan 37 (2) (2017) 93–104. https://doi.org/10.11440/rssj.37.93",
    "segami2026": "G. Segami, K. Oyoshi, S. Sobue, W. Takeuchi, Characterizing L-band backscatter in inundated and non-inundated rice paddies for water management monitoring, Remote Sens. 18 (2) (2026) 370. https://doi.org/10.3390/rs18020370",
    "huang2021inund": "X. Huang, et al., Rice inundation assessment using polarimetric UAVSAR data, Earth Space Sci. 8 (3) (2021). https://doi.org/10.1029/2020EA001554",
    "mandal2020": "D. Mandal, V. Kumar, D. Ratha, S. Dey, A. Bhattacharya, J.M. Lopez-Sanchez, H. McNairn, Y.S. Rao, Dual polarimetric radar vegetation index for crop growth monitoring using Sentinel-1 SAR data, Remote Sens. Environ. 247 (2020) 111954. https://doi.org/10.1016/j.rse.2020.111954",
    "veloso2017": "A. Veloso, S. Mermoz, A. Bouvet, T. Le Toan, M. Planells, J.-F. Dejoux, E. Ceschia, Understanding the temporal behavior of crops using Sentinel-1 and Sentinel-2-like data for agricultural applications, Remote Sens. Environ. 199 (2017) 415–426. https://doi.org/10.1016/j.rse.2017.07.015",
    "khabbazan2019": "S. Khabbazan, P. Vermunt, S. Steele-Dunne, et al., Crop monitoring using Sentinel-1 data: a case study from the Netherlands, Remote Sens. 11 (16) (2019) 1887. https://doi.org/10.3390/rs11161887",
    "maze2025": "M. Maze, S. Attaher, M.O. Taqi, et al., Enhanced agricultural land use/land cover classification in the Nile Delta using Sentinel-1 and Sentinel-2 data and machine learning, ISPRS J. Photogramm. Remote Sens. 229 (2025) 239–253. https://doi.org/10.1016/j.isprsjprs.2025.08.019",
    "ali2021": "A.M. Ali, I. Savin, A. Poddubskiy, M. Abouelghar, N. Saleh, K. Abutaleb, M. El-Shirbeny, P. Dokukin, Integrated method for rice cultivation monitoring using Sentinel-2 data and leaf area index, Egypt. J. Remote Sens. Space Sci. 24 (3) (2021) 431–441. https://doi.org/10.1016/j.ejrs.2020.06.007",
    "cyran2025": "K. Cyran, et al., Retrieving crop phenology at field-scale in the Nile Delta based on Sen2Like and PlanetScope data, Int. J. Appl. Earth Obs. Geoinf. 142 (2025) 104716. https://doi.org/10.1016/j.jag.2025.104716",
    "riice2022": "R. Mathieu (IRRI), Tanta University, ESA, Mapping of rice areas in Egypt using SAR imagery, RIICE technical report, Zenodo (2022). https://doi.org/10.5281/zenodo.7539805",
    "shi2022": "S. Shi, Y. Ye, R. Xiao, Evaluation of food security based on remote sensing data — taking Egypt as an example, Remote Sens. 14 (12) (2022) 2876. https://doi.org/10.3390/rs14122876",
    "jiang2025": "J. Jiang, et al., The 20 m Africa rice distribution map of 2023, Earth Syst. Sci. Data 17 (2025) 1781–1805. https://doi.org/10.5194/essd-17-1781-2025. Dataset: https://doi.org/10.5281/zenodo.13729353",
    "attema1978": "E.P.W. Attema, F.T. Ulaby, Vegetation modeled as a water cloud, Radio Sci. 13 (2) (1978) 357–364. https://doi.org/10.1029/RS013i002p00357",
    "dersimonian1986": "R. DerSimonian, N. Laird, Meta-analysis in clinical trials, Control. Clin. Trials 7 (3) (1986) 177–188. https://doi.org/10.1016/0197-2456(86)90046-2",
    "gcovspec": "NASA/JPL NISAR, Alaska Satellite Facility, Product specification document for the NISAR geocoded polarimetric covariance product, NISAR D-102274 Rev F; NISAR_L2_GCOV_PROVISIONAL_V1 collection record. https://doi.org/10.5067/NIL2GCOV-P1",
    "kim2012": "Y. Kim, T. Jackson, R. Bindlish, H. Lee, S. Hong, Radar vegetation index for estimating the vegetation water content of rice and soybean, IEEE Geosci. Remote Sens. Lett. 9 (4) (2012) 564–568. https://doi.org/10.1109/LGRS.2011.2174777",
    "bhogapurapu2022": "N. Bhogapurapu, S. Dey, D. Mandal, A. Bhattacharya, L. Karthikeyan, H. McNairn, Y.S. Rao, Soil moisture retrieval over croplands using dual-pol L-band GRD SAR data, Remote Sens. Environ. 271 (2022) 112900. https://doi.org/10.1016/j.rse.2022.112900",
    "iirs2026": "Indian Institute of Remote Sensing (ISRO), C3 vs C4 in kharif season 2026 peak growth stages — analysis through Indian NISAR S-band data: a comparative approach, Sudoor Manthan — IIRS Science Portal (2026). https://science.iirs.gov.in/c3-vs-c4-in-kharif-season-2026-peak-growth-stages-analysis-through-indian-nisar-s-band-data-a-comparative-approach/",
    "asfknownissues": "Alaska Satellite Facility, NISAR provisional product known issues, NISAR Data User Guide (updated 30 July 2026). https://hyp3-docs.asf.alaska.edu/nisar-docs/provisional-known-issues/",
}

TITLE = ("When Radar Greenness Diverges from Optical Greenness: Early "
         "NISAR L-Band Observations over Irrigated Croplands in the Nile "
         "Delta")

ABSTRACT = (
    "Radar vegetation indices proxy canopy "
    "development, but they were calibrated mostly in rain-fed and "
    "temperate systems; in irrigated agriculture, where standing "
    "water and soil moisture vary with the crop calendar, they can "
    "diverge from optical greenness for reasons unrelated to the "
    "canopy. NISAR, the NASA–ISRO mission launched in 2025, images "
    "cropland at L-band worldwide, yet its agricultural behaviour is "
    "barely evaluated — and, in the peer-reviewed record we have "
    "located, not at all in an arid, fully irrigated smallholder "
    "system. We evaluate Provisional NISAR GCOV against Sentinel-2 "
    "NDVI at five Nile Delta sites spanning a historical "
    "(2023) rice-share gradient, in a single summer season "
    "(June–October 2026), using 500 m block panels (5,748 blocks; "
    "9–10 dates per site). Backscatter tracked "
    "greenness positively at every site (pooled ρ = 0.71 HH, 0.63 "
    "HV), but the dual-pol radar vegetation index diverged from NDVI "
    "along the rice gradient: −0.13 in low-rice blocks, −0.66 in "
    "rice-dominant blocks, and +0.68 at the low-rice Menoufia site, "
    "where HV was the strongest channel. A pre-specified decision "
    "table supported "
    "a substantially water-related reading at the two highest-rice "
    "sites but matched no row pooled; post hoc analyses show the "
    "rice gradient is partly compositional (≈57% "
    "between-site) and that HH-coefficient attenuation is a combined "
    "seasonal-covariate effect, not soil moisture alone. On "
    "identical block-dates NISAR HV showed no consistent advantage "
    "over Sentinel-1 VH, and in leave-one-site-out benchmarks NISAR "
    "features added no consistent predictive value beyond "
    "Sentinel-1 and environmental covariates. NISAR's early value "
    "in irrigated deltas is thus a distinct physical observable — "
    "sensitivity to water dynamics "
    "— and its ratio indices require flooding-aware interpretation "
    "in paddy-dominated mosaics."
)

KEYWORDS = ["NISAR", "L-band SAR", "Nile Delta", "NDVI", "Flooded rice",
            "Soil moisture", "Sentinel-1 benchmark"]

# ---------------------------------------------------------------------------
# Content blocks: ('h1'|'h2', text) ('p', text) ('pb', bold, text)
# ('list', [items]) ('eq', latex) ('fig', file, caption)
# ('table', csvfile, caption)
# ---------------------------------------------------------------------------

BLOCKS = [
    ("h1", "1. Introduction"),
    ("p",
     "Vegetation indices derived from radar backscatter are attractive "
     "because radar images through cloud and at night, but a radar index "
     "is not a greenness measurement. Dual-polarisation ratios mix "
     "canopy volume scattering with surface scattering from soil and "
     "standing water, and the balance between those terms is set by the "
     "agricultural system, not by the sensor. In rain-fed and temperate "
     "systems the canopy term usually dominates the seasonal course, "
     "and radar indices behave accordingly. In irrigated systems — and "
     "above all in flooded rice, where fields stand in water for much "
     "of the season — the surface term is large, seasonal, and "
     "synchronised with the crop calendar, so a radar vegetation index "
     "can fall precisely when the canopy is greenest. How far that "
     "divergence extends in the operational L-band record now "
     "beginning has not been established with actual data."),
    ("p",
     "The NASA–ISRO Synthetic Aperture Radar (NISAR) mission, launched on "
     "30 July 2025, images the Earth's land and ice surfaces systematically "
     "at L-band (24 cm wavelength) on ascending and descending passes with a "
     "12-day exact repeat ⟦rosen2025⟧. Crop monitoring is among its primary "
     "objectives, and its science requirements include a cropland-area "
     "measurement capability that pre-launch studies were designed to "
     "anticipate ⟦chapman2024⟧. The peer-reviewed record based on actual "
     "NISAR data is nevertheless still thin: the most prominent early-product "
     "evaluation available at the time of writing is a soil-moisture "
     "assessment over United States networks ⟦shi2026⟧; actual-data "
     "agricultural use so far appears in an institutional S-band report "
     "⟦iirs2026⟧ and conference abstracts only, while agricultural "
     "preparation for the mission has rested on proxies — UAVSAR, "
     "PALSAR/ALOS-2 and Sentinel-1 — over cropland in the United States, "
     "Japan and Canada ⟦huang2021uavsar,anconitano2024,kraatz2021,nihar2026⟧, "
     "and soil-moisture algorithm work has likewise used ALOS-2 as a "
     "stand-in ⟦lal2025⟧. Whether "
     "conclusions drawn from those proxies survive contact with the real "
     "sensor, in agricultural regimes the proxies never covered, is an open "
     "question. The novelty claimed here is correspondingly specific: "
     "not the L-band physics, which is established, but its first "
     "panel-scale evaluation with the operational NISAR product in an "
     "irrigated smallholder system."),
    ("p",
     "The physics that NISAR brings to cropland is not new. Flooded rice has "
     "a characteristic rising radar response driven by wave–vegetation–water "
     "interaction — double-bounce scattering between vertical stems and the "
     "water surface — established with ERS-1 data and modelling three decades "
     "ago ⟦letoan1997,ribes1999⟧. Season-long scatterometer measurements over "
     "paddy rice showed fresh biomass best correlated with L-band HH and "
     "cross-polarised backscatter ⟦inoue2002⟧, and dual-polarisation PALSAR "
     "observations documented scattering-mechanism switching within the "
     "season, with double-bounce dominating the vegetative and reproductive "
     "stages before direct canopy scattering takes over at grain filling "
     "⟦nakamura2017⟧. L-band inundation beneath a canopy is detectable "
     "precisely because surface and double-bounce physics, not volume "
     "scattering, carry the flooded signal ⟦huang2021inund,segami2026⟧. "
     "Ratio indices built from dual-polarisation data, including the radar "
     "vegetation index (RVI), inherit all of this physics: they mix canopy "
     "structure and surface moisture by construction, and the dual-pol RVI "
     "was already the weakest of several indices tested against canopy "
     "variables at C-band ⟦mandal2020⟧. At C-band, Sentinel-1 time series "
     "track crop phenology through a combination of soil and canopy "
     "contributions, and cross/co-polarisation ratios partly suppress, but "
     "do not remove, the soil-moisture influence ⟦veloso2017,khabbazan2019⟧. "
     "Under non-flooded, single-field conditions, ground-based "
     "full-polarisation measurements found L-band RVI rising with "
     "vegetation water content and greenness ⟦kim2012⟧ — the textbook "
     "behaviour. The regime those experiments did not cover is the "
     "flooded, smallholder mosaic at satellite scale, where the water "
     "term is at its largest."),
    ("p",
     "Irrigated deltas are a strong test bed for this divergence because "
     "they hold the canopy calendar broadly comparable across sites "
     "while varying the water regime — flooding practice, drainage and "
     "soil — almost independently. The Nile Delta is a stringent and so "
     "far unexamined case. It is arid, fully irrigated from Nile canals, and cultivated "
     "in small, fragmented smallholder fields; summer cropping is dominated "
     "by rice, maize and cotton, and rice — the Delta's only major "
     "standing-water crop — is administratively restricted to designated "
     "northern governorates, creating a real north–south rice gradient. "
     "Delta remote sensing is active but optical-led and "
     "classification-led: Sentinel-1/2 machine-learning land-use mapping "
     "⟦maze2025⟧, Sentinel-2 rice monitoring in Kafr El Sheikh ⟦ali2021⟧, "
     "field-scale phenology retrieval from fused optical series "
     "⟦cyran2025⟧, operational Sentinel-1 rice-area mapping ⟦riice2022⟧ and "
     "national food-security assessment ⟦shi2022⟧. No published study "
     "located by our audit evaluates NISAR — or any L-band time series — "
     "against optical greenness in this system, and none benchmarks radar "
     "sensors against each other on identical spatial and temporal support. "
     "Throughout, we treat NDVI as an independent comparator, never as "
     "truth: proxy work for NISAR itself found NDVI ineffective as crop "
     "ground truth ⟦anconitano2024⟧, and this study has no field "
     "measurements for the 2026 season (Section 2.5)."),
    ("p",
     "A pilot analysis of the first NISAR season at one Delta site (Kafr El "
     "Sheikh; eight matched dates) found HV and HH backscatter rising with "
     "NDVI (Spearman ρ = 0.667 and 0.762) but the dual-pol RVI "
     "anti-correlating with NDVI at ρ = −0.976, because HH rose faster "
     "(≈ +4.2 dB) than HV (≈ +3.0 dB) into peak season. That anomaly — a "
     "vegetation index falling as greenness peaks — is the mechanistic "
     "question this study is designed to discriminate, not merely to "
     "replicate. We therefore analyse five Delta sites chosen as a contrast "
     "design along the rice gradient, under an analysis plan frozen before "
     "the multi-site outcomes were computed, and ask three questions. "
     "(Q1) Does NISAR L-band HH/HV γ⁰ seasonal change agree with optical "
     "greenness within fields' neighbourhoods across sites and the summer "
     "2026 season? (Q2) What does NISAR add over Sentinel-1 C-band over the "
     "same blocks and dates? (Q3) How much of the backscatter seasonality is "
     "consistent with soil moisture, irrigation and flooding rather than "
     "canopy volume, and can the negative RVI–NDVI association be explained "
     "by scattering physics? The contributions are:"),
    ("list", [
        "a five-site panel evaluation of actual NISAR GCOV backscatter "
        "against optical greenness — among the first for any agricultural "
        "system, and the first we have located for an arid irrigated "
        "smallholder system — with dependence-aware inference and effective "
        "sample sizes;",
        "a pre-specified mechanism discrimination (tests D1–D6 with a "
        "binding decision table) of the RVI anomaly, organised by a "
        "block-level rice-share gradient;",
        "a paired Sentinel-1 benchmark on identical block-dates, in which "
        "“no added value” was accepted in advance as a reportable outcome; and",
        "a pre-specified machine-learning added-value benchmark with "
        "leave-one-site-out cross-validation, reported with the same "
        "prominence whether positive or null.",
    ]),
    ("p",
     "Two scope statements belong in the open rather than in a limitations "
     "afterthought. The NISAR product analysed is the Provisional GCOV "
     "release, and the study covers a single summer season (June–October "
     "2026); both facts condition every claim below, and Section 4.7 shows "
     "that no like-for-like comparison against the later Validated product "
     "is possible for this season. The analysis plan (v2.0) was frozen "
     "internally, with a dated amendment log, before any outcome at the "
     "four expansion sites was computed; it is a pre-specified plan, not an "
     "external pre-registration."),

    ("h1", "2. Study area and data"),
    ("h2", "2.1. Study area"),
    ("p",
     "The five study sites are 20 × 20 km windows in the Nile Delta "
     "(Fig. 1, Table 1). S0 Kafr El Sheikh (31.10°N, 30.95°E) is the pilot "
     "site: a rice-heavy old-clay plain in the northern Delta. "
     "S1 Mansoura–Belqas, "
     "Dakahlia (31.08°N, 31.42°E), is the deliberate replication pair to "
     "S0 — old lands, rice-dominant, on the Damietta branch. S2 Kafr "
     "Saad–Faraskur, Damietta (31.28°N, 31.70°E), is the water-and-salinity "
     "end-member, including the Lake Manzala shore, aquaculture ponds and "
     "coastal saline soils. S3 Damanhur–Nubaria fringe, Beheira (30.95°N, "
     "30.42°E), crosses from old alluvial clay to reclaimed sandy soils "
     "within one window, at the lowest window rice share of the five "
     "sites (0.068). S4 Shibin El "
     "Kom–Quesna, Menoufia (30.62°N, 30.95°E), at the Delta apex, is the "
     "low-rice contrast: dominated by non-rice summer crops, with no paddy "
     "flooding stage; its window-mean 2023 rice share is 0.089, so we "
     "describe it throughout as low-rice, not rice-free, and analyse the "
     "contrast as a gradient. Window-mean rice shares (2023 map, fraction "
     "of window area) span 0.443 (S0), 0.333 (S1), 0.184 (S2), 0.068 (S3) "
     "and 0.089 (S4). All five windows are fully irrigated; summer rainfall "
     "is negligible, so water-input contrasts between sites concern "
     "flooding practice and drainage context, not rain-fed versus irrigated "
     "agriculture. Delta fields are small and fragmented (commonly around "
     "or below one feddan, 0.42 ha), which motivates the 500 m block — an "
     "aggregate of many fields — as the analysis unit (Section 3.1)."),
    ("fig", "fig1_study_area.png",
     "Fig. 1. Study sites in the Nile Delta. Rectangles show the five "
     "20 × 20 km analysis windows (S0 Kafr El Sheikh, S1 Dakahlia, S2 "
     "Damietta, S3 Beheira, S4 Menoufia), each annotated with its 2023 "
     "rice share (fraction of window area, Africa Rice Map 2023 ⟦jiang2025⟧). "
     "The coastline and the Rosetta and Damietta Nile branches are "
     "schematic; site positions are the frozen window centres of the "
     "analysis plan."),
    ("h2", "2.2. NISAR GCOV"),
    ("p",
     "NISAR data are Level-2 Geocoded Covariance (GCOV) products "
     "⟦gcovspec⟧, "
     "Provisional V1 (CRID P05023), dual-polarisation HH/HV, obtained "
     "through NASA Earthdata (ASF). The γ⁰ HH and HV layers were "
     "average-resampled from the native GCOV grid onto the 50 m analysis "
     "grid (EPSG:32636) shared with the optical and Sentinel-1 processing, "
     "and summarised per block as medians over the common mask "
     "(Section 3.1). Native HH/HV values that are non-finite or ≤ 0 are "
     "set to NaN before resampling; no additional noise-floor correction "
     "is applied to the Provisional product. Processed acquisitions span "
     "23 June to 21 October "
     "2026 (26 June to 12 October at S2). One primary track per site — "
     "selected by coverage only (most "
     "processed dates; ties toward ascending) — carries all confirmatory "
     "estimands: 129_A (10 dates) at S0, S1, S3 and S4, and 007_D (9 dates) "
     "at S2; the remaining processed tracks (028_A at S0, S1, S2 and S4 — "
     "no 028_A granule covers the S3 window; "
     "007_D at the four sites where it is not the primary track) are "
     "retained for "
     "sensitivity analyses only and are never pooled into headline "
     "estimands, because incidence-angle and pass-direction differences "
     "would otherwise alias into apparent seasonality. A further "
     "catalogue track at S2 (079_D, ten granules) was not processed. "
     "Incidence angles "
     "over the windows lie in the mission's Background Land range of "
     "approximately 33–47°."),
    ("h2", "2.3. Optical NDVI"),
    ("p",
     "Optical greenness is the normalised difference vegetation index from "
     "Sentinel-2 surface reflectance,"),
    ("eq", r"\mathrm{NDVI}=\frac{\mathrm{NIR}-\mathrm{Red}}{\mathrm{NIR}+\mathrm{Red}}"),
    ("p",
     "computed on the same 50 m grid and summarised as block medians on the "
     "common mask. The common mask is Sentinel-2-based: pixels valid on at "
     "least 80% of a site's optical dates (45–75 dates per site; Table 1). "
     "Radar dates were matched to the nearest unused optical date within "
     "±4 days, by date and quality only, following the pilot study's rule; "
     "no lag search was performed. Every primary-track radar date at "
     "every site was matched (49 of 49), with realised gaps of at most "
     "2 days (median 1; Supplementary Table S18). (The pilot used "
     "Landsat 8/9 NDVI; the "
     "expansion's primary optical source is Sentinel-2, and the Landsat-"
     "source panel at S0 is retained as a provenance sensitivity.)"),
    ("h2", "2.4. Sentinel-1"),
    ("p",
     "Sentinel-1 radiometrically terrain-corrected γ⁰ (VV and VH) was "
     "processed through the same pipeline — same 50 m grid, same blocks, "
     "same common mask, same matching rule — so that the benchmark of "
     "Section 3.4 compares sensors, not processing chains. Because the "
     "processed series mixes pass directions across dates, the "
     "confirmatory benchmark is restricted to one primary geometry per "
     "site, again chosen by coverage only: relative orbit 58 ascending "
     "(25–26 dates) at S0, S1, S2 and S4, and relative orbit 131 ascending "
     "(26 dates) at S3. The as-processed all-dates series is reported "
     "alongside as a labelled sensitivity. NISAR HH/HV and Sentinel-1 VV/VH "
     "are not interchangeable channels — frequency, incidence, resolution, "
     "noise floor and processing all differ — and no claim below rests on "
     "treating them as such."),
    ("h2", "2.5. Triangulated reference data and confounders"),
    ("p",
     "No field measurements exist for summer 2026 at any site, and official "
     "summer-2026 crop statistics will not be published until late 2027. "
     "The study therefore uses published layers strictly as triangulated "
     "reference data — for stratification, timing and covariates — and "
     "never as ground truth. Block rice shares come from the 20 m Africa "
     "Rice Map 2023 ⟦jiang2025⟧ (reported average classification accuracy "
     ">85%); the variable is named rice_share_2023 throughout, is a "
     "stratification prior subject to field rotation, and supports "
     "rice-gradient statements only — it cannot identify maize or cotton, "
     "which appear below only as part of a non-rice mixture. ESA WorldCover "
     "2021 v200 supplies static per-block land-cover shares used for the "
     "cropland mask and the non-crop control panels; it is a land-cover "
     "product, not a crop map. Soil moisture is SMAP SPL3SMP_E v006 (9 km), "
     "used strictly as a site-date covariate — 4–9 pixel centres fall in "
     "each window (6, 9, 6, 4 and 6 at S0–S4), the daily value is the "
     "morning overpass where available and the afternoon overpass "
     "otherwise, and no block-level moisture claim is made from "
     "it. On the NISAR acquisition dates themselves this rule yields "
     "afternoon-overpass values at S0, S1 and S4, morning values at S3 "
     "and a mixture at S2, because the two overpasses fall on largely "
     "disjoint days. SMAP retrieval-quality flags were not applied; "
     "values are medians of the valid (non-fill, ≤ 1 m³/m³) pixel "
     "values, so coastal and standing-water pixels — present in the S2 "
     "window — are retained. Weather covariates are ERA5 daily "
     "precipitation (summed over the "
     "12 days preceding each acquisition) and 2 m temperature, obtained "
     "via the Open-Meteo Archive route as a site-centre point series "
     "(ERA5 0.25° grid), not a window average; in this fully irrigated system "
     "precipitation is a background covariate, not a measure of water "
     "input, and irrigation itself is not observed at block level. "
     "Phenological timing is anchored to the published field-derived Delta "
     "crop calendar of Cyran et al. ⟦cyran2025⟧ (rice planted 15 May, "
     "harvested 10 October; maize 1 May–10 August; ±15-day tolerance), "
     "transferred from El Gharbia fields observed in 2017–2022 and used "
     "with that tolerance stated."),

    ("h1", "3. Methods"),
    ("h2", "3.1. Panel construction and common support"),
    ("p",
     "Each window is divided into 1,600 fixed blocks of 500 × 500 m. A "
     "block enters a site's eligible crop panel if at least 50% of its "
     "area is WorldCover cropland, at least 50% of the block lies inside "
     "the common mask, and at least 80% of its in-mask pixels are valid on "
     "at least 80% of matched dates; block-dates with valid fraction below "
     "0.5 are excluded, and per-block correlations require at least four "
     "matched dates (per-variable analysed block counts fall slightly "
     "below the panel count only through the |ρ| ≥ 0.999 exclusion of "
     "Section 3.2; Table 2). The base mask is common to all sensors; sensor- and "
     "date-specific validity is intersected with it, so contributing "
     "pixels are not claimed to be identical beyond that rule. The "
     "resulting panels (Table 1) comprise 1,468 (S0), 318 (S1), 1,188 (S2), "
     "1,488 (S3) and 1,286 (S4) blocks — 5,748 blocks and 56,292 "
     "block-dates in total. S1's panel is much the smallest: its "
     "Sentinel-2 common mask covers only 22.6% of the window (the "
     "pre-specified ≥80%-of-dates rule applied to a cloudy window), a "
     "limitation carried into Section 5.4 rather than repaired by relaxing "
     "the rule after outcomes were known. A post hoc retained-versus-"
     "excluded comparison (Supplementary Table S30) shows the retained "
     "S1 blocks are rice-richer than the excluded remainder (mean 2023 "
     "rice share 0.62 vs 0.26), so S1 estimates describe the window's "
     "cloud-free, rice-heavy subset. Water/aquaculture and urban "
     "blocks are excluded from the crop panel but retained as the "
     "pre-specified non-crop control panels of test D5."),
    ("table", "table1_sites_inventory.csv",
     "Table 1. Study sites and data inventory. Rice share is the fraction "
     "of the window area mapped as rice in the Africa Rice Map 2023 "
     "⟦jiang2025⟧; common-mask coverage is the percentage of the 20 × 20 km "
     "window covered by the Sentinel-2 common mask (pixels valid on ≥80% "
     "of dates). Crop-panel blocks are the eligible 500 m blocks of the "
     "frozen analysis plan."),
    ("h2", "3.2. Estimands and inference"),
    ("p",
     "The primary estimand (E1) is the within-block temporal association: "
     "for each block §b§ and radar variable §x§, the Spearman rank "
     "correlation §\\rho_b§ between the block's seasonal series of §x§ and "
     "its NDVI series over matched dates. The radar variables are γ⁰ HH and "
     "HV (dB) and the dual-pol radar vegetation index, computed per pixel "
     "from linear γ⁰ and summarised per block-date as the median of the "
     "per-pixel values,"),
    ("eq", r"\mathrm{RVI}=\frac{4\sigma^{\circ}_{HV}}{\sigma^{\circ}_{HH}+\sigma^{\circ}_{HV}}"),
    ("p",
     "RVI is a monotone transform of the cross-polarised share of total "
     "power; RVI, the HV/HH ratio and HH−HV (dB) are one evidence family, "
     "not independent confirmations, and are reported as such. With ranks "
     "§r_i§ and §s_i§ of the two series within a block of §n_b§ dates,"),
    ("eq", r"\rho_b=\frac{\sum_{i=1}^{n_b}(r_i-\bar{r})(s_i-\bar{s})}{\sqrt{\sum_{i=1}^{n_b}(r_i-\bar{r})^2\sum_{i=1}^{n_b}(s_i-\bar{s})^2}}"),
    ("p",
     "Site summaries are the median §\\rho_b§ (with a 2 km super-block "
     "bootstrap 95% confidence interval, 2,000 replicates, seed 20261130) "
     "and a DerSimonian–Laird random-effects summary on the Fisher-z scale,"),
    ("eq", r"z_b=\mathrm{arctanh}(\rho_b)=\frac{1}{2}\ln\frac{1+\rho_b}{1-\rho_b}"),
    ("p",
     "where the between-block variance is estimated as ⟦dersimonian1986⟧"),
    ("eq", r"\tau^2=\max\left\{0,\frac{Q-(k-1)}{\sum_i w_i-\frac{\sum_i w_i^2}{\sum_i w_i}}\right\}"),
    ("p",
     "and pooled estimates use weights §w_i^{*}=1/(v_i+\\tau^2)§,"),
    ("eq", r"\hat{\theta}=\frac{\sum_i w_i^{*}\theta_i}{\sum_i w_i^{*}}"),
    ("p",
     "The pooled five-site estimand applies the same random-effects "
     "machinery across sites (k = 5), reporting τ², I² and Cochran's Q; a "
     "block-level random-effects summary over all blocks is a sensitivity. "
     "No null-hypothesis significance tests are reported in this article: "
     "confirmatory statements rest on the pre-specified effect-size "
     "criteria of the decision table (Section 3.3) and on interval "
     "estimates. "
     "Because every block shares its site's seasonal cycle, ordinary E1 "
     "cannot by itself separate block-level agreement from two seasonal "
     "curves moving together. The double-anomaly estimand therefore "
     "removes both block means and site-date medians from radar and NDVI "
     "before correlation,"),
    ("eq", r"\tilde{x}_{bt}=x_{bt}-\bar{x}_{b\cdot}-\bar{x}_{\cdot t}+\bar{x}_{\cdot\cdot}"),
    ("p",
     "and is reported alongside E1 for every variable. Secondary estimands "
     "are E2, the regional association of site-median series (descriptive; "
     "its sample size is the number of dates), E3, the between-block "
     "spatial association within each date, and E4, the first-difference "
     "association,"),
    ("eq", r"\Delta x_{bt}=x_{bt}-x_{b,t-1}"),
    ("p",
     "computed within the primary track only. Raw block-date counts are "
     "never presented as sample sizes: for every estimand we report the "
     "number of dates, blocks and block-dates together with an effective "
     "sample size. Temporal ESS per block follows the AR(1) design effect "
     "on the NDVI series,"),
    ("eq", r"T_{\mathrm{eff}}=T\frac{1-\hat{\rho}_1}{1+\hat{\rho}_1}"),
    ("p",
     "and panel ESS is reported as blocks × mean §T_{\\mathrm{eff}}§. The "
     "inferential hierarchy was fixed in the frozen plan: the pooled E1 "
     "family (HH, HV, RVI) is primary; the double-anomaly, benchmark and "
     "D-test families are confirmatory secondaries; all remaining results "
     "are exploratory. Effect sizes and intervals lead; no site ranking is "
     "attached to small differences."),
    ("p",
     "Dependence was audited post hoc. Per-block association fields are "
     "spatially autocorrelated at every site (Moran's I = 0.24–0.51 "
     "across variables and sites, rook adjacency, permutation p ≤ 0.001), "
     "and empirical semivariograms of the ρ fields decay to ≈0.1 at "
     "3–4 km, a practical range of roughly 4–6 km (Supplementary "
     "Table S20). The 2 km super-block therefore captures the bulk of "
     "the short-range dependence, but it does not span the full "
     "practical range, so wherever the site-median intervals are "
     "summarised the frozen 2 km intervals are accompanied by a post "
     "hoc conservative bound: at 4 km super-blocks the median "
     "intervals widen by up to a factor of ≈2 relative to 2 km "
     "(widths 0.03–0.32 across sites and variables), and at 6 km — "
     "the upper end of the practical range — by a factor of "
     "≈1.2–2.8 relative to 2 km at the four sites whose panels span "
     "at least ten distinct 6 km super-blocks. At S1 the panel's 318 "
     "blocks occupy only five distinct 6 km super-blocks, so the S1 "
     "sensitivity stops at 4 km, where its intervals are already "
     "discreteness-dominated. No median changes sign at any "
     "super-block size (Supplementary Table S21). Combining the AR(1) "
     "temporal design effect with a Moran's-I spatial design effect, a "
     "site panel's effective information is roughly an order of "
     "magnitude below its nominal block-date count (e.g. ≈1,050–1,230 "
     "effective contrasts for S0's 14,680 block-dates; Supplementary "
     "Table S23)."),
    ("p",
     "The Fisher-z sampling variance 1/(n − 3) is the Pearson "
     "approximation applied to Spearman coefficients from series of "
     "n = 9–10; it is mildly optimistic (≈6% in variance), the "
     "per-block z values are discrete at this series length, and tied "
     "values are handled by midranks. Site summaries are dominated by "
     "the between-block variance τ² rather than by this approximation, "
     "and the median intervals are bootstrap-based. Blocks with "
     "|ρ_b| ≥ 0.999 are excluded before transformation (23 "
     "block-variables across all panels, ≤0.75% of any panel, all "
     "perfectly concordant); no block was excluded for a constant "
     "series on the primary panels."),
    ("h2", "3.3. Discriminating tests D1–D6 and the decision table"),
    ("p",
     "Six tests, specified in advance, discriminate among three physical "
     "accounts of the seasonal signal: canopy volume scattering (H-VOL), "
     "surface/soil-moisture scattering (H-SURF), and stem–water "
     "double-bounce in flooded rice (H-DB). All quantities are dual-pol: "
     "no Freeman–Durden decomposition and no Cloude–Pottier parameters "
     "can be computed from HH/HV data, and none is claimed."),
    ("list", [
        "D1 — Ratio trajectories by stratum. RVI–NDVI association within "
        "rice-dominant (rice_share_2023 ≥ 0.5), mixed (0.2–0.5) and "
        "low-rice (< 0.2) block strata, per site and pooled. H-VOL requires "
        "RVI to rise with NDVI in non-rice strata; the pilot pattern "
        "replicated only in rice strata supports H-DB; replicated "
        "everywhere it supports a general HH-led account.",
        "D2 — Moisture attenuation. A mixed model NDVI ~ HV + HH (block "
        "random intercepts) is refitted with SMAP soil moisture, antecedent "
        "precipitation, rice share and the HV × rice interaction added; "
        "the attenuation of the HH coefficient,",
    ]),
    ("eq", r"A_{HH}=\frac{\beta_{HH}^{\mathrm{unadj}}-\beta_{HH}^{\mathrm{adj}}}{\beta_{HH}^{\mathrm{unadj}}}"),
    ("p",
     "is bootstrapped over 2 km super-blocks (60 replicates per site, 24 "
     "pooled; Supplementary Table S8). The model is fitted with "
     "statsmodels MixedLM, and covariates with no within-season variation "
     "at a site are dropped from that site's adjusted fit. The site-date "
     "covariates rest on 9–10 unique site-dates per site (49 in total), "
     "and SMAP is observed on only 4–9 of those dates per site. D2 is an attenuation/"
     "consistency test at site-date resolution: soil moisture may be a "
     "confounder, a mediator, or another radar outcome, and attenuation is "
     "not proof of mediation (Section 5.4)."),
    ("list", [
        "D3 — Flooding window. In rice-dominant blocks, the HH excess "
        "(residual after the pooled NDVI model) inside the Cyran-calendar "
        "flooding window is contrasted with outside it, under the frozen "
        "window and ±15-day shifts, without selecting the most favourable "
        "shift. The operative window is the flooding/transplant period "
        "from planting (15 May) through 15 July 2026, so window "
        "membership for an acquisition is date ≤ 15 July; the ±15-day "
        "shifts close the window on 30 June and 30 July respectively. "
        "Rice planting (15 May) precedes the first acquisition "
        "(23 June), so the window's start is left-censored and the test "
        "is interpreted as bounded consistency only; two acquisitions "
        "per site fall inside the window.",
        "D4 — Band comparison. The paired Sentinel-1 benchmark of "
        "Section 3.4, read mechanistically: convergent L- and C-band ratio "
        "behaviour weakens an L-band-specific penetration account; "
        "divergence in rice strata supports it.",
        "D5 — Non-crop controls. RVI trajectories over open-water/"
        "aquaculture and urban blocks should show no NDVI coupling; "
        "seasonal structure there triggers investigation of processing or "
        "moisture artefacts. Controls are diagnostics, not a binary veto.",
        "D6 — Water-cloud model term shares. The water-cloud model "
        "⟦attema1978⟧ is fitted per stratum and polarisation,",
    ]),
    ("eq", r"\sigma^{\circ}=A\,W\cos\theta\left(1-\tau^2\right)+\tau^2\left(C+D\,m_s\right),\qquad \tau^2=\exp\left(\frac{-2BW}{\cos\theta}\right)"),
    ("p",
     "with §W§ proxied by NDVI, §m_s§ the SMAP soil moisture and "
     "§\\cos\\theta=0.8§ fixed (≈37°). Fitted vegetation- and soil-term "
     "shares at peak season are reported with the explicit caveat that "
     "the model is weakly identified when NDVI proxies vegetation water "
     "content (Section 5.4)."),
    ("p",
     "The decision table binding the discussion was fixed in advance. "
     "Row 1 (RVI falls only in rice strata; HH excess in the flooding "
     "window; partial attenuation) concludes a double-bounce/surface "
     "contribution in flooded rice superimposed on a volume signal "
     "elsewhere. Row 2 (RVI falls in all strata including the low-rice "
     "contrast site; §A_{HH}\\geq 0.5§; water-cloud soil term dominant) "
     "concludes that the seasonal L-band signal is substantially "
     "soil-moisture/irrigation-driven and NDVI agreement is partly a "
     "shared-seasonality artefact, to be reported as such. Row 3 (RVI "
     "rises in non-rice strata and falls only in rice; §\\beta_{HV}§ "
     "robust to soil-moisture adjustment) confirms volume scattering for "
     "dryland crops with rice as the exception. Row 4 (D5 controls fail) "
     "suspends all mechanism claims. The table is applied per site and "
     "pooled, exactly as written; if no row matches, conclusions are "
     "bounded accordingly."),
    ("h2", "3.4. Paired Sentinel-1 benchmark"),
    ("p",
     "The benchmark is paired, not parallel. For each site, NISAR HV and "
     "Sentinel-1 VH per-block Spearman coefficients against NDVI are "
     "computed on identical block-dates — the same block, the same matched "
     "optical date, the eligible crop panel — and summarised as the mean "
     "paired Fisher-z difference (positive favours NISAR) with a 2 km "
     "super-block bootstrap 95% confidence interval (1,000 replicates per "
     "site; the pooled interval of Section 4.5 uses 2,000). "
     "The confirmatory variant restricts Sentinel-1 to the primary "
     "geometry of Section 2.4; the all-dates variant is the sensitivity. "
     "A site or variant is reported as not estimable when the frozen "
     "pairing rule leaves fewer than ten paired blocks with at least four "
     "shared matched dates each (at S1 only two of the ten optical dates "
     "were shared). Realised NISAR–Sentinel-1 separations in the paired "
     "set are 1–3 days (median 1–3 by site and geometry; the two "
     "sensors share no calendar day), so the benchmark compares "
     "near-coincident, not coincident, series (post hoc audit; "
     "Supplementary Table S28)."),
    ("h2", "3.5. Machine-learning added-value benchmark"),
    ("p",
     "A secondary, pre-specified benchmark asks whether NISAR features "
     "carry out-of-sample predictive information about NDVI dynamics "
     "beyond Sentinel-1 and confounders. Targets are the within-block NDVI "
     "anomaly and the NDVI first difference; raw NDVI level is never a "
     "target, because it is dominated by static block identity. Feature "
     "groups are Sentinel-1 (VV, VH, VV−VH, C-band RVI), NISAR (HH, HV, "
     "HH−HV, RVI) and confounders (SMAP soil moisture, 12-day ERA5 "
     "precipitation and temperature, rice_share_2023, day of year), "
     "combined in an ablation ladder: A = Sentinel-1 only, B = NISAR "
     "only, C = A + B, D = C + confounders. A NISAR date enters only if it "
     "has both an optical match (±4 days) and a Sentinel-1 match "
     "(±6 days), so all ablations are compared on identical rows "
     "(139,662 common-support block-dates). This frame differs from the "
     "primary panel of Section 3.2 (56,292 block-dates) on three axes: "
     "it pools all processed NISAR tracks rather than the primary "
     "track only, it imposes no crop-eligibility restriction (6,788 "
     "blocks, versus 5,748 eligible crop-panel blocks), and it "
     "therefore carries 15–26 matched dates per site rather than "
     "9–10. The date matcher is one-to-one and no (block, "
     "optical-date) pair is duplicated in the frame (post hoc audit); "
     "the tracks instead interleave at 2–3-day spacing, so rows are "
     "strongly temporally dependent and 96% of first-difference pairs "
     "join different tracks. Models are ridge regression "
     "and histogram gradient boosting (scikit-learn 1.9.1, fixed "
     "hyperparameters, seed 20261130). Leave-one-site-out cross-validation "
     "is primary — the held-out site is entirely unseen — with spatially "
     "blocked folds over 2 km super-blocks as a secondary scheme; random "
     "row-wise cross-validation is prohibited, and imputation and scaling "
     "are fitted inside training folds only. Headline contrasts are the "
     "paired per-fold ΔRMSE and ΔR² for C − A and D − C; grouped "
     "permutation importance is computed on held-out folds only and is "
     "exploratory and non-causal. A null result for C − A is a designed, "
     "reportable outcome. The NDVI-anomaly target is defined by "
     "within-block centring over the full matched season: it uses only "
     "the block's own outcome series — no feature and no other block "
     "or site contributes — so leave-one-site-out evaluation is free "
     "of cross-site target leakage, but because the centring uses "
     "dates later than a row's own date, the anomaly benchmark is "
     "retrospective: it quantifies out-of-sample explanation of "
     "within-season variation, not operational forecasting skill. The "
     "first-difference target uses only its own pair of dates and is "
     "free of this caveat. A post hoc audit (Section 4.6) shows the "
     "spatial folds share all acquisition dates between training and "
     "test sets, so that scheme measures spatial interpolation within "
     "known site-dates and is reported only as a labelled secondary "
     "check."),
    ("h2", "3.6. Product maturity check"),
    ("p",
     "Because the main analysis uses Provisional GCOV, the frozen plan "
     "specified a maturity sensitivity check: search the Validated "
     "collection (NISAR_L2_GCOV_V1, CRID P05036) for the S0 primary track "
     "on the final Provisional acquisition date (129_A, 21 October 2026); "
     "failing that, test whether any Validated granule shares track and "
     "date with any processed Provisional granule, in which case the pair "
     "would be processed through identical machinery and per-block HH/HV "
     "differences reported. If no like-for-like pair exists, the "
     "consequence is recorded as a limitation (Section 4.7). At "
     "revision, the same search was repeated for all five sites (post "
     "hoc extension; Section 4.7)."),
]

BLOCKS += [
    ("h1", "4. Results"),
    ("h2", "4.1. Seasonal trajectories"),
    ("p",
     "Regional (crop-panel-median) trajectories on the primary track repeat "
     "the pilot's inverted-U shape at all five sites (Fig. 2). At S0, "
     "median HH rose from −8.8 dB on 23 June to −4.5 dB on 10 August "
     "(+4.3 dB) and fell back to −8.6 dB by 21 October, while HV rose from "
     "−18.9 dB to −15.7 dB (+3.2 dB) over the same interval; NDVI peaked "
     "at 0.48 on 10 August. The co-polarised channel thus again grew "
     "faster than the cross-polarised channel into peak season: HH−HV "
     "widened from 10.2 dB in late June to a maximum of 11.2 dB on "
     "10 August — a differential of about 1.1 dB — before narrowing to "
     "9.3 dB in late October, and the regional RVI fell from 0.36 to 0.26 "
     "at peak greenness before recovering to 0.43. The same qualitative "
     "pattern — HH-led growth, a mid-season RVI minimum — appears in the "
     "regional series of S1, S3 and (more weakly) S2, but not at S4, where "
     "HV grew more than three times as much as HH (+3.5 vs +1.0 dB) and "
     "the regional RVI rose to its seasonal maximum at peak greenness "
     "(Section 4.3). The rice-flooding window "
     "of the reference calendar opens at planting (15 May), before the "
     "first acquisition at every site, so its start is unobserved; the "
     "two earliest acquisitions at each site still fall inside the "
     "window (through 15 July), by which time transplanting is "
     "complete (Fig. 2)."),
    ("fig", "fig2_seasonal_trajectories.png",
     "Fig. 2. Seasonal trajectories of regional (crop-panel-median) NISAR γ⁰ "
     "HH and HV (dB, left axis) and matched Sentinel-2 NDVI (right axis) "
     "on the primary NISAR track of each site (129_A at S0, S1, S3 and "
     "S4; 007_D at S2), summer 2026 (10 dates per site; 9 at S2). Points "
     "are medians over the site crop panel on the common optical mask. "
     "The shaded band marks the observed portion of the D3 "
     "rice-flooding window (Cyran et al. ⟦cyran2025⟧ calendar: "
     "flooding/transplanting from planting on 15 May through 15 July). "
     "The window opens before the first acquisition, so its start is "
     "left-censored; the two earliest acquisitions at each site "
     "(23 June and 5 July; 26 June and 8 July at S2) fall inside it."),
    ("h2", "4.2. Within-block agreement with NDVI"),
    ("p",
     "Within-block temporal agreement (E1) is positive for both γ⁰ "
     "channels at every site (Fig. 3, Table 2). Random-effects site "
     "estimates for HV range from 0.52 (S2) to 0.77 (S4); for HH from 0.46 "
     "(S2) to 0.83 (S3). HH exceeds HV at S0, S1 and S3 "
     "(0.80 vs 0.59; 0.70 vs 0.57; 0.83 vs 0.65), at S2 the ordering "
     "already reverses weakly (HH 0.46 vs HV 0.52), and the ordering "
     "reverses at low-rice S4, where HV (0.77) — the strongest HV "
     "estimate in the study — exceeds HH (0.67). Pooled across the five sites, E1 is "
     "0.71 [0.57, 0.82] for HH and 0.63 [0.52, 0.72] for HV, with moderate "
     "between-site heterogeneity (τ² = 0.08 and 0.03 on the Fisher-z "
     "scale). A block-level sensitivity over all blocks (n = 5,731–5,747 "
     "by variable) gives nearly identical pooled values (HH 0.73 "
     "[0.73, 0.74], HV 0.65 [0.64, 0.65], RVI −0.32 [−0.34, −0.30]). "
     "Heterogeneity on the I² scale is saturated for the pooled "
     "estimands (99.6–100.0%, with Cochran's Q between 902 and 8,483; "
     "Supplementary Table S6), an expected artefact of the very small "
     "within-site standard errors that thousands of blocks per site "
     "produce; τ² is therefore the interpretable heterogeneity scale. "
     "Excluding any single site in turn moves the pooled E1 estimates "
     "only within 0.68–0.76 for HH, 0.59–0.66 for HV and −0.57 to "
     "−0.21 for RVI, and the pooled double-anomaly RVI within −0.26 "
     "to −0.04 (Supplementary Table S17); no single site drives the "
     "pooled conclusions."),
    ("p",
     "Two post hoc robustness checks bound the pooled estimates. "
     "First, deleting any single acquisition date moves a site's E1 "
     "estimate by at most 0.10 (largest at the nine-date site S2) and "
     "never changes its sign (Supplementary Table S22). Second, "
     "re-pooling under REML and Paule–Mandel τ² estimators leaves "
     "every pooled estimate unchanged to three decimals; the "
     "DerSimonian–Laird τ² for RVI (0.84) is larger than the "
     "REML/Paule–Mandel value (0.49), and Hartung–Knapp intervals at "
     "k = 5 are wider than the normal intervals throughout (HH "
     "[0.51, 0.84]; Supplementary Table S24). Prediction intervals are "
     "wide — for HH, [−0.09, 0.95] — so the pooled means describe "
     "these five sites, not a guaranteed value at a new site; for RVI "
     "the prediction interval spans the attainable scale, formalising "
     "the site-dependence of its sign. The site medians carry their "
     "own post hoc bound: under the 4 km super-block sensitivity "
     "their intervals widen by up to a factor of ≈2 relative to the "
     "frozen 2 km intervals, and under 6 km by ≈1.2–2.8 at the four "
     "sites where that size is estimable (S1 stops at 4 km; "
     "Section 3.2), without any change of sign; those wider "
     "intervals are the conservative bound on the median estimates "
     "(Supplementary Table S21)."),
    ("fig", "fig3_forest_e1.png",
     "Fig. 3. Forest plot of the primary estimand E1 — the within-block "
     "temporal association between NISAR backscatter and NDVI (per-block "
     "Spearman ρ between a block's seasonal backscatter series and its "
     "NDVI series, summarised per site by a Fisher-z random-effects "
     "estimate with 95% confidence interval). (a) HH, (b) HV, "
     "(c) RVI = 4·HV/(HH+HV), computed from linear γ⁰. Site panels rest on 318–1,488 crop-panel "
     "blocks per site (Table 2); diamonds show the DerSimonian–Laird "
     "pooled estimate across the five sites (k = 5). HH and HV track "
     "NDVI positively at every site, whereas the RVI association is "
     "negative at the four rice-growing sites and positive at the "
     "low-rice contrast site S4."),
    ("p",
     "The double-anomaly estimand, which removes block means and "
     "site-date medians from both series, attenuates but does not remove "
     "the agreement: pooled double-anomaly ρ is 0.53 [0.42, 0.64] for HH "
     "and 0.47 [0.34, 0.58] for HV, and it remains positive at every site "
     "for both channels. The association is therefore not only two shared "
     "seasonal curves: blocks that green earlier or more strongly than "
     "their site's median trajectory also backscatter more. "
     "First-difference associations (E4) tell the same story at the "
     "acquisition-to-acquisition scale (HV: 0.27–0.66 across sites; HH: "
     "0.24–0.70), with RVI first differences negative at the rice sites "
     "(−0.46 to −0.07) and positive at S4 (+0.58). The between-block "
     "spatial estimand E3 is, by contrast, weak and inconsistent: median "
     "within-date spatial ρ across dates ranges from −0.19 to +0.42 for "
     "HV and is near zero at several sites, so greener blocks within a "
     "site are not systematically the stronger-backscattering blocks on a "
     "given date. Effective sample sizes discipline these statements: "
     "NDVI lag-1 autocorrelation of 0.50–0.72 leaves only 1.7–3.0 "
     "effective dates per block, and panel ESS ranges from 641 (S1) to "
     "3,607 (S2) effective block-date contrasts (Table 2). Adding the "
     "spatial design effect of Section 3.2 reduces these by roughly "
     "half again (Supplementary Table S23)."),
    ("table", "table2_e1_panel.csv",
     "Table 2. E1 within-block temporal association between NISAR "
     "backscatter and NDVI, per site and pooled. ρ is the per-block "
     "Spearman coefficient across the block's matched dates; site "
     "summaries are the median and the DerSimonian–Laird random-effects "
     "(RE) estimate on the Fisher-z scale. Double-anomaly values remove "
     "block and site-date effects. §T_{\\mathrm{eff}}§ is the effective "
     "number of independent dates per block under an AR(1) model; panel "
     "ESS = blocks × §T_{\\mathrm{eff}}§. Pooled rows are random-effects "
     "meta-analyses across the five sites (k = 5). Super-block bootstrap "
     "confidence intervals for the site medians are tabled in "
     "Supplementary Table S2; their post hoc conservative bound under "
     "4 km (and, where estimable, 6 km) super-blocks is tabled in "
     "Supplementary Table S21."),
    ("h2", "4.3. The RVI anomaly and the rice gradient"),
    ("p",
     "The pilot's anomaly replicates at panel scale and organises itself "
     "along the rice gradient (Fig. 4). Site E1 estimates for RVI are "
     "−0.72 (S0), −0.57 (S1), −0.23 (S2) and −0.66 (S3) — but +0.68 at "
     "low-rice S4, where the RVI association is as strongly positive as "
     "the rice sites' are negative, and where the double-anomaly RVI also "
     "reverses (+0.39, against −0.13 to −0.46 elsewhere). The pooled RVI "
     "estimate (−0.34) is correspondingly uninformative on its own: its "
     "95% interval [−0.82, 0.42] spans zero and between-site "
     "heterogeneity is very large (τ² = 0.84), because the sign of the "
     "quantity is site-dependent. The pooled D1 stratification resolves "
     "the pattern: across all five sites, the RVI–NDVI random-effects ρ "
     "is −0.66 [−0.69, −0.62] in rice-dominant blocks (n = 1,080), −0.41 "
     "[−0.45, −0.37] in mixed blocks (n = 1,422) and −0.13 [−0.17, −0.10] "
     "in low-rice blocks (n = 3,229) — a monotone gradient in block-level "
     "rice share. Within sites, the same ordering holds at S0, S1 and S2 "
     "(Table 3). Two qualifications matter. First, S3 breaks the "
     "site-level pattern: despite the lowest window rice share (0.068), "
     "its RVI association is strongly negative (−0.66), and even its "
     "low-rice stratum is negative (−0.65 on 1,305 blocks), so block rice "
     "share does not explain everything; Section 5.1 examines S3's "
     "soil and land-history contrast post hoc and finds that it does "
     "not separate the anomaly either. Second, the headline RVI is "
     "the block median of per-pixel RVI (Section 3.2); computing RVI "
     "instead from block-median γ⁰ changes site E1 by at most 0.07 "
     "(largest at S2) with no sign change at any site (post hoc; "
     "Supplementary Table S29), so the anomaly is not an artefact of "
     "aggregation order."),
    ("fig", "fig4_rice_gradient.png",
     "Fig. 4. The RVI anomaly follows the rice gradient. (a) Pooled D1 "
     "test: random-effects RVI–NDVI Spearman ρ by block rice stratum "
     "(2023 rice share of the 500 m block), pooled across all five "
     "sites — rice-dominant (≥50% rice; n = 1,080 blocks), mixed "
     "(n = 1,422) and low-rice (n = 3,229); error bars are 95% "
     "confidence intervals. (b) Per-site E1 RVI–NDVI random-effects ρ "
     "(95% confidence interval) against the site rice share (fraction of "
     "window area, 2023 map). The anomaly strengthens monotonically with "
     "block-level rice share in (a); at site level the low-rice contrast "
     "site S4 (Menoufia) reverses sign, while S3 (Beheira) remains strongly "
     "negative despite a low site-mean rice share."),
    ("p",
     "Modelling rice share continuously (post hoc; Fisher-z of the "
     "per-block RVI ρ on rice share with a quadratic term and site "
     "fixed effects; 2 km super-block bootstrap, 500 replicates; "
     "Supplementary Table S25) gives fitted ρ of −0.22 [−0.28, −0.16] "
     "at rice share 0, −0.41 at 0.5 and −0.54 [−0.64, −0.39] at 1.0; "
     "the quadratic term is unresolved, so the curve's curvature is "
     "undetermined. A within/between decomposition separates a "
     "within-site gradient (−0.40 z per unit rice share) from a "
     "steeper between-site gradient (−1.67 z): about 57% of the "
     "pooled three-stratum contrast reflects which sites contribute "
     "which strata rather than a within-site gradient. The gradient's "
     "direction is stable to leaving out any one site (fitted "
     "rice-0-to-rice-1 contrast 0.26–0.48) and to equal site "
     "weighting (fitted ρ at rice share 1: −0.61). These are "
     "associations along a historical (2023) rice-share gradient; "
     "they do not estimate an effect of rice."),
    ("h2", "4.4. Mechanism tests and the decision table"),
    ("p",
     "Table 3 collects D1–D6 and the decision-table outcome per site and "
     "pooled. For D2, adjusting the HH coefficient for SMAP soil "
     "moisture, antecedent precipitation, rice share and the HV × rice "
     "interaction attenuates it by 0.54 [0.48, 0.60] at S0 and 0.67 "
     "[0.32, 0.84] at S1 — both above the pre-specified 50% criterion — "
     "by 0.31 [0.27, 0.36] at S3, and not at all in the pooled fit (0.03 "
     "[−0.01, 0.05] over 34,012 block-dates), because S2's adjustment "
     "moves the coefficient the other way (−1.49 [−2.38, −0.98]: at the "
     "coastal site, covariate adjustment strengthens the HH association). "
     "At S4 the attenuation ratio is not interpretable (62.6 with an "
     "interval spanning [−39, 58]) because the unadjusted HH coefficient "
     "is near zero; we report it as unstable rather than as a value. The "
     "HV coefficient does not attenuate in the pooled fit (it increases "
     "after adjustment), satisfying the decision table's HV-robustness "
     "check. For D3, the HH excess inside the flooding window is negative "
     "at the rice sites and pooled (−1.27 dB; −0.95 dB and −1.45 dB "
     "under −15-day and +15-day window shifts, respectively): there is "
     "no positive flooding-window HH "
     "excess of the kind a simple stem–water double-bounce lead would "
     "predict — a bounded statement, since the window's start is "
     "left-censored (Section 4.1) "
     "and the excess is defined relative to a pooled NDVI model. D5 "
     "controls pass at every site: non-crop RVI trajectories are confined "
     "to narrow ranges (urban regional range 0.07–0.10; the few water "
     "blocks at S2, 0.18) with no NDVI coupling of the crop panel's kind, "
     "so no processing artefact is indicated. D6 water-cloud fits return "
     "soil-term dominance for HV at peak season in every stratum (pooled "
     "soil share 0.60–0.74; per site 0.62–0.99), but several fits sit at "
     "parameter bounds, so D6 is recorded as weakly identified and is "
     "used only as consistency evidence."),
    ("p",
     "A post hoc sequential ladder for D2 (SMAP first, then weather, "
     "then rice share, then the HV × rice interaction; Supplementary "
     "Table S26) qualifies the attenuation reading. SMAP adjustment "
     "alone attenuates the HH coefficient by 0.30 at S0 but by only "
     "0.03–0.19 at the other sites and pooled, and it strengthens the "
     "coefficient at S2; the weather step (antecedent precipitation "
     "and 2 m temperature) contributes most of the remaining "
     "attenuation, and the pooled attenuation is 0.03 under the "
     "frozen covariate set but 0.44 once temperature is included. At "
     "S2 the SMAP-only and fully adjusted attenuations move in "
     "opposite directions (−1.66 and +0.87), so no single attenuation "
     "number summarises that site. The seasonal covariates are "
     "mutually collinear (site-date correlations with day of year up "
     "to |r| = 0.76; day-of-year variance inflation factor 5.4) and "
     "rest on only 9–10 unique site-dates per site — for SMAP, on "
     "the 4–9 of those dates with a retrieval. The frozen "
     "decision-table application below is unchanged — it applies "
     "the frozen model exactly as written — but the ladder shows "
     "that D2 attenuation cannot be attributed to soil moisture "
     "specifically: it is sensitivity of the HH coefficient to "
     "seasonal conditioning, reported as association only. "
     "Bootstrap intervals for the full-ladder attenuation rest on "
     "an extended run of the identical bootstrap (post hoc "
     "inference fix): 600 replicates per scope, combined from "
     "seed-offset chunks, with the interval widths at the "
     "500-replicate checkpoint within 10% of the final widths at "
     "every scope — convergence demonstrated rather than asserted "
     "(Supplementary Table S26). The extension matters most where "
     "the original time-boxed run was thinnest: the pooled "
     "full-ladder interval widens from [0.41, 0.47] at 24 "
     "replicates to [0.39, 0.50] at 600, and every time-boxed "
     "interval is nested within its extended counterpart, so no "
     "attenuation reading changes — the pooled interval still "
     "excludes the frozen pooled attenuation of 0.03 by a wide "
     "margin."),
    ("p",
     "Applied exactly as written, the decision table matches Row 2 at S0 "
     "and at S1 individually: at the two highest-rice sites, the seasonal "
     "L-band signal is substantially soil-moisture/irrigation-driven and "
     "the NDVI agreement is partly a shared-seasonality artefact — "
     "reported here as the table's conclusion, with the D2 caveat of "
     "Section 5.4. At S2, S3 and S4 no row matches, and — decisively — "
     "the pooled five-site table also matches no row: the pooled checks "
     "record RVI falling in all pooled strata (true), HV robustness "
     "(true), water-cloud soil dominance (true) and passing controls "
     "(true), but neither the ≥50% pooled attenuation nor a "
     "flooding-window HH excess. The S0 result therefore does not "
     "generalise into a Delta-wide Row-2 claim, and the mechanism "
     "language of Section 5 is bounded accordingly: what generalises is "
     "the rice-gradient dependence of the RVI anomaly (D1), not the "
     "attenuation magnitude."),
    ("table", "table3_d_tests.csv",
     "Table 3. Pre-specified discriminating tests D1–D6 per site and "
     "pooled, with the decision-table row matched (Section 3.3). D2 "
     "attenuation is the proportional reduction of the HH coefficient "
     "after adjustment for SMAP soil moisture, antecedent precipitation, "
     "rice share and the HV × rice interaction; it is a consistency test "
     "at site-date resolution, not a mediation analysis. D3 contrasts "
     "are bounded-consistency only (left-censored flooding window). D6 "
     "shares are fitted water-cloud model term shares at peak season "
     "and are weakly identified (Section 5.4)."),
    ("h2", "4.5. Paired Sentinel-1 benchmark"),
    ("p",
     "On identical block-dates, NISAR HV shows no consistent advantage "
     "over Sentinel-1 VH for tracking NDVI (Fig. 5, Table 4). The "
     "confirmatory primary-geometry variant is estimable at only two "
     "sites — the ascending Sentinel-1 pass is nearly anti-phased with "
     "the NISAR cadence at S0, S1 and S4, leaving fewer than four shared "
     "optical dates — and there it disagrees with itself: +0.23 "
     "[0.17, 0.30] in NISAR's favour at S2 (518 blocks) against −0.03 "
     "[−0.11, 0.05] at S3 (888 blocks), pooling to +0.07 [0.02, 0.12] "
     "over 1,406 blocks. The all-dates sensitivity covers four sites and "
     "pools to −0.03 [−0.05, −0.01] over 2,738 blocks (S0 +0.01 "
     "[−0.02, 0.05]; S2 +0.23; S3 +0.04 [0.00, 0.08]; S4 −0.38 "
     "[−0.43, −0.34], where Sentinel-1 VH is clearly stronger at the "
     "low-rice site). S1 is not estimable under either variant. The two "
     "variants bracket zero, and the per-site differences are large in "
     "both directions: for this estimand, in this season and geometry "
     "configuration, there is no consistent NISAR cross-polarisation "
     "advantage over Sentinel-1. This is the pre-accepted reportable "
     "outcome of the benchmark design, stated with the same bounds as an "
     "advantage would have been."),
    ("p",
     "In a post hoc sensitivity analysis the paired benchmark was "
     "recomputed with optical matching tolerances of ±2 and ±7 days "
     "around the frozen ±4 days (Supplementary Table S27). The "
     "primary-geometry estimates were unchanged at every tolerance "
     "(S2 +0.232; S3 −0.029), as were all all-dates estimates except "
     "S3, where greedy date reassignment moved the sensitivity "
     "estimate from −0.02 (±2 d) to +0.25 (±7 d); we therefore report "
     "the S3 all-dates figure only with that range. The benchmark's "
     "null is thus a statement about this design — two estimable "
     "primary-geometry sites, near-coincident rather than coincident "
     "acquisitions, and different wavelengths, polarisations and "
     "geometries between the sensors: the finding is 'no demonstrated "
     "advantage under this design', not a general verdict on NISAR's "
     "agricultural value."),
    ("fig", "fig5_paired_benchmark.png",
     "Fig. 5. Paired Sentinel-1 benchmark: per-block paired Fisher-z "
     "difference in Spearman ρ (NISAR HV minus Sentinel-1 VH, each "
     "against NDVI) computed on identical block-dates, with 95% "
     "bootstrap confidence intervals (2 km super-block bootstrap, 1,000 "
     "replicates per site and 2,000 for the pooled intervals). Positive values favour NISAR. (a) Confirmatory "
     "variant restricted to each site's primary Sentinel-1 geometry "
     "(relative orbit 58 ascending; orbit 131 at S3): estimable only at "
     "S2 and S3, because the ascending Sentinel-1 pass is nearly "
     "anti-phased with the NISAR cadence at the other sites; pooled "
     "difference +0.067 [0.015, 0.122] over 1,406 paired blocks. "
     "(b) All-processed-dates sensitivity: pooled difference −0.031 "
     "[−0.054, −0.006] over 2,738 paired blocks. S1 is not estimable in "
     "either variant (only 2 of 10 optical dates shared). The two "
     "variants bracket zero: there is no consistent NISAR "
     "cross-polarisation advantage over Sentinel-1 for this estimand."),
    ("table", "table4_paired_benchmark.csv",
     "Table 4. Paired NISAR–Sentinel-1 benchmark on identical "
     "block-dates. The paired Fisher-z difference is the mean per-block "
     "difference between Fisher-z(ρ) for NISAR HV–NDVI and Sentinel-1 "
     "VH–NDVI (positive favours NISAR), with 2 km super-block bootstrap "
     "95% confidence intervals (1,000 replicates per site; 2,000 for the "
     "pooled intervals). “Not estimable” means the frozen pairing rule "
     "left fewer than ten paired blocks with at least four shared matched "
     "dates each. “Paired block-date rows” counts the rows of the paired "
     "frame after merging the NISAR and Sentinel-1 panels on block and "
     "matched optical date: a Sentinel-1 series contributes one row per "
     "acquisition matched to that optical date, so the count can exceed "
     "the number of NISAR block-dates."),
    ("h2", "4.6. Machine-learning added-value benchmark"),
    ("p",
     "The predictive benchmark returns the designed null for NISAR's "
     "added value, and a clear positive for the confounders (Fig. 6, "
     "Table 5). For the NDVI-anomaly target under leave-one-site-out "
     "cross-validation, adding NISAR features to the Sentinel-1 baseline "
     "(C − A) changes R² by −0.017 (ridge; ΔRMSE +0.0011) and by +0.060 "
     "(histogram gradient boosting; ΔRMSE −0.0041, with the tree model "
     "ahead in three of five held-out sites) — small, model-dependent, "
     "and not consistent enough to support an added-value claim. NISAR "
     "alone (B) is worse than Sentinel-1 alone (A) out of site for both "
     "models (R² 0.08 vs 0.21 ridge; 0.19 vs 0.30 HGB). Adding the "
     "confounders (D − C) is the largest single improvement in the "
     "ladder (ΔR² +0.167 ridge, +0.150 HGB), and grouped permutation "
     "importance of the full tree model ranks the groups in the same "
     "order: confounders 0.030, Sentinel-1 0.021, NISAR 0.008. For the "
     "first-difference target, every ablation of both models is near "
     "null (R² between −0.01 and 0.08), i.e. neither radar predicts "
     "acquisition-to-acquisition NDVI changes out of site in this system. "
     "Under the secondary spatially blocked scheme (Supplementary Table "
     "S14), the confounder gain is similar (ΔR² +0.17 to +0.27) and the "
     "NISAR increment is larger (up to +0.15 for HGB) — a post hoc "
     "audit shows why: the spatial folds split space only, so "
     "training and test sets share all 106 site-dates, and the scheme "
     "measures spatial interpolation within known site-dates rather "
     "than transfer to an unseen site or date, which is why "
     "leave-one-site-out is primary and the spatial results are "
     "retained only as a labelled interpolation check. "
     "NISAR's contribution here is therefore mechanistic rather than "
     "predictive: it constrains why backscatter evolves over the season "
     "(Sections 4.3–4.4), even where it does not improve on the "
     "operational C-band benchmark at forecasting NDVI anomalies."),
    ("p",
     "Expanding the ladder post hoc to isolate NISAR's increment "
     "over Sentinel-1 and environmental covariates together (steps "
     "E–H and the F − D contrast are post hoc; A–D and "
     "leave-one-site-out evaluation were pre-specified; in the "
     "expanded naming the pre-specified full model D is step F; "
     "Supplementary Tables S33–S35), the headline contrast is F − D: "
     "adding NISAR to a Sentinel-1 + environmental model changes "
     "leave-one-site-out RMSE for the (retrospective) NDVI anomaly "
     "by −0.0002 (ridge; ΔR² +0.004) and −0.0024 (histogram "
     "gradient boosting; ΔR² +0.031, with the sign reversing at one "
     "of five held-out sites). The environmental covariates, not "
     "either radar, carry the ladder (D − A: ΔR² +0.15 to +0.18; "
     "F − C: +0.15 to +0.17, consistent across sites); an "
     "environmental-only model matches Sentinel-1 alone under the "
     "tree model (R² 0.30 for both); and a day-of-year-only "
     "baseline reaches R² 0.24 under the tree model — the full "
     "model F clears that baseline clearly (ΔR² +0.27) and the "
     "radar-only model C modestly (+0.12). On a primary-track-only "
     "frame (post hoc; 62,681 block-dates), F − D shrinks to "
     "−0.0002/−0.0003, so multi-track pooling, if anything, "
     "flattered NISAR's apparent increment. A temporal holdout "
     "(post hoc; first ≈70% of dates for training) gives no "
     "contrary evidence: for first differences — the target free "
     "of the retrospective-centring caveat — every step is at or "
     "below R² = 0 on the late-season test period. We therefore "
     "retain the designed conclusion: in this system NISAR's "
     "contribution is mechanistic rather than predictive."),
    ("fig", "fig6_ml_benchmark.png",
     "Fig. 6. Machine-learning benchmark (leave-one-site-out "
     "cross-validation, five folds; 139,662 common-support block-dates). "
     "Feature sets: A = Sentinel-1 only, B = NISAR only, C = Sentinel-1 "
     "+ NISAR, D = C + confounders (SMAP soil moisture, ERA5 "
     "precipitation and temperature, 2023 rice share, day of year). "
     "(a, b) Paired fold-mean changes in R² and RMSE for the "
     "NDVI-anomaly target when NISAR features are added to Sentinel-1 "
     "(C − A) and when confounders are added (D − C), for ridge "
     "regression and histogram gradient boosting (HGB). Adding NISAR "
     "changes R² by −0.017 (ridge) and +0.060 (HGB); adding confounders "
     "changes R² by +0.167 (ridge) and +0.150 (HGB). (c) Grouped "
     "permutation importance (ΔRMSE, mean ± s.d. across folds) of the "
     "full model (D, HGB): confounders 0.030, Sentinel-1 0.021, NISAR "
     "0.008. (d) The first-difference target is near-null for both "
     "models (all R² ≈ 0–0.08). The anomaly target is retrospective "
     "(full-season within-block centring; Section 3.5)."),
    ("table", "table5_ml_benchmark.csv",
     "Table 5. Machine-learning added-value benchmark under "
     "leave-one-site-out cross-validation (five folds; 139,662 "
     "common-support block-dates). Feature sets: A, Sentinel-1 only; "
     "B, NISAR only; C, Sentinel-1 + NISAR; D, C + confounders (SMAP "
     "soil moisture, ERA5 precipitation and temperature, 2023 rice "
     "share, day of year). Values are fold means; deltas are paired "
     "per-fold differences. The anomaly target is retrospective "
     "(Section 3.5). The post hoc expanded ladder (steps E–H, with "
     "the F − D headline contrast) is tabled in Supplementary "
     "Tables S33–S35."),
    ("h2", "4.7. Product maturity check"),
    ("p",
     "No Validated GCOV granule shares a track and acquisition date "
     "with any processed Provisional granule at any of the five sites "
     "(the S0 check specified in the frozen plan, extended post hoc "
     "to all sites; Supplementary Table S36): the 46 Validated "
     "granules over the five windows in October–November 2026 all "
     "begin on 24 October, after the final processed Provisional "
     "acquisition at every site (21 October; 12 October at S2). A "
     "like-for-like "
     "Provisional-versus-Validated comparison is therefore not possible "
     "for summer 2026, and product-maturity effects cannot be bounded "
     "empirically in this study; the seasonal analysis uses Provisional "
     "GCOV throughout, and this is carried as a stated limitation "
     "(Section 5.4)."),

    ("h1", "5. Discussion"),
    ("h2", "5.1. Interpretation"),
    ("p",
     "Three findings organise the discussion. First, the agreement is "
     "real. NISAR HH and HV track NDVI within blocks at every site, the "
     "association survives removal of the shared seasonal cycle "
     "(double-anomaly), and it reappears in first differences; this is "
     "not the phenology tautology that a regional two-curve correlation "
     "would be, and it echoes, at satellite scale, the scatterometer "
     "result that L-band backscatter follows the seasonal course of the "
     "canopy ⟦inoue2002⟧. Second, the channel that carries the agreement "
     "depends on the cropping system. In the rice belt, HH — the channel "
     "most sensitive to surface and double-bounce returns — leads, and "
     "the cross-polarised share of power falls as greenness peaks; at "
     "the low-rice Menoufia site the ordering inverts, HV leads, and RVI "
     "rises with NDVI exactly as a volume-scattering account predicts. "
     "The RVI anomaly is thus not a sensor malfunction or a processing "
     "artefact (the D5 controls are clean and the aggregation order does "
     "not matter); it is the signature of a mosaic in which a flooded "
     "crop's water-related returns outgrow its volume returns "
     "mid-season. Third, the mechanism evidence is genuinely two-sided, "
     "and the frozen decision table keeps us honest about it: the "
     "moisture-attenuation criterion is met at the two highest-rice "
     "sites but fails pooled, largely because the coastal S2 site "
     "reverses it, and the flooding-window test finds no positive HH "
     "excess where a simple double-bounce lead would put one. The "
     "defensible synthesis is narrower than either headline: in "
     "flooded-rice settings the seasonal L-band signal is substantially "
     "consistent with soil-moisture/irrigation-driven surface and "
     "double-bounce contributions superimposed on a canopy signal — the "
     "Row-2 reading at S0 and S1 — while the quantity that generalises "
     "across the Delta is the dependence of the RVI anomaly on rice "
     "share, not a single Delta-wide attenuation number. The post hoc "
     "covariate ladder (Section 4.4) further bounds the attenuation "
     "half of that synthesis: at S0 and S1 the attenuation is a "
     "combined seasonal-covariate effect, not a soil-moisture effect "
     "in isolation."),
    ("p",
     "S3 is the site that most resists this synthesis, and it is "
     "instructive. Its window-mean rice share is the study's lowest, yet "
     "its RVI anomaly is among the strongest, including within its "
     "low-rice stratum. Rice share at block level is therefore a strong "
     "organiser but not a complete explanation. Two post hoc checks "
     "bound the exception (Supplementary Table S32). Splitting the S3 "
     "window into its western (reclaimed-fringe) and eastern "
     "(old-alluvial) halves — a crude geographic proxy for the "
     "design's soil crossing — leaves the RVI association equally "
     "negative in both (−0.65 and −0.67), although absolute HH levels "
     "differ by ≈1.5 dB; SoilGrids centre values are directionally "
     "consistent with the design (S3 is the sandiest of the measured "
     "centres, sand 39%, clay 30%; S4 the most clay-rich, 37%), but "
     "the within-window split does not support a reclaimed-sand "
     "explanation of S3's anomaly. The evidence favours instead a "
     "site-wide irrigation/moisture-regime account — an HH-led "
     "response to irrigation itself, of which rice flooding is a "
     "strong special case — which this study cannot separate "
     "further; it remains a labelled hypothesis. At S4, "
     "symmetrically, the 56 historically rice-dominant blocks are "
     "ordinary cropland (89% WorldCover cropland) concentrated in "
     "the window's north-east, and their positive RVI association "
     "matches the rest of S4 (north +0.68, south +0.68): the sign of "
     "the RVI association tracks the water regime rather than the "
     "2023 crop label."),
    ("h2", "5.2. Relation to previous work"),
    ("p",
     "The HH-led rice response is physically precedented: it is the "
     "satellite-scale counterpart of the wave–vegetation–water "
     "interaction described for ERS-1 and RADARSAT rice monitoring "
     "⟦letoan1997,ribes1999⟧, of the mechanism switching documented with "
     "dual-pol PALSAR over paddy ⟦nakamura2017⟧, and of L-band inundation "
     "sensitivity under canopy ⟦huang2021inund,segami2026⟧. What this "
     "study adds is the demonstration, with the operational NISAR "
     "product, at panel scale, and with the sign reversal at a low-rice "
     "contrast site observed in the same design. The RVI result extends "
     "rather than contradicts the index literature: dual-pol RVI was "
     "already the weakest performer among C-band dual-pol indices "
     "against canopy variables ⟦mandal2020⟧, and C-band ratios are known "
     "to mix moisture and structure ⟦veloso2017,khabbazan2019⟧; a "
     "negative RVI–NDVI relation over a flooded-rice mosaic is what "
     "those precedents predict once a co-pol water-related term grows "
     "faster than the cross-pol volume term. At L-band specifically, "
     "a dual-pol ratio descriptor is documented to carry coupled "
     "vegetation and soil-moisture information strongly enough to be "
     "used as the vegetation correction inside a soil-moisture "
     "retrieval over croplands ⟦bhogapurapu2022⟧, and the textbook "
     "positive RVI behaviour comes from full-polarisation, "
     "single-field scatterometer experiments over non-flooded crops "
     "⟦kim2012⟧ — the regime our mosaic-scale, flooded-rice result "
     "complements rather than contradicts. Two apparent tensions with "
     "the proxy literature dissolve on inspection of the estimand. "
     "Anconitano et al. ⟦anconitano2024⟧ found L-band HV at 100 m, not "
     "HH, to meet the NISAR cropland-area requirement — a classification "
     "estimand about crop presence, where depolarised volume return "
     "separates cropland from non-cropland; our HH-led result concerns "
     "seasonal greenness agreement within cropland, where the water "
     "term lives in HH. Likewise the UAVSAR finding that volume terms "
     "are the most reliable crop signals in United States cropland "
     "⟦huang2021uavsar⟧ is a rain-fed/irrigated-temperate result; our "
     "low-rice site reproduces it, and the flooded-rice sites bound its "
     "regime. Finally, the early NISAR soil-moisture evaluation's "
     "central lesson — pooled agreement can be near zero while "
     "within-site temporal agreement is positive ⟦shi2026⟧ — is "
     "mirrored here in reverse: our pooled RVI estimate is small and "
     "imprecise (−0.34 [−0.82, 0.42]) precisely "
     "because the site-level values are strongly signed in opposite "
     "directions, which is why the panel decomposition, not the pooled "
     "number, carries the result."),
    ("h2", "5.3. Implications for NISAR agricultural monitoring"),
    ("p",
     "For monitoring practice in irrigated deltas, the implications are "
     "concrete. (i) NISAR HH and HV seasonal trajectories are usable "
     "greenness-tracking signals in this system — including under the "
     "cloud conditions that ration optical data — and within-block "
     "anomaly agreement, not raw levels, is the form in which they "
     "should be consumed. (ii) Ratio indices of the RVI family should "
     "not be transferred into flooded-rice mosaics as vegetation "
     "measures: over rice they can move against greenness for "
     "well-understood physical reasons, and any NISAR cropland or "
     "vegetation product that ingests them needs a flooding-aware "
     "interpretation in such systems ⟦chapman2024,anconitano2024⟧. "
     "(iii) For the specific task of predicting NDVI dynamics out of "
     "site, the operational Sentinel-1 remains competitive: NISAR's "
     "added value in this study is mechanistic — L-band's sensitivity "
     "to the water side of the system (surface moisture, flooding, "
     "double-bounce) that C-band samples differently — rather than "
     "incremental predictive skill over C-band for greenness itself. "
     "That is a useful, bounded statement for the operational rice "
     "monitoring context in Egypt ⟦riice2022⟧: the new sensor's "
     "contribution is a different physical observable, not a better "
     "NDVI."),
    ("h2", "5.4. Limitations"),
    ("list", [
        "Product maturity. The analysis uses Provisional GCOV; no "
        "Validated granule shares track and date with any processed "
        "Provisional granule (Section 4.7), so product-maturity effects "
        "— material in principle, because the HH−HV seasonal differential "
        "behind the RVI anomaly is only ≈1.1 dB — cannot be bounded "
        "empirically for this season. The documented Provisional "
        "phase-calibration issue affects coherent cross-terms, not the "
        "HHHH/HVHV intensity layers used here ⟦asfknownissues⟧, so the "
        "intensity-only analysis is not exposed to that specific issue; "
        "Provisional calibration is nevertheless described by ASF as "
        "limited-site.",
        "One season, left-censored. A single summer season is analysed; "
        "rice planting and the start of flooding (from 15 May) precede "
        "the first acquisition (23 June), so the opening of the "
        "flooding window is unobserved (left-censored start) and D3 "
        "rests on the two in-window acquisitions per site; early "
        "flooding dynamics before 23 June are unobserved. Winter "
        "replication — a season with no flooded crop — is the natural "
        "control and remains future work.",
        "No field measurements. Reference data are triangulated "
        "published products (Section 2.5), not 2026 ground truth; the "
        "2023 rice map predates the season by three years and fields "
        "rotate, so rice strata are priors; the Cyran calendar is "
        "transferred across governorates and years with ±15-day "
        "tolerance; nothing in the study validates crop condition, "
        "biomass, yield or product accuracy. No rice or crop-type map "
        "covering the Delta for a season after 2023 was available at "
        "revision, and a post hoc rule-based 2026 rice proxy built "
        "from Sentinel-1/2 signatures (NISAR excluded) agreed only "
        "weakly with the 2023 map (AUC 0.69), so no contemporary "
        "relabelling was defensible; D1 was verified insensitive to "
        "alternative thresholds and to simulated rotation and "
        "classification error (Supplementary Table S31).",
        "Confounder resolution. SMAP soil moisture is a 9 km site-date "
        "covariate summarised from few pixel centres per window; "
        "irrigation — the dominant water input — is not observed at "
        "block level; D2 attenuation is therefore a consistency test, "
        "not evidence of mediation, and soil moisture may itself be a "
        "mediator or a fellow radar outcome. SMAP retrieval-quality "
        "flags were not applied, and on NISAR dates the AM-preferred "
        "covariate is realised as afternoon values at three sites "
        "(Section 2.5); the post hoc ladder (Section 4.4) shows the "
        "D2 attenuation is specification-sensitive, and the effective "
        "information for site-date covariates is 9–10 unique "
        "site-dates per site.",
        "Block scale. Confirmatory estimands are stated at the 500 m "
        "block scale. In a post-freeze sensitivity (Supplementary "
        "Table S19), aggregating the panel to 1 km and 2 km blocks — "
        "block medians approximated by medians of constituent 500 m "
        "block medians — changes no association's sign and leaves "
        "magnitudes stable to slightly larger at four of five sites "
        "(S2 slightly weaker; the RVI magnitude grows at every site), "
        "so the 500 m conclusions are not an artefact of that "
        "aggregation choice; exact 250 m block medians are not "
        "computable from the retained products, which store 500 m "
        "block medians only. Post hoc mask sensitivities "
        "(Supplementary Table S30) leave every conclusion unchanged: "
        "cropland-eligibility thresholds of 40% and 60% (frozen: 50%) "
        "move site E1 RVI by ≤0.014 and the pooled D1 contrast by "
        "≤0.02, and 26–33% of panel blocks carry ≥10% built-up or "
        "water in the static 2021 mask, a dilution caveat on "
        "magnitudes.",
        "Site and panel caveats. S1's common mask covers 22.6% of its "
        "window and its panel (318 blocks) is the smallest; five "
        "purposively chosen windows are not a probability sample of the "
        "Delta, and pooled estimates average over these sites. Per-block "
        "correlations rest on 9–10 dates and are individually noisy; "
        "inference leans on the panel structure and ESS reporting. "
        "Spatial dependence compounds this: combined temporal × "
        "spatial effective sample sizes are roughly an order of "
        "magnitude below nominal block-date counts (Section 3.2), and "
        "the pooled RVI prediction interval spans the attainable "
        "scale (Section 4.2), so pooled means describe these five "
        "sites only.",
        "Dual-pol scope. HH/HV intensities support ratio and model-based "
        "analyses only; no polarimetric decomposition (Freeman–Durden, "
        "Cloude–Pottier) is possible or claimed, and the D6 water-cloud "
        "fits are weakly identified (NDVI proxies vegetation water "
        "content; several fits reach parameter bounds), so D6 is "
        "consistency evidence only. NDVI itself saturates in dense "
        "canopies and is soil-background sensitive early in the season.",
    ]),
    ("h1", "6. Conclusions"),
    ("p",
     "Across five Nile Delta sites in the first full summer season of "
     "Provisional NISAR GCOV coverage, L-band HH and HV backscatter agreed with optical "
     "greenness within 500 m blocks (pooled ρ = 0.71 and 0.63), and the "
     "agreement survived removal of the shared seasonal cycle. The "
     "dual-pol radar vegetation index did not behave as a vegetation "
     "index in the rice belt: its association with NDVI ran from −0.66 "
     "in rice-dominant blocks to −0.13 in low-rice blocks and reversed "
     "to +0.68 at the low-rice Menoufia site, where HV was the strongest "
     "channel — the textbook volume-scattering pattern. A pre-specified "
     "decision table supports a substantially water-related reading "
     "of the seasonal signal at the two "
     "highest-rice sites — a combined seasonal-covariate effect, not "
     "soil moisture alone, on the post hoc ladder — but matches no "
     "row pooled, so the mechanism "
     "conclusion is the rice-gradient dependence itself, stated with "
     "site bounds. NISAR HV showed no consistent paired advantage over "
     "Sentinel-1 VH on identical block-dates, and NISAR features added "
     "no consistent out-of-site predictive value for NDVI anomalies "
     "beyond Sentinel-1; the confounders carried the largest predictive "
     "gain. NISAR's early agricultural value in irrigated deltas is "
     "thus a distinct physical observable — sensitive to the water "
     "dynamics that structure these systems — rather than a superior "
     "greenness sensor, and its ratio indices require flooding-aware "
     "interpretation wherever paddy rice dominates the mosaic."),
    ("h1", "Acknowledgements"),
    ("p",
     "This study uses NISAR data provided by NASA and ISRO through the "
     "Alaska Satellite Facility DAAC, Sentinel-1 and Sentinel-2 data "
     "from the Copernicus programme, SMAP data from the NASA National "
     "Snow and Ice Data Center, and ERA5 data from the Copernicus "
     "Climate Change Service. The project originated as Team "
     "Shiblanga's entry in the NASA Space Apps Challenge."),
    ("h1", "Data availability"),
    ("p",
     "All analysis code, the frozen analysis plan (v2.0) with its "
     "amendment log, the derived per-block tables, the results files "
     "behind every number in this article, and the figure and table "
     "generation scripts are available in the project's public "
     "repository: https://github.com/MohamedO6/undula-nisar-nile-delta. "
     "NISAR GCOV products are available from NASA Earthdata (ASF DAAC); "
     "Sentinel-1 RTC and Sentinel-2 products from the Microsoft "
     "Planetary Computer; SMAP SPL3SMP_E from the NSIDC DAAC; the "
     "Africa Rice Map 2023 from Zenodo (https://doi.org/10.5281/"
     "zenodo.13729353); and ESA WorldCover 2021 from the WorldCover "
     "portal."),
]


# ---------------------------------------------------------------------------
# Renderers
# ---------------------------------------------------------------------------

AFFILIATION = ("Communications and Information Engineering Program, Zewail "
               "City of Science and Technology, October Gardens, 6th of "
               "October City, Giza 12578, Egypt")
AUTHOR_EMAIL = "s-mohamed.tamer@zewailcity.edu.eg"


def strip_template(doc):
    body = doc.element.body
    sect = body.find(qn("w:sectPr"))
    for child in list(body):
        if child is not sect:
            body.remove(child)


def build_docx(path):
    doc = docx.Document(str(MANU / "style_reference_geotoknet.docx"))
    strip_template(doc)

    # Title
    p = doc.add_paragraph(style="Normal")
    r = p.add_run(TITLE)
    r.bold = True
    r.font.size = Pt(18)

    # Authors
    p = doc.add_paragraph(style="Normal")
    p.add_run("Mohamed Tamer Mohamed")
    r = p.add_run("1,*")
    r.font.superscript = True
    p.add_run(", [Co-authors to be added]")

    # Affiliation
    p = doc.add_paragraph(style="Normal")
    r = p.add_run("1")
    r.font.superscript = True
    p.add_run(AFFILIATION)

    doc.add_paragraph(style="Normal")
    p = doc.add_paragraph(style="Normal")
    p.add_run("* Corresponding author. E-mail address: "
              f"{AUTHOR_EMAIL} (Mohamed Tamer Mohamed).")
    doc.add_paragraph(style="Normal")

    # ARTICLE INFO / ABSTRACT block
    tbl = doc.add_table(rows=1, cols=2)
    tbl.style = doc.styles["Normal Table"]
    tbl.autofit = False
    c0, c1 = tbl.rows[0].cells
    c0.width = Emu(1651000)
    c1.width = Emu(4080510)
    p = c0.paragraphs[0]
    p.style = doc.styles["Normal"]
    r = p.add_run("A R T I C L E   I N F O")
    r.bold = True
    pk = c0.add_paragraph(style="Normal")
    r = pk.add_run("Keywords:")
    r.bold = True
    for kw in KEYWORDS:
        c0.add_paragraph(style="Normal").add_run(kw)
    p = c1.paragraphs[0]
    p.style = doc.styles["Normal"]
    r = p.add_run("A B S T R A C T")
    r.bold = True
    pa = c1.add_paragraph(style="Normal")
    pa.add_run(ABSTRACT)
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        '<w:tblBorders %s><w:top w:val="single" w:sz="6" w:space="0" '
        'w:color="000000"/><w:left w:val="nil"/><w:bottom w:val="single" '
        'w:sz="6" w:space="0" w:color="000000"/><w:right w:val="nil"/>'
        '<w:insideH w:val="nil"/><w:insideV w:val="nil"/></w:tblBorders>'
        % nsdecls("w")
    )
    tblPr.append(borders)

    eq_no = 0
    first_after_heading = False
    for block in BLOCKS:
        kind = block[0]
        if kind == "h1":
            doc.add_paragraph(block[1], style="Heading 1")
            first_after_heading = True
        elif kind == "h2":
            doc.add_paragraph(block[1], style="Heading 2")
            first_after_heading = True
        elif kind == "p":
            style = "First Paragraph" if first_after_heading else "Body Text"
            add_rich_para(doc, style, block[1])
            first_after_heading = False
        elif kind == "pb":
            style = "First Paragraph" if first_after_heading else "Body Text"
            add_rich_para(doc, style, block[2], bold_prefix=block[1])
            first_after_heading = False
        elif kind == "list":
            for item in block[1]:
                add_rich_para(doc, "List Item", item)
            first_after_heading = False
        elif kind == "eq":
            eq_no += 1
            add_display_equation(doc, block[1], eq_no)
        elif kind == "fig":
            add_figure(doc, MANU / "figures" / block[1], block[2])
            first_after_heading = False
        elif kind == "table":
            add_table_from_csv(doc, MANU / "tables" / block[1], block[2])
            first_after_heading = False
        else:
            raise ValueError(kind)

    # References
    doc.add_paragraph("References", style="Heading 1")
    for key in sorted(CITENUM, key=lambda k: CITENUM[k]):
        p = doc.add_paragraph(style="Bibliography1")
        p.add_run(f"[{CITENUM[key]}]  {REFERENCES[key]}")

    cp = doc.core_properties
    cp.title = TITLE
    cp.author = "Mohamed Tamer Mohamed"
    doc.save(str(path))
    return eq_no


def md_text(text):
    """Render a content string to Markdown (citations + inline math)."""
    def cite_sub(m):
        return cite_str(m.group(1))
    text = CITE_RE.sub(cite_sub, text)
    text = MATH_RE.sub(lambda m: "$" + m.group(1) + "$", text)
    return text


def build_md(path):
    lines = []
    lines.append(f"# {TITLE}")
    lines.append("")
    lines.append("Mohamed Tamer Mohamed<sup>1,*</sup>, [Co-authors to be added]")
    lines.append("")
    lines.append(f"<sup>1</sup>{AFFILIATION}")
    lines.append("")
    lines.append(f"\\* Corresponding author. E-mail address: {AUTHOR_EMAIL} "
                 "(Mohamed Tamer Mohamed).")
    lines.append("")
    lines.append("## Abstract")
    lines.append("")
    lines.append(ABSTRACT)
    lines.append("")
    lines.append("**Keywords:** " + "; ".join(KEYWORDS))
    lines.append("")
    for block in BLOCKS:
        kind = block[0]
        if kind == "h1":
            lines.append(f"## {block[1]}")
        elif kind == "h2":
            lines.append(f"### {block[1]}")
        elif kind == "p":
            lines.append(md_text(block[1]))
        elif kind == "pb":
            lines.append(f"**{block[1]}** " + md_text(block[2]))
        elif kind == "list":
            for item in block[1]:
                lines.append(f"- {md_text(item)}")
        elif kind == "eq":
            lines.append("$$" + block[1] + "$$")
        elif kind == "fig":
            lines.append(f"![{block[2][:40]}...](figures/{block[1]})")
            lines.append("")
            lines.append(md_text(block[2]))
        elif kind == "table":
            lines.append(md_text(block[2]))
            lines.append("")
            with open(MANU / "tables" / block[1], newline="",
                      encoding="utf-8") as f:
                rows = list(csv.reader(f))
            lines.append("| " + " | ".join(rows[0]) + " |")
            lines.append("| " + " | ".join("---" for _ in rows[0]) + " |")
            for row in rows[1:]:
                lines.append("| " + " | ".join(row) + " |")
        lines.append("")
    lines.append("## References")
    lines.append("")
    for key in sorted(CITENUM, key=lambda k: CITENUM[k]):
        lines.append(f"[{CITENUM[key]}]  {REFERENCES[key]}")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


# ---------------------------------------------------------------------------
# Verification
# ---------------------------------------------------------------------------

US_FORMS = ["organize", "organization", "behavior", "utilize", "summarize",
            "characterize", "maximize", "minimize", "labeled", "modeling",
            "fiber", "traveled", "canceled", "center ", "summarized",
            "analyzed", "recognize", "emphasize", "standardize", "generaliz",
            "customize", "prioritize", "digitize", "harmonize", "minimise "]

PROHIBITED = ["no-rice control", "no rice control", "ground-truth",
              "pre-registered", "Freeman–Durden decomposition was",
              "we validate", "validates NISAR", "validation of the NISAR"]


def verify(docx_path, md_path):
    import zipfile

    z = zipfile.ZipFile(docx_path)
    xml = z.read("word/document.xml").decode("utf-8")
    n_omath = xml.count("<m:oMath>") + xml.count("<m:oMath ")
    n_omathpara = xml.count("<m:oMathPara>")
    n_blip = xml.count("<a:blip")
    n_tbl = xml.count("<w:tbl>")
    d = docx.Document(str(docx_path))
    words = 0
    for p in d.paragraphs:
        words += len(p.text.split())
    for t in d.tables:
        for row in t.rows:
            for c in row.cells:
                for p in c.paragraphs:
                    words += len(p.text.split())
    md = md_path.read_text(encoding="utf-8")
    abs_words = len(ABSTRACT.split())
    issues = []
    low = md.lower()
    for form in US_FORMS:
        if form in low:
            issues.append(f"US spelling form present: {form!r}")
    for phrase in PROHIBITED:
        if phrase.lower() in low:
            issues.append(f"Prohibited phrase present: {phrase!r}")
    if "validation" in low:
        # allowed only in the Chapman et al. reference title / negations
        for m in re.finditer(r"[^.]*validation[^.]*\.", low):
            s = m.group(0)
            if "measurement requirements" not in s and "not" not in s \
                    and "never" not in s and "no " not in s:
                issues.append(f"Check 'validation' sentence: {s.strip()[:110]}")
    print(f"m:oMath elements: {n_omath} (oMathPara: {n_omathpara})")
    print(f"embedded figures (a:blip): {n_blip}")
    print(f"tables (w:tbl): {n_tbl} = 1 info block + {n_tbl - 6} others "
          f"(expect 5 data + 11 equation tables + 1 info = 17)")
    print(f"total words (docx, incl. tables): {words}")
    print(f"abstract words: {abs_words}")
    print(f"references cited: {len(CITENUM)}")
    print("issues:", issues if issues else "none")
    return issues


def main():
    order = collect_citations(BLOCKS)
    missing = [k for k in order if k not in REFERENCES]
    if missing:
        raise SystemExit(f"Citation keys missing from REFERENCES: {missing}")
    unused = [k for k in REFERENCES if k not in CITENUM]
    if unused:
        print("Unused references (will be dropped):", unused)
        for k in unused:
            del REFERENCES[k]
    docx_path = MANU / "manuscript.docx"
    md_path = MANU / "manuscript.md"
    neq = build_docx(docx_path)
    build_md(md_path)
    print(f"display equations: {neq}")
    verify(docx_path, md_path)


if __name__ == "__main__":
    main()
