"""Generate the light mode 8x8 Bayer ordered-dither aurora & sparkle wallpaper."""

import math
import os
import struct
import subprocess
import tempfile
import zlib

# Exact 8x8 Bayer threshold matrix (values 0..63)
BAYER_8 = [
    [ 0, 48, 12, 60,  3, 51, 15, 63],
    [32, 16, 44, 28, 35, 19, 47, 31],
    [ 8, 56,  4, 52, 11, 59,  7, 55],
    [40, 24, 36, 20, 43, 27, 39, 23],
    [ 2, 50, 14, 62,  1, 49, 13, 61],
    [34, 18, 46, 30, 33, 17, 45, 29],
    [10, 58,  6, 54,  9, 57,  5, 53],
    [42, 26, 38, 22, 41, 25, 37, 21],
]


def hex_to_rgba(h):
    if h == "transparent":
        return (0, 0, 0, 0)
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


# Light mode alabaster-sky palettes (crisp daylight counterpart to the dark aurora)
SKY_PALETTE = [hex_to_rgba(c) for c in ["#f4f6fc", "#e5ebfa", "#c3d0f2", "#8ba3e6", "#5865d6"]]
AURORA_PALETTE = [hex_to_rgba(c) for c in ["transparent", "#d8defa", "#a292f7", "#4f7cf5", "#273ea8"]]


def clamp(x, lo=0.0, hi=1.0):
    return lo if x < lo else (hi if x > hi else x)


def fract(x):
    return x - math.floor(x)


def hash2(ix, iy):
    return fract(math.sin(ix * 127.1 + iy * 311.7) * 43758.5453123)


def vnoise(x, y):
    ix, iy = math.floor(x), math.floor(y)
    fx, fy = x - ix, y - iy
    ux = fx * fx * (3.0 - 2.0 * fx)
    uy = fy * fy * (3.0 - 2.0 * fy)
    a = hash2(ix, iy)
    b = hash2(ix + 1, iy)
    c = hash2(ix, iy + 1)
    d = hash2(ix + 1, iy + 1)
    return a + (b - a) * ux + (c - a) * uy + (a - b - c + d) * ux * uy


def fbm(x, y, octaves=3):
    val, amp = 0.0, 0.5
    for _ in range(octaves):
        val += amp * vnoise(x, y)
        x = x * 2.03 + 11.7
        y = y * 2.03 + 7.3
        amp *= 0.5
    return val


def quantize_scalar_bayer8(val, cx, cy, palette):
    """Multi-stop ordered Bayer 8x8 scalar step quantizer."""
    v = clamp(val, 0.0, 1.0)
    n_seg = len(palette) - 1
    scaled = v * n_seg
    idx = int(scaled)
    if idx >= n_seg:
        return palette[-1]
    frac = scaled - idx
    thresh = (BAYER_8[cy & 7][cx & 7] + 0.5) / 64.0
    return palette[idx + 1] if frac > thresh else palette[idx]


def write_png(path, width, height, buf):
    def chunk(tag, data):
        crc = zlib.crc32(tag + data) & 0xffffffff
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", crc)

    raw = bytearray()
    stride = width * 4
    for y in range(height):
        raw.append(0)
        raw.extend(buf[y * stride:(y + 1) * stride])
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 6, 0, 0, 0)
    idat = zlib.compress(bytes(raw), level=6)
    png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)


def sparkle_field(u, v, t=6.0, gain=0.64):
    """3 parallax layers of crisp periwinkle/indigo daylight sparkles."""
    total = 0.0
    aspect = 16.0 / 9.0
    for fi in range(3):
        scale = 26.0 + fi * 18.0
        px = u * scale * aspect + t * (0.04 + fi * 0.03)
        py = v * scale
        ix, iy = math.floor(px), math.floor(py)
        fx, fy = px - ix - 0.5, py - iy - 0.5
        h = hash2(ix + fi * 71.3, iy + fi * 37.9)
        if h > 0.912:
            ox = (hash2(ix + 13.1, iy + 5.7) - 0.5) * 0.65
            oy = (hash2(ix + 29.4, iy + 41.2) - 0.5) * 0.65
            dist = math.hypot(fx - ox, fy - oy)
            twinkle = 0.6 + 0.4 * math.sin(t * (1.0 + 0.6 * fi) + h * 6.28318)
            rad = 0.24 - fi * 0.045
            s = math.exp(-(dist * dist) / (rad * rad * 0.28)) * twinkle
            total += s * (0.65 + 0.35 * hash2(ix + 99.1, iy + 3.7))
    return clamp(total * gain, 0.0, 1.0)


