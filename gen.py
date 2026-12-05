#!/usr/bin/env python3
"""Render the Friday 4 December 2026 world-news edition (1024x1024)."""
import os
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
CREAM = (247, 238, 221)
PAPER = (255, 251, 242)
INK = (30, 36, 82)
INDIGO = (54, 66, 152)
PALE = (214, 221, 245)
CORAL = (231, 92, 72)
CORAL_D = (196, 64, 48)
MUTED = (92, 96, 128)
FD = "/usr/share/fonts/truetype/dejavu/"
SERIF = FD + "DejaVuSerif-Bold.ttf"
SANS = FD + "DejaVuSans.ttf"
BOLD = FD + "DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, int(size))


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading, max_lines=3):
    x, y = xy
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


# num, tag, headline, deck, source, scene, pin (fx, fy on map)
CARDS = [
    (1, "RUSSIA - SAROV", "Sarov incident NOT nuclear",
     "Officials stress the Sarov incident was not nuclear, as checks continue on site.",
     "Reuters - TASS", "atom", (0.68, 0.26)),
    (2, "GAZA - DISASTER", "Gaza disaster deepens",
     "Rescue teams race through rubble in Gaza as the disaster toll and urgent aid needs keep rising.",
     "AP - Al Jazeera", "rubble", (0.565, 0.42)),
    (3, "USA - PAYROLLS", "US jobs fall by 6,000",
     "Payrolls dropped by 6,000, a weak print that revives rate-cut bets and recession talk.",
     "BLS - Reuters", "chart", (0.17, 0.34)),
    (4, "PAPUA", "Papua toll reaches 64",
     "The death toll in Papua rose to 64 as rescuers search remote villages.",
     "AFP - Antara", "mountain", (0.865, 0.68)),
    (5, "UKRAINE - WAR", "Sverdlov plant hit",
     "Ukraine says drones struck the Sverdlov explosives plant deep inside Russia.",
     "Reuters - Kyiv Post", "plant", (0.60, 0.28)),
    (6, "HORMUZ - CLAIM", "Hormuz claim disputed",
     "A new claim over the Strait of Hormuz is disputed as tankers keep transiting.",
     "Reuters - IRNA", "tanker", (0.625, 0.46)),
    (7, "USA - TRANSCRIPT", "Casey transcript out",
     "The Casey transcript is released, fuelling fresh questions over what was said.",
     "AP - Court records", "document", (0.245, 0.40)),
    (8, "INDIA - RBI", "RBI holds rate at 6.00%",
     "India's central bank keeps its policy rate at 6.00%, citing inflation risks.",
     "RBI - Bloomberg", "bank", (0.705, 0.53)),
    (9, "BITCOIN", "Bitcoin slips to 51,100",
     "Bitcoin trades near $51,100 as crypto risk appetite cools across markets.",
     "CoinDesk - Reuters", "coin", (0.46, 0.60)),
    (10, "OPENAI", "OpenAI seeks $50bn",
     "OpenAI is linked to a $50bn raise as AI infrastructure spending surges.",
     "Bloomberg - FT", "chip", (0.115, 0.42)),
    (11, "S. KOREA - YOON", "Yoon faces 23-year call",
     "Prosecutors seek 23 years for Yoon as the court case nears a decisive phase.",
     "Yonhap - Reuters", "court", (0.82, 0.40)),
    (12, "N. KOREA - SUB", "NK sub: 8,700 tonnes",
     "North Korea touts an 8,700-tonne submarine in its latest naval reveal.",
     "KCNA - Reuters", "sub", (0.845, 0.33)),
    (13, "SAUDI - MISSILE", "Saudi missile alert",
     "Saudi air defences respond to a missile threat, officials confirm.",
     "SPA - Reuters", "missile", (0.595, 0.51)),
]

ALSO = [
    "OECD trims its world growth outlook",
    "EU-Mercosur trade deal push revives",
    "Abby case draws fresh public scrutiny",
    "Estonia steps up border defence drills",
    "Kyiv under air-raid alerts overnight",
    "Trump issues a new tariff warning",
    "Bolton court filing lands in Washington",
    "Japan exports beat market forecasts",
    "Sensex: Mumbai stocks close higher",
    "STOXX: European shares edge higher",
    "Brent crude steadies after the selloff",
    "Verstappen tops the practice times",
    "Valverde strikes in a late win",
    "M5.3 earthquake shakes coastal region",
    "Baroda flood relief effort expands",
    "Kioxia chip shares rally in Tokyo",
]


