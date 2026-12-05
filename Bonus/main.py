import pygame
from OpenGL.GL import (
    GL_DEPTH_TEST,
    GL_LIGHTING,
    GL_MODELVIEW,
    GL_PROJECTION,
    glDisable,
    glEnable,
    glLoadIdentity,
    glMatrixMode,
    glOrtho,
    glPopMatrix,
    glPushMatrix,
)
from gl_core import SpaceGLContext
from solar_system import SolarSystemScene


def draw_hud(width: int, height: int, font: pygame.font.Font, lines: list[str]) -> None:
    """Renders a crisp semi-transparent text overlay on top of the OpenGL scene."""
    if not lines:
        return

    padding = 10
    line_surfaces = [font.render(text, True, (235, 242, 255)) for text in lines]
    box_w = max(surf.get_width() for surf in line_surfaces) + padding * 2
    box_h = sum(surf.get_height() for surf in line_surfaces) + padding * 2 + (len(line_surfaces) - 1) * 3

    panel = pygame.Surface((box_w, box_h), pygame.SRCALPHA)
    panel.fill((8, 14, 28, 165))

    y_cursor = padding
    for surf in line_surfaces:
        panel.blit(surf, (padding, y_cursor))
        y_cursor += surf.get_height() + 3

    panel_rgba = pygame.image.tostring(panel, "RGBA", True)

    glDisable(GL_LIGHTING)
    glDisable(GL_DEPTH_TEST)

    glMatrixMode(GL_PROJECTION)
    glPushMatrix()
    glLoadIdentity()
    glOrtho(0, width, 0, height, -1, 1)

    glMatrixMode(GL_MODELVIEW)
    glPushMatrix()
    glLoadIdentity()

    from OpenGL.GL import glDrawPixels, glRasterPos2i, GL_RGBA, GL_UNSIGNED_BYTE
    glRasterPos2i(12, height - box_h - 12)
    glDrawPixels(box_w, box_h, GL_RGBA, GL_UNSIGNED_BYTE, panel_rgba)

    glPopMatrix()
    glMatrixMode(GL_PROJECTION)
    glPopMatrix()
    glMatrixMode(GL_MODELVIEW)

    glEnable(GL_DEPTH_TEST)
    glEnable(GL_LIGHTING)

def main() -> None:
    ctx = SpaceGLContext(width=1280, height=800, title="Realistic Solar System - OpenGL")
    scene = SolarSystemScene(seed=42)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 16)

    paused = False
    show_orbits = True
    show_hud = True
    time_scale = 1.0
    focus_index = -1  

    dragging = False
    last_mouse = (0, 0)
    running = True

    focus_keys = {
        pygame.K_0: -1,
        pygame.K_1: 0,
        pygame.K_2: 1,
        pygame.K_3: 2,
        pygame.K_4: 3,
        pygame.K_5: 4,
        pygame.K_6: 5,
        pygame.K_7: 6,
        pygame.K_8: 7,
    }

    while running:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.VIDEORESIZE:
                ctx.resize(event.w, event.h)
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_o:
                    show_orbits = not show_orbits
                elif event.key == pygame.K_h:
                    show_hud = not show_hud
                elif event.key in (pygame.K_PLUS, pygame.K_EQUALS, pygame.K_KP_PLUS):
                    time_scale = min(10.0, round(time_scale + 0.25, 2))
                elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                    time_scale = max(0.0, round(time_scale - 0.25, 2))
                elif event.key in focus_keys:
                    idx = focus_keys[event.key]
                    if idx < len(scene.planets):
                        focus_index = idx
                        if idx == -1:
                            ctx.distance = 42.0
                        else:
                            ctx.distance = max(4.5, scene.planets[idx].radius * 4.5)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:
                    dragging = True
                    last_mouse = event.pos
                elif event.button == 4:
                    ctx.distance = max(2.0, ctx.distance * 0.9)
                elif event.button == 5:
                    ctx.distance = min(180.0, ctx.distance * 1.1)
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                dragging = False
            elif event.type == pygame.MOUSEMOTION and dragging:
                dx = event.pos[0] - last_mouse[0]
                dy = event.pos[1] - last_mouse[1]
                last_mouse = event.pos
                ctx.yaw += dx * 0.35
                ctx.pitch = max(-85.0, min(85.0, ctx.pitch + dy * 0.35))

        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            ctx.yaw -= 65.0 * dt
        if keys[pygame.K_RIGHT]:
            ctx.yaw += 65.0 * dt
        if keys[pygame.K_UP]:
            ctx.pitch = min(85.0, ctx.pitch + 65.0 * dt)
        if keys[pygame.K_DOWN]:
            ctx.pitch = max(-85.0, ctx.pitch - 65.0 * dt)
        if keys[pygame.K_w]:
            ctx.distance = max(2.0, ctx.distance - 24.0 * dt)
        if keys[pygame.K_s]:
            ctx.distance = min(180.0, ctx.distance + 24.0 * dt)

        if not paused:
            scene.update(dt, time_scale=time_scale)

        if 0 <= focus_index < len(scene.planets):
            focused = scene.planets[focus_index]
            ctx.target = list(focused.world_pos)
            focus_label = focused.name
        else:
            ctx.target = list(scene.sun_position)
            focus_label = "Sun (System Center)"

        ctx.begin_frame()
        ctx.apply_camera(sun_pos=scene.sun_position)
        scene.draw(show_orbits=show_orbits)

        if show_hud:
            status = "PAUSED" if paused else f"Speed: {time_scale:.2f}x"
            hud_lines = [
                f"Focus: {focus_label} | {status} | FPS: {clock.get_fps():.0f}",
                "Drag / Arrows: Orbit Camera | Scroll / W-S: Zoom | Space: Pause",
                "O: Toggle Orbits | 0: Sun Center | 1-8: Focus Planets | H: Hide HUD",
            ]
            draw_hud(ctx.width, ctx.height, font, hud_lines)
        ctx.end_frame()

    scene.cleanup()
    pygame.quit()


if __name__ == "__main__":
    main()