"""Render the data-based promotional images for No Invincibility Frames.

Reads docs/test-results.json (the actual NeoForge/RCON test outcomes) and
produces 1600x900 PNGs for Chinese and English. No synthetic results are
invented; the numbers shown are the same values recorded in
docs/test-evidence/rcon-test-results-1.1.0.txt.
"""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "docs" / "test-results.json").read_text(encoding="utf-8"))
OUT = ROOT / "promo"
ICON_PATH = ROOT / "java/src/main/resources/assets/noinvincibilityframes/icon.png"
FONT_DIR = Path(r"C:\Windows\Fonts")

W, H = 1600, 900

COLORS = {
    "bg_top": (7, 11, 17),
    "bg_bottom": (14, 22, 32),
    "panel": (10, 16, 24),
    "panel_border": (42, 57, 76),
    "line": (27, 39, 54),
    "text": (241, 246, 253),
    "muted": (151, 169, 191),
    "dim": (103, 122, 145),
    "orange": (255, 164, 76),
    "blue": (139, 190, 255),
    "green": (109, 232, 174),
    "green_bg": (18, 54, 43),
    "green_border": (42, 107, 86),
    "muted_bg": (28, 38, 51),
    "muted_border": (55, 72, 93),
    "header": (14, 22, 32),
}


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONT_DIR / name), size)


def draw_spaced(draw: ImageDraw.ImageDraw, x: int, y: int, text: str, fnt, fill, spacing: float = 1.5, anchor: str = "la"):
    cur = x
    for ch in text:
        draw.text((cur, y), ch, font=fnt, fill=fill, anchor=anchor)
        cur += draw.textlength(ch, font=fnt) + spacing
    return cur


