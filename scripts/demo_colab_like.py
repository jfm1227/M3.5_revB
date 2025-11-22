# Quick demo similar to the Colab flow (no external deps except requirements.txt)
import os
import cv2
import numpy as np

from m3_5.compositor import CanvasSpec, RuleParams, BlendParams, SyncParams, ScaleRef, run
from m3_5.utils import list_png  # いまは未使用だが将来拡張用

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
OUT = os.path.join(ROOT, "out")
POSE_JSON = os.path.join(OUT, "timeline.pose.json")
FG_DIR = os.path.join(OUT, "fg")
BG = os.path.join(OUT, "bg.mp4")
ASSETS_FRONT = os.path.join(ROOT, "m3_5", "assets", "base", "front", "front.png")

os.makedirs(OUT, exist_ok=True)
os.makedirs(FG_DIR, exist_ok=True)


# 1) dummy pose timeline (metrics付き)
def write_dummy_timeline(path, n_frames=150, fps=25):
    cmd = f"python scripts/ggenerate_dummy_timeline_with_metrics.py --out {path} --frames {n_frames} --fps {fps}"
    os.system(cmd)


# 2) placeholder FG (copy sprite -> per-frame)
def prime_fg(dir_path, n_frames=150, sprite_path=ASSETS_FRONT):
    spr = cv2.imread(sprite_path, cv2.IMREAD_UNCHANGED)
    if spr is None:
        raise FileNotFoundError(f"Failed to read sprite: {sprite_path}")
    for i in range(n_frames):
        cv2.imwrite(os.path.join(dir_path, f"{i:08d}.png"), spr)


# 3) tiny BG video
def write_bg(path, n_frames=150, fps=25, canvas=(1280, 720)):
    W, H = canvas
    vw = cv2.VideoWriter(path, cv2.VideoWriter_fourcc(*"mp4v"), fps, (W, H))
    if not vw.isOpened():
        raise RuntimeError(f"Failed to open VideoWriter for {path}")
    for i in range(n_frames):
        img = np.full((H, W, 3), 200, np.uint8)
        cv2.putText(
            img,
            f"BG t={i/fps:.2f}s",
            (30, 60),
            cv2.FONT_HERSHEY_SIMPLEX,
            1.5,
            (0, 0, 0),
            3,
            cv2.LINE_AA,
        )
        vw.write(img)
    vw.release()


if __name__ == "__main__":
    n_frames = 150
    fps = 25

    write_dummy_timeline(POSE_JSON, n_frames=n_frames, fps=fps)
    prime_fg(FG_DIR, n_frames=n_frames)
    write_bg(BG, n_frames=n_frames, fps=fps, canvas=(1280, 720))

    canvas = CanvasSpec(1280, 720)
    sync = SyncParams(demo_fps=fps, strict_bg_sync=True, bg_fps=fps, bg_start_ms=0)
    rule = RuleParams(scale_base=2.0, scale_per_bbox=0.8)
    blend = BlendParams()
    scale_ref = ScaleRef()  # configを読まずにデフォルトで動かす

    out_mp4, log_csv = run(
        POSE_TIMELINE_JSON=POSE_JSON,
        FG_DIR=FG_DIR,
        FG_INDEX_CSV=None,
        BG_VIDEO=BG,
        OUT_DIR=OUT,
        canvas=canvas,
        sync=sync,
        rule=rule,
        blend=blend,
        mode="rule",
        scale_ref=scale_ref,
    )
    print(out_mp4, log_csv)
