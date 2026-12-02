"""tree.py: a Christmas tree in ASCII dots.

  python3 tree.py 12.5         print frame t
  python3 tree.py 12.5 f.png   save it as dots
  python3 tree.py --gif t.gif  the whole 20 s loop
  python3 tree.py --hud        counters, 30 fps
"""
import json
import sys
from pathlib import Path

import numpy as np

COLS, ROWS = 120, 144        # one cell = 9 px
RAMP = " .:-=+*#%@"          # dim to bright
FPS, LOOP = 30, 20.0
SPIN = 2 * np.pi / LOOP      # one turn a loop
TILT = .2                    # we look down a bit
SCALE, FOOT = 39.5, 114     # cells a metre; foot row
rng = np.random.default_rng(456)

# when each part arrives (seconds)
T_GROW = (1.5, 6.0)          # branches, low to high
T_TRUNK = 6.0
T_GARLAND = (6.3, 7.6)
T_BALLS = (7.7, 9.5)
T_LIGHTS = (8.2, 11.5)
T_RUDY, T_GIFTS = 10.0, 10.3
T_STAR, T_HELLO = 12.0, 12.9
T_FOLD = 19.4                # full until here, then
FOLD = .55                   # it sinks in the last .55 s

GREEN, DEEP = (.2, .72, .3), (.05, .3, .12)
RED, GOLD = (.92, .2, .16), (1., .78, .2)
WHITE, BLUE = (1., 1., 1.), (.35, .6, 1.)
WARM, BARK = (1., .82, .45), (.5, .3, .15)
HELLO = "MERRY CHRISTMAS 2026"


# --- the canvas: a colour per cell ----------------
def put(img, x, y, rgb):
    """Light the cells under points (x, y), in
    cells. A later point paints over an earlier."""
    c = np.round(np.asarray(x)).astype(int)
    r = np.round(np.asarray(y)).astype(int)
    c, r = np.atleast_1d(c), np.atleast_1d(r)
    rgb = np.broadcast_to(rgb, (len(c), 3))
    ok = (c >= 0) & (c < COLS) & (r >= 0) & (r < ROWS)
    img[r[ok], c[ok]] = rgb[ok]


def place(p, turn=0.):
    """3D points (metres, y up, the tree's foot at
    0) to cells: turn about the trunk, look down
    by TILT, far points first (painter's order)."""
    c, s = np.cos(turn), np.sin(turn)
    x = p[:, 0] * c + p[:, 2] * s
    z = -p[:, 0] * s + p[:, 2] * c
    y = p[:, 1] * np.cos(TILT) - z * np.sin(TILT)
    o = np.argsort(z)
    near = .65 + .35 * (z[o] + 1.5) / 3
    return (60 + SCALE * x[o], FOOT - SCALE * y[o],
            o, near)


def turn(p, a):
    """Turn points about the trunk by a radians."""
    c, s = np.cos(a), np.sin(a)
    return np.c_[p[:, 0] * c + p[:, 2] * s, p[:, 1],
                 -p[:, 0] * s + p[:, 2] * c]


def ball(c, r, n, rgb):
    """A filled ball of n points."""
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    v *= rng.random((n, 1)) ** .3
    return np.asarray(c) + r * v, np.tile(rgb, (n, 1))


def box(c, w, h, d, a, body, ribbon, n=1400):
    """A present: points on a box's faces, a ribbon
    crossing its top and sides, turned by a."""
    p = rng.random((n, 3)) * 2 - 1
    face = rng.integers(0, 3, n)
    p[np.arange(n), face] = np.where(
        face == 1, 1, rng.choice([-1, 1], n))
    band = (abs(p[:, 0]) < .14) | (abs(p[:, 2]) < .14)
    col = np.where(band[:, None], ribbon, body)
    p = p * (w / 2, h / 2, d / 2) + (0, h / 2, 0)
    c_, s_ = np.cos(a), np.sin(a)
    p = np.c_[p[:, 0] * c_ + p[:, 2] * s_, p[:, 1],
              -p[:, 0] * s_ + p[:, 2] * c_]
    return p + c, col


