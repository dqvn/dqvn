#!/usr/bin/env python
"""Generate cards for the number words (nul ... tien) and the time words
vandaag / gisteren / week / jaar.

Photos of "one" or "week" are meaningless (a letter A, a world map, a planet orbit...),
so these words get small drawn cards instead: a big numeral with that many dots, a
yesterday-today-tomorrow strip, a 7-day strip, a 12-month grid.
Writes 256x192 JPEGs into assets/img/words/ and updates data/images.json.

    python tools/make-number-images.py

Needs Pillow and the Windows Arial fonts (falls back to PIL's built-in font).
"""
import json
import os

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
DIR = os.path.join(ROOT, "assets", "img", "words")
JSON_FILE = os.path.join(ROOT, "data", "images.json")
W, H = 256, 192

NUMBERS = ["nul", "een", "twee", "drie", "vier", "vijf", "zes", "zeven", "acht", "negen", "tien"]
ENGLISH = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine", "ten"]


def font(bold, size):
    for name in (("arialbd.ttf" if bold else "arial.ttf"), "calibrib.ttf" if bold else "calibri.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def centered(d, text, y, f, fill):
    d.text(((W - d.textlength(text, font=f)) / 2, y), text, fill=fill, font=f)


def fit(d, text, max_w, size, bold=True):
    f = font(bold, size)
    while d.textlength(text, font=f) > max_w and size > 16:
        size -= 2
        f = font(bold, size)
    return f


def number_card(n):
    im = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(im)
    centered(d, str(n), 2, font(True, 84), "#1d4ed8")
    # dots: rows of up to 5
    r, gap = 7, 8
    rows = [min(5, n - i) for i in range(0, n, 5)] if n else []
    y = 104
    for cnt in rows:
        x0 = (W - (cnt * 2 * r + (cnt - 1) * gap)) / 2
        for i in range(cnt):
            x = x0 + i * (2 * r + gap)
            d.ellipse([x, y, x + 2 * r, y + 2 * r], fill="#f59e0b")
        y += 2 * r + 6
    if n == 0:
        d.ellipse([W / 2 - 14, 108, W / 2 + 14, 136], outline="#94a3b8", width=3)
    name = NUMBERS[n]
    centered(d, name + " = " + ENGLISH[n], 156, fit(d, name + " = " + ENGLISH[n], W - 24, 24), "#0f172a")
    return im


def day_strip_card(idx, dutch, english):
    """yesterday | today | tomorrow with box idx highlighted"""
    im = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(im)
    labels = [("gisteren", "yesterday"), ("vandaag", "today"), ("morgen", "tomorrow")]
    cw, gap = 74, 6
    x0 = (W - (3 * cw + 2 * gap)) // 2
    for i, (nl, _) in enumerate(labels):
        on = i == idx
        x = x0 + i * (cw + gap)
        d.rounded_rectangle([x, 24, x + cw, 24 + 56], radius=10, fill="#2563eb" if on else "#dbeafe")
        f = fit(d, nl, cw - 6, 15)
        d.text((x + (cw - d.textlength(nl, font=f)) / 2, 44), nl, fill="white" if on else "#1e40af", font=f)
    centered(d, dutch, 100, fit(d, dutch, W - 24, 38), "#0f172a")
    centered(d, english, 150, font(False, 20), "#475569")
    return im


def week_card():
    im = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(im)
    ab = ["Ma", "Di", "Wo", "Do", "Vr", "Za", "Zo"]
    cell, gap = 30, 4
    x0 = (W - (7 * cell + 6 * gap)) // 2
    for i, a in enumerate(ab):
        wk = i >= 5
        x = x0 + i * (cell + gap)
        d.rounded_rectangle([x, 22, x + cell, 56], radius=7, fill="#ea580c" if wk else "#2563eb")
        f = font(True, 15)
        d.text((x + (cell - d.textlength(a, font=f)) / 2, 30), a, fill="white", font=f)
    centered(d, "week", 70, font(True, 44), "#0f172a")
    centered(d, "7 dagen = 7 days", 128, font(False, 20), "#475569")
    return im


def year_card():
    im = Image.new("RGB", (W, H), "#f8fafc")
    d = ImageDraw.Draw(im)
    ab = ["jan", "feb", "mrt", "apr", "mei", "jun", "jul", "aug", "sep", "okt", "nov", "dec"]
    cw, ch, gx, gy = 36, 24, 4, 4
    x0 = (W - (6 * cw + 5 * gx)) // 2
    for i, a in enumerate(ab):
        x, y = x0 + (i % 6) * (cw + gx), 12 + (i // 6) * (ch + gy)
        d.rounded_rectangle([x, y, x + cw, y + ch], radius=6, fill="#2563eb")
        f = font(True, 12)
        d.text((x + (cw - d.textlength(a, font=f)) / 2, y + 5), a, fill="white", font=f)
    centered(d, "jaar", 76, font(True, 44), "#0f172a")
    centered(d, "12 maanden = 12 months", 136, fit(d, "12 maanden = 12 months", W - 20, 20, False), "#475569")
    return im


def main():
    with open(JSON_FILE, encoding="utf-8") as fh:
        images = json.load(fh)
    # "nul.jpg" is a reserved device name on Windows, so zero gets nul-0.jpg
    cards = {n: (("nul-0" if n == "nul" else n) + ".jpg", number_card(i)) for i, n in enumerate(NUMBERS)}
    cards["vandaag"] = ("vandaag.jpg", day_strip_card(1, "vandaag", "today"))
    cards["gisteren"] = ("gisteren.jpg", day_strip_card(0, "gisteren", "yesterday"))
    cards["week"] = ("week.jpg", week_card())
    cards["jaar"] = ("jaar.jpg", year_card())
    for key, (fn, im) in cards.items():
        im.save(os.path.join(DIR, fn), quality=88)
        images[key] = ["assets/img/words/" + fn]
    with open(JSON_FILE, "w", encoding="utf-8") as fh:
        json.dump(images, fh, ensure_ascii=False, indent=1)
        fh.write("\n")
    print(len(cards), "cards written")


main()
