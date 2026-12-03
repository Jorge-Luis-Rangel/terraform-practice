"""Vectorized 2D Perlin noise generation rendered to PNG."""

import io

import numpy as np
from PIL import Image


def _fade(t):
    return t * t * t * (t * (t * 6 - 15) + 10)


def perlin(width, height, scale, rng):
    """Single octave of Perlin noise in roughly [-1, 1], shape (height, width)."""
    cells_x = int(np.ceil(width / scale)) + 1
    cells_y = int(np.ceil(height / scale)) + 1

    angles = rng.uniform(0, 2 * np.pi, (cells_y + 1, cells_x + 1))
    gradients = np.stack((np.cos(angles), np.sin(angles)), axis=-1)

    ys, xs = np.mgrid[0:height, 0:width] / scale
    x0 = xs.astype(int)
    y0 = ys.astype(int)
    fx = xs - x0
    fy = ys - y0

    def dot(ix, iy, dx, dy):
        g = gradients[iy, ix]
        return g[..., 0] * dx + g[..., 1] * dy

    n00 = dot(x0, y0, fx, fy)
    n10 = dot(x0 + 1, y0, fx - 1, fy)
    n01 = dot(x0, y0 + 1, fx, fy - 1)
    n11 = dot(x0 + 1, y0 + 1, fx - 1, fy - 1)

    u = _fade(fx)
    v = _fade(fy)
    nx0 = n00 + u * (n10 - n00)
    nx1 = n01 + u * (n11 - n01)
    return (nx0 + v * (nx1 - nx0)) * np.sqrt(2)


def fractal_noise(width, height, scale=64.0, octaves=4, persistence=0.5, seed=None):
    """Sum several octaves of Perlin noise and normalize to [0, 1]."""
    rng = np.random.default_rng(seed)
    total = np.zeros((height, width))
    amplitude = 1.0
    max_amplitude = 0.0
    for _ in range(octaves):
        total += amplitude * perlin(width, height, max(scale, 1.0), rng)
        max_amplitude += amplitude
        amplitude *= persistence
        scale /= 2
    total /= max_amplitude
    return (total - total.min()) / (np.ptp(total) or 1.0)


def noise_png(**kwargs):
    """Return Perlin noise as grayscale PNG bytes."""
    data = fractal_noise(**kwargs)
    image = Image.fromarray((data * 255).astype(np.uint8), mode="L")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()
