import math
from typing import Callable, List, Set, Tuple

RGB = Tuple[int, int, int]
RGBFloat = Tuple[float, float, float]
PutPixel = Callable[[int, int, RGB], None]
GetPixel = Callable[[int, int], RGB]


def _clamp_rgb(c: RGBFloat) -> RGB:
    return (
        max(0, min(255, int(round(c[0] * 255.0)))),
        max(0, min(255, int(round(c[1] * 255.0)))),
        max(0, min(255, int(round(c[2] * 255.0)))),
    )


def _lerp_color(c1: RGBFloat, c2: RGBFloat, t: float) -> RGB:
    t = max(0.0, min(1.0, t))
    return _clamp_rgb((
        c1[0] + (c2[0] - c1[0]) * t,
        c1[1] + (c2[1] - c1[1]) * t,
        c1[2] + (c2[2] - c1[2]) * t,
    ))


def _plot_8_circle_points(xc: int, yc: int, x: int, y: int, color: RGB, put_pixel: PutPixel) -> None:
    """8 points of the circle"""
    put_pixel(xc + x, yc + y, color)
    put_pixel(xc - x, yc + y, color)
    put_pixel(xc + x, yc - y, color)
    put_pixel(xc - x, yc - y, color)
    put_pixel(xc + y, yc + x, color)
    put_pixel(xc - y, yc + x, color)
    put_pixel(xc + y, yc - x, color)
    put_pixel(xc - y, yc - x, color)


def _draw_horizontal_span(x_left: int, x_right: int, y: int, color: RGB, put_pixel: PutPixel) -> None:
    for px in range(x_left, x_right + 1):
        put_pixel(px, y, color)


def midpoint_circle_outline(xc: int, yc: int, radius: int, color: RGB, put_pixel: PutPixel) -> None:
    """mid point circle alogrithm for Saturn's orbits"""
    if radius <= 0:
        put_pixel(xc, yc, color)
        return

    x = 0
    y = radius
    d = 1 - radius
    _plot_8_circle_points(xc, yc, x, y, color, put_pixel)

    while x < y:
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1
        _plot_8_circle_points(xc, yc, x, y, color, put_pixel)


def midpoint_filled_circle(
    xc: int,
    yc: int,
    radius: int,
    fill_color: RGB,
    put_pixel: PutPixel,
    highlight_shift: bool = True,
) -> None:
    """ Saturn's orbits """
    if radius <= 0:
        put_pixel(xc, yc, fill_color)
        return

    x = 0
    y = radius
    d = 1 - radius

    def fill_symmetric_rows(cx_off: int, cy_off: int) -> None:
        _draw_horizontal_span(xc - cx_off, xc + cx_off, yc + cy_off, fill_color, put_pixel)
        _draw_horizontal_span(xc - cx_off, xc + cx_off, yc - cy_off, fill_color, put_pixel)
        _draw_horizontal_span(xc - cy_off, xc + cy_off, yc + cx_off, fill_color, put_pixel)
        _draw_horizontal_span(xc - cy_off, xc + cy_off, yc - cx_off, fill_color, put_pixel)

    fill_symmetric_rows(x, y)
    while x < y:
        x += 1
        if d < 0:
            d += 2 * x + 1
        else:
            y -= 1
            d += 2 * (x - y) + 1
        fill_symmetric_rows(x, y)

    #sun light 
    if highlight_shift and radius >= 4:
        spec_color: RGB = (
            min(255, int(fill_color[0] * 1.25 + 25)),
            min(255, int(fill_color[1] * 1.25 + 25)),
            min(255, int(fill_color[2] * 1.25 + 25)),
        )
        hx = xc - max(1, radius // 4)
        hy = yc - max(1, radius // 4)
        hr = max(1, radius // 3)
        midpoint_filled_circle(hx, hy, hr, spec_color, put_pixel, highlight_shift=False)


def gouraud_shaded_sun(
    xc: int,
    yc: int,
    radius: int,
    core_color: RGBFloat,
    edge_color: RGBFloat,
    put_pixel: PutPixel,
) -> None:
    
    if radius <= 0:
        put_pixel(xc, yc, _clamp_rgb(core_color))
        return

    r_sq = float(radius * radius)
    for dy in range(-radius, radius + 1):
        max_dx = int(math.floor(math.sqrt(max(0.0, r_sq - dy * dy))))
        y = yc + dy
        for dx in range(-max_dx, max_dx + 1):
            dist = math.sqrt(dx * dx + dy * dy) / radius
            col = _lerp_color(core_color, edge_color, dist)
            put_pixel(xc + dx, y, col)


def parametric_ellipse_ring(
    xc: int,
    yc: int,
    rx_inner: int,
    ry_inner: int,
    rx_outer: int,
    ry_outer: int,
    tilt_rad: float,
    color: RGB,
    put_pixel: PutPixel,
) -> None:
    
    if rx_outer <= 0 or ry_outer <= 0:
        return

    cos_t = math.cos(tilt_rad)
    sin_t = math.sin(tilt_rad)
    rings = max(2, rx_outer - rx_inner)
    steps = max(90, rx_outer * 6)

    for r_step in range(rings + 1):
        t_r = r_step / float(rings)
        a = rx_inner + (rx_outer - rx_inner) * t_r
        b = ry_inner + (ry_outer - ry_inner) * t_r
        for i in range(steps):
            theta = 2.0 * math.pi * i / steps
            ex = a * math.cos(theta)
            ey = b * math.sin(theta)
            rx = ex * cos_t - ey * sin_t
            ry = ex * sin_t + ey * cos_t
            put_pixel(int(round(xc + rx)), int(round(yc + ry)), color)


def stack_flood_fill(
    get_pixel: GetPixel,
    put_pixel: PutPixel,
    seed_x: int,
    seed_y: int,
    boundary_color: RGB,
    fill_color: RGB,
    width: int,
    height: int,
) -> None:
    """Flood Fill باستخدام Stack صريح."""
    if boundary_color == fill_color:
        return

    stack: List[Tuple[int, int]] = [(seed_x, seed_y)]
    visited: Set[Tuple[int, int]] = set()

    while stack:
        x, y = stack.pop()
        if (x, y) in visited or x < 0 or x >= width or y < 0 or y >= height:
            continue

        c = get_pixel(x, y)
        if c == boundary_color or c == fill_color:
            continue

        visited.add((x, y))
        put_pixel(x, y, fill_color)

        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if (nx, ny) not in visited:
                stack.append((nx, ny))