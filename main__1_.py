import math
import random
from dataclasses import dataclass, field
from typing import List, Tuple

import pygame

from algo_draw import (
    RGB,
    gouraud_shaded_sun,
    midpoint_circle_outline,
    midpoint_filled_circle,
    parametric_ellipse_ring,
    stack_flood_fill,
)
from algo_math import ViewPipeline, apply_matrix, compose_right_to_left, rotate, translate

WIDTH, HEIGHT = 1000, 700
SPACE_BG: RGB = (10, 13, 22)
ORBIT_COLOR: RGB = (52, 64, 88)
TEXT_COLOR: RGB = (225, 232, 245)


@dataclass
class MoonBody:
    name: str
    radius: float
    distance: float
    speed: float
    color: RGB
    phase: float = 0.0


@dataclass
class PlanetBody:
    name: str
    radius: float
    orbit_radius: float
    orbit_speed: float
    color: RGB
    phase: float = 0.0
    has_ring: bool = False
    moons: List[MoonBody] = field(default_factory=list)


SOLAR_BODIES: List[PlanetBody] = [
    PlanetBody("Mercury", 1.7, 13.0, 1.55, (168, 162, 155), 0.3),
    PlanetBody("Venus", 2.9, 20.0, 1.15, (228, 185, 110), 1.7),
    PlanetBody(
        "Earth",
        3.3,
        28.5,
        0.95,
        (65, 138, 235),
        3.0,
        moons=[MoonBody("Moon", 0.95, 6.0, 4.0, (205, 205, 212), 0.5)],
    ),
    PlanetBody("Mars", 2.3, 37.0, 0.76, (218, 92, 62), 4.4),
    PlanetBody(
        "Jupiter",
        6.4,
        49.0,
        0.44,
        (210, 172, 128),
        1.1,
        moons=[
            MoonBody("Io", 1.0, 9.2, 4.8, (240, 215, 95), 0.2),
            MoonBody("Europa", 0.9, 11.4, 3.2, (200, 205, 215), 2.4),
        ],
    ),
    PlanetBody("Saturn", 5.2, 62.0, 0.30, (224, 196, 132), 5.1, has_ring=True),
    PlanetBody("Uranus", 3.8, 73.0, 0.22, (125, 205, 230), 2.2),
    PlanetBody("Neptune", 3.7, 83.0, 0.17, (62, 105, 225), 4.8),
]


