# Share QR code

A QR code for `https://climate.umt.edu/share`, the short link to the office's
sharing form. The link is a redirect on this site (`src/data/redirects.json`),
so the printed code keeps working if the form moves: change the redirect,
not the code.

- `mco-share-qr.svg`, `mco-share-qr.png` (2000 px): the final code. 33 × 33
  modules, error correction H, round dots, rounded finder squares, the MCO
  badge on a white plate in the centre.
- `make_qr_opencv.py`: made the SVG. `make_mco_qr.py` (Python, `qrcode` +
  PIL) and `make_mco_qr.R` (R, `qrcode` + `grid`) draw the same layout, for
  remaking it without OpenCV. Run each from the repository root.

Checked 30 Nov 2026: all three outputs decode to the URL with zxing-cpp and
OpenCV's WeChat decoder at 2000, 800, 400 and 200 px. **Scan it with a phone
before it is printed.** This folder is not part of the site build.
