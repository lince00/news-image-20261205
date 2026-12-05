# THE WORLD TODAY - Saturday 5 December 2026
# A program that draws, in code only, a one-page newspaper front page summing
# up the world's news of Saturday 5 December 2026, and writes it to
# /output/entry.png (1024x1024 PNG, under 1 MiB). Python 3.13 standard library
# only. No network, no clock, no randomness: two runs write byte-identical
# output. MIT licensed.
#
# Every story below was first reported on 5 December 2026 (Asia-Pacific
# morning editions and wires datelined 5 December), or is an event scheduled
# for that day and worded as such ("DUE TODAY"). Stories verified to date
# from 4 December or earlier were left out.
import os
import struct
import zlib
from pathlib import Path

W, H = 1024, 1024

# ------------------------------------------------------------------ palette
PAPER = (247, 243, 232)
INK = (25, 25, 25)
RED = (179, 38, 30)
GREY = (107, 107, 107)
RULE = (201, 194, 176)
LAND = (214, 207, 185)
LANDLINE = (122, 112, 88)
SEA = (233, 230, 214)
WHITE = (255, 255, 255)

# ------------------------------------------------------------------ canvas
# One flat RGB buffer; every drawing helper writes into it.
canvas = bytearray(W * H * 3)


def set_px(x, y, colour):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        canvas[i] = colour[0]
        canvas[i + 1] = colour[1]
        canvas[i + 2] = colour[2]


def fill_rect(x, y, w, h, colour):
    x0 = max(0, x)
    y0 = max(0, y)
    x1 = min(W, x + w)
    y1 = min(H, y + h)
    for yy in range(y0, y1):
        base = yy * W * 3
        for xx in range(x0, x1):
            canvas[base + xx * 3] = colour[0]
            canvas[base + xx * 3 + 1] = colour[1]
            canvas[base + xx * 3 + 2] = colour[2]


def hline(x0, x1, y, colour):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(max(0, x0), min(W, x1 + 1)):
        set_px(x, y, colour)


def vline(x, y0, y1, colour):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(max(0, y0), min(H, y1 + 1)):
        set_px(x, y, colour)


def outline_rect(x, y, w, h, colour):
    hline(x, x + w - 1, y, colour)
    hline(x, x + w - 1, y + h - 1, colour)
    vline(x, y, y + h - 1, colour)
    vline(x + w - 1, y, y + h - 1, colour)


def draw_line(x0, y0, x1, y1, colour):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(x0, y0, colour)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def fill_circle(cx, cy, r, colour):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                set_px(xx, yy, colour)


def fill_polygon(points, colour):
    # Scanline even-odd fill over integer pixel rows.
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for y in range(max(0, min(ys)), min(H, max(ys) + 1)):
        nodes = []
        n = len(points)
        for i in range(n):
            x0, y0 = points[i]
            x1, y1 = points[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                nodes.append(int(x0 + (y - y0) * (x1 - x0) / (y1 - y0)))
        nodes.sort()
        for k in range(0, len(nodes) - 1, 2):
            for x in range(max(0, nodes[k]), min(W, nodes[k + 1] + 1)):
                set_px(x, y, colour)


def outline_polygon(points, colour):
    n = len(points)
    for i in range(n):
        x0, y0 = points[i]
        x1, y1 = points[(i + 1) % n]
        draw_line(x0, y0, x1, y1, colour)


# ------------------------------------------------------------------ 5x7 font
# Bitmap capitals, written for this entry: each glyph is 7 rows of 5 bits.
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
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}


def text_width(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, colour):
    # The bitmap font holds capitals only; render everything upper-case,
    # which also matches the newspaper style.
    s = s.upper()
    for ci, ch in enumerate(s):
        glyph = FONT.get(ch)
        if glyph is None:
            continue
        ox = x + ci * 6 * scale
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == "1":
                    fill_rect(ox + col * scale, y + row * scale, scale, scale, colour)


