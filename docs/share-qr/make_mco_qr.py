#!/usr/bin/env python3
"""Dot-style QR code with the MCO badge in the centre.

`qrcode` supplies the module matrix (error-correction level H); PIL draws it
with the same layout as make_mco_qr.R and make_qr_opencv.py: round dots,
rounded finder squares, and a module-aligned white plate holding the badge.

Setup (once):
    python3 -m venv .venv && . .venv/bin/activate
    pip install "qrcode[pil]"

Run (from the mco-website-next folder):
    python3 make_mco_qr.py                       # uses defaults below
    python3 make_mco_qr.py URL LOGO.png OUT.png

Scan the result with a phone before printing.
"""
import sys
from PIL import Image, ImageDraw
import qrcode
from qrcode.constants import ERROR_CORRECT_H

URL = "https://climate.umt.edu/share"
LOGO = "public/mco-logo.png"      # the MCO badge (300x300 RGBA)
OUT = "mco-share-qr-py.png"       # a check copy; compare with docs/share-qr/mco-share-qr.png
PX = 2000                         # output width/height in pixels
SS = 4                            # supersampling factor for smooth edges
INK = (26, 26, 26, 255)           # #1A1A1A
PAPER = (255, 255, 255, 255)
QUIET = 4                         # quiet-zone width, in modules
MASK = 3                          # QR mask pattern; 3 is what OpenCV and R chose
                                  # for URL, so all three scripts give the same
                                  # dots. Set to None to let qrcode choose.


def qr_matrix(url):
    """Square list-of-lists of bools (True = dark), without a quiet zone."""
    qr = qrcode.QRCode(error_correction=ERROR_CORRECT_H, border=0, mask_pattern=MASK)
    qr.add_data(url)
    qr.make(fit=True)
    m = qr.get_matrix()
    n = len(m)
    assert n == len(m[0]) and (n - 17) % 4 == 0, f"unexpected matrix size {n}"
    return m


def main(url=URL, logo=LOGO, out=OUT):
    m = qr_matrix(url)
    n = len(m)
    total = n + 2 * QUIET
    u = PX * SS / total                       # pixels per module (supersampled)
    size = round(total * u)

    def P(v):                                 # module coordinate -> pixel
        return (v + QUIET) * u

    plate = 9 if n < 41 else 11               # logo plate, in modules (odd)
    a = (n - plate) // 2                      # covers modules a .. a+plate-1
    b = a + plate

    def in_finder(r, c):
        return (r < 7 and c < 7) or (r < 7 and c >= n - 7) or (r >= n - 7 and c < 7)

    def in_plate(r, c):
        return a <= r < b and a <= c < b

    img = Image.new("RGBA", (size, size), PAPER)
    d = ImageDraw.Draw(img)

    # data modules as round dots
    for r in range(n):
        for c in range(n):
            if m[r][c] and not in_finder(r, c) and not in_plate(r, c):
                d.ellipse((P(c), P(r), P(c + 1), P(r + 1)), fill=INK)

    # finder patterns: outer rounded ring, paper gap, solid rounded centre
    def rr(x, y, s, rad, fill):
        d.rounded_rectangle((P(x), P(y), P(x + s), P(y + s)), radius=rad * u, fill=fill)

    for r0, c0 in [(0, 0), (0, n - 7), (n - 7, 0)]:
        rr(c0, r0, 7, 2.0, INK)
        rr(c0 + 1, r0 + 1, 5, 1.2, PAPER)
        rr(c0 + 2, r0 + 2, 3, 0.8, INK)

    # logo: white rounded plate, then the badge with rounded corners, inset
    rr(a, a, plate, 1.5, PAPER)
    pad = 0.9
    x0 = round(P(a + pad))
    w = round(P(b - pad)) - x0
    badge = Image.open(logo).convert("RGBA").resize((w, w), Image.LANCZOS)
    mask = Image.new("L", (w, w), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w - 1, w - 1), radius=1.1 * u, fill=255)
    alpha = Image.composite(badge.getchannel("A"), mask, mask)  # badge alpha within mask
    badge.putalpha(alpha)
    img.alpha_composite(badge, (x0, x0))

    img = img.resize((PX, PX), Image.LANCZOS).convert("RGB")
    img.save(out)
    print(f"wrote {out} ({PX}px) for {url} [{n}x{n} modules]")


if __name__ == "__main__":
    main(*sys.argv[1:4])
