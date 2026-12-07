"""Turn flight-search results (JSON) into a shareable A4 PDF ("answer first" layout).

Usage:
    python make_report.py results.json Flight-Prices.pdf

Page 1: title, trip rules as chips, one summary card per route (its best
option), then a table of all options. Page 2: tips, promo codes, and what the
prices include. See example.json for the input shape. Text may use <b> and <i>.
Needs reportlab:  pip install "reportlab>=4,<6"
"""
import json
import re
import sys

try:
    from reportlab.lib import colors
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.lib.units import mm
    from reportlab.pdfbase.pdfmetrics import stringWidth
    from reportlab.pdfgen import canvas as rl_canvas
    from reportlab.platypus import (Flowable, KeepTogether, PageBreak, Paragraph,
                                    SimpleDocTemplate, Spacer, Table, TableStyle)
except ImportError:
    sys.exit("reportlab is missing. Install it with:  pip install \"reportlab>=4,<6\"")

NAVY = colors.HexColor("#1F3A5F")
INK = colors.HexColor("#1C2430")
GREY = colors.HexColor("#6B7480")
RULE = colors.HexColor("#E3E8EF")
GROUP = colors.HexColor("#9AA6B5")
CHIP_BG = colors.HexColor("#EEF2F7")
CHIP_FG = colors.HexColor("#33415A")
BEST_BG = colors.HexColor("#FFF6DD")

PAGE_W, PAGE_H = A4
MARGIN = 16 * mm
CONTENT_W = PAGE_W - 2 * MARGIN - 12  # the page frame keeps 6 pt padding on each side


def style(name, parent=None, **kw):
    if parent is not None:
        return ParagraphStyle(name, parent=parent, **kw)
    base = dict(fontName="Helvetica", fontSize=9.5, leading=12.5, textColor=INK)
    base.update(kw)
    return ParagraphStyle(name, **base)


TITLE = style("title", fontName="Helvetica-Bold", fontSize=21, leading=25, textColor=NAVY)
META = style("meta", fontSize=8.5, leading=11, textColor=GREY, alignment=2)
H2 = style("h2", fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=NAVY, spaceBefore=12, spaceAfter=5)
BODY = style("body")
CARD_ROUTE = style("croute", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=GREY)
CARD_PRICE = style("cprice", fontName="Helvetica-Bold", fontSize=20, leading=23, textColor=NAVY)
CARD_LINE = style("cline", fontSize=9, leading=11.5)
CARD_SMALL = style("csmall", fontSize=8, leading=10.5, textColor=GREY)
TH = style("th", fontName="Helvetica-Bold", fontSize=8, leading=10, textColor=GREY)
TD = style("td", fontSize=8.5, leading=10.5)
TDB = style("tdb", parent=TD, fontName="Helvetica-Bold")
TDR = style("tdr", parent=TD, alignment=2)
TDRB = style("tdrb", parent=TDB, alignment=2)
BUL = style("bul", leftIndent=10, bulletIndent=0, spaceAfter=4)
CODE = style("code", fontName="Courier-Bold", fontSize=10, leading=12.5)


def esc(text):
    """Escape bare & and < for reportlab's mini-markup, keeping <b>/<i>/<u>/<br/>."""
    text = re.sub(r"&(?!(\w+|#\d+);)", "&amp;", str(text))
    return re.sub(r"<(?!/?(b|i|u|br/?)>)", "&lt;", text)


def esc_plain(text):
    """Escape everything: for text read off web pages (route, airline, dates, flights, site, price)."""
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def P(text, st=BODY):
    return Paragraph(esc(text), st)


def T(text, st=BODY):
    """A paragraph of scraped text: no markup allowed."""
    return Paragraph(esc_plain(text), st)


