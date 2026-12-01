import math
import numpy as np
from PIL import Image
from OpenGL.GL import (
    GL_CLAMP_TO_EDGE,
    GL_LINEAR,
    GL_LINEAR_MIPMAP_LINEAR,
    GL_REPEAT,
    GL_RGB,
    GL_RGBA,
    GL_TEXTURE_2D,
    GL_TEXTURE_MAG_FILTER,
    GL_TEXTURE_MIN_FILTER,
    GL_TEXTURE_WRAP_S,
    GL_TEXTURE_WRAP_T,
    GL_UNSIGNED_BYTE,
    glBindTexture,
    glGenTextures,
    glTexImage2D,
    glTexParameteri,
)


def _smooth_periodic_noise(width: int, height: int, seed: int, octaves: int = 4) -> np.ndarray:

    rng = np.random.default_rng(seed)
    total = np.zeros((height, width), dtype=np.float32)
    weight_sum = 0.0

    for octave in range(octaves):
        freq_x = max(2, 4 * (2 ** octave))
        freq_y = max(2, 2 * (2 ** octave))
        amp = 0.5 ** octave

        grid = rng.random((freq_y, freq_x), dtype=np.float32)

        u = np.linspace(0.0, freq_x, width, endpoint=False, dtype=np.float32)
        v = np.linspace(0.0, freq_y, height, endpoint=False, dtype=np.float32)

        x0 = np.floor(u).astype(np.int32) % freq_x
        x1 = (x0 + 1) % freq_x
        fx = u - np.floor(u)
        sx = fx * fx * (3.0 - 2.0 * fx)

        y0 = np.floor(v).astype(np.int32)
        y1 = np.minimum(y0 + 1, freq_y - 1)
        fy = v - np.floor(v)
        sy = fy * fy * (3.0 - 2.0 * fy)

       
        top = grid[y0[:, None], x0[None, :]] * (1.0 - sx[None, :]) + grid[y0[:, None], x1[None, :]] * sx[None, :]
        bot = grid[y1[:, None], x0[None, :]] * (1.0 - sx[None, :]) + grid[y1[:, None], x1[None, :]] * sx[None, :]
        layer = top * (1.0 - sy[:, None]) + bot * sy[:, None]

        total += layer * amp
        weight_sum += amp

    return np.clip(total / max(weight_sum, 1e-6), 0.0, 1.0)


def _upload_pil_texture(img: Image.Image, wrap_s: int = GL_REPEAT, wrap_t: int = GL_CLAMP_TO_EDGE) -> int:
    """Uploads a PIL Image to an OpenGL 2D texture and returns the texture ID."""
    mode = "RGBA" if img.mode == "RGBA" else "RGB"
    gl_fmt = GL_RGBA if mode == "RGBA" else GL_RGB
    rgba_img = img.convert(mode).transpose(Image.FLIP_TOP_BOTTOM)
    data = rgba_img.tobytes()
    w, h = rgba_img.size

    tex_id = glGenTextures(1)
    glBindTexture(GL_TEXTURE_2D, tex_id)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_S, wrap_s)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_WRAP_T, wrap_t)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
    glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
    glTexImage2D(GL_TEXTURE_2D, 0, gl_fmt, w, h, 0, gl_fmt, GL_UNSIGNED_BYTE, data)
    return int(tex_id)


