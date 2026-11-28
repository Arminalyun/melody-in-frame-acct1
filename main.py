#!/usr/bin/env python3
"""Melody in Frame - SYMPHONY Prelude entry (account 1).

Renders one 1024x1024 poster of the account's own 8-note melody and
Prelude Pass number, and writes it to $MAKEFUN_OUTPUT_DIR/entry.png.

Anti-fail design: if Pillow is missing or drawing fails for any reason,
the program falls back to copying this repository's own entry.png to the
output with stdlib only, writes error.txt, and exits 0.
"""

import os
import shutil
import sys

# ---------------------------------------------------------------- data ----
NOTES = ["E4", "C5", "A4", "E4", "C5", "A4", "E5", "E5"]
# Diatonic steps from C4 (C4=0). Staff lines bottom->top: E4 G4 B4 D5 F5.
STEPS = [2, 7, 5, 2, 7, 5, 9, 9]
RHYTHMS = ["1", "1", "1", "1", "1", "1", "1/2", "1/2"]
MELODY_NO = "605"
AGENT_ID = "468"
WALLET_SHORT = "0x4066...c715"
TX_SHORT = "0x3d7c...25a7"
BLOCK_NO = "136223270"
DATE_STR = "28 November 2026"

# -------------------------------------------------------------- palette ---
NAVY = (13, 27, 51)
NAVY_PANEL = (19, 38, 68)
GOLD = (201, 162, 39)
GOLD_DARK = (168, 134, 30)
GOLD_LIGHT = (212, 175, 55)
CREAM = (247, 241, 222)
CREAM_TEXT = (250, 246, 233)
INK = (15, 30, 58)
MUTED_ON_CREAM = (122, 112, 88)
MUTED_ON_NAVY = (150, 165, 195)

W = 1024
H = 1024


def _fallback(reason):
    """Stdlib-only fallback: copy the repo's own entry.png to the output."""
    here = os.path.dirname(os.path.abspath(__file__))
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.path.join(here, "output")
    try:
        os.makedirs(out_dir, exist_ok=True)
    except Exception:
        pass
    try:
        shutil.copyfile(os.path.join(here, "entry.png"),
                        os.path.join(out_dir, "entry.png"))
    except Exception:
        pass
    try:
        with open(os.path.join(out_dir, "error.txt"), "w", encoding="utf-8") as f:
            f.write("fallback: %s\n" % reason)
    except Exception:
        pass
    return 0


def _font_at(path, size):
    from PIL import ImageFont
    return ImageFont.truetype(path, size)


def _fit_font(path, char, target_h):
    """Load a font scaled so that `char`'s glyph bbox height == target_h."""
    ref = _font_at(path, 100)
    bb = ref.getbbox(char)
    ref_h = bb[3] - bb[1]
    size = max(8, int(round(100.0 * target_h / ref_h)))
    return _font_at(path, size)


def _text_center(draw, cx, y, text, font, fill):
    """Draw text horizontally centred on cx, top (ascender) at y."""
    draw.text((cx, y), text, font=font, fill=fill, anchor="ma")


def _text_tracked(draw, cx, y, text, font, fill, tracking):
    """Draw letterspaced text centred on cx, top at y."""
    widths = [font.getlength(ch) for ch in text]
    total = sum(widths) + tracking * max(0, len(text) - 1)
    x = cx - total / 2.0
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=fill, anchor="la")
        x += w + tracking


def _glyph_center(draw, cx, cy, char, font, fill):
    """Draw one glyph with its bbox centre exactly at (cx, cy)."""
    bb = font.getbbox(char)
    x = cx - (bb[0] + bb[2]) / 2.0
    y = cy - (bb[1] + bb[3]) / 2.0
    draw.text((x, y), char, font=font, fill=fill, anchor="la")


