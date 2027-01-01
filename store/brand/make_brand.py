"""Draws the EPIC logo and banner as SVG. Letters are custom shapes bulged to fill a circle."""
import math

RED, CREAM, INK, SUN = "#F23D1D", "#FFF3DC", "#2A0B12", "#FFB81C"


def arc(cx, cy, rx, ry, a0, a1, n=24):
    return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
             cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# Each letter: (width, [closed outlines]) with y running from -1 (top) to 1 (bottom).
S = 88
LETTERS = [
    (196, [[(0, -1), (196, -1), (196, -.56), (S, -.56), (S, -.21), (178, -.21), (178, .21),
            (S, .21), (S, .56), (196, .56), (196, 1), (0, 1)]]),
    (214, [[(0, -1)] + arc(118, -.36, 96, .64, -90, 0) + arc(118, -.30, 96, .64, 0, 90)
           + [(S, .34), (S, 1), (0, 1)],
           [(S, -.60)] + arc(112, -.40, 18, .20, -90, 0) + arc(112, -.26, 18, .20, 0, 90)
           + [(S, -.06)]]),
    (S, [[(0, -1), (S, -1), (S, 1), (0, 1)]]),
    (200, [[(200, -1)] + arc(100, -.40, 100, .60, -90, -180) + arc(100, .40, 100, .60, 180, 90)
           + [(200, 1), (200, .52)] + arc(112, .34, 24, .18, 90, 180)
           + arc(112, -.34, 24, .18, 180, 270) + [(200, -.52)]]),
]
GAP = 18
W = sum(w for w, _ in LETTERS) + GAP * 3


def dense(pts, step=4):
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
        n = max(1, int(abs(x1 - x0) / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out


def height(x, side, mid):
    return side + (mid - side) * math.cos(math.pi * (x / W - .5))


def word(side=150, mid=305):
    """Path data for EPIC centred on 0,0."""
    d, x0 = "", 0
    for w, loops in LETTERS:
        for loop in loops:
            p = [(x0 + x - W / 2, y * height(x0 + x, side, mid)) for x, y in dense(loop)]
            d += "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in p) + "Z"
        x0 += w + GAP
    return d


def svg(w, h, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" '
            f'width="{w}" height="{h}">{body}</svg>')


def lockup(cx, cy, s, fill=CREAM, shadow=INK, depth=20):
    d = word()
    drop = "".join(f'<path d="{d}" transform="translate(0 {i})"/>' for i in range(2, depth + 1, 2))
    return (f'<g transform="translate({cx} {cy}) scale({s})" fill-rule="evenodd">'
            f'<g fill="{shadow}">{drop}</g><path d="{d}" fill="{fill}"/></g>')


def lens(cx, cy, rx, ry, fill):
    k = ry * 4 / 3
    return (f'<path d="M{cx-rx} {cy}C{cx-rx*.45} {cy-k} {cx+rx*.45} {cy-k} {cx+rx} {cy}'
            f'C{cx+rx*.45} {cy+k} {cx-rx*.45} {cy+k} {cx-rx} {cy}Z" fill="{fill}"/>')


def banner(w, h, s):
    """The word's own outline echoes outward, like a shout."""
    cx, cy, out = w / 2, h / 2, f'<rect width="{w}" height="{h}" fill="{RED}"/>'
    rings = [(3.9, INK), (3.35, RED), (2.85, SUN), (2.35, RED), (1.9, INK), (1.48, RED)]
    for k, c in rings:
        out += lens(cx, cy, W * .62 * s * k, 330 * s * (1 + (k - 1) * .62), c)
    return svg(w, h, out + lockup(cx, cy - 8 * s, s))


FILES = {
    "epic-logo": svg(1024, 1024, f'<rect width="1024" height="1024" fill="{RED}"/>' + lockup(512, 502, 1.1)),
    "epic-wordmark": svg(800, 680, lockup(400, 328, 1, fill=RED)),
    "epic-banner-wide": banner(1920, 640, .78),
    "epic-banner-16x9": banner(1920, 1080, .98),
}
if __name__ == "__main__":
    for name, s in FILES.items():
        open(name + ".svg", "w").write(s)
