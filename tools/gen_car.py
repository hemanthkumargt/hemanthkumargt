#!/usr/bin/env python3
"""Generate a shaded pixel-art Ferrari F1 car (on fire) as an SVG layer.

Rasterises real geometry onto a pixel grid, shades each pixel from local
surface orientation, quantises to a fixed palette, then run-length merges
into SVG rects.
"""
import math

W, H = 210, 100          # pixel grid
PX = 2                   # svg units per pixel
OX, OY = 580, 0          # offset within the 1000x300 banner

# material grid + explicit colour overrides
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


# ----------------------------------------------------------------- geometry
GROUND = 99
FT = (46, 86, 13)        # front tyre  cx, cy, r
RT = (132, 84, 15)       # rear tyre

# --- floor plank (runs the length, ties everything together) ----------
fill_poly([(26, 91), (150, 89), (154, 96), (26, 96)], 'dark')
# diffuser
fill_poly([(146, 85), (160, 83), (160, 96), (146, 96)], 'dark')

# --- main body: one continuous wedge, nose -> engine cover ------------
BODY = [(22, 94), (22, 86), (40, 83), (58, 80), (74, 77),
        (96, 73), (112, 70), (130, 75), (146, 81), (158, 88),
        (158, 94)]
fill_poly(BODY, 'red')

# nose black flash + yellow pinstripe (follows the nose line)
fill_poly([(23, 90), (44, 85), (54, 83), (54, 86), (30, 92), (23, 92)], 'blk')
fill_poly([(26, 90), (46, 85), (52, 84), (52, 85), (30, 90)], 'yel')

# --- sidepod (proud of the body, lighter) -----------------------------
fill_poly([(78, 80), (98, 77), (124, 80), (134, 88), (134, 95), (78, 95)], 'red2')
fill_poly([(81, 84), (87, 82), (88, 88), (81, 89)], 'blk')          # inlet
fill_poly([(96, 79), (122, 82), (122, 86), (96, 83)], 'yel')        # livery band
fill_poly([(82, 91), (130, 91), (130, 94), (82, 94)], 'dark')       # undercut

# --- airbox + engine cover --------------------------------------------
fill_poly([(98, 74), (102, 62), (112, 62), (115, 70), (115, 79), (98, 79)], 'red')
fill_poly([(103, 63), (111, 63), (111, 67), (103, 67)], 'blk')      # intake
fill_poly([(113, 69), (134, 76), (134, 84), (113, 82)], 'red')      # cover taper
fill_poly([(116, 72), (132, 78), (132, 81), (116, 76)], 'blk')      # cover stripe

# --- cockpit notch + halo + helmet ------------------------------------
fill_poly([(78, 78), (96, 75), (96, 79), (78, 82)], 'dark')
fill_ellipse(88, 75, 7, 6, 'white')                                 # helmet
fill_poly([(83, 74), (93, 72), (93, 74), (83, 76)], 'glass')        # visor slot
fill_poly([(85, 70), (92, 69), (92, 71), (85, 72)], 'yel')          # stripe
# halo hoop: thin arc hugging the helmet, both ends meeting bodywork
for i in range(0, 81):
    t = i / 80.0
    ax = 77 + t * 24
    ay = 79 - 11.0 * math.sin(math.pi * t) ** 0.85 - 2.0 * t
    put(ax, ay, 'blk')
    put(ax, ay + 1, 'blk')

# --- front wing (connected to the nose) --------------------------------
fill_poly([(8, 90), (40, 87), (40, 92), (8, 95)], 'red')
fill_poly([(12, 86), (36, 84), (36, 87), (12, 89)], 'blk')     # upper element
fill_poly([(7, 85), (12, 85), (12, 95), (7, 95)], 'blk')       # endplate
fill_poly([(14, 92), (38, 90), (38, 93), (14, 95)], 'dark')

# --- rear wing (pylon-mounted onto the body) ---------------------------
fill_rect(151, 68, 155, 87, 'blk')                              # pylon first
fill_poly([(146, 56), (170, 56), (170, 62), (146, 62)], 'red')  # main plane
fill_poly([(146, 64), (170, 64), (170, 69), (146, 69)], 'blk')  # flap
fill_poly([(165, 53), (171, 53), (171, 74), (165, 74)], 'blk')  # endplate
fill_poly([(165, 53), (171, 53), (171, 57), (165, 57)], 'yel')  # tip
fill_poly([(146, 70), (164, 72), (164, 74), (146, 72)], 'dark')  # beam wing