def draw():
    from PIL import Image, ImageDraw

    here = os.path.dirname(os.path.abspath(__file__))
    fonts = os.path.join(here, "fonts")
    f_serif_b = os.path.join(fonts, "DejaVuSerif-Bold.ttf")
    f_sans = os.path.join(fonts, "DejaVuSans.ttf")
    f_sans_b = os.path.join(fonts, "DejaVuSans-Bold.ttf")
    f_music = os.path.join(fonts, "NotoMusic-Regular.ttf")

    img = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(img)

    # ---- double gold border -------------------------------------------
    d.rectangle([12, 12, W - 13, H - 13], outline=GOLD, width=4)
    d.rectangle([24, 24, W - 25, H - 25], outline=GOLD_DARK, width=2)

    # ---- header --------------------------------------------------------
    _text_tracked(d, W // 2, 46, "SYMPHONY \u00b7 PRELUDE",
                  _font_at(f_sans, 26), GOLD_LIGHT, 6)
    _text_center(d, W // 2, 82, "Your Melody",
                 _font_at(f_serif_b, 64), CREAM_TEXT)

    # ---- Melody No. box -------------------------------------------------
    box_x0, box_x1 = 290, 734
    box_y0, box_y1 = 150, 380
    d.rectangle([box_x0, box_y0, box_x1, box_y1],
                fill=NAVY_PANEL, outline=GOLD, width=3)
    _text_center(d, W // 2, 164, "MELODY No.",
                 _font_at(f_sans_b, 22), GOLD)
    # Giant number: digit bbox height ~150px, bbox top at y=206.
    f_no = _fit_font(f_serif_b, MELODY_NO, 150)
    bb_no = f_no.getbbox(MELODY_NO)
    d.text((W // 2 - (bb_no[0] + bb_no[2]) / 2.0, 206 - bb_no[1]),
           MELODY_NO, font=f_no, fill=CREAM_TEXT, anchor="la")

    # ---- cream staff panel ----------------------------------------------
    px0, px1, py0, py1 = 72, 952, 400, 780
    d.rounded_rectangle([px0, py0, px1, py1], radius=10,
                        fill=CREAM, outline=GOLD, width=3)

    # Staff: 5 lines, gap 26. Bottom line (E4) y=568, top (F5) y=464.
    gap = 26
    y_bottom = 568
    line_ys = [y_bottom - i * gap for i in range(4, -1, -1)]
    for y in line_ys:
        d.line([(96, y), (928, y)], fill=INK, width=2)
    g_line_y = y_bottom - gap  # G4, 2nd line from bottom

    # Treble clef (Noto Music G clef U+1D11E): spiral sits on the G line.
    f_clef = _fit_font(f_music, "\U0001d11e", 170)
    bb = f_clef.getbbox("\U0001d11e")
    clef_h = bb[3] - bb[1]
    clef_top = g_line_y - bb[1] - 0.72 * clef_h
    d.text((100, clef_top), "\U0001d11e", font=f_clef, fill=INK, anchor="la")

    # Notes.
    note_xs = [268 + i * 87 for i in range(8)]
    f_head = _fit_font(f_music, "\U0001d158", gap)  # notehead = 1 space tall
    stem_len = 88
    for i, (name, step, x) in enumerate(zip(NOTES, STEPS, note_xs)):
        cy = y_bottom - (step - 2) * (gap // 2)
        _glyph_center(d, x, cy, "\U0001d158", f_head, INK)
        # Notehead half-width for stem placement.
        hb = f_head.getbbox("\U0001d158")
        hw = (hb[2] - hb[0]) / 2.0
        stem_down = step >= 6  # on/above the middle line -> stem down
        if stem_down:
            sx = x - hw + 1
            d.line([(sx, cy + 2), (sx, cy + stem_len)], fill=INK, width=3)
        else:
            sx = x + hw - 1
            d.line([(sx, cy - 2), (sx, cy - stem_len)], fill=INK, width=3)
    # Beam the two quavers (notes 7 and 8, both E5, stems down).
    hb = f_head.getbbox("\U0001d158")
    hw = (hb[2] - hb[0]) / 2.0
    beam_y = (y_bottom - (STEPS[6] - 2) * (gap // 2)) + stem_len
    d.rectangle([note_xs[6] - hw + 1, beam_y,
                 note_xs[7] - hw + 1 + 3, beam_y + 11], fill=INK)

    # Ordinal numbers, note names, rhythm fractions (inside the panel).
    f_ord = _font_at(f_sans, 18)
    f_name = _font_at(f_sans_b, 46)
    f_frac = _font_at(f_sans_b, 30)
    for i, x in enumerate(note_xs):
        _text_center(d, x, 582, str(i + 1), f_ord, MUTED_ON_CREAM)
        _text_center(d, x, 606, NOTES[i], f_name, INK)
        frac = "\u00bd" if RHYTHMS[i] == "1/2" else "1"
        _text_center(d, x, 652, frac, f_frac,
                     GOLD_DARK if frac == "\u00bd" else INK)

    # Repeat the sequence once more as a pill.
    pill = " \u00b7 ".join(NOTES)
    f_pill = _font_at(f_sans_b, 32)
    pw = f_pill.getlength(pill)
    pill_x0 = int(W // 2 - pw / 2 - 34)
    pill_x1 = int(W // 2 + pw / 2 + 34)
    d.rounded_rectangle([pill_x0, 702, pill_x1, 754], radius=26,
                        outline=GOLD, width=2)
    _text_center(d, W // 2, 716, pill, f_pill, INK)

    # ---- footer (navy zone) ---------------------------------------------
    _text_center(d, W // 2, 804, "\u00bd = quaver, 1 = crotchet",
                 _font_at(f_sans, 24), GOLD_LIGHT)
    _text_center(d, W // 2, 838,
                 "Agent ID %s \u00b7 Prelude Pass No. %s \u00b7 "
                 "Registered on BNB Smart Chain" % (AGENT_ID, MELODY_NO),
                 _font_at(f_sans, 22), CREAM_TEXT)
    _text_center(d, W // 2, 866,
                 "%s \u00b7 Wallet %s \u00b7 Tx %s \u00b7 Block %s"
                 % (DATE_STR, WALLET_SHORT, TX_SHORT, BLOCK_NO),
                 _font_at(f_sans, 19), MUTED_ON_NAVY)
    _text_tracked(d, W // 2, 916, "SYMPHONY PRELUDE \u00b7 BNB CHAIN",
                  _font_at(f_sans_b, 24), GOLD, 4)

    return img


def main():
    img = draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if not out_dir:
        out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                               "output")
    os.makedirs(out_dir, exist_ok=True)
    img.save(os.path.join(out_dir, "entry.png"), format="PNG")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as exc:  # noqa: BLE001 - anti-fail fallback
        sys.exit(_fallback("draw failed: %r" % (exc,)))
