"""Movimento compartilhado entre o combate e a oficina de K-7."""
import math

DASH_DURATION = .22
DASH_SPEED = 1080.
RUN_SPEED = 435.


def steer(vx, target_vx, dt, boosted=False):
    rate = 32 if boosted else 28
    if not target_vx:
        rate = 48
    elif target_vx * vx < 0:
        rate = 42
    vx += (target_vx - vx) * (1 - math.exp(-rate * dt))
    if abs(target_vx - vx) < 1:
        vx = target_vx
    return vx
