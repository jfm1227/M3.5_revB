# scale tuning memo (for final stage)

Current dummy TL test result:
- scale range: 0.7087 → 0.7672 (smooth)
- no clipping, no extreme up/down
- recommended adjustments pending real atlas

Values to tune when real data arrives:
- rule.scale_base = ?
- scale_ref.atlas_value = ?
- scale_ref.fudge = ?
- additional clamp if ∆scale jumps on blink/mouth-switch

Next test trigger:
- ETL v1.1 pose_timeline.json with `metrics.face_eye_norm`