# --- suspension --------------------------------------------------------
for (x0, y0, x1, y1) in [(50, 84, 64, 81), (50, 89, 64, 86),
                         (124, 82, 140, 80), (124, 88, 140, 86)]:
    n = int(max(abs(x1 - x0), abs(y1 - y0))) * 2
    for i in range(n + 1):
        t = i / n
        put(x0 + t * (x1 - x0), y0 + t * (y1 - y0), 'blk')

# --- tyres (drawn last, in front) --------------------------------------
for (cx, cy, r) in (FT, RT):
    fill_ellipse(cx, cy, r, r, 'tyre')
    fill_ellipse(cx, cy, r * 0.52, r * 0.52, 'rim')
    fill_ellipse(cx, cy, r * 0.34, r * 0.34, 'hub')


# ------------------------------------------------------------------ shading
CAR_MATS = {'red', 'red2', 'blk', 'dark', 'yel', 'white', 'glass',
            'tyre', 'rim', 'hub'}


def depth_above(x, y):
    """Depth below the car's own silhouette edge, ignoring material joins.

    Measuring against the whole body (not each polygon) keeps the car
    reading as one lit object instead of a patchwork of shapes.
    """
    d = 0
    yy = y - 1
    while yy >= 0 and mat[yy][x] in CAR_MATS and d < 18:
        d += 1
        yy -= 1
    return d


def hash_noise(x, y, s=0):
    h = (x * 374761393 + y * 668265263 + s * 1442695040888963407) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0


def mix(c1, c2, t):
    return tuple(int(round(a + (b - a) * t)) for a, b in zip(c1, c2))