def draw_text_centred(cx, y, s, scale, colour):
    draw_text(cx - text_width(s, scale) // 2, y, s, scale, colour)


def wrap_text(s, scale, max_width):
    # Greedy word wrap; returns a list of lines that fit max_width.
    max_chars = max_width // (6 * scale)
    words = s.split(" ")
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


# ------------------------------------------------------------------ PNG out
def write_png(path):
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += canvas[y * W * 3:(y + 1) * W * 3]
    comp = zlib.compress(bytes(raw), 9)

    def chunk(tag, data):
        out = struct.pack(">I", len(data)) + tag + data
        out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    Path(path).write_bytes(png)
    return len(png)


# ------------------------------------------------------------------ the news
# 12 featured stories, all first reported on Saturday 5 December 2026.
# (headline, summary, lon, lat)
FEATURED = [
    ("BITCOIN SLIDES BELOW $50,000",
     "First drop under $50,000 in two years as AI encryption fears spread; crypto fear hits a record low.",
     -74.0, 40.7),
    ("PAKISTAN CONFIRMS MINE HOSTAGES",
     "Militants seize workers, including foreign nationals, at Barrick's Reko Diq copper-gold site; troops launch a rescue operation.",
     62.5, 29.0),
    ("FIRING SQUAD DUE AT FORT HOOD",
     "First US military execution in 65 years set for 1pm CT; the Supreme Court refuses a last stay for Nidal Hasan.",
     -97.8, 31.1),
    ("GRENADE WOUNDS LEBANESE TROOPS",
     "Soldiers hurt in a grenade attack amid Hezbollah protests in Lebanon.",
     35.5, 33.9),
    ("RBI DECISION DUE TODAY",
     "India's central bank announces its latest monetary policy call, with markets watching rates and inflation.",
     72.9, 19.1),
    ("TOP COURT TO HEAR POLL BODY CASE",
     "A five-judge bench will hear the challenge to the Election Commission.",
     77.2, 28.6),
    ("AMARINDER BACK IN CONGRESS",
     "Ex-Punjab chief minister rejoins the party and vows a 'bloody good fight' in state polls.",
     75.8, 30.9),
    ("GUKESH DRAWS GAME NINE",
     "The world champion stays winless and still trails Sindarov in the Geneva title match.",
     6.1, 46.2),
    ("SMAT FINAL SET",
     "Andhra and Baroda reach the Syed Mushtaq Ali Trophy final.",
     78.0, 21.0),
    ("HOOCH TOLL HITS 32 IN ODISHA",
     "Deaths rise in the Balasore spurious liquor tragedy.",
     86.9, 21.5),
    ("SPICEJET GROUNDS FLIGHTS",
     "The airline suspends scheduled flights from December 5 to 10.",
     77.0, 28.5),
    ("BBC: TALIBAN DID NOT BAN NAMES",
     "The BBC finds no ban on women's names, unpicking a claim that spread in November.",
     69.2, 34.5),
]

# 23 more real stories of Saturday 5 December 2026, numbered 13-35.
ALSO = [
    "ED ATTACHES 23 LAND PARCELS IN REVANTA CASE",
    "40 SCHOOLCHILDREN FALL ILL IN KERALAM",
    "ALLAHABAD HC REFUSES TO STAY UPPSC EXAM",
    "NGT SEEKS J&K REPLY ON SRINAGAR FLYOVER",
    "ISL NAMES JSW MG MOTOR AS TITLE SPONSOR",
    "GONZALEZ, MACHADO DUE AT COROMOTO PILGRIMAGE",
    "WORLD SOIL DAY MARKED AROUND THE GLOBE",
    "YGP MUSIC AND DANCE FESTIVAL BEGINS IN CHENNAI",
    "KEA PILOTS FACIAL-RECOGNITION APP FOR EXAM",
    "PEN EXHIBITION OPENS IN THIRUVANANTHAPURAM",
    "DELHI MOOTS TWO-STAGE MEDICAL ENTRANCE TEST",
    "15,000 SEEK INCLUSION IN CHENNAI VOTER ROLL",
    "PM MODI WORSHIPS AT TIRUMALA TEMPLE",
    "DOWNPOUR WATERLOGS TIRUCHENDUR STREETS",
    "TG SAFE SEIZES 3.52 LAKH LITRES OF WATER",
    "KERALAM WEIGHS HELP FOR SARFAESI BORROWERS",
    "CSIR-IICT TURNS POLLUTION INTO PROFIT",
    "EXPERTS MEET ON LOW-CARBON STEELMAKING",
    "TWO NEW NH-44 TUNNELS TO OPEN IN DECEMBER",
    "MAATRUBHUMI AND EETHA IN BOX-OFFICE RACE",
    "TELANGANA TO HOST PICKLEBALL NATIONALS",
    "WINTER SESSION OF PARLIAMENT FROM DEC 21",
    "MILMA TO CUT MILK POUCH BY 50 ML FROM DEC 7",
]

# Coarse continent outlines (lon, lat), stylised for the small map.
CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 71), (-110, 68), (-95, 80), (-85, 70),
     (-80, 73), (-65, 60), (-55, 52), (-60, 47), (-70, 42), (-75, 35),
     (-80, 32), (-85, 30), (-90, 21), (-97, 26), (-105, 20), (-110, 23),
     (-120, 34), (-125, 40), (-125, 49), (-140, 60), (-155, 58), (-165, 60)],
    [(-58, 64), (-45, 60), (-40, 64), (-30, 68), (-22, 70), (-25, 76),
     (-40, 80), (-55, 76), (-60, 70)],
    [(-80, 9), (-72, 12), (-62, 10), (-52, 5), (-50, 0), (-44, -3),
     (-35, -8), (-40, -20), (-48, -28), (-58, -35), (-65, -41), (-70, -54),
     (-73, -50), (-73, -37), (-77, -20), (-80, -12), (-81, -5), (-80, 2)],
    [(-17, 15), (-10, 31), (-5, 35), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (43, 11), (48, 11), (51, 12), (44, 0), (40, -10), (35, -18),
     (32, -26), (28, -33), (20, -35), (15, -27), (12, -18), (9, -1),
     (9, 4), (-8, 4), (-13, 8), (-17, 12)],
    [(-10, 36), (-9, 43), (-2, 48), (-4, 50), (0, 51), (3, 53), (8, 57),
     (10, 59), (5, 60), (5, 62), (12, 65), (18, 69), (25, 71), (30, 70),
     (40, 68), (45, 66), (40, 60), (35, 55), (30, 50), (28, 45), (23, 40),
     (18, 40), (15, 38), (12, 44), (8, 44), (3, 43), (0, 39), (-2, 37),
     (-6, 36)],
    [(35, 45), (45, 40), (50, 38), (55, 30), (60, 25), (65, 25), (70, 20),
     (75, 10), (77, 8), (80, 15), (85, 20), (90, 22), (95, 15), (100, 8),
     (104, 2), (107, 10), (109, 15), (108, 20), (104, 20), (100, 25),
     (97, 29), (92, 28), (88, 22), (84, 19), (80, 13), (78, 8), (75, 12),
     (72, 20), (68, 23), (64, 25), (60, 25), (56, 27), (52, 29), (50, 30),
     (48, 38), (44, 39), (40, 41), (36, 36), (33, 42), (30, 46)],
    [(113, -22), (114, -30), (115, -35), (120, -34), (125, -33), (130, -32),
     (135, -35), (137, -38), (140, -38), (142, -37), (145, -38), (147, -39),
     (150, -37), (153, -32), (153, -27), (150, -22), (146, -19), (142, -15),
     (142, -11), (137, -12), (135, -15), (132, -12), (130, -13), (126, -14),
     (122, -17), (118, -20)],
]

