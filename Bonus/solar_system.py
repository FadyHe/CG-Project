from dataclasses import dataclass, field
import math
import numpy as np
from OpenGL.GL import (
    GL_DEPTH_BUFFER_BIT,
    GL_LIGHTING,
    GL_LINE_LOOP,
    GL_POINTS,
    GL_QUAD_STRIP,
    GL_TEXTURE_2D,
    glBegin,
    glBindTexture,
    glClear,
    glColor3f,
    glColor4f,
    glDisable,
    glEnable,
    glEnd,
    glLineWidth,
    glPointSize,
    glPopMatrix,
    glPushMatrix,
    glRotatef,
    glScalef,
    glTexCoord2f,
    glTranslatef,
    glVertex3f,
    glVertex3fv,
)
from OpenGL.GLU import GLU_FILL, gluDeleteQuadric, gluNewQuadric, gluQuadricTexture, gluSphere
from textures import generate_planet_texture, generate_ring_texture


@dataclass
class MoonSpec:
    name: str
    radius: float
    orbit_radius: float
    orbit_speed: float
    color: tuple[float, float, float]
    angle: float = 0.0


@dataclass
class PlanetSpec:
    name: str
    kind: str
    radius: float
    semi_major_x: float
    semi_major_z: float
    orbit_speed: float
    axial_tilt: float
    spin_speed: float
    orbit_color: tuple[float, float, float, float]
    has_rings: bool = False
    ring_inner: float = 0.0
    ring_outer: float = 0.0
    ring_tilt: float = 22.0
    moons: list[MoonSpec] = field(default_factory=list)
    orbit_angle: float = 0.0
    spin_angle: float = 0.0
    world_pos: tuple[float, float, float] = (0.0, 0.0, 0.0)
    tex_id: int = 0