GIFTS = [  # angle, w, h, d, body, ribbon
    (.3, .42, .34, .36, RED, GOLD),
    (1.35, .32, .24, .3, GOLD, RED),
    (2.4, .44, .3, .34, GREEN, RED),
    (3.5, .34, .4, .32, BLUE, WHITE),
    (4.6, .4, .26, .38, RED, WHITE),
    (5.6, .3, .32, .3, WHITE, RED)]


# --- the night ------------------------------------
SKY = rng.random((3, 300)) * [[COLS], [96], [6.3]]
dice = np.random.default_rng(25)       # the snow's
SKY = np.c_[SKY, dice.random((3, 350))  # own dice
            * [[COLS], [100], [6.3]]]
FLAKES = dice.random((4, 140)) * [[COLS], [ROWS],
                                  [6.3], [1]]
FIELD = dice.random((ROWS - 78, COLS))  # the snow


def stars(img, t):
    x, y, phase = SKY
    a = .4 + .35 * np.sin(np.pi * t + phase)
    put(img, x, y, a[:, None] * WHITE)


def snow(img, t):
    """A faint field of snow on the ground, and
    flakes falling: one or two screens a loop, so
    the last frame meets the first."""
    g = (.1 + .12 * FIELD) * np.linspace(
        .7, 1.2, len(FIELD))[:, None]
    img[78:] = g[:, :, None] * (.75, .82, 1.)
    x, y, phase, k = FLAKES
    v = ROWS / LOOP * (1 + (k > .6))  # rows a second
    y = (y + v * t) % ROWS
    x = x + 1.5 * np.sin(TAU * t / 5 + phase)
    put(img, x % COLS, y, (.45 + .3 * k)[:, None]
        * WHITE)


# --- the tree's outline ---------------------------
Y0, Y1, R0 = .3, 2.3, .8     # low branches, tip, width
TAU = 2 * np.pi


def radius(y):
    """The tree's outline: widest low, 0 at the tip."""
    return R0 * np.clip((Y1 - y) / (Y1 - Y0), 0, 1)


def rank(key):
    return np.argsort(np.argsort(key)) / len(key)


# --- the floor and the ring -----------------------
def ground(img):
    """The floor: rows of dim dots in perspective,
    fading with distance."""
    x, z = np.meshgrid(np.arange(-7, 7, .1),
                       np.arange(-9, 3, .45))
    p = np.c_[x.ravel(), x.ravel() * 0, z.ravel()]
    cx, cy, o, near = place(p)
    g = .1 + .22 * np.clip(near, 0, 1)
    put(img, cx, cy, g[:, None] * (.6, .7, 1.))


def ring(img, t):
    """Where the tree stands: a ring of white dots
    that turns with it, before it grows and after
    it sinks back (so the end meets the start)."""
    g = max(np.clip(1 - (t - T_GROW[0]) / 1.0, 0, 1),
            fold(t))
    if g <= 0:
        return
    a = np.linspace(0, TAU, 160, endpoint=False)
    p = R0 * np.c_[np.cos(a), a * 0, np.sin(a)]
    x, y, o, near = place(turn(p, SPIN * t))
    glow = .7 + .3 * np.cos((a[o] - TAU * t) / 2) ** 16
    put(img, x, y, g * glow[:, None] * WHITE)


