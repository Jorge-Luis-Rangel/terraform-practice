"""Top-down city map (streets and buildings) driven by Perlin noise.

The noise field acts as a "density" map: where it is high, blocks are
subdivided into smaller blocks and filled with taller, tightly packed
buildings (downtown); where it is low, blocks stay large and buildings are
sparse and short (outskirts).
"""

import io

import numpy as np
from PIL import Image, ImageDraw

from app.perlin import fractal_noise

ASPHALT = (52, 54, 58)
LANE_MARK = (214, 186, 82)
SIDEWALK = (178, 174, 166)
SHADOW = (92, 90, 88)
ROOF_LOW = np.array([206, 196, 178])
ROOF_HIGH = np.array([96, 112, 138])

MIN_BLOCK = 36
MAX_BLOCK = 180


def _lerp(a, b, t):
    return a + (b - a) * t


def _density_at(density, x0, y0, x1, y1):
    h, w = density.shape
    cx = min(max(int((x0 + x1) / 2), 0), w - 1)
    cy = min(max(int((y0 + y1) / 2), 0), h - 1)
    return float(density[cy, cx])


def _split_blocks(rect, depth, density, rng, blocks, streets):
    """Recursively cut a rectangle with streets until blocks are small enough."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    d = _density_at(density, *rect)
    target = _lerp(MAX_BLOCK, MIN_BLOCK, d ** 1.5)
    street = max(3, 14 - 3 * depth)

    min_length = MIN_BLOCK + street
    if (w <= target and h <= target) or max(w, h) < min_length:
        blocks.append((rect, d))
        return

    # Cut across the longer side so blocks stay roughly square.
    vertical = w > h if abs(w - h) > 8 else rng.random() < 0.5
    if (w if vertical else h) < min_length:
        vertical = not vertical
    length = w if vertical else h
    cut = int(length * rng.uniform(0.35, 0.65))
    half = street // 2

    if vertical:
        sx = x0 + cut
        streets.append(((sx - half, y0, sx + half, y1), True))
        a, b = (x0, y0, sx - half, y1), (sx + half, y0, x1, y1)
    else:
        sy = y0 + cut
        streets.append(((x0, sy - half, x1, sy + half), False))
        a, b = (x0, y0, x1, sy - half), (x0, sy + half, x1, y1)

    _split_blocks(a, depth + 1, density, rng, blocks, streets)
    _split_blocks(b, depth + 1, density, rng, blocks, streets)


def _split_lots(rect, lot_size, rng, lots, gap=2):
    """Subdivide a block into building lots."""
    x0, y0, x1, y1 = rect
    w, h = x1 - x0, y1 - y0
    if w <= lot_size and h <= lot_size or min(w, h) < 2 * 6 + gap:
        lots.append(rect)
        return
    vertical = w >= h
    length = w if vertical else h
    cut = int(length * rng.uniform(0.3, 0.7))
    if vertical:
        sx = x0 + cut
        _split_lots((x0, y0, sx, y1), lot_size, rng, lots, gap)
        _split_lots((sx + gap, y0, x1, y1), lot_size, rng, lots, gap)
    else:
        sy = y0 + cut
        _split_lots((x0, y0, x1, sy), lot_size, rng, lots, gap)
        _split_lots((x0, sy + gap, x1, y1), lot_size, rng, lots, gap)


def generate_city(width=512, height=512, scale=160.0, seed=None):
    """Render a city map and return a PIL RGB image."""
    rng = np.random.default_rng(seed)
    density = fractal_noise(
        width, height, scale=scale, octaves=3, persistence=0.5, seed=seed
    )

    blocks, streets = [], []
    _split_blocks((0, 0, width, height), 0, density, rng, blocks, streets)

    image = Image.new("RGB", (width, height), ASPHALT)
    draw = ImageDraw.Draw(image)

    # Dashed center line on main avenues.
    for (sx0, sy0, sx1, sy1), vertical in streets:
        if (sx1 - sx0 if vertical else sy1 - sy0) < 10:
            continue
        if vertical:
            cx = (sx0 + sx1) // 2
            for y in range(sy0, sy1, 12):
                draw.line([(cx, y), (cx, min(y + 6, sy1))], fill=LANE_MARK)
        else:
            cy = (sy0 + sy1) // 2
            for x in range(sx0, sx1, 12):
                draw.line([(x, cy), (min(x + 6, sx1), cy)], fill=LANE_MARK)

    buildings = []
    for (bx0, by0, bx1, by1), d in blocks:
        draw.rectangle([bx0, by0, bx1 - 1, by1 - 1], fill=SIDEWALK)
        inner = (bx0 + 3, by0 + 3, bx1 - 3, by1 - 3)
        if inner[2] - inner[0] < 4 or inner[3] - inner[1] < 4:
            continue

        lots = []
        lot_size = _lerp(16, 40, d)
        _split_lots(inner, lot_size, rng, lots)
        occupancy = _lerp(0.45, 0.98, d)
        for lx0, ly0, lx1, ly1 in lots:
            if rng.random() > occupancy:
                continue
            setback = int(rng.integers(0, 3)) if d < 0.5 else 0
            rect = (lx0 + setback, ly0 + setback, lx1 - setback, ly1 - setback)
            if rect[2] - rect[0] < 3 or rect[3] - rect[1] < 3:
                continue
            tall = min(1.0, max(0.0, d ** 2 * rng.uniform(0.6, 1.4)))
            buildings.append((rect, tall))

    # Shadows first so they never cover a neighbouring roof.
    for (x0, y0, x1, y1), tall in buildings:
        off = int(1 + tall * 7)
        draw.rectangle([x0 + off, y0 + off, x1 - 1 + off, y1 - 1 + off], fill=SHADOW)

    for (x0, y0, x1, y1), tall in buildings:
        base = _lerp(ROOF_LOW, ROOF_HIGH, tall) + rng.integers(-10, 11, 3)
        roof = tuple(int(c) for c in np.clip(base, 0, 255))
        edge = tuple(max(c - 30, 0) for c in roof)
        draw.rectangle([x0, y0, x1 - 1, y1 - 1], fill=roof, outline=edge)
        # Rooftop detail (AC unit / stairwell) on bigger buildings.
        if x1 - x0 > 14 and y1 - y0 > 14:
            px = int(rng.integers(x0 + 3, x1 - 8))
            py = int(rng.integers(y0 + 3, y1 - 8))
            draw.rectangle([px, py, px + 4, py + 4], fill=edge)

    return image


def city_png(**kwargs):
    """Return the generated city as PNG bytes."""
    buffer = io.BytesIO()
    generate_city(**kwargs).save(buffer, format="PNG")
    return buffer.getvalue()
