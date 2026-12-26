# -*- coding: utf-8 -*-
"""3차원 인형을 돌려 그림의 관절점과 가장 잘 맞는 카메라 각도를 찾는다.
같은 자세라는 가정에서만 뜻이 있다. 그래서 맞춘 뒤 남는 어긋남(resid, 몸 크기 대비)을 함께 낸다."""
import numpy as np
USE = [0, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16]   # 코, 어깨~발목

def view(P, J, yaw, pitch, dist, roll=0.0):
    y, p = np.radians(yaw), np.radians(pitch)
    mn, mx = J.min(0), J.max(0); c = (mn + mx) / 2; c[1] = (min(mn[1], 0) + mx[1]) / 2
    f = np.array([-np.sin(y) * np.cos(p), -np.sin(p), -np.cos(y) * np.cos(p)])
    r = np.array([np.cos(y), 0, -np.sin(y)]); u = np.cross(r, f)
    if roll:
        w = np.radians(roll); r, u = r * np.cos(w) + u * np.sin(w), u * np.cos(w) - r * np.sin(w)
    d = P - (c - f * dist); z = np.maximum(d @ f, .05)
    return np.stack([d @ r / z, -(d @ u) / z], 1)

def align(A, B, w):
    """A를 크기·위치만 바꿔 B에 맞춘다(기울기와 좌우는 바꾸지 않음). 가중 최소제곱."""
    W = w / w.sum(); a, b = (A * W[:, None]).sum(0), (B * W[:, None]).sum(0); A0, B0 = A - a, B - b
    s = max(1e-9, (W[:, None] * A0 * B0).sum() / max(1e-12, (W[:, None] * A0 ** 2).sum()))
    size = np.sqrt((W[:, None] * B0 ** 2).sum()); e = np.sqrt((W[:, None] * (A0 * s - B0) ** 2).sum())
    return e / max(size, 1e-9)

def body_yaw(shL, shR, yaw):
    l = np.array(shL) - np.array(shR); F = np.array([-l[2], l[0]]); y = np.radians(yaw); T = np.array([np.sin(y), np.cos(y)])
    return float(np.degrees(np.arccos(np.clip(F @ T / np.linalg.norm(F), -1, 1))))

def fit(scene, kp, conf, thr=.3):
    P, J = np.array(scene["kp3"], float), np.array(scene["j3"], float); kp = np.array(kp, float); conf = np.array(conf, float)
    idx = [i for i in USE if conf[i] > thr]
    if len(idx) < 8: return None
    w = np.ones(len(idx)); B = kp[idx]; best = (9, 0, 0, 0)
    def tryit(ys, ps, ds):
        nonlocal best
        for D in ds:
            for p in ps:
                for y in ys:
                    e = align(view(P[idx], J, y, p, D, scene["roll"]), B, w)
                    if e < best[0]: best = (e, y, p, D)
    tryit(range(-180, 180, 10), range(-40, 81, 10), (1.0, 1.7, 3.2))
    for st in (4, 1):
        _, y, p, D = best; tryit([y + st * k for k in range(-3, 4)], [p + st * k for k in range(-3, 4)], sorted({max(.6, D * m) for m in (.75, 1, 1.3)}))
    e, y, p, D = best
    return dict(yaw=(y + 180) % 360 - 180, pitch=p, dist=round(D, 2), resid=round(e, 4), body_yaw=round(body_yaw(scene["shL"], scene["shR"], y), 1), n=len(idx))