class Chips(Flowable):
    """A wrapping row of rounded tags, e.g. the trip rules."""

    def __init__(self, labels, size=8.5, pad_x=7, height=15, gap=5):
        super().__init__()
        self.labels, self.size, self.pad_x, self.h, self.gap = labels, size, pad_x, height, gap

    def _layout(self, avail):
        lines, line, x = [], [], 0
        for lab in self.labels:
            w = stringWidth(lab, "Helvetica", self.size) + 2 * self.pad_x
            if line and x + w > avail:
                lines.append(line)
                line, x = [], 0
            line.append((lab, x, w))
            x += w + self.gap
        if line:
            lines.append(line)
        return lines

    def wrap(self, avail_w, avail_h):
        self._lines = self._layout(avail_w)
        self.width = avail_w
        self.height = len(self._lines) * (self.h + self.gap)
        return self.width, self.height

    def draw(self):
        c = self.canv
        for row, line in enumerate(self._lines):
            y = self.height - (row + 1) * (self.h + self.gap) + self.gap
            for lab, x, w in line:
                c.setFillColor(CHIP_BG)
                c.roundRect(x, y, w, self.h, self.h / 2, stroke=0, fill=1)
                c.setFillColor(CHIP_FG)
                c.setFont("Helvetica", self.size)
                c.drawString(x + self.pad_x, y + (self.h - self.size) / 2 + 1.5, lab)


def best_option(route):
    opts = route.get("options", [])
    return next((o for o in opts if o.get("best")), opts[0] if opts else {})


def card(route, width):
    o = best_option(route)
    rows = [
        [T(route.get("route", "").upper(), CARD_ROUTE)],
        [T(o.get("price", "-"), CARD_PRICE)],
        [T(" · ".join(x for x in (o.get("airline", ""), o.get("dates", "")) if x), CARD_LINE)],
        [T(" · ".join(x for x in (o.get("flights", ""), o.get("site", "")) if x), CARD_SMALL)],
    ]
    for extra in (o.get("price_note"), route.get("note")):
        if extra:
            rows.append([P(extra, CARD_SMALL)])
    t = Table(rows, colWidths=[width])
    t.setStyle(TableStyle([
        ("BOX", (0, 0), (-1, -1), 1.2, NAVY),
        ("ROUNDEDCORNERS", [6, 6, 6, 6]),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 10),
        ("TOPPADDING", (0, 0), (-1, -1), 1.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 1.5),
        ("TOPPADDING", (0, 0), (-1, 0), 8), ("BOTTOMPADDING", (0, -1), (-1, -1), 8),
    ]))
    return t


def card_grid(routes):
    gap = 8
    w = (CONTENT_W - gap) / 2
    cards = [card(r, w) for r in routes]
    if len(cards) % 2:
        cards.append("")
    rows = [cards[i:i + 2] for i in range(0, len(cards), 2)]
    t = Table(rows, colWidths=[w + gap / 2, w + gap / 2])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("RIGHTPADDING", (0, 0), (0, -1), gap / 2), ("LEFTPADDING", (1, 0), (1, -1), gap / 2),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), gap),
    ]))
    return t


def options_table(routes):
    # A text tag, not a symbol font: phone PDF viewers often lack ZapfDingbats and show a box.
    star = '<font name="Helvetica-Bold" size="6.5" color="#A86F00">BEST</font>  '
    data = [[P("Route", TH), P("Airline &amp; dates", TH), P("Flights (out / back)", TH), P("Site", TH), P("Price", style("thr", parent=TH, alignment=2))]]
    st = [
        ("LINEBELOW", (0, 0), (-1, 0), 1, NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5),
        ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]
    for route in routes:
        first = len(data)
        for k, o in enumerate(route.get("options", [])):
            best = bool(o.get("best"))
            label = " · ".join(x for x in (o.get("airline", ""), o.get("dates", "")) if x)
            data.append([
                T(route.get("route", "") if k == 0 else "", TDB),
                Paragraph((star if best else "") + esc_plain(label), TDB if best else TD),
                T(o.get("flights", ""), TD),
                T(o.get("site", ""), TD),
                T(o.get("price", ""), TDRB if best else TDR),
            ])
            row = len(data) - 1
            st.append(("LINEBELOW", (0, row), (-1, row), 0.5, RULE))
            if best:
                st.append(("BACKGROUND", (1, row), (-1, row), BEST_BG))
        if first > 1:
            st.append(("LINEABOVE", (0, first), (-1, first), 0.8, GROUP))
    t = Table(data, colWidths=[22 * mm, 60 * mm, 46 * mm, 24 * mm, CONTENT_W - 152 * mm], repeatRows=1)
    t.setStyle(TableStyle(st))
    return t