def generate_planet_texture(kind: str, seed: int, width: int = 256, height: int = 128) -> int:
    """Creates realistic procedural textures for the Sun and planets."""
    n1 = _smooth_periodic_noise(width, height, seed=seed, octaves=4)
    n2 = _smooth_periodic_noise(width, height, seed=seed + 97, octaves=3)
    lat = np.linspace(-1.0, 1.0, height, dtype=np.float32)[:, None]
    lon = np.linspace(0.0, 2.0 * math.pi, width, endpoint=False, dtype=np.float32)[None, :]

    rgb = np.zeros((height, width, 3), dtype=np.float32)

    if kind == "sun":
        granules = 0.65 * n1 + 0.35 * n2
        hot = np.clip((granules - 0.35) * 1.8, 0.0, 1.0)
        rgb[..., 0] = 255.0
        rgb[..., 1] = np.clip(120.0 + 135.0 * hot, 0.0, 255.0)
        rgb[..., 2] = np.clip(20.0 + 165.0 * (hot ** 2.2), 0.0, 255.0)

    elif kind == "mercury":
        base = 0.55 * n1 + 0.45 * n2
        craters = np.clip((n2 - 0.58) * 2.5, 0.0, 0.35)
        val = np.clip(95.0 + 95.0 * base - 70.0 * craters, 35.0, 210.0)
        rgb[..., 0] = val * 1.03
        rgb[..., 1] = val * 1.00
        rgb[..., 2] = val * 0.95

    elif kind == "venus":
        swirl = 0.5 + 0.5 * np.sin(lat * 6.0 + n1 * 4.5 + 0.4 * np.cos(lon))
        mix = 0.5 * swirl + 0.5 * n2
        rgb[..., 0] = np.clip(195.0 + 50.0 * mix, 0.0, 255.0)
        rgb[..., 1] = np.clip(145.0 + 65.0 * mix, 0.0, 255.0)
        rgb[..., 2] = np.clip(75.0 + 45.0 * mix, 0.0, 255.0)

    elif kind == "earth":
        continent_field = 0.65 * n1 + 0.35 * n2 - 0.12 * (lat ** 2)
        is_land = continent_field > 0.52
        polar_ice = (np.abs(lat) + 0.15 * (n2 - 0.5)) > 0.86

        # Ocean
        ocean_r = 14.0 + 18.0 * n2
        ocean_g = 52.0 + 45.0 * n2
        ocean_b = 125.0 + 65.0 * n2

        # Land 
        land_r = 45.0 + 85.0 * n1
        land_g = 95.0 + 75.0 * (1.0 - np.abs(n1 - 0.55))
        land_b = 35.0 + 35.0 * n2

        rgb[..., 0] = np.where(is_land, land_r, ocean_r)
        rgb[..., 1] = np.where(is_land, land_g, ocean_g)
        rgb[..., 2] = np.where(is_land, land_b, ocean_b)

        # Clouds layer 
        clouds = np.clip((n2 - 0.54) * 2.6, 0.0, 0.75)
        rgb = rgb * (1.0 - clouds[..., None]) + 245.0 * clouds[..., None]

        # Polar ice caps
        rgb = np.where(polar_ice[..., None], [238.0, 244.0, 250.0], rgb)

    elif kind == "mars":
        rust = 0.6 * n1 + 0.4 * n2
        dark_patch = np.clip((n2 - 0.55) * 2.2, 0.0, 0.45)
        rgb[..., 0] = np.clip(165.0 + 65.0 * rust - 65.0 * dark_patch, 45.0, 235.0)
        rgb[..., 1] = np.clip(72.0 + 42.0 * rust - 35.0 * dark_patch, 25.0, 145.0)
        rgb[..., 2] = np.clip(45.0 + 25.0 * rust - 20.0 * dark_patch, 15.0, 95.0)

    elif kind == "jupiter":
        bands = 0.5 + 0.5 * np.sin(lat * 18.0 + n1 * 3.2)
        fine = 0.5 + 0.5 * np.cos(lat * 36.0 + n2 * 5.0)
        t = 0.65 * bands + 0.35 * fine
        rgb[..., 0] = np.clip(165.0 + 65.0 * t, 0.0, 255.0)
        rgb[..., 1] = np.clip(135.0 + 65.0 * (1.0 - 0.4 * np.abs(t - 0.5)), 0.0, 255.0)
        rgb[..., 2] = np.clip(105.0 + 75.0 * (1.0 - t), 0.0, 255.0)

    elif kind == "saturn":
        bands = 0.5 + 0.5 * np.sin(lat * 14.0 + n1 * 1.8)
        rgb[..., 0] = np.clip(195.0 + 42.0 * bands, 0.0, 255.0)
        rgb[..., 1] = np.clip(172.0 + 40.0 * bands, 0.0, 255.0)
        rgb[..., 2] = np.clip(122.0 + 35.0 * bands, 0.0, 255.0)

    elif kind == "uranus":
        bands = 0.5 + 0.5 * np.sin(lat * 8.0 + n1 * 1.1)
        rgb[..., 0] = np.clip(115.0 + 45.0 * bands, 0.0, 255.0)
        rgb[..., 1] = np.clip(195.0 + 40.0 * bands, 0.0, 255.0)
        rgb[..., 2] = np.clip(215.0 + 35.0 * bands, 0.0, 255.0)

    elif kind == "neptune":
        bands = 0.5 + 0.5 * np.sin(lat * 12.0 + n1 * 2.4)
        storm = np.clip((n2 - 0.68) * 3.0, 0.0, 0.4)
        rgb[..., 0] = np.clip(45.0 + 35.0 * bands, 0.0, 255.0)
        rgb[..., 1] = np.clip(85.0 + 65.0 * bands, 0.0, 255.0)
        rgb[..., 2] = np.clip(185.0 + 60.0 * bands - 40.0 * storm, 0.0, 255.0)

    else:
        val = 110.0 + 80.0 * n1
        rgb[..., 0] = val
        rgb[..., 1] = val
        rgb[..., 2] = val

    img = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    return _upload_pil_texture(img, wrap_s=GL_REPEAT, wrap_t=GL_CLAMP_TO_EDGE)


def generate_ring_texture(width: int = 256, height: int = 16) -> int:
    """Generates a radial RGBA texture for planetary rings (e.g., Saturn) with Cassini-like gaps."""
    u = np.linspace(0.0, 1.0, width, dtype=np.float32)
    
    gap = 1.0 - 0.78 * np.exp(-((u - 0.62) / 0.035) ** 2)
    fine = 0.75 + 0.25 * np.sin(u * 90.0) * np.cos(u * 37.0)
    edge_fade = np.sin(np.pi * u) ** 0.35

    alpha = np.clip(gap * fine * edge_fade * 215.0, 0.0, 235.0)
    r = np.clip(210.0 + 32.0 * fine, 0.0, 255.0)
    g = np.clip(188.0 + 30.0 * fine, 0.0, 255.0)
    b = np.clip(148.0 + 25.0 * fine, 0.0, 255.0)

    rgba = np.zeros((height, width, 4), dtype=np.uint8)
    rgba[..., 0] = r.astype(np.uint8)[None, :]
    rgba[..., 1] = g.astype(np.uint8)[None, :]
    rgba[..., 2] = b.astype(np.uint8)[None, :]
    rgba[..., 3] = alpha.astype(np.uint8)[None, :]

    img = Image.fromarray(rgba, mode="RGBA")
    return _upload_pil_texture(img, wrap_s=GL_CLAMP_TO_EDGE, wrap_t=GL_REPEAT)