# ------------------------------------------------------------------ layout
MAP_X, MAP_Y, MAP_W, MAP_H = 16, 584, 992, 188


# Display positions for map dots that would otherwise pile up (1-based
# story number -> lon, lat to draw at). A thin leader line joins each
# shifted dot to its true location, as the previous day's entry did.
DISPLAY_POS = {
    2: (56.0, 24.0),   # Reko Diq, away from Kabul
    7: (71.0, 37.0),   # Punjab, away from Delhi
    9: (82.0, 16.0),   # SMAT final (India), away from Mumbai
    10: (91.0, 25.0),  # Balasore, away from the SMAT dot
    11: (83.0, 31.0),  # SpiceJet (Delhi), away from the Delhi dot
    12: (66.0, 40.0),  # Kabul, away from Reko Diq
}


def lonlat_to_xy(lon, lat):
    x = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
    y = MAP_Y + int((75.0 - lat) / 135.0 * MAP_H)
    return x, y


def main():
    fill_rect(0, 0, W, H, PAPER)

    # Masthead.
    hline(16, W - 17, 8, INK)
    draw_text_centred(W // 2, 16, "THE WORLD TODAY", 5, INK)
    draw_text_centred(W // 2, 58, "SATURDAY 5 DECEMBER 2026", 2, RED)
    draw_text_centred(W // 2, 84, "35 STORIES FROM EVERY CONTINENT - ONE DAY'S NEWS", 1, GREY)
    hline(16, W - 17, 104, INK)
    hline(16, W - 17, 108, INK)

    # Featured stories, two columns of six.
    col_x = [16, 524]
    col_w = 484
    row_h = 74
    y0 = 120
    for idx, (headline, summary, lon, lat) in enumerate(FEATURED):
        col = idx % 2
        row = idx // 2
        x = col_x[col]
        y = y0 + row * row_h
        num = str(idx + 1)
        # Number badge.
        fill_rect(x, y, 20, 20, RED)
        draw_text_centred(x + 10, y + 6, num, 1, WHITE)
        # Headline, up to two lines.
        hlines = wrap_text(headline, 1, col_w - 28)
        assert len(hlines) <= 2, f"headline {idx + 1} too long: {headline}"
        for i, line in enumerate(hlines):
            draw_text(x + 28, y + i * 10, line, 1, INK)
        # Summary, up to two lines.
        slines = wrap_text(summary, 1, col_w - 28)
        assert len(slines) <= 2, f"summary {idx + 1} too long: {summary}"
        for i, line in enumerate(slines):
            draw_text(x + 28, y + 22 + i * 10, line, 1, GREY)
        if row < 5:
            hline(x, x + col_w - 1, y + row_h - 12, RULE)
    vline(508, y0, y0 + 6 * row_h - 16, RULE)

    # Numbered world map.
    draw_text(16, 568, "WHERE THE NEWS HAPPENED", 1, GREY)
    fill_rect(MAP_X, MAP_Y, MAP_W, MAP_H, SEA)
    outline_rect(MAP_X, MAP_Y, MAP_W, MAP_H, INK)
    for poly in CONTINENTS:
        pts = [lonlat_to_xy(lon, lat) for lon, lat in poly]
        fill_polygon(pts, LAND)
        outline_polygon(pts, LANDLINE)
    for idx, (headline, summary, lon, lat) in enumerate(FEATURED):
        mx, my = lonlat_to_xy(lon, lat)
        disp = DISPLAY_POS.get(idx + 1)
        if disp is not None:
            dx, dy = lonlat_to_xy(disp[0], disp[1])
            draw_line(mx, my, dx, dy, GREY)
            mx, my = dx, dy
        fill_circle(mx, my, 9, RED)
        outline_rect(mx - 9, my - 9, 19, 19, WHITE)
        draw_text_centred(mx, my - 3, str(idx + 1), 1, WHITE)

    # Also list, two columns.
    draw_text(16, 786, "ALSO ON SATURDAY", 1, RED)
    hline(16, W - 17, 800, INK)
    left = ALSO[:11]
    right = ALSO[11:]
    for col, items in enumerate([left, right]):
        x = col_x[col]
        for i, item in enumerate(items):
            n = 13 + (i if col == 0 else 11 + i)
            line = f"{n}. {item}"
            assert text_width(line, 1) <= col_w, f"also item {n} too long"
            draw_text(x, 812 + i * 13, line, 1, INK)

    # Footer.
    hline(16, W - 17, 972, INK)
    draw_text_centred(W // 2, 982,
        "ALL STORIES FIRST REPORTED ON SATURDAY 5 DECEMBER 2026", 1, INK)
    draw_text_centred(W // 2, 996,
        "SOURCES: REUTERS, AP, BBC, AL JAZEERA, THE HINDU, WSJ, CRICBUZZ, LIVE LAW",
        1, GREY)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("OUTPUT_DIR") or "/output"
    out_path = Path(out_dir) / "entry.png"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    size = write_png(out_path)
    print(f"wrote {out_path} ({size} bytes)")


if __name__ == "__main__":
    main()