class SolarSystemScene:
    """Renders the Sun in the center, orbiting planets with visible orbits, moons, rings, asteroids, and stars."""

    def __init__(self, seed: int = 42) -> None:
        self.sun_position = (0.0, 0.0, 0.0)
        self.sun_radius = 3.2
        self.sun_spin_angle = 0.0

        self._quadric = gluNewQuadric()
        gluQuadricTexture(self._quadric, True)

        self.sun_tex = generate_planet_texture("sun", seed=seed + 1, width=256, height=128)
        self.ring_tex = generate_ring_texture(width=256, height=16)

        self.planets: list[PlanetSpec] = [
            PlanetSpec(
                name="Mercury",
                kind="mercury",
                radius=0.45,
                semi_major_x=6.2,
                semi_major_z=6.0,
                orbit_speed=1.60,
                axial_tilt=0.03,
                spin_speed=12.0,
                orbit_color=(0.55, 0.55, 0.65, 0.35),
                orbit_angle=0.4,
            ),
            PlanetSpec(
                name="Venus",
                kind="venus",
                radius=0.82,
                semi_major_x=9.0,
                semi_major_z=8.8,
                orbit_speed=1.18,
                axial_tilt=177.0,
                spin_speed=-8.0,
                orbit_color=(0.82, 0.62, 0.35, 0.35),
                orbit_angle=1.8,
            ),
            PlanetSpec(
                name="Earth",
                kind="earth",
                radius=0.92,
                semi_major_x=12.6,
                semi_major_z=12.3,
                orbit_speed=0.88,
                axial_tilt=23.4,
                spin_speed=35.0,
                orbit_color=(0.30, 0.62, 1.00, 0.42),
                moons=[
                    MoonSpec(name="Moon", radius=0.25, orbit_radius=1.65, orbit_speed=3.4, color=(0.78, 0.80, 0.84), angle=0.7)
                ],
                orbit_angle=3.1,
            ),
            PlanetSpec(
                name="Mars",
                kind="mars",
                radius=0.62,
                semi_major_x=16.0,
                semi_major_z=15.6,
                orbit_speed=0.68,
                axial_tilt=25.2,
                spin_speed=33.0,
                orbit_color=(0.90, 0.42, 0.28, 0.38),
                moons=[
                    MoonSpec(name="Phobos", radius=0.12, orbit_radius=1.05, orbit_speed=4.8, color=(0.65, 0.58, 0.52), angle=1.2),
                    MoonSpec(name="Deimos", radius=0.09, orbit_radius=1.45, orbit_speed=2.6, color=(0.58, 0.54, 0.50), angle=3.8),
                ],
                orbit_angle=4.7,
            ),
            PlanetSpec(
                name="Jupiter",
                kind="jupiter",
                radius=2.15,
                semi_major_x=22.5,
                semi_major_z=21.8,
                orbit_speed=0.38,
                axial_tilt=3.1,
                spin_speed=65.0,
                orbit_color=(0.82, 0.68, 0.52, 0.35),
                moons=[
                    MoonSpec(name="Io", radius=0.22, orbit_radius=2.95, orbit_speed=4.2, color=(0.95, 0.85, 0.45), angle=0.2),
                    MoonSpec(name="Europa", radius=0.19, orbit_radius=3.55, orbit_speed=3.1, color=(0.82, 0.86, 0.92), angle=2.1),
                    MoonSpec(name="Ganymede", radius=0.28, orbit_radius=4.25, orbit_speed=2.1, color=(0.68, 0.65, 0.60), angle=4.4),
                ],
                orbit_angle=0.9,
            ),
            PlanetSpec(
                name="Saturn",
                kind="saturn",
                radius=1.78,
                semi_major_x=29.5,
                semi_major_z=28.6,
                orbit_speed=0.26,
                axial_tilt=26.7,
                spin_speed=58.0,
                orbit_color=(0.88, 0.78, 0.55, 0.38),
                has_rings=True,
                ring_inner=2.25,
                ring_outer=3.85,
                ring_tilt=26.7,
                moons=[
                    MoonSpec(name="Titan", radius=0.26, orbit_radius=4.45, orbit_speed=2.3, color=(0.90, 0.68, 0.32), angle=1.5),
                ],
                orbit_angle=2.5,
            ),
            PlanetSpec(
                name="Uranus",
                kind="uranus",
                radius=1.22,
                semi_major_x=36.0,
                semi_major_z=35.0,
                orbit_speed=0.18,
                axial_tilt=97.8,
                spin_speed=-42.0,
                orbit_color=(0.45, 0.82, 0.90, 0.35),
                orbit_angle=3.9,
            ),
            PlanetSpec(
                name="Neptune",
                kind="neptune",
                radius=1.18,
                semi_major_x=42.0,
                semi_major_z=41.0,
                orbit_speed=0.13,
                axial_tilt=28.3,
                spin_speed=45.0,
                orbit_color=(0.30, 0.52, 0.95, 0.38),
                orbit_angle=5.4,
            ),
        ]

        for idx, planet in enumerate(self.planets):
            planet.tex_id = generate_planet_texture(planet.kind, seed=seed + 10 * (idx + 1), width=256, height=128)
            self._update_planet_position(planet)

        # Starfield points on a large background shell
        rng = np.random.default_rng(seed + 777)
        num_stars = 2200
        u = rng.uniform(0.0, 2.0 * math.pi, num_stars).astype(np.float32)
        v = rng.uniform(-1.0, 1.0, num_stars).astype(np.float32)
        radii = rng.uniform(110.0, 195.0, num_stars).astype(np.float32)
        sin_phi = np.sqrt(np.clip(1.0 - v * v, 0.0, 1.0))

        self.star_positions = np.column_stack([
            radii * sin_phi * np.cos(u),
            radii * v,
            radii * sin_phi * np.sin(u),
        ]).astype(np.float32)

        brightness = rng.uniform(0.55, 1.0, num_stars).astype(np.float32)
        tint = rng.uniform(0.82, 1.0, (num_stars, 3)).astype(np.float32)
        self.star_colors = np.clip(brightness[:, None] * tint, 0.0, 1.0).astype(np.float32)

        # Asteroid belt between Mars (16.0) and Jupiter (22.5)
        num_asteroids = 420
        self.ast_radii = rng.uniform(18.0, 20.4, num_asteroids).astype(np.float32)
        self.ast_angles = rng.uniform(0.0, 2.0 * math.pi, num_asteroids).astype(np.float32)
        self.ast_speeds = rng.uniform(0.45, 0.62, num_asteroids).astype(np.float32)
        self.ast_heights = rng.normal(0.0, 0.35, num_asteroids).astype(np.float32)
        self.ast_sizes = rng.uniform(0.06, 0.16, num_asteroids).astype(np.float32)
        self.ast_shades = rng.uniform(0.42, 0.72, num_asteroids).astype(np.float32)

    def _update_planet_position(self, planet: PlanetSpec) -> None:
        x = planet.semi_major_x * math.cos(planet.orbit_angle)
        z = planet.semi_major_z * math.sin(planet.orbit_angle)
        planet.world_pos = (x, 0.0, z)

    def update(self, dt: float, time_scale: float = 1.0) -> None:
        """Advances orbital angles, planetary rotation, moons, and asteroid belt."""
        sim_dt = max(0.0, dt) * time_scale
        self.sun_spin_angle = (self.sun_spin_angle + 10.0 * sim_dt) % 360.0

        for planet in self.planets:
            planet.orbit_angle = (planet.orbit_angle + planet.orbit_speed * sim_dt) % (2.0 * math.pi)
            planet.spin_angle = (planet.spin_angle + planet.spin_speed * sim_dt) % 360.0
            self._update_planet_position(planet)

            for moon in planet.moons:
                moon.angle = (moon.angle + moon.orbit_speed * sim_dt) % (2.0 * math.pi)

        self.ast_angles = (self.ast_angles + self.ast_speeds * sim_dt) % (2.0 * np.pi)

    def draw(self, show_orbits: bool = True) -> None:
        """Draws the full solar system scene."""
        self._draw_starfield()

        if show_orbits:
            self._draw_orbits()

        self._draw_sun()
        self._draw_asteroids()

        for planet in self.planets:
            self._draw_planet_and_moons(planet)

    def _draw_starfield(self) -> None:
        glDisable(GL_LIGHTING)
        glPointSize(1.8)
        glBegin(GL_POINTS)
        for pos, col in zip(self.star_positions, self.star_colors):
            glColor3f(float(col[0]), float(col[1]), float(col[2]))
            glVertex3fv(pos)
        glEnd()
        glEnable(GL_LIGHTING)

    def _draw_orbits(self, segments: int = 180) -> None:
        """Draws clean elliptical orbital paths around the Sun."""
        glDisable(GL_LIGHTING)
        glLineWidth(1.25)

        for planet in self.planets:
            r, g, b, a = planet.orbit_color
            glColor4f(r, g, b, a)
            glBegin(GL_LINE_LOOP)
            for i in range(segments):
                theta = (2.0 * math.pi * i) / segments
                ox = planet.semi_major_x * math.cos(theta)
                oz = planet.semi_major_z * math.sin(theta)
                glVertex3f(ox, 0.0, oz)
            glEnd()

        glLineWidth(1.0)
        glEnable(GL_LIGHTING)

    def _draw_sun(self) -> None:
        """Draws the glowing Sun centered at (0, 0, 0)."""
        glDisable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.sun_tex)

        glPushMatrix()
        glTranslatef(*self.sun_position)
        glRotatef(90.0, 1.0, 0.0, 0.0)
        glRotatef(self.sun_spin_angle, 0.0, 0.0, 1.0)
        glColor3f(1.0, 0.94, 0.78)
        gluSphere(self._quadric, self.sun_radius, 48, 48)
        glPopMatrix()

        glDisable(GL_TEXTURE_2D)

        
        glPushMatrix()
        glTranslatef(*self.sun_position)
        glColor4f(1.0, 0.72, 0.25, 0.14)
        gluSphere(self._quadric, self.sun_radius * 1.18, 36, 36)
        glPopMatrix()

        glEnable(GL_LIGHTING)

    def _draw_planet_and_moons(self, planet: PlanetSpec) -> None:
        px, py, pz = planet.world_pos

        glPushMatrix()
       
        glTranslatef(px, py, pz)
        glRotatef(-planet.axial_tilt, 0.0, 0.0, 1.0)

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, planet.tex_id)
        glPushMatrix()
        glRotatef(90.0, 1.0, 0.0, 0.0)
        glRotatef(planet.spin_angle, 0.0, 0.0, 1.0)
        glColor3f(1.0, 1.0, 1.0)
        gluSphere(self._quadric, planet.radius, 36, 36)
        glPopMatrix()
        glDisable(GL_TEXTURE_2D)

        if planet.has_rings:
            self._draw_planetary_ring(planet.ring_inner, planet.ring_outer, planet.ring_tilt)

        glPopMatrix()

        
        for moon in planet.moons:
            mx = px + moon.orbit_radius * math.cos(moon.angle)
            mz = pz + moon.orbit_radius * math.sin(moon.angle)

            glPushMatrix()
            glTranslatef(mx, py, mz)
            glColor3f(*moon.color)
            gluSphere(self._quadric, moon.radius, 18, 18)
            glPopMatrix()

    def _draw_planetary_ring(self, inner_r: float, outer_r: float, tilt_deg: float, segments: int = 72) -> None:
        glDisable(GL_LIGHTING)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.ring_tex)

        glPushMatrix()
        glRotatef(tilt_deg * 0.35, 1.0, 0.0, 0.0)
        glColor4f(1.0, 0.96, 0.86, 0.88)

        glBegin(GL_QUAD_STRIP)
        for i in range(segments + 1):
            ang = (2.0 * math.pi * i) / segments
            ca = math.cos(ang)
            sa = math.sin(ang)
            u = i / float(segments)

            glTexCoord2f(0.0, u)
            glVertex3f(inner_r * ca, 0.0, inner_r * sa)

            glTexCoord2f(1.0, u)
            glVertex3f(outer_r * ca, 0.0, outer_r * sa)
        glEnd()

        glPopMatrix()
        glDisable(GL_TEXTURE_2D)
        glEnable(GL_LIGHTING)

    def _draw_asteroids(self) -> None:
        xs = self.ast_radii * np.cos(self.ast_angles)
        zs = self.ast_radii * np.sin(self.ast_angles)

        for x, y, z, size, shade in zip(xs, self.ast_heights, zs, self.ast_sizes, self.ast_shades):
            glPushMatrix()
            glTranslatef(float(x), float(y), float(z))
            glScalef(float(size), float(size * 0.75), float(size * 0.9))
            glColor3f(float(shade), float(shade * 0.96), float(shade * 0.90))
            gluSphere(self._quadric, 1.0, 8, 8)
            glPopMatrix()

    def cleanup(self) -> None:
        if self._quadric:
            gluDeleteQuadric(self._quadric)
            self._quadric = None