def aurora_field(u, v, t=6.0, curtains=3, height=0.62, spread=0.08, sway=1.1,
                 turbulence=0.6, rays=9.0, length=0.5, glow=1.0, intensity=0.72, shimmer=0.2):
    total = 0.0
    for k in range(curtains):
        fk = float(k)
        curve = (
            (fbm(u * 1.9 + fk * 3.7 + t * 0.04, fk * 5.1 + t * 0.05, 3) - 0.5) * 0.34 * sway
            + (vnoise(u * 4.8 + fk * 7.2 + t * 0.14, fk * 2.3 + t * 0.20) - 0.5) * 0.11 * turbulence
            + math.sin(u * 5.4 + fk * 2.1 + math.sin(t * 0.5) * 0.35) * 0.055 * sway
        )
        base_v = height + spread * fk + curve
        d = v - base_v

        edge = math.exp(-abs(d) * 95.0) * glow
        under = math.exp(d * 38.0) * 0.28 if d < 0.0 else 0.0

        if d >= 0.0:
            ray_n = vnoise(u * rays + fk * 4.3, v * 0.55 - t * 0.12 + fk * 1.9)
            ray_n2 = vnoise(u * rays * 2.35 + fk * 9.1, v * 0.35 - t * 0.08)
            ray = (ray_n ** 2.2) * 0.78 + (ray_n2 ** 3.0) * 0.55
            curt = math.exp(-d * 2.5 / max(0.05, length)) * (0.28 + 0.92 * ray)
        else:
            curt = 0.0

        shim = 1.0 - shimmer * 0.5 + shimmer * 0.5 * math.sin(u * 9.0 + fk * 2.7 + t * 0.3)
        atten = 1.0 - 0.55 * (fk / max(1.0, float(curtains - 1))) if curtains > 1 else 1.0
        total += (edge * 0.88 + under * 0.65 + curt * 0.72) * shim * atten
    return clamp(total * intensity, 0.0, 1.0)


def generate_light(out_path, out_w=1280, out_h=720, t=6.0, sky_cell=3, aur_cell=4, bloom_opacity=0.28):
    with tempfile.TemporaryDirectory() as tmp:
        sw, sh = out_w // sky_cell, out_h // sky_cell
        sky_buf = bytearray(sw * sh * 4)
        for cy in range(sh):
            v = 1.0 - (cy + 0.5) / sh
            for cx in range(sw):
                u = (cx + 0.5) / sw
                r, g, b, a = quantize_scalar_bayer8(sparkle_field(u, v, t), cx, sh - 1 - cy, SKY_PALETTE)
                idx = (cy * sw + cx) * 4
                sky_buf[idx:idx + 4] = bytes((r, g, b, a))
        sky_path = os.path.join(tmp, "sky_light.png")
        write_png(sky_path, sw, sh, sky_buf)

        aw, ah = out_w // aur_cell, out_h // aur_cell
        aur_buf = bytearray(aw * ah * 4)
        for cy in range(ah):
            v = 1.0 - (cy + 0.5) / ah
            for cx in range(aw):
                u = (cx + 0.5) / aw
                r, g, b, a = quantize_scalar_bayer8(aurora_field(u, v, t), cx, ah - 1 - cy, AURORA_PALETTE)
                idx = (cy * aw + cx) * 4
                aur_buf[idx:idx + 4] = bytes((r, g, b, a))
        aur_path = os.path.join(tmp, "aur_light.png")
        write_png(aur_path, aw, ah, aur_buf)

        # Soft pastel ink-glow halo behind the crisp aurora pixels (Over/Multiply style for light ground)
        os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
        subprocess.run([
            "magick",
            "(", sky_path, "-filter", "point", "-resize", f"{out_w}x{out_h}!", ")",
            "(", aur_path, "-resize", "50%", "-modulate", "100,125,100", "-blur", "0x7",
            "-resize", f"{out_w}x{out_h}!", "-channel", "A", "-evaluate", "multiply", f"{bloom_opacity:.2f}", "+channel", ")",
            "-compose", "Over", "-composite",
            "(", aur_path, "-filter", "point", "-resize", f"{out_w}x{out_h}!", ")",
            "-compose", "Over", "-composite",
            out_path,
        ], check=True)
    return os.path.getsize(out_path)


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    out = os.path.join(root, "assets", "home-astro-light.png")
    print(f"Wrote {out} ({generate_light(out)} bytes)")
