import math
from dataclasses import dataclass
from typing import List, Optional, Tuple

Vec2 = Tuple[float, float]
Vec3 = Tuple[float, float, float]
Mat3 = List[List[float]]


def identity() -> Mat3:
    return [
        [1.0, 0.0, 0.0],
        [0.0, 1.0, 0.0],
        [0.0, 0.0, 1.0],
    ]


def mat_mul(A: Mat3, B: Mat3) -> Mat3:
    """multipliging two matrics A*B"""
    return [
        [sum(A[i][k] * B[k][j] for k in range(3)) for j in range(3)]
        for i in range(3)
    ]


def compose_right_to_left(*matrices: Mat3) -> Mat3:
    """right to left rule"""
    acc = identity()
    for m in matrices:
        acc = mat_mul(m, acc)
    return acc


def mat_vec_mul(M: Mat3, v: Vec3) -> Vec3:
    x = M[0][0] * v[0] + M[0][1] * v[1] + M[0][2] * v[2]
    y = M[1][0] * v[0] + M[1][1] * v[1] + M[1][2] * v[2]
    w = M[2][0] * v[0] + M[2][1] * v[1] + M[2][2] * v[2]
    return (x, y, w)


def apply_matrix(M: Mat3, pt: Vec2) -> Vec2:
    x, y, w = mat_vec_mul(M, (pt[0], pt[1], 1.0))
    if abs(w) > 1e-9 and w != 1.0:
        return (x / w, y / w)
    return (x, y)


def translate(tx: float, ty: float) -> Mat3:
    T = identity()
    T[0][2] = float(tx)
    T[1][2] = float(ty)
    return T


def scale(sx: float, sy: float) -> Mat3:
    S = identity()
    S[0][0] = float(sx)
    S[1][1] = float(sy)
    return S


def rotate(theta_rad: float) -> Mat3:
    R = identity()
    c = math.cos(theta_rad)
    s = math.sin(theta_rad)
    R[0][0] = c
    R[0][1] = -s
    R[1][0] = s
    R[1][1] = c
    return R


def shear_x(shx: float) -> Mat3:
    Sh = identity()
    Sh[0][1] = float(shx)
    return Sh


def shear_y(shy: float) -> Mat3:
    Sh = identity()
    Sh[1][0] = float(shy)
    return Sh


def around_fixed_point(fx: float, fy: float, transform_mat: Mat3) -> Mat3:
    """T(fx, fy) * M * T(-fx, -fy). moveing around fixed point"""
    return compose_right_to_left(
        translate(-fx, -fy),
        transform_mat,
        translate(fx, fy),
    )


@dataclass
class ViewPipeline:
    """Window -> View -> Clip -> Viewport pipeline."""
    win_xmin: float
    win_ymin: float
    win_xmax: float
    win_ymax: float
    vp_width: int
    vp_height: int

    def build_matrix(self) -> Mat3:
        cx = 0.5 * (self.win_xmin + self.win_xmax)
        cy = 0.5 * (self.win_ymin + self.win_ymax)
        w = max(1e-6, self.win_xmax - self.win_xmin)
        h = max(1e-6, self.win_ymax - self.win_ymin)

        view = translate(-cx, -cy)
        clip = scale(2.0 / w, 2.0 / h)
        viewport = compose_right_to_left(
            scale(self.vp_width / 2.0, -self.vp_height / 2.0),
            translate(self.vp_width / 2.0, self.vp_height / 2.0),
        )
        return compose_right_to_left(view, clip, viewport)

    def world_to_screen(self, pt: Vec2, extra_mat: Optional[Mat3] = None) -> Vec2:
        pipe = self.build_matrix()
        if extra_mat is not None:
            pipe = compose_right_to_left(extra_mat, pipe)
        return apply_matrix(pipe, pt)

    def world_radius_to_screen(self, world_r: float) -> int:
        """ convert raduis in the screen to pixels"""
        p0 = self.world_to_screen((0.0, 0.0))
        p1 = self.world_to_screen((world_r, 0.0))
        return max(1, int(round(math.hypot(p1[0] - p0[0], p1[1] - p0[1]))))