# --- the parts: points, colours, arrival times -----
def tree_model():
    """Layers of drooping branches, low and long to
    high and short, some tips snowy, a dark core so
    nothing shows through, then the trunk."""
    pts, rgb, tips = [], [], []
    for k, y in enumerate(np.linspace(Y0, Y1, 22)):
        u = (y - Y0) / (Y1 - Y0)
        n = int(7 + 11 * (1 - u))         # branches
        for a in TAU * (np.arange(n) + .5 * rng.random(n)) \
                / n + .7 * k:
            L = radius(y) * rng.uniform(.85, 1.1) + .05
            s = rng.random(int(30 + 260 * L)) ** .7 * L
            side = rng.normal(0, .02 + .06 * s / L)
            p = np.c_[s * np.cos(a) - side * np.sin(a),
                      y + .05 * s - .22 * s ** 2,
                      s * np.sin(a) + side * np.cos(a)]
            pts.append(p)
            g = np.array(GREEN) * rng.uniform(.6, 1.2,
                                              (len(s), 1))
            snow = (s > .8 * L) & (rng.random(len(s)) < .08)
            rgb.append(np.where(snow[:, None], WHITE, g))
            tips.append(p[s > .85 * L])
    m = 6000                              # the core
    y = Y0 + (Y1 - Y0) * rng.random(m)
    a = TAU * rng.random(m)
    r = .6 * radius(y)
    pts.append(np.c_[r * np.cos(a), y, r * np.sin(a)])
    rgb.append(np.tile(DEEP, (m, 1)))
    p, rgb = np.concatenate(pts), np.concatenate(rgb)
    on = T_GROW[0] + np.diff(T_GROW) * rank(p[:, 1])
    m = 900                               # the trunk
    y, a = Y0 * rng.random(m), TAU * rng.random(m)
    trunk = np.c_[.12 * np.cos(a), y, .12 * np.sin(a)]
    return (np.r_[p, trunk], np.r_[rgb, np.tile(BARK,
            (m, 1))], np.r_[on, np.full(m, T_TRUNK)],
            np.concatenate(tips))


def garland_model():
    """A gold spiral, 3.5 turns, sagging between
    the points where it hangs; drawn upwards."""
    u = np.linspace(0, 1, 2400)
    y = Y0 + .1 + (Y1 - Y0 - .4) * u
    a = TAU * 3.5 * u
    y = y - .07 * np.abs(np.sin(a * 2.5))
    r = radius(y) + .06
    p = np.c_[r * np.cos(a), y, r * np.sin(a)]
    on = T_GARLAND[0] + np.diff(T_GARLAND) * u
    return p, np.tile(GOLD, (len(u), 1)), on


def baubles_model(k=34):
    """34 baubles on the branches, red and gold, each
    popping on at its own time."""
    pts, rgb, on = [], [], []
    for i, t0 in enumerate(np.sort(rng.uniform(
            *T_BALLS, k))):
        y = Y0 + .1 + (Y1 - Y0 - .4) * rng.random()
        a = i * 2.4 + rng.random() * .4  # spread round
        c = (radius(y) + .02) * np.array(
            [np.cos(a), 0, np.sin(a)]) + (0, y - .04, 0)
        p, col = ball(c, .07, 80, RED if i % 2 else GOLD)
        pts.append(p)
        rgb.append(col)
        on.append(np.full(80, t0))
    return np.concatenate(pts), np.concatenate(rgb), \
        np.concatenate(on)


def lights_model(tips, k=170):
    """170 fairy lights on branch tips, most warm,
    some white, switching on one by one."""
    p = tips[rng.choice(len(tips), k, replace=False)]
    rgb = np.where(rng.random((k, 1)) < .8, WARM, WHITE)
    on = np.sort(rng.uniform(*T_LIGHTS, k))
    return p, rgb, on