BASE = {
    'red':   ((255, 92, 78), (120, 0, 0)),     # top-lit -> deep shadow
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
        if m is None or col[y][x] is not None:
            continue
        if m in ('tyre', 'rim', 'hub'):
            continue
        hi, lo = BASE[m]
        d = depth_above(x, y)
        t = min(1.0, d / 13.0) ** 0.68
        c = mix(hi, lo, t)
        # faint specular sheen running along the flank
        sheen = math.sin((x * 0.09 + y * 0.05)) * 0.5 + 0.5
        if m in ('red', 'red2') and 1 <= d <= 5:
            c = mix(c, (255, 190, 180), 0.16 * sheen)
        c = mix(c, (0, 0, 0), 0.06 * hash_noise(x, y, 3))
        col[y][x] = c

# tyres: radial shading, light from upper-left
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
                edge = (dx * dx + dy * dy) ** 0.5
                if edge > 0.86:
                    c = mix(c, (8, 8, 10), (edge - 0.86) / 0.14)
            elif m == 'rim':
                c = mix((150, 112, 16), (255, 214, 92), lit)
            else:
                c = mix((88, 88, 96), (196, 196, 206), lit)
            c = mix(c, (0, 0, 0), 0.05 * hash_noise(x, y, 7))
            col[y][x] = c

# ground contact shadow
for x in range(14, 156):
    for y in range(97, 100):
        if mat[y][x] is None:
            put(x, y, 'shadow', (92, 78, 62))


# ------------------------------------------------------------------- fire
FLAME = dict(bx=118, by=72, top=22, wmax=16, lean=0.46)


def flame_intensity(x, y):
    f = FLAME
    if y > f['by'] or y < f['top']:
        return 0.0
    up = (f['by'] - y) / float(f['by'] - f['top'])      # 0 base -> 1 tip
    cx = f['bx'] + f['lean'] * (f['by'] - y)
    w = f['wmax'] * (1.0 - up) ** 0.62 + 1.5
    wob = (math.sin(y * 0.42) * 2.1 + math.sin(y * 0.19 + 1.3) * 3.0)
    d = abs(x - cx - wob) / w
    if d > 1.0:
        return 0.0
    v = (1.0 - d) * (1.0 - up * 0.55)
    v += (hash_noise(x, y, 11) - 0.5) * 0.30
    v += (hash_noise(x // 2, y // 2, 19) - 0.5) * 0.22
    return v


FIRE_BANDS = [(0.62, (255, 236, 170)), (0.46, (255, 206, 64)),
              (0.30, (255, 140, 26)), (0.15, (255, 74, 20)),
              (0.04, (198, 34, 12))]

for y in range(FLAME['top'] - 2, FLAME['by'] + 1):
    for x in range(W):
        v = flame_intensity(x, y)
        if v <= 0.04:
            continue
        for thr, c in FIRE_BANDS:
            if v >= thr:
                put(x, y, 'fire', c)
                break

# embers
for (ex, ey, s) in [(138, 30, 1), (150, 20, 2), (131, 40, 3), (158, 12, 4)]:
    put(ex, ey, 'fire', (255, 178, 70))
    put(ex + 1, ey, 'fire', (255, 150, 50))


# ------------------------------------------------------------------ smoke
SMOKE_PATH = [(142, 26, 7), (152, 20, 11), (164, 15, 15),
              (178, 10, 19), (194, 6, 23), (209, 3, 25)]

for (cx, cy, r) in SMOKE_PATH:
    for y in range(int(cy - r) - 2, int(cy + r) + 3):
        for x in range(int(cx - r) - 2, int(cx + r) + 3):
            if not (0 <= x < W and 0 <= y < H):
                continue
            if mat[y][x] == 'fire':
                continue
            dx, dy = x - cx, y - cy
            dist = (dx * dx + dy * dy) ** 0.5
            wob = (hash_noise(x // 2, y // 2, 23) - 0.5) * r * 0.55
            wob += math.sin(x * 0.5) * r * 0.08 + math.sin(y * 0.6) * r * 0.08
            if dist + wob > r:
                continue
            n = hash_noise(x // 2, y // 2, 29)
            n2 = hash_noise(x, y, 31)
            lit = max(0.0, 1.0 - ((dx + r * 0.3) ** 2 + (dy + r * 0.4) ** 2) ** 0.5 / (r * 1.5))
            base = mix((16, 16, 17), (74, 74, 78), lit * 0.85 + n * 0.3)
            base = mix(base, (0, 0, 0), 0.18 * n2)
            put(x, y, 'smoke', base)


# -------------------------------------------------------------- quantise
PALETTE = [
    (255, 255, 255), (238, 238, 242), (206, 206, 214), (168, 168, 178),
    (128, 128, 138), (92, 92, 100), (62, 62, 70), (40, 40, 46),
    (24, 24, 28), (12, 12, 14),
    (255, 160, 150), (255, 110, 96), (240, 64, 52), (212, 24, 18),
    (176, 8, 8), (140, 0, 0), (104, 0, 0), (72, 0, 0),
    (255, 240, 160), (255, 214, 60), (214, 164, 20), (150, 110, 10),
    (255, 232, 170), (255, 186, 60), (255, 132, 24), (226, 70, 18),
    (120, 170, 200), (40, 70, 92),
    (118, 100, 78),
]


def quant(c):
    best, bd = PALETTE[0], 1e9
    for p in PALETTE:
        d = (c[0] - p[0]) ** 2 * 0.30 + (c[1] - p[1]) ** 2 * 0.59 + (c[2] - p[2]) ** 2 * 0.11
        if d < bd:
            bd, best = d, p
    return best


grid = [[None] * W for _ in range(H)]
for y in range(H):
    for x in range(W):
        if col[y][x] is not None:
            grid[y][x] = '#%02x%02x%02x' % quant(col[y][x])


# -------------------------------------------------- run-length -> rects
runs = []          # (x, y, w, colour)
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

# merge vertically identical runs
runs.sort(key=lambda r: (r[0], r[2], r[3], r[1]))
merged = []
for r in runs:
    if merged:
        p = merged[-1]
        if p[0] == r[0] and p[2] == r[2] and p[3] == r[3] and p[1] + p[4] == r[1]:
            p[4] += 1
            continue
    merged.append([r[0], r[1], r[2], r[3], 1])

parts = []
for x, y, w, c, h in merged:
    parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="%s"/>' % (x, y, w, h, c))

out = ('<g transform="translate(%d,%d) scale(%d)" shape-rendering="crispEdges">\n'
       % (OX, OY, PX)) + ''.join(parts) + '\n</g>\n'

with open('car_layer.svg', 'w') as f:
    f.write(out)

print('rects:', len(merged), ' bytes:', len(out))