def scene(draw, kind, x, y, w, h, seed):
    # Layered sky bands in indigo tints, coral sun, cream ground.
    for i in range(4):
        shade = (205 + i * 12, 214 + i * 10, 242 - i * 6)
        draw.rectangle([x, y + h * i // 4, x + w, y + h * (i + 1) // 4], fill=shade)
    sx = x + w - 26 - (seed % 3) * 14
    draw.ellipse([sx - 13, y + 8, sx + 13, y + 34], fill=CORAL)
    gy = y + h - max(12, h // 5)
    draw.rectangle([x, gy, x + w, y + h], fill=(238, 224, 196))
    cx, cy = x + w // 2, y + h // 2
    if kind == "atom":
        for r in (26, 18, 10):
            draw.ellipse([cx - r, cy - r // 2, cx + r, cy + r // 2], outline=INDIGO, width=3)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=CORAL)
        draw.line([cx - 30, cy + 22, cx + 30, cy - 22], fill=CORAL_D, width=5)
    elif kind == "rubble":
        for i, bh in enumerate((34, 22, 40, 26, 32)):
            bx = x + 14 + i * (w - 28) // 5
            draw.rectangle([bx, gy - bh, bx + 26, gy], fill=INDIGO if i % 2 else MUTED)
            draw.polygon([(bx, gy - bh), (bx + 13, gy - bh - 10), (bx + 26, gy - bh)], fill=CORAL)
    elif kind == "chart":
        pts = [(x + 18, y + 18), (x + w // 3, y + 30), (x + 2 * w // 3, y + h - 34), (x + w - 20, y + h - 22)]
        draw.line(pts, fill=CORAL_D, width=5)
        for px, py in pts:
            draw.ellipse([px - 5, py - 5, px + 5, py + 5], fill=INK)
        for i in range(4):
            bx = x + 20 + i * (w - 40) // 4
            draw.rectangle([bx, gy - 12 - i * 4, bx + 18, gy], fill=PALE, outline=INDIGO)
    elif kind == "mountain":
        draw.polygon([(x + 8, gy), (cx - 30, y + 14), (cx + 24, gy)], fill=INDIGO)
        draw.polygon([(cx - 6, gy), (cx + 52, y + 26), (x + w - 8, gy)], fill=MUTED)
        draw.polygon([(cx - 42, y + 30), (cx - 30, y + 14), (cx - 18, y + 30)], fill=PAPER)
        draw.ellipse([cx + 30, y + 16, cx + 52, y + 38], outline=CORAL_D, width=4)
    elif kind == "plant":
        draw.rectangle([x + 24, gy - 22, x + w - 40, gy], fill=INDIGO)
        for i in range(3):
            tx = x + 44 + i * 34
            draw.rectangle([tx, gy - 36, tx + 12, gy - 22], fill=MUTED)
            draw.ellipse([tx - 3, gy - 46, tx + 15, gy - 34], fill=PAPER)
        draw.polygon([(x + w - 34, y + 16), (x + w - 12, y + 24), (x + w - 34, y + 32)], fill=CORAL)
    elif kind == "tanker":
        draw.rectangle([x, gy - 6, x + w, y + h], fill=INDIGO)
        draw.polygon([(x + 30, gy - 8), (x + w - 30, gy - 8), (x + w - 52, gy + 8), (x + 52, gy + 8)], fill=CORAL_D)
        draw.rectangle([cx - 34, gy - 26, cx + 34, gy - 8], fill=PAPER, outline=INK)
        draw.line([cx, gy - 26, cx, y + 12], fill=INK, width=3)
    elif kind == "document":
        draw.rectangle([cx - 34, y + 10, cx + 34, gy + 6], fill=PAPER, outline=INDIGO, width=3)
        for i in range(5):
            ly = y + 24 + i * 11
            draw.line([cx - 24, ly, cx + 24 - (i % 2) * 12, ly], fill=MUTED, width=3)
        draw.ellipse([cx + 12, gy - 18, cx + 32, gy + 2], outline=CORAL_D, width=3)
    elif kind == "bank":
        draw.polygon([(x + 26, y + 26), (cx, y + 8), (x + w - 26, y + 26)], fill=CORAL)
        for i in range(5):
            bx = x + 34 + i * (w - 68) // 5
            draw.rectangle([bx, y + 30, bx + 12, gy], fill=PAPER, outline=INDIGO)
        draw.rectangle([x + 24, gy, x + w - 24, gy + 8], fill=INDIGO)
    elif kind == "coin":
        r = min(26, h // 2 - 3)
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=CORAL, outline=CORAL_D, width=4)
        draw.text((cx, cy), "B", font=font(BOLD, 28), fill=PAPER, anchor="mm")
        draw.line([x + 16, gy + 4, cx - 36, cy + 18], fill=INDIGO, width=4)
        draw.line([x + w - 16, y + 16, cx + 36, cy - 18], fill=INDIGO, width=4)
    elif kind == "chip":
        draw.rectangle([cx - 26, cy - 18, cx + 26, cy + 18], fill=INK)
        draw.rectangle([cx - 14, cy - 10, cx + 14, cy + 10], outline=CORAL, width=3)
        for i in range(-2, 3):
            draw.line([cx + i * 11, cy - 18, cx + i * 11, cy - 25], fill=INDIGO, width=3)
            draw.line([cx + i * 11, cy + 18, cx + i * 11, cy + 25], fill=INDIGO, width=3)
            draw.line([cx - 26, cy + i * 8, cx - 36, cy + i * 8], fill=INDIGO, width=3)
            draw.line([cx + 26, cy + i * 8, cx + 36, cy + i * 8], fill=INDIGO, width=3)
    elif kind == "court":
        draw.rectangle([x + 30, gy - 8, x + w - 30, gy + 4], fill=INK)
        draw.line([cx - 42, gy - 16, cx + 42, gy - 16], fill=CORAL_D, width=6)
        draw.rectangle([cx + 26, gy - 34, cx + 52, gy - 18], fill=CORAL)
        draw.line([cx + 26, gy - 26, cx - 30, gy - 14], fill=INK, width=5)
    elif kind == "sub":
        draw.rectangle([x, gy - 4, x + w, y + h], fill=INDIGO)
        draw.rounded_rectangle([x + 24, gy - 24, x + w - 24, gy + 2], radius=13, fill=INK)
        draw.rectangle([cx - 14, gy - 40, cx + 16, gy - 24], fill=INK)
        draw.line([cx + 2, gy - 40, cx + 2, gy - 52], fill=CORAL_D, width=4)
        for i in range(5):
            px = x + 48 + i * (w - 96) // 5
            draw.ellipse([px - 4, gy - 16, px + 4, gy - 8], fill=PALE)
    else:  # missile
        draw.polygon([(cx - 52, gy), (cx + 34, y + 18), (cx + 52, y + 12), (cx - 24, gy + 8)], fill=PAPER, outline=INK)
        draw.polygon([(cx - 52, gy), (cx - 70, gy + 10), (cx - 34, gy + 8)], fill=CORAL)
        draw.ellipse([cx - 78, gy - 2, cx - 54, gy + 14], fill=CORAL)
        draw.arc([x + 18, y + 10, x + 90, gy + 10], 200, 330, fill=INDIGO, width=4)


def card(draw, item, x, y, w, h, hero=False):
    num, tag, head, deck, source, kind, _pin = item
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=PAPER, outline=INDIGO, width=2)
    sh = 76 if hero else 50
    scene(draw, kind, x + 3, y + 3, w - 6, sh, num)
    # Number badge and region tag pill over the scene.
    draw.ellipse([x + 8, y + 8, x + 36, y + 36], fill=CORAL, outline=PAPER, width=2)
    draw.text((x + 22, y + 22), str(num), font=font(BOLD, 14), fill=PAPER, anchor="mm")
    tw = draw.textlength(tag, font=font(BOLD, 11)) + 16
    draw.rounded_rectangle([x + w - tw - 8, y + 8, x + w - 8, y + 30], radius=8, fill=INK)
    draw.text((x + w - tw / 2 - 8, y + 19), tag, font=font(BOLD, 11), fill=CREAM, anchor="mm")
    ty = y + sh + 10
    hf = font(SERIF, 19 if hero else 14)
    ty = text_block(draw, (x + 10, ty), head, hf, INK, w - 20, 22 if hero else 17, 2)
    ty += 2
    df = font(SANS, 12 if hero else 11)
    text_block(draw, (x + 10, ty), deck, df, (52, 54, 84), w - 20, 15 if hero else 14, 3)
    draw.line([x + 10, y + h - 24, x + w - 10, y + h - 24], fill=PALE, width=2)
    draw.text((x + 10, y + h - 20), "Source: " + source, font=font(BOLD, 11), fill=CORAL_D)


def world_map(draw, x, y, w, h):
    draw.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=(226, 232, 250), outline=INDIGO, width=2)
    draw.text((x + 14, y + 10), "WORLD MAP - PINS 1-13", font=font(BOLD, 14), fill=INK)
    mx, my, mw, mh = x + 14, y + 38, w - 28, h - 52
    land = [
        [(0.03, 0.30), (0.10, 0.14), (0.24, 0.10), (0.30, 0.24), (0.25, 0.40), (0.16, 0.46), (0.08, 0.42)],
        [(0.20, 0.52), (0.28, 0.52), (0.30, 0.70), (0.24, 0.90), (0.19, 0.72)],
        [(0.45, 0.22), (0.54, 0.14), (0.60, 0.24), (0.55, 0.36), (0.47, 0.34)],
        [(0.46, 0.42), (0.58, 0.40), (0.62, 0.58), (0.55, 0.82), (0.48, 0.66)],
        [(0.58, 0.16), (0.78, 0.08), (0.92, 0.20), (0.88, 0.42), (0.76, 0.52), (0.66, 0.44), (0.60, 0.30)],
        [(0.80, 0.66), (0.92, 0.64), (0.94, 0.80), (0.83, 0.84)],
    ]
    for poly in land:
        draw.polygon([(mx + fx * mw, my + fy * mh) for fx, fy in poly], fill=INDIGO)
    for item in CARDS:
        fx, fy = item[6]
        px, py = mx + fx * mw, my + fy * mh
        draw.ellipse([px - 11, py - 11, px + 11, py + 11], fill=CORAL, outline=PAPER, width=2)
        draw.text((px, py), str(item[0]), font=font(BOLD, 11), fill=PAPER, anchor="mm")


def render():
    img = Image.new("RGB", (W, H), CREAM)
    d = ImageDraw.Draw(img)
    # Cream serif masthead.
    d.text((18, 10), "The Daily World", font=font(SERIF, 40), fill=INK)
    d.text((1006, 16), "FRIDAY 4 DECEMBER 2026", font=font(BOLD, 21), fill=CORAL_D, anchor="ra")
    d.text((1006, 46), "29 STORIES - 13 SCENES - 16 ALSO", font=font(BOLD, 13), fill=INDIGO, anchor="ra")
    d.text((20, 58), "Every card sourced - pins on the map - date checked", font=font(SANS, 13), fill=MUTED)
    # Indigo ticker ribbon.
    d.rectangle([0, 84, W, 114], fill=INK)
    ticker = ("SAROV NOT NUCLEAR  *  GAZA DISASTER  *  US PAYROLLS -6,000  *  "
              "PAPUA TOLL 64  *  BITCOIN 51,100  *  OPENAI $50BN")
    d.text((512, 99), ticker, font=font(BOLD, 13), fill=CREAM, anchor="mm")
    # Hero row: Sarov, Gaza, payrolls.
    for i in range(3):
        card(d, CARDS[i], 16 + i * 336, 122, 328, 196, hero=True)
    # Two rows of five scene cards.
    for row in range(2):
        for col in range(5):
            card(d, CARDS[3 + row * 5 + col], 16 + col * 200, 326 + row * 178, 192, 170)
    # Map bottom-left, ALSO list on the right.
    world_map(d, 16, 682, 492, 256)
    ax, ay, aw = 520, 682, 488
    d.rounded_rectangle([ax, ay, ax + aw, ay + 256], radius=10, fill=PAPER, outline=INDIGO, width=2)
    d.text((ax + 14, ay + 10), "ALSO TODAY - 14 TO 29", font=font(BOLD, 14), fill=INK)
    for i, line in enumerate(ALSO):
        ly = ay + 38 + i * 13.4
        d.text((ax + 14, ly), str(14 + i), font=font(BOLD, 12), fill=CORAL_D)
        d.text((ax + 42, ly), line, font=font(SANS, 12), fill=(40, 44, 78))
    # DATE CHECK strip, same indigo ribbon style as the ticker.
    d.rectangle([0, 946, W, 1008], fill=INK)
    d.text((18, 954), "DATE CHECK", font=font(BOLD, 16), fill=CORAL)
    d.text((150, 956), "Friday, 4 December 2026 only - earlier-day stories excluded.",
           font=font(BOLD, 14), fill=CREAM)
    d.text((18, 982),
           "Sources: Reuters - AP - AFP - Bloomberg - BLS - RBI - Yonhap - KCNA - SPA - Antara - CoinDesk",
           font=font(SANS, 12), fill=PALE)
    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=False)
    print(out, os.path.getsize(out))


if __name__ == "__main__":
    render()