def rudy_model(path=None):
    """Rudy, our duck, baked to points from his
    3D model, in a Santa hat, at the foot of
    the tree among the presents."""
    d = np.load(path or Path(__file__).with_name("rudy_points.npz"))
    keep = ~np.isin(d["part"], ["Icosphere", "tuft"])
    k = .3                                # his size
    pts = d["xyz"][keep] * k
    rgb = d["rgb"][keep] ** (1 / 2.2)   # to sRGB
    h = rng.random((900, 2))
    up, ang = h[:, 0], h[:, 1] * TAU
    r = .34 * (1 - up)
    hat = k / .58 * np.c_[r * np.cos(ang) - .16 * up ** 2,
                      1.1 + .56 * up, r * np.sin(ang)]
    hat_rgb = np.where(up[:, None] < .15, WHITE, RED)
    hat_rgb[up > .93] = WHITE             # pompom
    p, rgb = np.r_[pts, hat], np.r_[rgb, hat_rgb]
    a = -.35                              # face us
    p = np.c_[p[:, 0] * np.cos(a) + p[:, 2] * np.sin(a),
              p[:, 1] - p[:, 1].min(),
              -p[:, 0] * np.sin(a) + p[:, 2] * np.cos(a)]
    p = p + (.8, 0, 1.3)
    on = T_RUDY + .8 * rank(p[:, 1])
    return p, rgb, on


def gifts_model():
    """Six presents round the foot of the tree, built
    one after another, bottom up."""
    pts, rgb, on = [], [], []
    for i, (a, w, h, d, body, rib) in enumerate(GIFTS):
        c = 1.1 * np.array([np.cos(a), 0, np.sin(a)])
        p, col = box(c, w, h, d, a, body, rib)
        pts.append(p)
        rgb.append(col)
        on.append(T_GIFTS + .3 * i + .4 * rank(p[:, 1]))
    return np.concatenate(pts), np.concatenate(rgb), \
        np.concatenate(on)


# --- the star, the greeting -----------------------
def star(img, t):
    """The star on top: it bursts white, long beams
    of light falling on it from above, then it
    settles to gold, the beams faint."""
    if t < T_STAR or fold(t) >= 1:
        return
    tip = place(np.array([[0., Y1 + .12, 0.]]))
    cx, cy = tip[0][0], tip[1][0]
    flash = np.clip(1 - (t - T_STAR) / 1.5, 0, 1) ** 2
    g = 1 - fold(t)
    col = g * (np.array(GOLD) + (1 - np.array(GOLD))
               * flash)
    for deg in (90, 65, 115, 40, 140, 0, 180):
        a = -np.radians(deg)              # the beams
        s = np.arange(6, min(45, cy / max(.01,
                      -np.sin(a))), 1.)
        fade = (1 - s / 46) ** .6
        b = g * (.12 + .88 * flash) * fade
        put(img, cx + s * np.cos(a), cy + s * np.sin(a),
            b[:, None] * (1, .95, .8))
    y, x = np.mgrid[-6:7, -6:7]
    a = np.arctan2(y, x) + np.pi / 2
    r = (2.6 + 1.9 * np.cos(5 * a)) * (1 + .3 * flash)
    inside = np.hypot(x, y) <= r          # five points
    put(img, cx + x[inside], cy + y[inside], col)


def hello(txt, t, row=129):
    """The greeting, a letter every 0.2 s;
    the letters fall away from T_FOLD."""
    n = int(np.clip((t - T_HELLO) / .2, 0, len(HELLO)))
    col = (COLS - 3 * len(HELLO)) // 2
    drop = max(0., t - T_FOLD) * 60
    for i, ch in enumerate(HELLO[:n]):
        r = int(row + drop * (1 + i % 3))
        if ch != " " and r < ROWS:
            txt[r][col + 3 * i] = ch


# --- one frame ------------------------------------
TREE, TREE_RGB, TREE_ON, TIPS = tree_model()
PARTS = [(TREE, TREE_RGB, TREE_ON), garland_model(),
         baubles_model(), lights_model(TIPS),
         gifts_model()]
RUDY = rudy_model()


