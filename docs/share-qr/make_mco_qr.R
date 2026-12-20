#!/usr/bin/env Rscript
# Dot-style QR code with the MCO badge in the centre.
#
# Setup (once):   install.packages(c("qrcode", "png"))
#                 install.packages("ragg")   # optional; nicer PNG output
# Run (from the mco-website-next folder):
#   Rscript make_mco_qr.R
#   Rscript make_mco_qr.R "https://climate.umt.edu/share" public/mco-logo.png mco-share-qr-r.png
#
# The `qrcode` package supplies the module matrix; everything else is base grid
# drawing. Run and checked 30 Nov 2026: its output decodes at every size and
# matches docs/share-qr/mco-share-qr.png. Scan with a phone before printing.

suppressPackageStartupMessages({
  library(qrcode)
  library(grid)
  library(png)
})

args <- commandArgs(trailingOnly = TRUE)
url   <- if (length(args) >= 1) args[1] else "https://climate.umt.edu/share"
logo  <- if (length(args) >= 2) args[2] else "public/mco-logo.png"
out   <- if (length(args) >= 3) args[3] else "mco-share-qr-r.png"
px    <- 2000
ink   <- "#1A1A1A"
paper <- "#FFFFFF"
quiet <- 4  # quiet-zone width, in modules

# --- 1. QR matrix (error-correction level H tolerates the logo) -------------
code <- qr_code(url, ecl = "H")
m <- matrix(as.logical(unclass(code)), nrow = nrow(code))  # TRUE = dark; row 1 = top
# qr_code() pads its own quiet zone (3 modules in qrcode 0.3); trim it so the
# matrix starts at the finder pattern, then add our own `quiet` below.
keep_r <- range(which(rowSums(m) > 0)); keep_c <- range(which(colSums(m) > 0))
m <- m[keep_r[1]:keep_r[2], keep_c[1]:keep_c[2], drop = FALSE]
n <- nrow(m)
stopifnot(n == ncol(m), (n - 17) %% 4 == 0)  # valid QR sizes are 21, 25, 29, ...
total <- n + 2 * quiet

in_finder <- function(r, c) {
  (r <= 7 & c <= 7) | (r <= 7 & c > n - 7) | (r > n - 7 & c <= 7)
}
plate <- if (n < 41) 9 else 11               # logo plate, in modules
a <- (n - plate) %/% 2                        # modules a+1 .. a+plate are covered
in_plate <- function(r, c) r > a & r <= a + plate & c > a & c <= a + plate

# --- 2. Logo with rounded corners (alpha-mask the corners of the PNG) -------
img <- readPNG(logo)
if (dim(img)[3] == 3) {                       # add an alpha channel if missing
  img <- array(c(img, matrix(1, dim(img)[1], dim(img)[2])),
               dim = c(dim(img)[1:2], 4))
}
h <- dim(img)[1]; w <- dim(img)[2]
rad <- 0.22 * min(h, w)
yy <- matrix(rep(seq_len(h) - 0.5, times = w), h, w)
xx <- matrix(rep(seq_len(w) - 0.5, each = h), h, w)
cx <- pmin(pmax(xx, rad), w - rad)            # nearest point of the inner rectangle
cy <- pmin(pmax(yy, rad), h - rad)
img[, , 4] <- img[, , 4] * ((xx - cx)^2 + (yy - cy)^2 <= rad^2)

# --- 3. Draw ----------------------------------------------------------------
if (requireNamespace("ragg", quietly = TRUE)) {
  ragg::agg_png(out, width = px, height = px)
} else {
  png(out, width = px, height = px)
}
grid.newpage()
# Normal (upward) y-scale: a reversed yscale breaks roundrect radii and
# "top" justification. Rows count down from the top, so flip with Y().
Y <- function(row) total - row
pushViewport(viewport(xscale = c(0, total), yscale = c(0, total),
                      width = unit(1, "snpc"), height = unit(1, "snpc")))
grid.rect(gp = gpar(fill = paper, col = NA))

# data modules as round dots
rc <- which(m, arr.ind = TRUE)
keep <- !in_finder(rc[, 1], rc[, 2]) & !in_plate(rc[, 1], rc[, 2])
rc <- rc[keep, , drop = FALSE]
grid.circle(x = unit(rc[, 2] - 0.5 + quiet, "native"),
            y = unit(Y(rc[, 1] - 0.5 + quiet), "native"),
            r = unit(0.5, "native"), gp = gpar(fill = ink, col = NA))

# finder patterns as rounded squares (outer ring, paper gap, solid centre)
rr <- function(x, y, size, radius, fill) {
  grid.roundrect(x = unit(x, "native"), y = unit(Y(y), "native"),
                 width = unit(size, "native"), height = unit(size, "native"),
                 just = c("left", "top"), r = convertWidth(unit(radius, "native"), "inches"),
                 gp = gpar(fill = fill, col = NA))
}
for (corner in list(c(0, 0), c(0, n - 7), c(n - 7, 0))) {
  y0 <- corner[1] + quiet; x0 <- corner[2] + quiet
  rr(x0,     y0,     7, 2.0, ink)
  rr(x0 + 1, y0 + 1, 5, 1.2, paper)
  rr(x0 + 2, y0 + 2, 3, 0.8, ink)
}

# logo: white rounded plate, then the badge inset by a little padding
p0 <- a + quiet
rr(p0, p0, plate, 1.5, paper)
pad <- 0.9
grid.raster(img, x = unit(p0 + pad, "native"), y = unit(Y(p0 + pad), "native"),
            width = unit(plate - 2 * pad, "native"),
            height = unit(plate - 2 * pad, "native"),
            just = c("left", "top"), interpolate = TRUE)

invisible(dev.off())
message("wrote ", out, " (", px, "px) for ", url, " [", n, "x", n, " modules]")