def header(title, meta_lines):
    t = Table([[P(title, TITLE), P("<br/>".join(esc(m) for m in meta_lines), META)]],
              colWidths=[CONTENT_W * 0.66, CONTENT_W * 0.34])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
        ("LINEBELOW", (0, 0), (-1, 0), 2.5, NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def make_canvas(footer_text):
    class NumberedCanvas(rl_canvas.Canvas):
        """Adds a footer with 'page / total' after the whole document is laid out."""

        def __init__(self, *a, **kw):
            super().__init__(*a, **kw)
            self._pages = []

        def showPage(self):
            self._pages.append(dict(self.__dict__))
            self._startPage()

        def save(self):
            total = len(self._pages)
            for state in self._pages:
                self.__dict__.update(state)
                self.setStrokeColor(RULE)
                self.setLineWidth(0.6)
                self.line(MARGIN + 6, 12 * mm, PAGE_W - MARGIN - 6, 12 * mm)
                self.setFont("Helvetica", 7.5)
                self.setFillColor(GREY)
                self.drawString(MARGIN + 6, 8.5 * mm, footer_text)
                self.drawRightString(PAGE_W - MARGIN - 6, 8.5 * mm, f"{self._pageNumber} / {total}")
                super().showPage()
            super().save()

    return NumberedCanvas


def build(data, out):
    routes = data.get("routes", [])
    story = [header(data.get("title", "Flight prices"), data.get("meta", [])), Spacer(1, 9)]
    if data.get("rules"):
        story += [Chips(data["rules"]), Spacer(1, 4)]
    if routes:
        story += [card_grid(routes), P(data.get("table_title", "All options"), H2), options_table(routes)]
    for note in data.get("notes", []):
        story += [Spacer(1, 5), P(note, CARD_SMALL)]

    tips, promos, includes = data.get("tips"), data.get("promos"), data.get("includes")
    if tips or promos or includes:
        story += [PageBreak(), header(data.get("page2_title", "Tips &amp; promo codes"),
                                      [data.get("promo_disclaimer", "Codes not tested at checkout")]), Spacer(1, 6)]
        if tips:
            story += [P("Tips", H2)] + [Paragraph(esc(t), BUL, bulletText="•") for t in tips]
        if promos:
            rows = [[P(p.get("code", ""), CODE), P(p.get("text", ""), BODY)] for p in promos]
            t = Table(rows, colWidths=[40 * mm, CONTENT_W - 40 * mm])
            t.setStyle(TableStyle([
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LINEBELOW", (0, 0), (-1, -2), 0.5, RULE),
                ("LEFTPADDING", (0, 0), (-1, -1), 0),
                ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ]))
            story += [KeepTogether([P(data.get("promos_title", "Promo codes you could use"), H2), t])]
        if includes:
            story += [P("What the prices include", H2)] + [Paragraph(esc(t), BUL, bulletText="•") for t in includes]

    doc = SimpleDocTemplate(out, pagesize=A4, leftMargin=MARGIN, rightMargin=MARGIN,
                            topMargin=14 * mm, bottomMargin=18 * mm,
                            title=re.sub("<[^>]+>", "", data.get("title", "Flight prices")), author="")
    doc.build(story, canvasmaker=make_canvas(data.get("footer", "Prices change often. Confirm on the site before booking.")))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        payload = json.load(f)
    build(payload, sys.argv[2])
    print(sys.argv[2])
