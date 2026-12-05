#!/usr/bin/env python3
"""news-image-20261204: a dense newspaper front page summing up the world news
of Friday, 4 December 2026. Pure Python standard library only.

Draws a 1024x1024 PNG with an embedded 5x7 bitmap font (written here from
scratch) and a hand-rolled PNG encoder (zlib + struct). No network, no clock,
no randomness: the output is fully deterministic.
"""

import os
import struct
import zlib

# --------------------------------------------------------------------------
# Canvas
# --------------------------------------------------------------------------

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (18, 18, 18)
RED = (178, 28, 28)
NAVY = (28, 48, 80)
GREY = (110, 108, 100)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)
GOLD = (146, 104, 20)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits, '#' = on, '.' = off.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "*": ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "@": ("01110", "10001", "10111", "10101", "10110", "10000", "01110"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "[": ("01110", "01000", "01000", "01000", "01000", "01000", "01110"),
    "]": ("01110", "00010", "00010", "00010", "00010", "00010", "01110"),
    ">": ("10000", "01000", "00100", "00010", "00100", "01000", "10000"),
    "<": ("00001", "00010", "00100", "01000", "00100", "00010", "00001"),
    "|": ("00100", "00100", "00100", "00100", "00100", "00100", "00100"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
}


def text_width(text, scale):
    """Pixel width of text at the given scale (6 units per char)."""
    return len(text) * 6 * scale - scale


def wrap(text, max_chars):
    """Greedy word wrap into lines of at most max_chars characters."""
    words = text.split(" ")
    lines = []
    cur = ""
    for word in words:
        if not cur:
            cur = word
        elif len(cur) + 1 + len(word) <= max_chars:
            cur += " " + word
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * (W * H))

    def put(self, x, y, color):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i] = color[0]
            self.px[i + 1] = color[1]
            self.px[i + 2] = color[2]

    def rect(self, x, y, w, h, color):
        for yy in range(y, y + h):
            if 0 <= yy < H:
                base = (yy * W + max(x, 0)) * 3
                for xx in range(max(x, 0), min(x + w, W)):
                    i = base + (xx - max(x, 0)) * 3
                    self.px[i] = color[0]
                    self.px[i + 1] = color[1]
                    self.px[i + 2] = color[2]

    def hline(self, x, y, w, color, thick=1):
        self.rect(x, y, w, thick, color)

    def vline(self, x, y, h, color, thick=1):
        self.rect(x, y, thick, h, color)

    def circle(self, cx, cy, r, color):
        for a in range(360):
            import math
            x = int(cx + r * math.cos(math.radians(a)))
            y = int(cy + r * math.sin(math.radians(a)))
            self.put(x, y, color)

    def draw_glyph(self, x, y, ch, scale, color):
        glyph = FONT.get(ch.upper(), FONT[" "])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    self.rect(x + col * scale, y + row * scale, scale, scale, color)

    def text(self, x, y, s, scale=1, color=INK, bold=False):
        """Draw one line; returns the y just below the text."""
        cx = x
        for ch in s:
            self.draw_glyph(cx, y, ch, scale, color)
            if bold:
                self.draw_glyph(cx + 1, y, ch, scale, color)
            cx += 6 * scale
        return y + 7 * scale + 2

    def para(self, x, y, s, scale, color, width, max_lines=None, bold=False,
             leading=None):
        """Word-wrapped paragraph; returns y just below it."""
        if leading is None:
            leading = 7 * scale + 2
        max_chars = max(1, width // (6 * scale))
        lines = wrap(s, max_chars)
        if max_lines is not None:
            lines = lines[:max_lines]
        for line in lines:
            self.text(x, y, line, scale, color, bold=bold)
            y += leading
        return y

    def centered(self, y, s, scale, color=INK, bold=False):
        w = text_width(s, scale)
        x = (W - w) // 2
        self.text(x, y, s, scale, color, bold=bold)
        return y + 7 * scale + 2


# --------------------------------------------------------------------------
# The news of Friday, 4 December 2026 — every story real, first reported
# that day, with its source outlet. Researched from AP, Reuters, NYT, BBC,
# WSJ, Semafor, Nikkei, The Information, Sky Sports, XTB, AmeriCorps.
# --------------------------------------------------------------------------

LEAD_HEADLINE = "BLAST AT RUSSIA'S NUCLEAR ARMS CENTRE KILLS FIVE"
LEAD_DECK = ("Fire erupts at the Federal Nuclear Centre in Sarov, one of "
             "Russia's most sensitive weapons research sites. Officials say "
             "radiation levels are normal and there is no threat to the public.")
LEAD_SOURCE = "AP / REUTERS"

# (headline, deck, source) — decks are one or two short lines.
WORLD = [
    ("THREE MORE TANKERS HIT MINES IN STRAIT OF HORMUZ",
     "Iran's Guards say tankers struck mines overnight.",
     "MIDDLE EAST EYE / CBS"),
    ("HOUTHI STRIKE KILLS SYRIA'S NAVY CHIEF",
     "Missile hit a base in Saudi Arabia, killing four.",
     "AP"),
    ("SAUDI ARMY INTERCEPTS MISSILE AIMED AT RIYADH",
     "Air defences downed a missile aimed at Riyadh.",
     "AP"),
    ("INTERNATIONAL FORCE COULD ENTER GAZA IN A MONTH",
     "A stabilisation force could deploy within weeks.",
     "AP"),
    ("EISENKOT: NEW ISRAELI GOVERNMENT COMING NEXT WEEK",
     "He will present a coalition without Netanyahu.",
     "AP"),
    ("RUSSIA SUMMONED OVER 'FAKE' MACRON-BURNHAM CALL",
     "London and Paris reject the purported transcript.",
     "REUTERS"),
    ("DRONE HITS KYIV BALLET AS DANCERS REHEARSE",
     "A drone struck during a ballet rehearsal.",
     "NYT"),
    ("EU RELEASES EUR 1.8BN MORE FOR UKRAINE DEFENCE",
     "Funding to back air defence and priority needs.",
     "OPEN CHRONICLE"),
    ("CONGO REBEL VIOLENCE RAGES ON DESPITE PEACE CLAIMS",
     "Fighting continues in eastern Congo.",
     "AP"),
    ("PAPUA UNREST DEATH TOLL RISES TO 62",
     "Thousands displaced after riots in Papua.",
     "AP"),
    ("NEPAL DECLARES AUGUST FLOOD MISSING DEAD",
     "Missing flood victims formally declared dead.",
     "AP"),
    ("KIM JONG UN WRAPS UP FIRST STATE VISIT TO CHINA",
     "Kim travelled by armoured train, 1-3 December.",
     "REUTERS"),
    ("PHILIPPINE VP TESTIFIES AT IMPEACHMENT TRIAL",
     "Sara Duterte faces charges over wealth.",
     "AP"),
    ("HEZBOLLAH BACKERS BLOCK BEIRUT ROADS",
     "Tensions rise in Lebanon over a weapons case.",
     "AP"),
    ("IRAN COURTS NEIGHBOURS AS US BLOCKADE BITES",
     "Tehran hosts a summit seeking sanctions relief.",
     "AP"),
    ("POVERTY IN FRANCE HITS 20-YEAR HIGH",
     "About 5.6m live in poverty in France.",
     "AP"),
]

MARKETS_TECH = [
    ("US ECONOMY SHED 6,000 JOBS IN NOVEMBER",
     "Far below the 90,000 expected; jobless rate 4.0%.",
     "REUTERS / BLS"),
    ("NVIDIA DELAYS 10-Q FILING; SHARES PLUNGE 8%",
     "Late filing wipes more than $250bn off its value.",
     "SEMAFOR / XTB"),
    ("BITCOIN BREAKS BELOW $50,000",
     "Crypto tumbles on quantum fears; lowest since 2024.",
     "ONETURN / XTB"),
    ("OPENAI REVENUE STALLS NEAR $50BN",
     "Flat since September, about 20% below Q4 target.",
     "WSJ"),
    ("WALL STREET SINKS: S&P -1.5%, NASDAQ -2.6%",
     "A tech rout ends the week sharply lower.",
     "INVESTINGLIVE"),
    ("TSMC TO INVEST ANOTHER $100BN IN THE US",
     "On top of $265bn already planned, in Phoenix.",
     "REUTERS"),
    ("EU HITS CHINA TYRES AND PAPER WITH DUTIES",
     "Tariffs of about 24% on tyres and thermal paper.",
     "REUTERS"),
    ("GOLD UP, OIL DOWN AS FEAR SPREADS",
     "Gold $3,807 (+1%); Brent $91.73 as crude falls.",
     "XTB"),
    ("KOSPI TUMBLES 5% AS CHIP FEARS SPREAD",
     "South Korea's chip-heavy index leads Asia lower.",
     "XTB"),
    ("SENATORS GRILL NVIDIA CHIEF HUANG",
     "Bipartisan rebuke over China intelligence ties.",
     "REUTERS"),
    ("TRUMP DEFENDS NVIDIA CHIEF HUANG",
     "President backs the chip boss amid the storm.",
     "OPEN CHRONICLE"),
    ("YOUTUBE MAY OPEN AD SALES TO OUTSIDERS",
     "Talks with Yahoo and Trade Desk; growth slows to 9%.",
     "THE INFORMATION"),
    ("DAIICHI LIFE TO DEPLOY ANTHROPIC'S MYTHOS",
     "Japanese insurer to use AI for cyber defence.",
     "NIKKEI"),
    ("NRG ENERGY DISCLOSES DATA BREACH",
     "Hackers took customer names, addresses, birth dates.",
     "REUTERS"),
    ("TIKTOK PULLS MIGRATION CONTENT AT SENEGAL'S REQUEST",
     "Removes posts promoting deadly boat crossings.",
     "REUTERS"),
    ("NASDAQ PAYS $8M TO SETTLE SEC CHARGES",
     "Exchange operator settles charges over microcap IPOs.",
     "STOCKHOUSE"),
]

SPORT_LIFE = [
    ("CHIEFS HOLD OFF RAMS 17-10",
     "Mahomes throws for 315 yards despite two picks.",
     "AP"),
    ("BAVUMA BACK TO LEAD SOUTH AFRICA v ENGLAND",
     "Captain returns for this month's home Test series.",
     "REUTERS"),
    ("MK DONS AND BRADFORD REACH FA CUP THIRD ROUND",
     "MK Dons beat Wycombe; Bradford see off Wimborne.",
     "BBC"),
    ("PSG MAKE IT TEN WINS IN A ROW",
     "Champions keep rolling; Olise fires Bayern top.",
     "SKY SPORTS"),
    ("RONALDO CLOSES IN ON 1,000 GOALS",
     "Al Nassr edge Al Qadsiah; just 12 to go.",
     "SKY SPORTS"),
    ("TRUMP BEATS O'SULLIVAN TO REACH UK SEMIS",
     "Judd Trump wins 6-4 at the York Barbican.",
     "BBC"),
    ("KLAY THOMPSON PASSES RAY ALLEN",
     "Heat guard third on NBA all-time three-point list.",
     "MORNING BRIEF"),
    ("AIKMAN TO LEAVE ESPN AFTER SUPER BOWL",
     "Hall of Famer ends his Monday Night Football run.",
     "MORNING BRIEF"),
    ("WORLD'S LARGEST WILDLIFE CROSSING OPENS NEAR LA",
     "The crossing over the 101 freeway opens to animals.",
     "ONETURN"),
    ("STORM KILLS THREE IN SOUTHERN CALIFORNIA",
     "Mud, rescues and a closed border crossing.",
     "AP"),
    ("31% OF AMERICANS VOLUNTEERED IN 2025",
     "A 24-year high for volunteering, AmeriCorps says.",
     "THE CONVERSATION"),
    ("FORT HOOD SHOOTER TO FACE FIRING SQUAD",
     "Execution set for Saturday in Texas.",
     "ONETURN"),
    ("EPILEPSY DRUG GIVES PATIENTS MORE SEIZURE-FREE DAYS",
     "Bexicaserin adds 4.4 seizure-free days a month.",
     "REUTERS"),
    ("CANADIAN PILOT DROPS LEAFLETS OVER HAVANA",
     "Plane calls for free elections in Cuba.",
     "AP"),
    ("EL SALVADOR BOOMS - BUT MANY ARE LEFT BEHIND",
     "Growth follows the war on gangs; poverty persists.",
     "AP"),
    ("CUBANS SCAVENGE SUNKEN CARGO SHIP",
     "The wreck of the Halima is a windfall amid crisis.",
     "AP"),
]

# (UTC time, label) for the day's timeline strip.
TIMELINE = [
    ("03:17", "ASIA STOCKS SLIDE"),
    ("08:30", "US JOBS: -6,000"),
    ("12:50", "EU DUTIES ON CHINA"),
    ("14:30", "YOUTUBE AD TALKS"),
    ("15:01", "KIM ENDS CHINA TRIP"),
    ("17:38", "KANATA LNG BID"),
    ("20:05", "TSMC +$100BN IN US"),
    ("21:40", "NRG BREACH"),
]

# One-line briefs for the bottom band — all first reported 4 December 2026.
IN_BRIEF = [
    ("ITALY HIT BY NATIONWIDE STRIKE", "OPEN CHRONICLE"),
    ("MEXICO'S TECH EXPORTS SURGE", "SEMAFOR"),
    ("UN: HUMANS MUST CONTROL ALL NUCLEAR WEAPONS", "AP"),
    ("OSCE MINISTERIAL ENDS AMID DIVISIONS", "OPEN CHRONICLE"),
    ("ETHIOPIA APPROVES SHIFT TO PRESIDENTIAL SYSTEM", "ONETURN"),
    ("US LEGAL SECTOR JOBS HIT RECORD HIGH", "REUTERS"),
    ("SWARA BABY IPO GETS BIDS FOR ONLY 66% OF SHARES", "REUTERS"),
    ("TIGER WOODS STRUGGLES ON RETURN AT HERO EVENT", "SKY SPORTS"),
    ("PRETORIUS AND STUBBS BLOW BANGLADESH AWAY", "SKY SPORTS"),
    ("WESTVIEW WINS TENNESSEE 3A TITLE 43-13", "TENNESSEAN"),
    ("KANATA PLANS NATIONAL-INTEREST LNG BID IN CANADA", "REUTERS"),
    ("INDIGENOUS REMAINS RETURN HOME AFTER 134 YEARS", "AP"),
]

TICKER = ("S&P 500 -1.5%   |   NASDAQ -2.6%   |   DOW -0.8%   |   NVIDIA -7.8%   "
          "|   BITCOIN -8.2% $48,435   |   GOLD +1.0% $3,807   |   BRENT $91.73")

FOOTER = ("SOURCES: AP, REUTERS, NYT, BBC, WSJ, SEMAFOR, NIKKEI, THE INFORMATION, "
          "SKY SPORTS, XTB, AMERICORPS. ALL EVENTS FIRST REPORTED FRIDAY 4 DECEMBER 2026.")


# --------------------------------------------------------------------------
# Layout
# --------------------------------------------------------------------------

def section_header(pg, x, y, w, label):
    pg.rect(x, y, w, 16, INK)
    pg.text(x + 6, y + 4, label, 1, WHITE, bold=True)
    return y + 20


def story_block(pg, x, y, w, headline, deck, source, deck_lines=1):
    y = pg.para(x, y, headline, 1, INK, w, max_lines=2, bold=True, leading=8)
    y = pg.para(x, y, deck, 1, (60, 58, 52), w, max_lines=deck_lines, leading=8)
    pg.text(x, y, source, 1, RED, bold=False)
    return y + 9


def draw_globe(pg, x, y, w, h):
    """Stylised globe in a navy panel for the lead art box."""
    pg.rect(x, y, w, h, NAVY)
    cx, cy = x + w // 2, y + h // 2 - 6
    r = 52
    pg.circle(cx, cy, r, WHITE)
    pg.circle(cx, cy, r - 1, WHITE)
    # meridians and parallels
    for k in range(-2, 3):
        off = k * 20
        pg.vline(cx + off, cy - r + 8, 2 * r - 16, (120, 140, 180), 1)
    pg.hline(cx - r + 4, cy - 26, 2 * r - 8, (120, 140, 180), 1)
    pg.hline(cx - r + 4, cy, 2 * r - 8, (120, 140, 180), 1)
    pg.hline(cx - r + 4, cy + 26, 2 * r - 8, (120, 140, 180), 1)
    # red marker star over Sarov / Europe
    mx, my = cx + 18, cy - 22
    pg.rect(mx - 8, my - 2, 16, 4, RED)
    pg.rect(mx - 2, my - 8, 4, 16, RED)
    pg.text(x + 8, y + h - 16, "SAROV, RUSSIA - THE FEDERAL NUCLEAR CENTRE", 1, WHITE)
    pg.text(x + 8, y + h - 8, "FIVE KILLED IN FIRE AT WEAPONS RESEARCH SITE", 1, (200, 200, 200))


def build_page():
    pg = Page()
    # --- masthead ---
    pg.hline(0, 0, W, INK, 6)
    pg.centered(14, "THE WORLD TODAY", 5, INK, bold=True)
    pg.hline(24, 62, W - 48, INK, 2)
    pg.centered(70, "FRIDAY, 4 DECEMBER 2026", 2, RED, bold=True)
    pg.centered(96, "ONE DAY - ONE PAGE - EVERY STORY FIRST REPORTED TODAY",
                1, GREY)
    pg.hline(24, 116, W - 48, INK, 2)

    # --- lead story ---
    lx, lw = 24, 640
    y = 128
    pg.text(lx, y, "LEAD STORY - SAROV, RUSSIA", 1, RED, bold=True)
    y += 12
    y = pg.para(lx, y, LEAD_HEADLINE, 2, INK, lw, max_lines=2, bold=True,
                leading=17)
    y += 2
    y = pg.para(lx, y, LEAD_DECK, 1, (60, 58, 52), lw, max_lines=3, leading=9)
    pg.text(lx, y, LEAD_SOURCE, 1, RED)
    # lead art box on the right
    draw_globe(pg, 688, 128, 312, 132)

    # --- timeline strip ---
    ty = 272
    pg.hline(24, ty, W - 48, INK, 2)
    pg.text(24, ty + 6, "THE DAY IN UTC", 1, INK, bold=True)
    pg.text(24, ty + 15, "FROM THE FIRST MARKETS TO THE LAST WIRE", 1, GREY)
    slot = (W - 48) // 8
    for i, (t, label) in enumerate(TIMELINE):
        sx = 24 + i * slot
        pg.vline(sx, ty + 28, 34, GREY, 1)
        pg.text(sx + 4, ty + 30, t, 1, RED, bold=True)
        pg.para(sx + 4, ty + 40, label, 1, INK, slot - 6, max_lines=2,
                leading=8)
    pg.hline(24, ty + 66, W - 48, INK, 2)

    # --- markets ticker ---
    pg.rect(24, 348, W - 48, 18, LIGHT)
    pg.text(30, 353, "MARKETS", 1, RED, bold=True)
    pg.text(30 + text_width("MARKETS ", 1) + 8, 353, TICKER, 1, INK)

    # --- three columns ---
    col_y = 378
    col_w = 312
    cols = [
        (24, "WORLD", WORLD),
        (356, "MARKETS & TECH", MARKETS_TECH),
        (688, "SPORT & LIFE", SPORT_LIFE),
    ]
    for cx, label, stories in cols:
        y = section_header(pg, cx, col_y, col_w, label)
        for headline, deck, source in stories:
            y = story_block(pg, cx, y, col_w, headline, deck, source)
            pg.hline(cx, y - 4, col_w, LIGHT, 1)

    # --- in-brief band across the bottom ---
    by = 872
    pg.rect(24, by, W - 48, 16, INK)
    pg.text(30, by + 4, "IN BRIEF - MORE FROM THE DAY", 1, WHITE, bold=True)
    by += 20
    for i, (headline, source) in enumerate(IN_BRIEF):
        bx = 24 if i < 6 else 524
        brow = by + (i % 6) * 19
        pg.text(bx, brow, "- " + headline, 1, INK, bold=True)
        pg.text(bx + text_width("- " + headline + " ", 1), brow, source, 1,
                RED)

    # --- footer ---
    pg.hline(24, 1012, W - 48, INK, 2)
    pg.para(24, 1016, FOOTER, 1, GREY, W - 48, max_lines=1, leading=8)
    return pg


# --------------------------------------------------------------------------
# PNG encoder (RGB, no filtering, zlib level 9)
# --------------------------------------------------------------------------

def chunk(ctype, data):
    out = struct.pack(">I", len(data)) + ctype + data
    out += struct.pack(">I", zlib.crc32(ctype + data) & 0xFFFFFFFF)
    return out


def encode_png(pg):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += pg.px[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    pg = build_page()
    data = encode_png(pg)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as f:
        f.write(data)
    print("wrote %d bytes, %dx%d" % (len(data), W, H))


if __name__ == "__main__":
    main()
