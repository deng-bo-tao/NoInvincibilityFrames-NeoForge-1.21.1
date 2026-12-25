"""Render 16:10 MC百科 cover images (1280x800) from the real RCON data."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
DATA = json.loads((ROOT / "docs" / "test-results.json").read_text(encoding="utf-8"))
OUT = ROOT / "promo"
ICON_PATH = ROOT / "java/src/main/resources/assets/noinvincibilityframes/icon.png"
FONTS = Path(r"C:\Windows\Fonts")
W, H = 1280, 800

C = {
    "text": (241, 246, 253),
    "muted": (151, 169, 191),
    "dim": (103, 122, 145),
    "orange": (255, 164, 76),
    "green": (109, 232, 174),
    "green_bg": (18, 54, 43),
    "green_border": (42, 107, 86),
    "muted_bg": (28, 38, 51),
    "muted_border": (55, 72, 93),
    "panel": (10, 16, 24),
    "panel_border": (42, 57, 76),
    "header": (14, 22, 32),
    "line": (27, 39, 54),
}


def f(name, size):
    return ImageFont.truetype(str(FONTS / name), size)


def background():
    img = Image.new("RGB", (W, H), (7, 11, 17))
    px = img.load()
    top, bottom = (7, 11, 17), (14, 22, 32)
    for y in range(H):
        t = y / (H - 1)
        col = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        for x in range(W):
            px[x, y] = col
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((920, -330, 1460, 220), fill=(255, 136, 42, 55))
    gd.ellipse((-190, 520, 420, 1130), fill=(66, 126, 222, 44))
    glow = glow.filter(ImageFilter.GaussianBlur(105))
    return Image.alpha_composite(img.convert("RGBA"), glow).convert("RGBA")


def render(lang):
    zh = lang == "zh_CN"
    img = background()
    d = ImageDraw.Draw(img)
    f_t_title = f("msyhbd.ttc", 66) if zh else f("seguibl.ttf", 50)
    f_t_sub = f("seguisb.ttf", 24) if zh else f("msyhbd.ttc", 27)
    f_badge = f("msyhbd.ttc", 21) if zh else f("seguisb.ttf", 19)
    f_cmd = f("consolab.ttf", 26)
    f_val = f("seguisb.ttf", 39)
    f_h = f("msyhbd.ttc", 28) if zh else f("seguisb.ttf", 28)
    f_small = f("msyh.ttc", 17) if zh else f("seguisb.ttf", 17)
    f_mono = f("consola.ttf", 17)
    f_tiny = f("seguisb.ttf", 16)

    icon = Image.open(ICON_PATH).convert("RGBA").resize((98, 98), Image.Resampling.LANCZOS)
    img.alpha_composite(icon, (48, 34))
    if zh:
        d.text((160, 28), "无无敌帧", font=f_t_title, fill=C["text"])
        d.text((165, 113), "NO INVINCIBILITY FRAMES", font=f_t_sub, fill=C["orange"])
    else:
        d.text((160, 40), "NO INVINCIBILITY FRAMES", font=f_t_title, fill=C["text"])
        d.text((165, 105), "无无敌帧", font=f_t_sub, fill=C["orange"])
    d.text((W - 48, 54), "MINECRAFT 1.21.1", font=f_tiny, fill=C["muted"], anchor="ra")
    d.text((W - 48, 79), "NEOFORGE 21.1.268", font=f_tiny, fill=C["muted"], anchor="ra")
    d.text((W - 48, 104), "Rust native core · JNI", font=f_tiny, fill=C["dim"], anchor="ra")

    px0, py0, px1, py1 = 48, 174, W - 48, 738
    d.rounded_rectangle((px0, py0, px1, py1), radius=26, fill=C["panel"], outline=C["panel_border"], width=2)
    d.rounded_rectangle((px0 + 2, py0 + 2, px1 - 2, py0 + 60), radius=24, fill=C["header"])
    d.rectangle((px0 + 2, py0 + 34, px1 - 2, py0 + 60), fill=C["header"])
    for i, col in enumerate(((255, 111, 97), (255, 191, 92), (109, 232, 174))):
        cx = px0 + 28 + i * 22
        d.ellipse((cx - 6, py0 + 23, cx + 6, py0 + 35), fill=col)
    d.text((px0 + 108, py0 + 30), "实测数据" if zh else "REAL TEST DATA", font=f_h, fill=C["text"], anchor="lm")
    d.text((px0 + 108 + d.textlength("实测数据" if zh else "REAL TEST DATA", font=f_h) + 16, py0 + 32),
           "RCON · same-tick /damage · NoAI zombie, 20 HP", font=f_mono, fill=C["muted"], anchor="lm")

    by_key = {r["key"]: r for r in DATA["results"]}
    rows = [by_key["twice_player_attack"], by_key["player_attack_then_fall"],
            by_key["twice_tacz"], by_key["twice_fall"]]
    row_top = py0 + 68
    row_h = 93
    for i, r in enumerate(rows):
        cy = row_top + i * row_h + row_h // 2 - 2
        cmd = r["command"].replace("->", "→")
        d.text((px0 + 30, cy - 3), cmd, font=f_cmd, fill=C["text"], anchor="lm")
        val = f'{r["before"]:.2f} → {r["after"]:.2f}'
        d.text((px0 + 568, cy - 3), val, font=f_val, fill=C["green"] if i < 3 else C["muted"], anchor="lm")
        note = r["note_zh"] if zh else r["note_en"]
        bg, border, fg = (C["green_bg"], C["green_border"], C["green"]) if i < 3 else (C["muted_bg"], C["muted_border"], C["muted"])
        tw = d.textlength(note, font=f_badge)
        bx1 = px1 - 24
        bx0 = int(bx1 - tw - 30)
        d.rounded_rectangle((bx0, cy - 19, bx1, cy + 19), radius=19, fill=bg, outline=border, width=2)
        d.text(((bx0 + bx1) / 2, cy), note, font=f_badge, fill=fg, anchor="mm")
        if i != len(rows) - 1:
            d.line((px0 + 24, row_top + (i + 1) * row_h - 1, px1 - 24, row_top + (i + 1) * row_h - 1), fill=C["line"], width=1)

    fy = py1 - 28
    d.line((px0 + 24, fy - 22, px1 - 24, fy - 22), fill=C["line"], width=1)
    if zh:
        d.text((px0 + 28, fy), "数据来源：NeoForge 21.1.268 专用服 RCON 实测 · 同 tick 两次 /damage", font=f_small, fill=C["muted"], anchor="lm")
    else:
        d.text((px0 + 28, fy), "Source: actual RCON output from the NeoForge 21.1.268 dedicated server · two /damage in one tick", font=f_small, fill=C["muted"], anchor="lm")

    d.text((48, 766), "No Invincibility Frames 1.1.0  ·  Rust + NeoForge 21.1.268", font=f_small, fill=C["dim"])
    d.text((W - 48, 766), "docs/test-evidence/rcon-test-results-1.1.0.txt", font=f_mono, fill=C["dim"], anchor="ra")
    OUT.mkdir(exist_ok=True)
    out = OUT / f"cover-16x10-{lang}.png"
    img.convert("RGB").save(out, optimize=True)
    print(out, out.stat().st_size, "ratio", W / H)


if __name__ == "__main__":
    render("zh_CN")
    render("en_US")
