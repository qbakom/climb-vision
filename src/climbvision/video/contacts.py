"""Reference (baseline) contact detector: pose keypoints in image pixels -> contact events on holds.

Pipeline for one video, independent of the pose model (MediaPipe, ViTPose, YOLO-pose ...):
1. estimate the image -> wall homography once per fixed camera (>= 4 clicked hold centres or the
   four board corners; ``estimate_homography``),
2. map each frame's hand (or foot) point to wall centimetres (``image_to_wall``),
3. a limb is "in contact" with the nearest hold when it is within ``max_dist_cm`` of the hold centre
   and nearly still (speed <= ``max_speed_cm_s``) for at least ``min_duration_s``. The 0.5 s default is
   the persistence threshold that The Way Up (Maschek & Schedl, arXiv:2505.12854) found most reliable;
   the four-corner homography is also their choice (1.51 px mean error vs 1.20 px with 350 points).
Only numpy is needed. Thresholds are starting values to be tuned on the team's annotated pilot videos.
"""

from __future__ import annotations

import numpy as np

from climbvision.board import Board


def estimate_homography(image_pts: np.ndarray, wall_pts: np.ndarray) -> np.ndarray:
    """Direct linear transform (normalised) from >= 4 point pairs; returns H with wall ~ H @ [px, py, 1]."""
    image_pts, wall_pts = np.asarray(image_pts, float), np.asarray(wall_pts, float)
    if len(image_pts) < 4 or image_pts.shape != wall_pts.shape:
        raise ValueError("need >= 4 matching point pairs")

    def norm(p):
        c = p.mean(axis=0)
        s = np.sqrt(2) / max(np.mean(np.linalg.norm(p - c, axis=1)), 1e-9)
        return np.array([[s, 0, -s * c[0]], [0, s, -s * c[1]], [0, 0, 1]])

    Ti, Tw = norm(image_pts), norm(wall_pts)
    pi = (Ti @ np.c_[image_pts, np.ones(len(image_pts))].T).T
    pw = (Tw @ np.c_[wall_pts, np.ones(len(wall_pts))].T).T
    rows = []
    for (x, y, _), (u, v, _) in zip(pi, pw):
        rows.append([-x, -y, -1, 0, 0, 0, u * x, u * y, u])
        rows.append([0, 0, 0, -x, -y, -1, v * x, v * y, v])
    _, _, vt = np.linalg.svd(np.asarray(rows))
    Hn = vt[-1].reshape(3, 3)
    H = np.linalg.inv(Tw) @ Hn @ Ti
    return H / H[2, 2]


def image_to_wall(H: np.ndarray, pts_px: np.ndarray) -> np.ndarray:
    pts = np.c_[np.asarray(pts_px, float), np.ones(len(pts_px))]
    w = (H @ pts.T).T
    return w[:, :2] / w[:, 2:3]


def detect_contacts(
    t: np.ndarray,
    xy_cm: np.ndarray,
    limb: str,
    board: Board,
    max_dist_cm: float | None = None,
    max_speed_cm_s: float = 20.0,
    min_duration_s: float = 0.5,
    max_gap_frames: int = 2,
    visibility: np.ndarray | None = None,
    min_visibility: float = 0.5,
    window_s: float = 0.2,
) -> list[dict]:
    """Contact intervals of one limb. ``xy_cm``: (n_frames, 2) wall coordinates, NaN = not detected."""
    t = np.asarray(t, float)
    xy = np.asarray(xy_cm, float)
    n = len(t)
    if max_dist_cm is None:
        max_dist_cm = 0.5 * board.pitch_cm  # half the 20 cm grid pitch
    ok = np.isfinite(xy).all(axis=1)
    if visibility is not None:
        ok &= np.asarray(visibility, float) >= min_visibility
    # Keypoint jitter makes frame-to-frame speed meaningless at 60 fps, so positions are averaged
    # over a centred window and speed is a central difference across the same window.
    half = max(1, int(round(0.5 * window_s / max(np.median(np.diff(t)) if n > 1 else 1.0, 1e-6))))
    sm = np.full_like(xy, np.nan)
    for i in range(n):
        seg = xy[max(0, i - half): i + half + 1]
        seg = seg[np.isfinite(seg).all(axis=1)]
        if len(seg):
            sm[i] = seg.mean(axis=0)
    speed = np.full(n, np.inf)
    for i in range(n):
        j0, j1 = max(0, i - half), min(n - 1, i + half)
        if j1 > j0 and np.isfinite(sm[[j0, j1]]).all():
            speed[i] = np.hypot(*(sm[j1] - sm[j0])) / max(t[j1] - t[j0], 1e-6)
    hold = np.array([None] * n, dtype=object)
    for i in np.where(ok)[0]:
        hid, dist = board.nearest_hold(sm[i, 0], sm[i, 1], max_dist_cm)
        if hid is not None and speed[i] <= max_speed_cm_s:
            hold[i] = hid
    events, i = [], 0
    while i < n:
        if hold[i] is None:
            i += 1
            continue
        h, j, gap = hold[i], i, 0
        k = i + 1
        while k < n and (hold[k] == h or (hold[k] is None and gap < max_gap_frames)):
            gap = gap + 1 if hold[k] is None else 0
            if hold[k] == h:
                j = k
            k += 1
        if t[j] - t[i] >= min_duration_s:
            frac = float(np.mean(hold[i : j + 1] == h))
            events.append({"t_start": float(t[i]), "t_end": float(t[j]), "frame_start": int(i), "frame_end": int(j),
                           "limb": limb, "hold_id": h, "event_type": "contact", "confidence": round(frac, 3)})
        i = j + 1
    return events


# MediaPipe Pose Landmarker (33 landmarks) indices used for hand/foot points.
MEDIAPIPE_POINTS = {
    "left_hand": (15, 17, 19),  # left wrist, left pinky, left index
    "right_hand": (16, 18, 20),
    "left_foot": (29, 31),  # left heel, left foot index
    "right_foot": (30, 32),
}