def frame(t):
    img = np.zeros((ROWS, COLS, 3))
    txt = [[None] * COLS for _ in range(ROWS)]
    snow(img, t)
    stars(img, t)
    ground(img)
    ring(img, t)
    pts = [turn(p, SPIN * t) for p, _, _ in PARTS]
    rgb = [c for _, c, _ in PARTS]
    on = [o for _, _, o in PARTS]
    p, c, o = RUDY                         # he stays
    pts, rgb, on = (np.concatenate(pts + [p]),
                    np.concatenate(rgb + [c]),
                    np.concatenate(on + [o]))
    x, y, i, near = place(pts)
    seen = t >= on[i]                      # arrived
    hot = np.clip(1 - (t - on[i]) / .25, 0, 1)  # new
    col = rgb[i] * np.clip(near, 0, 1)[:, None]
    col = col + (1 - col) * hot[:, None]
    sink = fold(t)                         # the fold
    y = y + sink * SCALE * pts[i, 1] * np.cos(TILT)
    if sink < 1:                           # all gone
        put(img, x[seen], y[seen],
            (1 - sink) * col[seen])
    star(img, t)
    hello(txt, t)
    for r, row in enumerate(txt):          # a letter
        for c_, ch in enumerate(row):      # replaces
            if ch:                         # its dots
                img[r - 1:r + 4, c_ - 1:c_ + 5] = 0
    lit = (t >= PARTS[3][2]).sum()
    hud = {"t": round(t, 2),
           "rotation": round(float(np.degrees(
               SPIN * t)) % 360, 2),
           "lights": int(round(lit * (1 - sink))),
           "dots": int((img.max(2) > .05).sum())}
    return img, txt, hud


# --- the loop point -------------------------------
def fold(t):
    """0 until T_FOLD, then 1 by the loop point:
    everything sinks back into the ring."""
    u = np.clip((t - T_FOLD) / FOLD, 0, 1)
    return u * u * (3 - 2 * u)


# --- the output -----------------------------------
def ascii_art(img, txt):
    b = img.max(2)
    rows = []
    for r in range(ROWS):
        rows.append("".join(
            txt[r][c] or RAMP[int(b[r, c] * 9.99)]
            for c in range(COLS)))
    return "\n".join(rows)


def dots_png(img, txt, path, cell=9):
    dots_image(img, txt, cell).save(path)


def dots_image(img, txt, cell=9):
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (COLS * cell, ROWS * cell),
                   (12, 18, 38))
    d = ImageDraw.Draw(im)
    for r, c in zip(*np.nonzero(img.max(2) > .05)):
        rad = cell * .46 * np.sqrt(img[r, c].max())
        x, y = (c + .5) * cell, (r + .5) * cell
        d.ellipse((x - rad, y - rad, x + rad, y + rad),
                  fill=tuple(int(255 * v)
                             for v in img[r, c]))
    for r in range(ROWS):
        for c in range(COLS):
            if txt[r][c]:
                d.text((c * cell, r * cell), txt[r][c],
                       fill=(255, 210, 90))
    return im


def gif(path, fps=15, cell=5):
    """The whole loop as an animated GIF."""
    n = int(LOOP * fps)
    ims = []
    for f in range(n):
        img, txt, _ = frame(f / fps)
        ims.append(dots_image(img, txt, cell))
        print(f"\rframe {f + 1}/{n}", end="", flush=True)
    ims[0].save(path, save_all=True, append_images=ims[1:],
                duration=round(1000 / fps), loop=0)
    print(f"\nsaved {path}")


if __name__ == "__main__":
    if sys.argv[1:2] == ["--gif"]:
        gif(sys.argv[2] if sys.argv[2:] else "tree.gif")
    elif sys.argv[1:] == ["--hud"]:
        for f in range(int(LOOP * FPS)):
            print(json.dumps(frame(f / FPS)[2]))
    else:
        t = float(sys.argv[1]) if sys.argv[1:] else 10.
        img, txt, hud = frame(t)
        if len(sys.argv) > 2:
            dots_png(img, txt, sys.argv[2])
        else:
            print(ascii_art(img, txt))
        print(hud)