def generate_starfield(count: int = 160) -> List[Tuple[float, float, RGB]]:
    rng = random.Random(42)
    stars: List[Tuple[float, float, RGB]] = []
    for _ in range(count):
        sx = rng.uniform(-160.0, 160.0)
        sy = rng.uniform(-120.0, 120.0)
        b = rng.randint(120, 240)
        stars.append((sx, sy, (b, b, min(255, b + 15))))
    return stars


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Solar System — Circle & Matrix Algorithms Lab")
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 15)

    def put_pixel(px: int, py: int, col: RGB) -> None:
        if 0 <= px < WIDTH and 0 <= py < HEIGHT:
            screen.set_at((px, py), col)

    stars = generate_starfield()
    sim_t = 0.0
    speed_mult = 1.0
    paused = False
    show_orbits = True
    show_controls = True 
    zoom = 1.0
    pan_x, pan_y = 0.0, 0.0

    running = True
    while running:
        dt = clock.tick(60) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key in (pygame.K_EQUALS, pygame.K_PLUS):
                    speed_mult = min(8.0, speed_mult * 1.4)
                elif event.key == pygame.K_MINUS:
                    speed_mult = max(0.2, speed_mult / 1.4)
                elif event.key == pygame.K_o:
                    show_orbits = not show_orbits
                elif event.key == pygame.K_h:
                    show_controls = not show_controls
                elif event.key == pygame.K_r:
                    zoom = 1.0
                    pan_x, pan_y = 0.0, 0.0
                    speed_mult = 1.0
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos
                top_guard = 34 if show_controls else 0
                if my > top_guard:
                    stack_flood_fill(
                        get_pixel=lambda px, py: screen.get_at((px, py))[:3],  # type: ignore[return-value]
                        put_pixel=put_pixel,
                        seed_x=mx,
                        seed_y=my,
                        boundary_color=ORBIT_COLOR,
                        fill_color=(18, 25, 42),
                        width=WIDTH,
                        height=HEIGHT,
                    )

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            pan_x -= 40.0 * dt / zoom
        if keys[pygame.K_RIGHT]:
            pan_x += 40.0 * dt / zoom
        if keys[pygame.K_UP]:
            pan_y += 40.0 * dt / zoom
        if keys[pygame.K_DOWN]:
            pan_y -= 40.0 * dt / zoom
        if keys[pygame.K_z]:
            zoom = min(3.2, zoom + 0.85 * dt)
        if keys[pygame.K_x]:
            zoom = max(0.45, zoom - 0.85 * dt)

        if not paused:
            sim_t += dt * speed_mult

        half_w = 92.0 / zoom
        half_h = (92.0 * (HEIGHT / WIDTH)) / zoom
        pipeline = ViewPipeline(
            win_xmin=pan_x - half_w,
            win_ymin=pan_y - half_h,
            win_xmax=pan_x + half_w,
            win_ymax=pan_y + half_h,
            vp_width=WIDTH,
            vp_height=HEIGHT,
        )

        screen.fill(SPACE_BG)

        # رسم النجوم عبر الـ 2D Pipeline
        for sx, sy, scol in stars:
            px, py = pipeline.world_to_screen((sx, sy))
            put_pixel(int(round(px)), int(round(py)), scol)

        # موقع الشمس ونصف قطرها بعد التحويل + تدرج Gouraud دائري
        sun_screen = pipeline.world_to_screen((0.0, 0.0))
        sun_sx, sun_sy = int(round(sun_screen[0])), int(round(sun_screen[1]))
        sun_sr = pipeline.world_radius_to_screen(7.4)
        gouraud_shaded_sun(
            sun_sx,
            sun_sy,
            sun_sr,
            core_color=(1.0, 0.92, 0.30),
            edge_color=(0.96, 0.36, 0.05),
            put_pixel=put_pixel,
        )

        
        for planet in SOLAR_BODIES:
            if show_orbits:
                orbit_sr = pipeline.world_radius_to_screen(planet.orbit_radius)
                midpoint_circle_outline(sun_sx, sun_sy, orbit_sr, ORBIT_COLOR, put_pixel)

            orbit_angle = planet.phase + planet.orbit_speed * sim_t
            
            planet_mat = compose_right_to_left(
                translate(planet.orbit_radius, 0.0),
                rotate(orbit_angle),
            )
            planet_world = apply_matrix(planet_mat, (0.0, 0.0))
            planet_screen = pipeline.world_to_screen(planet_world)
            px_i, py_i = int(round(planet_screen[0])), int(round(planet_screen[1]))
            pr_i = pipeline.world_radius_to_screen(planet.radius)

            midpoint_filled_circle(px_i, py_i, pr_i, planet.color, put_pixel)

            if planet.has_ring:
                parametric_ellipse_ring(
                    px_i,
                    py_i,
                    rx_inner=int(round(pr_i * 1.35)),
                    ry_inner=int(round(pr_i * 0.45)),
                    rx_outer=int(round(pr_i * 2.15)),
                    ry_outer=int(round(pr_i * 0.72)),
                    tilt_rad=math.radians(-22.0),
                    color=(205, 180, 125),
                    put_pixel=put_pixel,
                )

            for moon in planet.moons:
                moon_angle = moon.phase + moon.speed * sim_t
                moon_rel = apply_matrix(
                    compose_right_to_left(translate(moon.distance, 0.0), rotate(moon_angle)),
                    (0.0, 0.0),
                )
                moon_world = (planet_world[0] + moon_rel[0], planet_world[1] + moon_rel[1])
                moon_screen = pipeline.world_to_screen(moon_world)
                mx_i, my_i = int(round(moon_screen[0])), int(round(moon_screen[1]))
                mr_i = pipeline.world_radius_to_screen(moon.radius)
                midpoint_filled_circle(mx_i, my_i, mr_i, moon.color, put_pixel, highlight_shift=False)

        if show_controls:
            pygame.draw.rect(screen, (20, 25, 38), (0, 0, WIDTH, 32))
            info = (
                f"Speed: {speed_mult:.1f}x | Zoom: {zoom:.2f}x | "
                f"[H] Hide/Show [Space] Pause [+/-] Speed [Z/X] Zoom [Arrows] Pan [O] Orbits [R] Reset"
            )
            screen.blit(font.render(info, True, TEXT_COLOR), (12, 8))

        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()