def pill(draw: ImageDraw.ImageDraw, box, text: str, fnt, fg, bg, border, pad_x: int = 18, pad_y: int = 10, anchor_right: int | None = None):
    x0, y0, x1, y1 = box
    if anchor_right is not None:
        tw = draw.textlength(text, font=fnt)
        x1 = anchor_right
        x0 = int(x1 - tw - 2 * pad_x)
    draw.rounded_rectangle((x0, y0, x1, y1), radius=(y1 - y0) // 2, fill=bg, outline=border, width=2)
    draw.text(((x0 + x1) / 2, (y0 + y1) / 2), text, font=fnt, fill=fg, anchor="mm")
    return x0


def gradient_background() -> Image.Image:
    img = Image.new("RGB", (W, H), COLORS["bg_top"])
    px = img.load()
    top, bottom = COLORS["bg_top"], COLORS["bg_bottom"]
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = c
    # subtle colored glows
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((1180, -380, 1780, 240), fill=(255, 136, 42, 55))
    gd.ellipse((-220, 580, 520, 1320), fill=(66, 126, 222, 44))
    glow = glow.filter(ImageFilter.GaussianBlur(130))
    img = Image.alpha_composite(img.convert("RGBA"), glow).convert("RGB")
    # faint diagonal grid
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(-H, W, 64):
        od.line((x, 0, x + H, H), fill=(118, 154, 190, 13), width=1)
    for y in range(0, H, 64):
        od.line((0, y, W, y), fill=(118, 154, 190, 9), width=1)
    return Image.alpha_composite(img.convert("RGBA"), overlay).convert("RGB")


def render(lang: str) -> Path:
    assert lang in ("zh_CN", "en_US")
    zh = lang == "zh_CN"
    img = gradient_background().convert("RGBA")
    draw = ImageDraw.Draw(img)

    f_title_zh = font("msyhbd.ttc", 82)
    f_title_en = font("seguibl.ttf", 62)
    f_subtitle_en = font("seguisb.ttf", 28)
    f_subtitle_zh = font("msyhbd.ttc", 32)
    f_small = font("seguisb.ttf", 20)
    f_tiny = font("seguisb.ttf", 17)
    f_small_zh = font("msyh.ttc", 20)
    f_tiny_zh = font("msyh.ttc", 16)
    f_mono = font("consola.ttf", 21)
    f_mono_b = font("consolab.ttf", 26)
    f_value = font("seguisb.ttf", 39)
    f_badge_en = font("seguisb.ttf", 21)
    f_badge_zh = font("msyhbd.ttc", 22)
    f_header = font("msyhbd.ttc", 31) if zh else font("seguisb.ttf", 31)

    # icon
    icon = Image.open(ICON_PATH).convert("RGBA").resize((120, 120), Image.Resampling.LANCZOS)
    img.alpha_composite(icon, (62, 44))

    # title
    if zh:
        draw.text((208, 44), "无无敌帧", font=f_title_zh, fill=COLORS["text"])
        draw_spaced(draw, 214, 148, "NO INVINCIBILITY FRAMES", f_subtitle_en, COLORS["orange"], spacing=1.2)
    else:
        draw.text((208, 54), "NO INVINCIBILITY FRAMES", font=f_title_en, fill=COLORS["text"])
        draw.text((214, 142), "无无敌帧", font=f_subtitle_zh, fill=COLORS["orange"])

    # top-right badges
    right = 1536
    badges = [("MINECRAFT 1.21.1", COLORS["blue"], (14, 29, 48), (45, 78, 122)),
              ("NEOFORGE 21.1.268", COLORS["green"], (18, 42, 34), (40, 88, 68))]
    by = 48
    for text, fg, bg, border in badges:
        tw = draw.textlength(text, font=f_tiny)
        px, py = 16, 9
        bx1 = right
        bx0 = int(bx1 - tw - 2 * px)
        draw.rounded_rectangle((bx0, by, bx1, by + 38), radius=19, fill=bg, outline=border, width=2)
        draw.text(((bx0 + bx1) / 2, by + 19), text, font=f_tiny, fill=fg, anchor="mm")
        by += 47
    draw.text((right, by + 2), "Rust native core · JNI", font=f_tiny, fill=COLORS["muted"], anchor="ra")

    # main terminal/stat panel
    px0, py0, px1, py1 = 64, 226, 1536, 808
    draw.rounded_rectangle((px0, py0, px1, py1), radius=30, fill=COLORS["panel"], outline=COLORS["panel_border"], width=2)
    # header strip
    draw.rounded_rectangle((px0 + 2, py0 + 2, px1 - 2, py0 + 66), radius=28, fill=COLORS["header"])
    draw.rectangle((px0 + 2, py0 + 37, px1 - 2, py0 + 66), fill=COLORS["header"])
    for i, c in enumerate(((255, 111, 97), (255, 191, 92), (109, 232, 174))):
        cx = px0 + 32 + i * 26
        draw.ellipse((cx - 7, py0 + 25, cx + 7, py0 + 39), fill=c)
    heading = "实测数据" if zh else "REAL TEST DATA"
    draw.text((px0 + 130, py0 + 33), heading, font=f_header, fill=COLORS["text"], anchor="lm")
    heading_w = draw.textlength(heading, font=f_header)
    draw.text((px0 + 130 + heading_w + 18, py0 + 35), "RCON · same-tick /damage · NoAI zombie, 20 HP", font=f_mono, fill=COLORS["muted"], anchor="lm")
    draw.line((px0 + 20, py0 + 67, px1 - 20, py0 + 67), fill=COLORS["panel_border"], width=1)

    rows = DATA["results"]
    row_top = py0 + 76
    row_h = 88
    for i, r in enumerate(rows):
        cy = row_top + i * row_h + row_h // 2 - 2
        cmd = r["command"].replace("->", "→")
        # command + value
        draw.text((px0 + 34, cy), cmd, font=f_mono_b, fill=COLORS["text"], anchor="lm")
        sub_font = f_tiny_zh if zh else f_tiny
        draw.text((px0 + 34, cy + 29), "same tick · one function" if not zh else "同一 tick · 同一函数", font=sub_font, fill=COLORS["dim"], anchor="lm")
        # big number
        value = f'{r["before"]:.2f} → {r["after"]:.2f}'
        val_color = COLORS["green"] if i < 4 else COLORS["muted"]
        draw.text((px0 + 650, cy - 2), value, font=f_value, fill=val_color, anchor="lm")
        note = r["note_zh"] if zh else r["note_en"]
        bf = f_badge_zh if zh else f_badge_en
        if i < 4:
            bg, border, fg = COLORS["green_bg"], COLORS["green_border"], COLORS["green"]
        else:
            bg, border, fg = COLORS["muted_bg"], COLORS["muted_border"], COLORS["muted"]
        tw = draw.textlength(note, font=bf)
        bx1 = px1 - 28
        bx0 = int(bx1 - tw - 34)
        draw.rounded_rectangle((bx0, cy - 20, bx1, cy + 20), radius=20, fill=bg, outline=border, width=2)
        draw.text(((bx0 + bx1) / 2, cy), note, font=bf, fill=fg, anchor="mm")
        if i != len(rows) - 1:
            draw.line((px0 + 28, row_top + (i + 1) * row_h - 1, px1 - 28, row_top + (i + 1) * row_h - 1), fill=COLORS["line"], width=1)

    # in-panel footer
    fy = py1 - 33
    draw.line((px0 + 28, fy - 24, px1 - 28, fy - 24), fill=COLORS["line"], width=1)
    if zh:
        foot_l = "数据来源：实际 NeoForge 21.1.268 专用服 RCON 输出"
        foot_r = "默认范围：minecraft:player_attack + tacz:bullet*"
    else:
        foot_l = "Source: actual RCON output from the NeoForge 21.1.268 dedicated server"
        foot_r = "Default scope: minecraft:player_attack + tacz:bullet*"
    foot_font = f_small_zh if zh else f_small
    draw.text((px0 + 34, fy), foot_l, font=foot_font, fill=COLORS["muted"], anchor="lm")
    draw.text((px1 - 34, fy), foot_r, font=foot_font, fill=COLORS["muted"], anchor="rm")

    # outside footer
    oy = 848
    draw.text((64, oy), "docs/test-evidence/rcon-test-results-1.1.0.txt", font=f_mono, fill=COLORS["dim"])
    draw.text((1536, oy), "No Invincibility Frames 1.1.0  ·  MIT", font=f_small, fill=COLORS["dim"], anchor="ra")

    OUT.mkdir(parents=True, exist_ok=True)
    out = OUT / f"promo-{lang}.png"
    img.convert("RGB").save(out, optimize=True)
    print(out, out.stat().st_size)
    return out


if __name__ == "__main__":
    render("zh_CN")
    render("en_US")
