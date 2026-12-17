#!/usr/bin/env python3
"""Generate the whole profile banner as pixel art: an F1 trackside scene
with a burning Ferrari, framed by a cherry-blossom branch.

Geometry is rasterised onto a pixel grid, shaded per-pixel, quantised to a
fixed palette, then run-length merged into SVG rects.
"""
import math

W, H = 500, 150          # pixel grid
PX = 2                   # svg units per pixel  -> 1000 x 300 banner
DX, DY = 255, 29         # car offset within the grid

mat = [[None] * W for _ in range(H)]
col = [[None] * W for _ in range(H)]


def put(x, y, m, c=None):
    x, y = int(x), int(y)
    if 0 <= x < W and 0 <= y < H:
        mat[y][x] = m
        col[y][x] = c


def fill_poly(pts, m, c=None):
    ys = [p[1] for p in pts]
    for y in range(int(math.floor(min(ys))), int(math.ceil(max(ys))) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]
            x2, y2 = pts[(i + 1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                t = (y - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for i in range(0, len(xs) - 1, 2):
            for x in range(int(math.ceil(xs[i])), int(math.floor(xs[i + 1])) + 1):
                put(x, y, m, c)


def fill_ellipse(cx, cy, rx, ry, m, c=None):
    for y in range(int(cy - ry), int(cy + ry) + 1):
        for x in range(int(cx - rx), int(cx + rx) + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(x, y, m, c)


def fill_rect(x0, y0, x1, y1, m, c=None):
    for y in range(int(y0), int(y1) + 1):
        for x in range(int(x0), int(x1) + 1):
            put(x, y, m, c)


def nz(x, y, s=0):
    h = (int(x) * 374761393 + int(y) * 668265263 + s * 144269504) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def mix(c1, c2, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


def P(pts):
    return [(x + DX, y + DY) for x, y in pts]


# ================================================================ BACKGROUND
# --- grandstand crowd -------------------------------------------------
CROWD = [(238, 238, 244), (226, 58, 54), (40, 92, 196), (246, 200, 40),
         (240, 128, 36), (232, 130, 170), (44, 160, 90), (70, 196, 210),
         (150, 150, 160), (90, 70, 150), (200, 90, 60), (250, 250, 250)]
for y in range(0, 30):
    for x in range(W):
        base = mix((30, 30, 38), (16, 16, 22), (y % 6) / 6.0)
        put(x, y, 'bg', base)
for y in range(1, 29):
    if y % 6 == 0:
        for x in range(W):
            put(x, y, 'bg', (12, 12, 16))        # tier separator
        continue
    for x in range(W):
        bx, by = x // 3, y // 2
        if nz(bx, by, 1) > 0.34:
            c = CROWD[int(nz(bx, by, 2) * len(CROWD)) % len(CROWD)]
            c = mix(c, (0, 0, 0), 0.30 * (1.0 - y / 30.0))
            put(x, y, 'bg', c)

# --- trackside hoarding ------------------------------------------------
PANELS = [(26, 86, 180), (30, 140, 86), (232, 232, 236), (26, 86, 180),
          (198, 40, 40), (30, 140, 86)]
for x in range(W):
    seg = (x // 46) % len(PANELS)
    base = PANELS[seg]
    for y in range(30, 44):
        c = mix(base, (255, 255, 255), 0.22 if y < 33 else 0.0)
        c = mix(c, (0, 0, 0), 0.32 if y > 41 else 0.05 * nz(x // 5, y // 3, 7))
        put(x, y, 'bg', c)
    # abstract lettering blocks (no real wordmarks)
    lx = x % 46
    if 6 <= lx <= 40 and nz(x // 3, seg, 11) > 0.45:
        for y in range(35, 40):
            put(x, y, 'bg', mix(base, (255, 255, 255), 0.82))
for x in range(W):
    put(x, 29, 'bg', (232, 232, 238))            # top rail
    put(x, 44, 'bg', (14, 14, 18))

# --- grass with mown stripes (a nod to Minecraft grass) ----------------
for y in range(45, 58):
    for x in range(W):
        band = (x // 22) % 2
        g = (74, 148, 54) if band else (58, 126, 44)
        g = mix(g, (0, 0, 0), 0.09 * nz(x // 3, y // 2, 13))
        if y <= 46:
            g = mix(g, (126, 198, 76), 0.55)     # bright lit top edge
        put(x, y, 'bg', g)

# --- red / white kerb ---------------------------------------------------
for y in range(58, 65):
    for x in range(W):
        c = (206, 42, 40) if (x // 9) % 2 == 0 else (238, 238, 240)
        c = mix(c, (255, 255, 255), 0.30 if y == 58 else 0.0)
        c = mix(c, (0, 0, 0), 0.34 if y >= 63 else 0.05 * nz(x // 4, y // 2, 17))
        put(x, y, 'bg', c)

# --- asphalt -------------------------------------------------------------
for y in range(65, H):
    for x in range(W):
        d = (y - 65) / float(H - 65)
        base = mix((78, 78, 86), (46, 46, 52), d * 0.75)
        # racing line: slightly darker, polished band
        rl = math.exp(-((y - 108) ** 2) / 420.0)
        base = mix(base, (34, 34, 40), 0.42 * rl)
        base = mix(base, (0, 0, 0), 0.09 * nz(x // 4, y // 3, 19))
        base = mix(base, (255, 255, 255), 0.05 * nz(x // 7, y // 5, 23))
        put(x, y, 'bg', base)
for x in range(W):                                # white track edge line
    for y in range(65, 69):
        put(x, y, 'bg', mix((248, 248, 250), (0, 0, 0), 0.07 * nz(x // 4, y, 29)))


# ===================================================================== CAR
GROUND = 99
FT = (46 + DX, 86 + DY, 13)
RT = (132 + DX, 84 + DY, 15)

fill_poly(P([(26, 91), (150, 89), (154, 96), (26, 96)]), 'dark')
fill_poly(P([(146, 85), (160, 83), (160, 96), (146, 96)]), 'dark')

BODY = [(22, 94), (22, 86), (40, 83), (58, 80), (74, 77),
        (96, 73), (112, 70), (130, 75), (146, 81), (158, 88), (158, 94)]
fill_poly(P(BODY), 'red')
fill_poly(P([(23, 90), (44, 85), (54, 83), (54, 86), (30, 92), (23, 92)]), 'blk')
fill_poly(P([(26, 90), (46, 85), (52, 84), (52, 85), (30, 90)]), 'yel')

fill_poly(P([(78, 80), (98, 77), (124, 80), (134, 88), (134, 95), (78, 95)]), 'red2')
fill_poly(P([(81, 84), (87, 82), (88, 88), (81, 89)]), 'blk')
fill_poly(P([(96, 79), (122, 82), (122, 86), (96, 83)]), 'yel')
fill_poly(P([(82, 91), (130, 91), (130, 94), (82, 94)]), 'dark')

fill_poly(P([(98, 74), (102, 62), (112, 62), (115, 70), (115, 79), (98, 79)]), 'red')
fill_poly(P([(103, 63), (111, 63), (111, 67), (103, 67)]), 'blk')
fill_poly(P([(113, 69), (134, 76), (134, 84), (113, 82)]), 'red')
fill_poly(P([(116, 72), (132, 78), (132, 81), (116, 76)]), 'blk')

fill_poly(P([(78, 78), (96, 75), (96, 79), (78, 82)]), 'dark')
fill_ellipse(88 + DX, 75 + DY, 7, 6, 'white')
fill_poly(P([(83, 74), (93, 72), (93, 74), (83, 76)]), 'glass')
fill_poly(P([(85, 70), (92, 69), (92, 71), (85, 72)]), 'yel')
for i in range(0, 81):
    t = i / 80.0
    ax = 77 + t * 24 + DX
    ay = 79 - 11.0 * math.sin(math.pi * t) ** 0.85 - 2.0 * t + DY
    put(ax, ay, 'blk')
    put(ax, ay + 1, 'blk')

fill_poly(P([(8, 90), (40, 87), (40, 92), (8, 95)]), 'red')
fill_poly(P([(12, 86), (36, 84), (36, 87), (12, 89)]), 'blk')
fill_poly(P([(7, 85), (12, 85), (12, 95), (7, 95)]), 'blk')
fill_poly(P([(14, 92), (38, 90), (38, 93), (14, 95)]), 'dark')

fill_rect(151 + DX, 68 + DY, 155 + DX, 87 + DY, 'blk')
fill_poly(P([(146, 56), (170, 56), (170, 62), (146, 62)]), 'red')
fill_poly(P([(146, 64), (170, 64), (170, 69), (146, 69)]), 'blk')
fill_poly(P([(165, 53), (171, 53), (171, 74), (165, 74)]), 'blk')
fill_poly(P([(165, 53), (171, 53), (171, 57), (165, 57)]), 'yel')
fill_poly(P([(146, 70), (164, 72), (164, 74), (146, 72)]), 'dark')

for (x0, y0, x1, y1) in [(50, 84, 64, 81), (50, 89, 64, 86),
                         (124, 82, 140, 80), (124, 88, 140, 86)]:
    n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2
    for i in range(n + 1):
        t = i / n
        put(x0 + t * (x1 - x0) + DX, y0 + t * (y1 - y0) + DY, 'blk')

for (cx, cy, r) in (FT, RT):
    fill_ellipse(cx, cy, r, r, 'tyre')
    fill_ellipse(cx, cy, r * 0.52, r * 0.52, 'rim')
    fill_ellipse(cx, cy, r * 0.34, r * 0.34, 'hub')


# ================================================================= SHADING
CAR_MATS = {'red', 'red2', 'blk', 'dark', 'yel', 'white', 'glass',
            'tyre', 'rim', 'hub'}


def depth_above(x, y):
    d, yy = 0, y - 1
    while yy >= 0 and mat[yy][x] in CAR_MATS and d < 18:
        d += 1
        yy -= 1
    return d


BASE = {
    'red':   ((255, 92, 78), (120, 0, 0)),
    'red2':  ((255, 120, 104), (140, 4, 4)),
    'blk':   ((70, 70, 80), (8, 8, 10)),
    'dark':  ((46, 46, 54), (6, 6, 8)),
    'yel':   ((255, 240, 150), (168, 122, 0)),
    'white': ((255, 255, 255), (150, 150, 158)),
    'glass': ((120, 170, 200), (18, 34, 48)),
}

for y in range(H):
    for x in range(W):
        m = mat[y][x]
        if m is None or col[y][x] is not None or m in ('tyre', 'rim', 'hub'):
            continue
        hi, lo = BASE[m]
        d = depth_above(x, y)
        c = mix(hi, lo, min(1.0, d / 13.0) ** 0.68)
        sheen = math.sin(x * 0.09 + y * 0.05) * 0.5 + 0.5
        if m in ('red', 'red2') and 1 <= d <= 5:
            c = mix(c, (255, 190, 180), 0.16 * sheen)
        col[y][x] = mix(c, (0, 0, 0), 0.06 * nz(x, y, 3))

for (cx, cy, r) in (FT, RT):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            if not (0 <= x < W and 0 <= y < H):
                continue
            m = mat[y][x]
            if m not in ('tyre', 'rim', 'hub'):
                continue
            dx, dy = (x - cx) / r, (y - cy) / r
            lit = max(0.0, 1.0 - (((dx + 0.45) ** 2 + (dy + 0.5) ** 2) ** 0.5))
            if m == 'tyre':
                c = mix((26, 26, 32), (62, 62, 74), lit)
                e = (dx * dx + dy * dy) ** 0.5
                if e > 0.86:
                    c = mix(c, (8, 8, 10), (e - 0.86) / 0.14)
            elif m == 'rim':
                c = mix((150, 112, 16), (255, 214, 92), lit)
            else:
                c = mix((88, 88, 96), (196, 196, 206), lit)
            col[y][x] = mix(c, (0, 0, 0), 0.05 * nz(x, y, 7))

# contact shadow on the asphalt
for x in range(14 + DX, 160 + DX):
    for y in range(97 + DY, 101 + DY):
        if mat[y][x] == 'bg':
            put(x, y, 'bg', mix(col[y][x], (10, 10, 14), 0.62))


# ==================================================================== FIRE
FLAME = dict(bx=118 + DX, by=72 + DY, top=22 + DY, wmax=16, lean=0.46)
FIRE_BANDS = [(0.62, (255, 236, 170)), (0.46, (255, 206, 64)),
              (0.30, (255, 140, 26)), (0.15, (255, 74, 20)),
              (0.04, (198, 34, 12))]

for y in range(FLAME['top'] - 2, FLAME['by'] + 1):
    for x in range(W):
        f = FLAME
        if y > f['by'] or y < f['top']:
            continue
        up = (f['by'] - y) / float(f['by'] - f['top'])
        cx = f['bx'] + f['lean'] * (f['by'] - y)
        w = f['wmax'] * (1.0 - up) ** 0.62 + 1.5
        wob = math.sin(y * 0.42) * 2.1 + math.sin(y * 0.19 + 1.3) * 3.0
        d = abs(x - cx - wob) / w
        if d > 1.0:
            continue
        v = (1.0 - d) * (1.0 - up * 0.55)
        v += (nz(x, y, 11) - 0.5) * 0.30 + (nz(x // 2, y // 2, 19) - 0.5) * 0.22
        if v <= 0.04:
            continue
        for thr, c in FIRE_BANDS:
            if v >= thr:
                put(x, y, 'fire', c)
                break


# =================================================================== SMOKE
SMOKE_PATH = [(142, 26, 7), (152, 20, 11), (163, 14, 15), (176, 8, 19),
              (190, 2, 22), (206, -3, 25), (224, -8, 27)]
for (scx, scy, r) in SMOKE_PATH:
    cx, cy = scx + DX, scy + DY
    for y in range(int(cy - r) - 2, int(cy + r) + 3):
        for x in range(int(cx - r) - 2, int(cx + r) + 3):
            if not (0 <= x < W and 0 <= y < H) or mat[y][x] == 'fire':
                continue
            dx, dy = x - cx, y - cy
            dist = (dx * dx + dy * dy) ** 0.5
            wob = (nz(x // 2, y // 2, 23) - 0.5) * r * 0.55
            wob += math.sin(x * 0.5) * r * 0.08 + math.sin(y * 0.6) * r * 0.08
            if dist + wob > r:
                continue
            n, n2 = nz(x // 2, y // 2, 29), nz(x, y, 31)
            lit = max(0.0, 1.0 - ((dx + r * 0.3) ** 2 + (dy + r * 0.4) ** 2) ** 0.5 / (r * 1.5))
            c = mix((16, 16, 17), (74, 74, 78), lit * 0.85 + n * 0.3)
            put(x, y, 'smoke', mix(c, (0, 0, 0), 0.18 * n2))


# ========================================================= CHERRY BLOSSOM
PINKS = [(255, 214, 230), (250, 180, 206), (238, 142, 178), (214, 102, 146)]
BARK = [(86, 58, 42), (62, 40, 28), (110, 76, 54)]


def branch(x0, y0, x1, y1, thick):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) * 3 + 1
    for i in range(n + 1):
        t = i / n
        bx, by = x0 + t * (x1 - x0), y0 + t * (y1 - y0)
        th = max(1, int(round(thick * (1.0 - 0.55 * t))))
        for oy in range(-th, th + 1):
            for ox in range(-max(0, th - 1), max(0, th - 1) + 1):
                c = BARK[int(nz(bx + ox, by + oy, 37) * 3) % 3]
                put(bx + ox, by + oy, 'tree', c)


def blossom(cx, cy, r=3):
    for y in range(int(cy - r), int(cy + r) + 1):
        for x in range(int(cx - r), int(cx + r) + 1):
            dx, dy = x - cx, y - cy
            if dx * dx + dy * dy > r * r + 1:
                continue
            k = (dx * dx + dy * dy) ** 0.5 / r
            idx = 0 if k < 0.38 else (1 if k < 0.72 else 2)
            c = PINKS[idx]
            if nz(x, y, 41) > 0.84:
                c = PINKS[3]
            put(x, y, 'tree', mix(c, (0, 0, 0), 0.10 * nz(x, y, 43)))
    if r >= 4:                                     # bigger flowers get a
        for (ox, oy) in ((0, 0), (1, 0), (0, 1), (-1, 0), (0, -1)):
            put(cx + ox, cy + oy, 'tree', (250, 214, 110))   # stamen cluster
    else:
        put(cx, cy, 'tree', (250, 214, 110))


# a heavy bough sweeping in from the top-left, framing the scene
BOUGHS = [
    (-8, 5, 86, 26, 8),
    (38, 16, 130, 5, 6),
    (76, 22, 172, 34, 6),
    (128, 10, 214, 24, 5),
    (16, 11, 60, 54, 5),
    (-4, 30, 48, 72, 5),
    (154, 30, 228, 15, 4),
    (98, 28, 150, 62, 4),
    (190, 20, 246, 40, 4),
]
for (x0, y0, x1, y1, t) in BOUGHS:
    branch(x0, y0, x1, y1, t)

# blossoms clustered along every bough
for bi, (x0, y0, x1, y1, t) in enumerate(BOUGHS):
    steps = max(4, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** 0.5 / 8))
    for i in range(steps + 1):
        s = i / steps
        bx = x0 + s * (x1 - x0) + (nz(bi, i, 71) - 0.5) * 15
        by = y0 + s * (y1 - y0) + (nz(bi, i, 73) - 0.5) * 15
        blossom(bx, by, 5)
        for k in range(3):
            ox = int((nz(bi * 7 + i, k, 80) - 0.5) * 18)
            oy = int((nz(bi * 7 + i, k, 90) - 0.5) * 16)
            blossom(bx + ox, by + oy, 3 if k else 4)


# ================================================================ QUANTISE
PALETTE = [
    (255, 255, 255), (238, 238, 242), (210, 210, 218), (176, 176, 186),
    (138, 138, 148), (104, 104, 112), (74, 74, 82), (52, 52, 58),
    (34, 34, 40), (20, 20, 24), (10, 10, 12),
    (255, 160, 150), (255, 110, 96), (240, 64, 52), (212, 24, 18),
    (176, 8, 8), (140, 0, 0), (104, 0, 0), (72, 0, 0),
    (255, 240, 160), (255, 214, 60), (214, 164, 20), (150, 110, 10),
    (255, 232, 170), (255, 186, 60), (255, 132, 24), (226, 70, 18),
    (126, 198, 76), (86, 162, 60), (62, 132, 46), (42, 96, 34),
    (40, 92, 196), (26, 64, 150), (70, 196, 210), (90, 70, 150),
    (30, 140, 86), (232, 130, 170), (240, 128, 36),
    (255, 214, 230), (250, 180, 206), (238, 142, 178), (214, 102, 146),
    (250, 214, 110), (110, 76, 54), (86, 58, 42), (58, 38, 26),
    (120, 170, 200), (40, 70, 92),
]


def quant(c):
    best, bd = PALETTE[0], 1e18
    for p in PALETTE:
        d = ((c[0] - p[0]) ** 2 * 0.30 + (c[1] - p[1]) ** 2 * 0.59
             + (c[2] - p[2]) ** 2 * 0.11)
        if d < bd:
            bd, best = d, p
    return best


cache = {}
grid = [[None] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        c = col[y][x]
        if c is None:
            continue
        if c not in cache:
            cache[c] = '#%02x%02x%02x' % quant(c)
        grid[y][x] = cache[c]


# ====================================================== run-length -> rects
runs = []
for y in range(H):
    x = 0
    while x < W:
        c = grid[y][x]
        if c is None:
            x += 1
            continue
        x2 = x
        while x2 + 1 < W and grid[y][x2 + 1] == c:
            x2 += 1
        runs.append([x, y, x2 - x + 1, c])
        x = x2 + 1

runs.sort(key=lambda r: (r[0], r[2], r[3], r[1]))
merged = []
for r in runs:
    if merged:
        p = merged[-1]
        if p[0] == r[0] and p[2] == r[2] and p[3] == r[3] and p[1] + p[4] == r[1]:
            p[4] += 1
            continue
    merged.append([r[0], r[1], r[2], r[3], 1])

# group by colour so "fill" is written once per colour, not once per rect
by_colour = {}
for x, y, w, c, h in merged:
    by_colour.setdefault(c, []).append((x, y, w, h))
rects = ''.join(
    '<g fill="%s">%s</g>' % (c, ''.join(
        '<rect x="%d" y="%d" width="%d" height="%d"/>' % r for r in rs))
    for c, rs in sorted(by_colour.items()))

PETALS = ''.join(
    '<rect x="%d" y="%d" width="4" height="4" fill="%s" opacity="0.9">'
    '<animate attributeName="y" values="%d;%d" dur="%ss" repeatCount="indefinite"/>'
    '<animate attributeName="opacity" values="0.9;0" dur="%ss" repeatCount="indefinite"/></rect>'
    % (px, py, c, py, py + 150, d, d)
    for (px, py, c, d) in [(96, 70, '#fab4ce', '6.5'), (168, 54, '#ffd6e6', '8'),
                           (242, 88, '#ee8eb2', '7.2'), (46, 96, '#fab4ce', '9'),
                           (300, 64, '#ffd6e6', '7.8')])

svg = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 300" '
    'width="1000" height="300" font-family="\'Courier New\',monospace" '
    'shape-rendering="crispEdges">\n'
    '<title>Hemanth Kumar G T — builder of AI &amp; multi-agent worlds</title>\n'
    '<g transform="scale(%d)">%s</g>\n' % (PX, rects)
    + PETALS +
    '<g text-anchor="middle">\n'
    '  <rect x="34" y="198" width="420" height="62" fill="#0e0e12" opacity="0.9"/>\n'
    '  <rect x="34" y="198" width="420" height="3" fill="#d21a1a"/>\n'
    '  <rect x="34" y="257" width="420" height="3" fill="#000000" opacity="0.8"/>\n'
    '  <text x="244" y="230" font-size="29" font-weight="bold" fill="#ffffff" '
    'letter-spacing="1">HEMANTH KUMAR G T</text>\n'
    '  <text x="244" y="249" font-size="12.5" font-weight="bold" fill="#ffd23f">'
    'builder of AI &amp; multi-agent worlds</text>\n'
    '</g>\n</svg>\n')

with open('profile-repo/assets/banner.svg', 'w') as f:
    f.write(svg)

print('rects:', len(merged), ' bytes:', len(svg))
