import math
import pygame
from OpenGL.GL import (
    GL_AMBIENT,
    GL_AMBIENT_AND_DIFFUSE,
    GL_BLEND,
    GL_COLOR_BUFFER_BIT,
    GL_COLOR_MATERIAL,
    GL_DEPTH_BUFFER_BIT,
    GL_DEPTH_TEST,
    GL_DIFFUSE,
    GL_FRONT_AND_BACK,
    GL_LIGHT0,
    GL_LIGHTING,
    GL_MODELVIEW,
    GL_ONE_MINUS_SRC_ALPHA,
    GL_POSITION,
    GL_PROJECTION,
    GL_SMOOTH,
    GL_SPECULAR,
    GL_SRC_ALPHA,
    glBlendFunc,
    glClear,
    glClearColor,
    glColorMaterial,
    glEnable,
    glLightfv,
    glLoadIdentity,
    glMatrixMode,
    glShadeModel,
    glViewport,
)
from OpenGL.GLU import gluLookAt, gluPerspective


class SpaceGLContext:
   

    def __init__(self, width: int = 1280, height: int = 800, title: str = "3D Solar System - OpenGL") -> None:
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive integers.")

        self.width = int(width)
        self.height = int(height)

        pygame.init()
        pygame.font.init()
        self.screen = pygame.display.set_mode((self.width, self.height), pygame.OPENGL | pygame.DOUBLEBUF | pygame.RESIZABLE)
        pygame.display.set_caption(title)

        
        self.yaw: float = 28.0
        self.pitch: float = 24.0
        self.distance: float = 42.0
        self.target: list[float] = [0.0, 0.0, 0.0]

        self._init_gl()
        self.resize(self.width, self.height)

    def _init_gl(self) -> None:
        glClearColor(0.008, 0.012, 0.028, 1.0)
        glEnable(GL_DEPTH_TEST)
        glShadeModel(GL_SMOOTH)

       
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        
        glEnable(GL_LIGHTING)
        glEnable(GL_LIGHT0)
        glLightfv(GL_LIGHT0, GL_AMBIENT, [0.14, 0.14, 0.18, 1.0])
        glLightfv(GL_LIGHT0, GL_DIFFUSE, [1.0, 0.97, 0.90, 1.0])
        glLightfv(GL_LIGHT0, GL_SPECULAR, [0.45, 0.45, 0.42, 1.0])

        glEnable(GL_COLOR_MATERIAL)
        glColorMaterial(GL_FRONT_AND_BACK, GL_AMBIENT_AND_DIFFUSE)

    def resize(self, width: int, height: int) -> None:
        self.width = max(1, int(width))
        self.height = max(1, int(height))
        glViewport(0, 0, self.width, self.height)

        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        aspect = self.width / float(self.height)
        gluPerspective(45.0, aspect, 0.1, 450.0)

        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

    def apply_camera(self, sun_pos: tuple[float, float, float] = (0.0, 0.0, 0.0)) -> None:
        glMatrixMode(GL_MODELVIEW)
        glLoadIdentity()

        yaw_rad = math.radians(self.yaw)
        pitch_rad = math.radians(self.pitch)

        cam_x = self.target[0] + self.distance * math.cos(pitch_rad) * math.cos(yaw_rad)
        cam_y = self.target[1] + self.distance * math.sin(pitch_rad)
        cam_z = self.target[2] + self.distance * math.cos(pitch_rad) * math.sin(yaw_rad)

        gluLookAt(
            cam_x, cam_y, cam_z,
            self.target[0], self.target[1], self.target[2],
            0.0, 1.0, 0.0,
        )

        
        glLightfv(GL_LIGHT0, GL_POSITION, [sun_pos[0], sun_pos[1], sun_pos[2], 1.0])

    def begin_frame(self) -> None:
        glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    def end_frame(self) -> None:
        pygame.display.flip()