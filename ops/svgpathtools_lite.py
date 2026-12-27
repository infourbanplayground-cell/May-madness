"""The few SVG path commands the HEADLINERS mark uses, as polygons."""
import re


def polys(d, n=10):
    out, cur, x, y, sx, sy = [], [], 0, 0, 0, 0
    for c, a in re.findall(r"([MLHVQCZ])([^MLHVQCZ]*)", d):
        v = [float(q) for q in re.findall(r"-?\d*\.?\d+", a)]
        if c == "Z":
            if len(cur) > 2: out.append(cur[:-1] if cur[0] == cur[-1] else cur)
            cur = []; x, y = sx, sy
        elif c == "M": x, y = v[:2]; sx, sy = x, y; cur = [(x, y)]; cur += [(v[i], v[i + 1]) for i in range(2, len(v), 2)]; x, y = cur[-1]
        elif c == "L": cur += [(v[i], v[i + 1]) for i in range(0, len(v), 2)]; x, y = cur[-1]
        elif c == "H":
            for q in v: x = q; cur.append((x, y))
        elif c == "V":
            for q in v: y = q; cur.append((x, y))
        elif c == "Q":
            for i in range(0, len(v), 4):
                a_, b, e, f = v[i:i + 4]; cur += [((1 - t) ** 2 * x + 2 * t * (1 - t) * a_ + t * t * e, (1 - t) ** 2 * y + 2 * t * (1 - t) * b + t * t * f) for t in (k / n for k in range(1, n + 1))]; x, y = e, f
        elif c == "C":
            for i in range(0, len(v), 6):
                a_, b, e, f, g, h = v[i:i + 6]; cur += [((1 - t) ** 3 * x + 3 * t * (1 - t) ** 2 * a_ + 3 * t * t * (1 - t) * e + t ** 3 * g, (1 - t) ** 3 * y + 3 * t * (1 - t) ** 2 * b + 3 * t * t * (1 - t) * f + t ** 3 * h) for t in (k / n for k in range(1, n + 1))]; x, y = g, h
    return out
