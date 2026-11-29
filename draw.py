#!/usr/bin/env python3
"""Draw the 29 November 2026 world-news front page (1024x1024 PNG).

Editorial front page for make.fun news-image-20261129. Every story and
figure was verified against reporting from 29 Nov 2026 (Guardian, BBC,
Al Jazeera, CBS, France 24, via the One Turn day page and wire reports).
Drawn programmatically with PIL so every word is crisp and legible.
Deterministic: same input, same bytes (no timestamps, no randomness).
"""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (247, 243, 232)      # #F7F3E8
INK = (23, 33, 43)           # #17212B
NAVY = (24, 54, 74)          # #18364A
CREAM = (247, 243, 232)
ACCENT = (164, 73, 53)       # #A44935 lead red
TEAL = (40, 108, 101)        # #286C65 health
GREY = (83, 97, 107)         # #53616B
RULE = (180, 172, 150)
SKY = (214, 226, 232)
SEA = (24, 54, 74)
SAND = (226, 205, 160)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Word-wrap text to a pixel width; returns list of lines."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_tanker(d, x, y, w, h):
    """Oil tanker with a smoke plume and a naval mine in the water."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # sun
    d.ellipse([x + w - 52, y + 12, x + w - 14, y + 50], fill=(240, 200, 90))
    # sea
    d.rectangle([x, y + int(h * 0.62), x + w, y + h], fill=SEA)
    # waves
    for i, wx in enumerate(range(x + 8, x + w - 10, 34)):
        d.arc([wx, y + int(h * 0.66) + (i % 2) * 8, wx + 26,
               y + int(h * 0.66) + 14 + (i % 2) * 8],
              200, 340, fill=(140, 170, 190), width=3)
    # hull
    hy = y + int(h * 0.52)
    d.polygon([(x + 12, hy), (x + w - 12, hy), (x + w - 34, hy + 34),
               (x + 34, hy + 34)], fill=(90, 40, 30))
    d.rectangle([x + 12, hy, x + w - 12, hy + 6], fill=ACCENT)
    # deck containers
    cx, cy = x + 30, hy - 26
    for cw, col in [(34, (200, 120, 60)), (30, (70, 110, 90)), (34, (180, 60, 50))]:
        d.rectangle([cx, cy, cx + cw, hy - 4], fill=col, outline=INK, width=1)
        cx += cw + 6
    # funnel + smoke plume
    fx = x + w - 78
    d.rectangle([fx, hy - 44, fx + 26, hy - 4], fill=(40, 40, 40))
    d.rectangle([fx, hy - 44, fx + 26, hy - 36], fill=(220, 220, 220))
    for i, (sx, sy, sr) in enumerate([(fx + 8, hy - 62, 9), (fx + 16, hy - 82, 12),
                                      (fx + 6, hy - 104, 15), (fx + 18, hy - 126, 12)]):
        d.ellipse([sx, sy, sx + sr * 2, sy + sr * 2], fill=(120, 120, 120))
    # naval mine in the water
    mx, my = x + w - 58, y + int(h * 0.78)
    for ang in range(0, 360, 45):
        import math
        dx = math.cos(math.radians(ang)) * 14
        dy = math.sin(math.radians(ang)) * 14
        d.line([mx, my, mx + dx, my + dy], fill=(20, 20, 20), width=3)
    d.ellipse([mx - 11, my - 11, mx + 11, my + 11], fill=(20, 20, 20))


def draw_ballot(d, x, y, w, h):
    """Ballot box with a ballot sliding in; Spanish red-yellow-red accent."""
    d.rectangle([x, y, x + w, y + h], fill=(238, 232, 214))
    # flag stripes on the wall behind
    d.rectangle([x, y, x + w, y + 12], fill=(170, 30, 30))
    d.rectangle([x, y + 12, x + w, y + 22], fill=(240, 200, 60))
    d.rectangle([x, y + 22, x + w, y + 32], fill=(170, 30, 30))
    # ballot paper sliding into the slot, clearly above the box
    d.polygon([(x + w // 2 - 36, y + 38), (x + w // 2 + 28, y + 34),
               (x + w // 2 + 40, y + 66), (x + w // 2 - 24, y + 70)],
              fill=(255, 255, 255), outline=INK)
    d.line([x + w // 2 - 24, y + 48, x + w // 2 + 20, y + 45], fill=INK, width=3)
    d.line([x + w // 2 - 14, y + 56, x + w // 2 - 4, y + 63], fill=ACCENT, width=4)
    d.line([x + w // 2 - 4, y + 63, x + w // 2 + 12, y + 42], fill=ACCENT, width=4)
    # box
    bx, by, bw, bh = x + 34, y + h - 44, w - 68, 40
    d.rectangle([bx, by, bx + bw, by + bh], fill=NAVY)
    d.rectangle([bx, by, bx + bw, by + 6], fill=(170, 30, 30))
    d.rectangle([bx + bw // 2 - 26, by - 3, bx + bw // 2 + 26, by + 3], fill=INK)
    d.text((bx + bw // 2, by + bh // 2 + 4), "VOTA", font=font(SANS_B, 18),
           fill=CREAM, anchor="mm")


def draw_drone(d, x, y, w, h):
    """Quadcopter drone in the sky with an olive sprig (talks offer)."""
    d.rectangle([x, y, x + w, y + h], fill=SKY)
    # clouds
    for cx, cy, cr in [(x + 30, y + 22, 16), (x + 52, y + 16, 20),
                       (x + w - 60, y + 30, 18), (x + w - 38, y + 22, 14)]:
        d.ellipse([cx, cy, cx + cr * 2, cy + cr], fill=(255, 255, 255))
    # drone body
    cx, cy = x + w // 2, y + h // 2 - 6
    d.ellipse([cx - 26, cy - 14, cx + 26, cy + 14], fill=INK)
    d.ellipse([cx - 12, cy - 6, cx + 12, cy + 6], fill=ACCENT)
    for dx, dy in [(-52, -30), (52, -30), (-52, 30), (52, 30)]:
        d.line([cx, cy, cx + dx, cy + dy], fill=INK, width=5)
        d.ellipse([cx + dx - 22, cy + dy - 5, cx + dx + 22, cy + dy + 5],
                  outline=INK, width=3)
    # camera eye
    d.ellipse([cx - 5, cy + 8, cx + 5, cy + 16], fill=(200, 220, 230))
    # olive sprig bottom-left
    ox, oy = x + 18, y + h - 26
    d.line([ox, oy, ox + 66, oy - 12], fill=TEAL, width=4)
    for i in range(4):
        lx = ox + 10 + i * 15
        ly = oy - 4 - i * 3
        d.ellipse([lx, ly - 8, lx + 16, ly + 2], fill=TEAL)
    d.text((x + w - 12, y + h - 14), "1,246 downed", font=font(SANS_B, 18),
           fill=INK, anchor="rb")


def draw_troops(d, x, y, w, h):
    """Soldiers on the march in the desert, green flag, dashed arrow."""
    d.rectangle([x, y, x + w, y + h], fill=SAND)
    d.ellipse([x + w - 56, y + 10, x + w - 18, y + 48], fill=(240, 200, 90))
    # dunes
    d.polygon([(x, y + h), (x, y + h - 26), (x + w // 2, y + h - 44),
               (x + w, y + h - 20), (x + w, y + h)], fill=(210, 180, 130))
    # flag
    fx = x + w - 44
    d.line([fx, y + 22, fx, y + 78], fill=INK, width=4)
    d.polygon([(fx, y + 22), (fx + 34, y + 30), (fx, y + 40)], fill=(0, 110, 60))
    # soldiers
    for i, sx in enumerate([x + 26, x + 78, x + 130]):
        sy = y + h - 66
        d.ellipse([sx + 8, sy - 26, sx + 30, sy - 4], fill=INK)  # helmet
        d.polygon([(sx, sy), (sx + 38, sy), (sx + 32, sy + 44),
                   (sx + 6, sy + 44)], fill=INK)  # body
        d.line([sx + 10, sy + 44, sx + 4, sy + 62], fill=INK, width=5)
        d.line([sx + 28, sy + 44, sx + 34, sy + 62], fill=INK, width=5)
        d.line([sx + 38, sy + 8, sx + 58, sy + 2], fill=INK, width=4)  # rifle
    # dashed arrow
    ax, ay = x + 190, y + 34
    for i in range(6):
        d.line([ax + i * 16, ay, ax + i * 16 + 9, ay], fill=ACCENT, width=4)
    d.polygon([(ax + 100, ay - 8), (ax + 100, ay + 8), (ax + 116, ay)],
              fill=ACCENT)


def draw_syringe(d, x, y, w, h):
    """Syringe and vial on a teal clinical panel."""
    d.rectangle([x, y, x + w, y + h], fill=(214, 232, 226))
    # medical cross badge
    d.ellipse([x + w - 46, y + 12, x + w - 10, y + 48], fill=TEAL)
    d.rectangle([x + w - 34, y + 20, x + w - 22, y + 40], fill=CREAM)
    d.rectangle([x + w - 40, y + 26, x + w - 16, y + 34], fill=CREAM)
    # vial
    vx, vy = x + 22, y + h - 64
    d.rectangle([vx, vy, vx + 34, vy + 44], fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([vx + 6, vy - 8, vx + 28, vy], fill=TEAL)
    d.rectangle([vx + 4, vy + 14, vx + 30, vy + 30], fill=(120, 180, 200))
    # syringe, diagonal
    import math
    ang = math.radians(-38)
    cx, cy = x + w // 2 + 8, y + h // 2 + 6
    # barrel
    bx, by = cx - 52, cy - 14
    d.rectangle([bx, by, bx + 78, by + 28], fill=(255, 255, 255), outline=INK, width=2)
    d.rectangle([bx + 8, by + 4, bx + 40, by + 24], fill=(120, 180, 200))
    for i in range(4):
        d.line([bx + 50 + i * 7, by + 4, bx + 50 + i * 7, by + 12], fill=INK, width=2)
    # needle
    d.line([bx + 78, by + 14, bx + 112, by + 14], fill=INK, width=3)
    # plunger
    d.line([bx, by + 14, bx - 22, by + 14], fill=INK, width=4)
    d.line([bx - 22, by + 2, bx - 22, by + 26], fill=INK, width=4)
    # small drops
    for dx, dy in [(bx + 118, by + 14), (bx + 130, by + 8)]:
        d.ellipse([dx, dy, dx + 6, dy + 8], fill=(120, 180, 200))


def draw_court(d, x, y, w, h):
    """Courthouse facade: pediment, columns, steps."""
    d.rectangle([x, y, x + w, y + h], fill=(232, 228, 214))
    # pediment
    d.polygon([(x + 14, y + 34), (x + w - 14, y + 34), (x + w // 2, y + 8)],
              fill=NAVY)
    d.ellipse([x + w // 2 - 8, y + 18, x + w // 2 + 8, y + 34], fill=CREAM)
    # columns
    for i in range(4):
        cx = x + 22 + i * ((w - 44) // 3)
        d.rectangle([cx - 7, y + 40, cx + 7, y + h - 34], fill=(250, 248, 240),
                    outline=GREY, width=1)
        d.rectangle([cx - 11, y + 36, cx + 11, y + 42], fill=(250, 248, 240),
                    outline=GREY, width=1)
    # entablature + steps
    d.rectangle([x + 12, y + h - 34, x + w - 12, y + h - 26], fill=NAVY)
    d.rectangle([x + 20, y + h - 24, x + w - 20, y + h - 18], fill=GREY)
    d.rectangle([x + 28, y + h - 16, x + w - 28, y + h - 10], fill=GREY)
    # scales of justice, small, on the pediment line
    d.text((x + w // 2, y + h - 46), "⚖", font=font(SANS, 22), fill=NAVY,
           anchor="mm")


def panel(d, x, y, w, h, label, label_color, headline, sub, pic_fn,
          pic_side="top", pic_h=118, head_size=30, sub_size=20):
    """One story panel: picture + location label + headline + sub-line."""
    d.rectangle([x, y, x + w, y + h], outline=RULE, width=2)
    if pic_side == "top":
        pic_fn(d, x + 2, y + 2, w - 4, pic_h)
        tx, ty, tw = x + 14, y + pic_h + 12, w - 28
    else:  # left
        pic_fn(d, x + 2, y + 2, 168, h - 4)
        tx, ty, tw = x + 184, y + 12, w - 198
    # location label, shrunk until it fits the text width
    ls = 19
    while ls > 13 and d.textlength(label, font=font(SANS_B, ls)) > tw:
        ls -= 1
    d.text((tx, ty), label, font=font(SANS_B, ls), fill=label_color)
    ty += 26
    hf = font(SERIF, head_size)
    for line in wrap(d, headline, hf, tw):
        d.text((tx, ty), line, font=hf, fill=INK)
        ty += head_size + 4
    ty += 4
    sf = font(SANS, sub_size)
    for line in wrap(d, sub, sf, tw):
        d.text((tx, ty), line, font=sf, fill=GREY)
        ty += sub_size + 5


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ----
    mf = font(SERIF, 60)
    d.text((W // 2, 52), "THE WORLD DAILY", font=mf, fill=INK, anchor="mm")
    d.line([24, 88, 1000, 88], fill=INK, width=3)
    d.line([24, 93, 1000, 93], fill=INK, width=1)

    # ---- date band ----
    d.rectangle([24, 100, 1000, 156], fill=NAVY)
    d.text((512, 128), "SUNDAY  29  NOVEMBER  2026", font=font(SANS_B, 36),
           fill=CREAM, anchor="mm")

    # ---- row 1: Hormuz lead (left, wide) + Spain (right) ----
    panel(d, 24, 170, 600, 264, "HORMUZ  •  IRAN SAYS", ACCENT,
          "Iran says tankers struck mines",
          "Two oil tankers struck naval mines in the Strait of Hormuz; "
          "one caught fire as the US blockade continues.",
          draw_tanker, pic_side="left", head_size=38, sub_size=20)
    panel(d, 640, 170, 360, 264, "SPAIN  •  SNAP ELECTION", ACCENT,
          "Spain votes; Vox could hold key",
          "Polls put the People's Party first; Vox may decide the majority.",
          draw_ballot, pic_side="top", pic_h=104, head_size=28, sub_size=18)

    # ---- row 2: Ukraine + Saudi Arabia ----
    panel(d, 24, 450, 480, 256, "UKRAINE  •  TALKS OFFER", NAVY,
          "Zelenskyy offers front-line fighting halt",
          "Kyiv offers to halt fighting on the front line; Russian strikes "
          "kill at least 10.",
          draw_drone, pic_side="top", pic_h=100, head_size=28, sub_size=18)
    panel(d, 520, 450, 480, 256, "SAUDI ARABIA  •  PAKISTANI TROOPS", NAVY,
          "Pakistan sends troops to Saudi Arabia",
          "Pakistan deploys troops as Houthi attacks go on; missiles aimed "
          "at Riyadh are intercepted.",
          draw_troops, pic_side="top", pic_h=100, head_size=28, sub_size=18)

    # ---- row 3: Uganda + Duterte (compact, picture left) ----
    panel(d, 24, 722, 480, 196, "UGANDA  •  VACCINE TRIAL", TEAL,
          "Uganda tests mRNA Ebola vaccine",
          "Africa's first mRNA Ebola vaccine trial is under way.",
          draw_syringe, pic_side="left", head_size=26, sub_size=18)
    panel(d, 520, 722, 480, 196, "THE HAGUE  •  PREVIEW", TEAL,
          "Duterte faces ICC drug-war trial",
          "Ex-president Duterte, 81, faces crimes against humanity charges; "
          "trial opens Monday.",
          draw_court, pic_side="left", head_size=26, sub_size=18)

    # ---- bottom ticker ----
    d.line([24, 934, 1000, 934], fill=INK, width=2)
    tf = font(SANS, 19)
    bf = font(SANS_B, 19)
    y = 946
    d.text((24, y), "ALSO:  ", font=bf, fill=ACCENT)
    off = d.textlength("ALSO:  ", font=bf)
    d.text((24 + off, y),
           "TAIWAN: DPP gains; KMT holds Taipei  •  MYANMAR: airstrikes kill 60+",
           font=tf, fill=INK)
    y += 26
    d.text((24, y),
           "AFGHANISTAN: blast kills 10 students  •  ISRAEL: Netanyahu–Eisenkot "
           "discuss rotating premiership",
           font=tf, fill=INK)
    d.line([24, 1000, 1000, 1000], fill=INK, width=2)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG", optimize=True)
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main()
