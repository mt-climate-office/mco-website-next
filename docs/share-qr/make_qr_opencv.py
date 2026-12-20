# The original: writes docs/share-qr/mco-share-qr.svg (run from the repo root).
# Needs opencv-contrib-python. The PNG is that SVG rendered at 2000 px:
#   rsvg-convert -w 2000 docs/share-qr/mco-share-qr.svg > docs/share-qr/mco-share-qr.png
import cv2, numpy as np, base64, re
URL = "https://climate.umt.edu/share"
INK = "#1a1a1a"
import sys
# The badge SVG lives in the kit: ../mco-web-style/assets/mco-logo.svg
LOGO = sys.argv[1] if len(sys.argv) > 1 else "../mco-web-style/assets/mco-logo.svg"

p = cv2.QRCodeEncoder_Params(); p.correction_level = cv2.QRCodeEncoder_CORRECT_LEVEL_H
img = cv2.QRCodeEncoder.create(p).encode(URL)
g = (img if img.ndim == 2 else img[..., 0]) < 128
ys, xs = np.where(g); g = g[ys.min():ys.max()+1, xs.min():xs.max()+1]
run = 0
while g[0, run]: run += 1
ms = run / 7; n = round(g.shape[0] / ms)
M = np.array([[g[int((r+.5)*ms), int((c+.5)*ms)] for c in range(n)] for r in range(n)])
print("modules:", n)

U = 50; Q = 4  # px per module, quiet zone modules
S = (n + 2*Q) * U
def px(v): return (v + Q) * U
# logo plate: odd number of modules, centered
plate = 9 if n < 41 else 11
a = (n - plate)//2; b = a + plate
def in_plate(r, c): return a <= r < b and a <= c < b
def in_finder(r, c): return (r < 7 and c < 7) or (r < 7 and c >= n-7) or (r >= n-7 and c < 7)

o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{S}" height="{S}" viewBox="0 0 {S} {S}">',
     '<title>QR code: climate.umt.edu/share (Montana Climate Office)</title>',
     f'<rect width="{S}" height="{S}" fill="#fff"/>', f'<g fill="{INK}">']
for r in range(n):
    for c in range(n):
        if M[r, c] and not in_finder(r, c) and not in_plate(r, c):
            o.append(f'<circle cx="{px(c)+U/2}" cy="{px(r)+U/2}" r="{U*0.5}"/>')
o.append('</g>')
for (r0, c0) in [(0, 0), (0, n-7), (n-7, 0)]:
    x, y = px(c0), px(r0)
    o.append(f'<rect x="{x+U/2}" y="{y+U/2}" width="{6*U}" height="{6*U}" rx="{1.6*U}" fill="none" stroke="{INK}" stroke-width="{U}"/>')
    o.append(f'<rect x="{x+2*U}" y="{y+2*U}" width="{3*U}" height="{3*U}" rx="{0.8*U}" fill="{INK}"/>')
# logo: white plate + rounded-corner badge
px0, px1 = px(a), px(b); w = px1 - px0
pad = 0.9*U
svg = open(LOGO).read()
b64 = base64.b64encode(svg.encode()).decode()
o.append(f'<rect x="{px0}" y="{px0}" width="{w}" height="{w}" rx="{1.5*U}" fill="#fff"/>')
o.append(f'<clipPath id="lc"><rect x="{px0+pad}" y="{px0+pad}" width="{w-2*pad}" height="{w-2*pad}" rx="{1.1*U}"/></clipPath>')
o.append(f'<image href="data:image/svg+xml;base64,{b64}" x="{px0+pad}" y="{px0+pad}" width="{w-2*pad}" height="{w-2*pad}" clip-path="url(#lc)"/>')
o.append('</svg>')
open("docs/share-qr/mco-share-qr.svg", "w").write("\n".join(o))
