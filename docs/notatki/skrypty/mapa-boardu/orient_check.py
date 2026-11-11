"""Visual check: official board render (PDF p.1 image, 650x1000) crops vs per-hold images h{n}.png rotated
clockwise by the PDF orientation (CSS convention N=0,NE=45,...). Writes a comparison sheet PNG.
Grid centre assumption (from andrew-houghton layout.css: padding-top 61px, margin-left 68px, 50px cells):
x = 68 + 50*c + 25, y = 61 + 50*(18-row) + 25.
Usage: python3 -I orient_check.py <board_png> <out_png> n:pos:ori [n:pos:ori ...]
"""
import sys, fitz

board_png, out_png = sys.argv[1], sys.argv[2]
items = [a.split(":") for a in sys.argv[3:]]
ROT = {"N": 0, "NE": 45, "E": 90, "SE": 135, "S": 180, "SW": 225, "W": 270, "NW": 315}
COLS = "ABCDEFGHIJK"
S = 3  # display scale
cell = 90
doc = fitz.open()
page = doc.new_page(width=len(items) * (2 * cell * S + 30), height=cell * S + 40)
page.draw_rect(page.rect, color=None, fill=(0.75, 0.75, 0.75))
board = fitz.open(board_png)
bpage = board[0]
for i, (n, pos, ori) in enumerate(items):
    c = COLS.index(pos[0]); r = int(pos[1:])
    cx = 68 + 50 * c + 25; cy = 61 + 50 * (18 - r) + 25
    clip = fitz.Rect(cx - 45, cy - 45, cx + 45, cy + 45)
    x0 = i * (2 * cell * S + 30)
    # left: crop from official render
    pix = bpage.get_pixmap(clip=clip, matrix=fitz.Matrix(S, S))
    page.insert_image(fitz.Rect(x0, 30, x0 + cell * S, 30 + cell * S), pixmap=pix)
    # right: h{n}.png rotated clockwise by ROT (manual nearest-neighbour rotation, image y axis points down)
    import math
    src = fitz.Pixmap(f"h{n}.png")
    if src.colorspace is None or src.colorspace.n != 3 or not src.alpha:
        src = fitz.Pixmap(fitz.csRGB, src)  # to RGB(A)
        if not src.alpha:
            src = fitz.Pixmap(src, 1)
    w, h, nch = src.width, src.height, src.n
    sb = src.samples
    out = bytearray(w * h * nch)
    a = math.radians(ROT[ori])
    ca, sa = math.cos(a), math.sin(a)
    cxs, cys = (w - 1) / 2, (h - 1) / 2
    for yy in range(h):
        for xx in range(w):
            dx, dy = xx - cxs, yy - cys
            # inverse of clockwise rotation (in screen coords, cw rotation by a: x'=x*ca - y*sa, y'=x*sa + y*ca)
            sx = dx * ca + dy * sa + cxs
            sy = -dx * sa + dy * ca + cys
            ix, iy = int(round(sx)), int(round(sy))
            if 0 <= ix < w and 0 <= iy < h:
                o = (yy * w + xx) * nch; s0 = (iy * w + ix) * nch
                out[o:o + nch] = sb[s0:s0 + nch]
    rot = fitz.Pixmap(src.colorspace, w, h, bytes(out), True)
    page.insert_image(fitz.Rect(x0 + cell * S + 10, 30, x0 + 2 * cell * S + 10, 30 + cell * S), pixmap=rot)
    page.insert_text((x0 + 4, 20), f"#{n} {pos} {ori}: official crop | h{n}.png rotated cw {ROT[ori]}", fontsize=10)
page.get_pixmap().save(out_png)
print("saved", out_png)
