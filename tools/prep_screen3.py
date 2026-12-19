"""화면3_상세 — 사용자가 Gemini에서 만든 '하늘휴게소 & 카페 상세' 이미지에서
헤더 오른쪽의 연필(편집) 아이콘과 '...' 아이콘(및 그 뒤의 반투명 원형 하이라이트)을 제거.

- 흰 헤더와 하늘색 띠(스카이 밴드)가 겹치는 아이콘 영역은, 아이콘이 없는
  왼쪽 구간의 '행별 세로 프로파일'을 그대로 복사해 띠를 복원(가로로 균일한 배경).
- 모서리(흰 카드의 둥근 모서리)가 걸리는 작은 구간은 알파 역산(un-blend) +
  좌우 대칭인 왼쪽 모서리 픽셀을 미러링해 복원.
- 결과: drafts/v3_화면3_아이콘제거.png (1080×1331, 원본 크기 그대로)

사용: python3 tools/prep_screen3.py
"""
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parents[1] / "attachments/2026-12-19/1000030790-d07211e1abc34dce87a19576090ad603.jpg"
OUT = ROOT / "drafts/v3_화면3_아이콘제거.png"

a = np.asarray(Image.open(SRC).convert("RGB")).astype(np.float32)
H, W = a.shape[:2]
out = a.copy()

# ── 1) 모서리 구간: 반투명 원 하이라이트 역산 ─────────────────────────────
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
A0, EDGE, R = 0.595, 1.8, 49.8
alpha = np.zeros((H, W), np.float32)
for cx, cy in [(793.0, 121.8), (928.0, 121.8)]:
    d = np.hypot(xx - cx, yy - cy)
    alpha = np.maximum(alpha, A0 * np.clip((R - d) / EDGE + 0.5, 0, 1))
un = np.clip((a - alpha[..., None] * 255) / (1 - alpha[..., None] + 1e-6), 0, 255)
reg = np.zeros((H, W), bool)
reg[147:176, 955:990] = True
out[reg] = un[reg]

# ── 2) 하늘색 띠: 아이콘이 없는 열들의 행별 프로파일로 복원 ────────────────
prof = {y: np.median(a[y, 150:700], axis=0) for y in range(112, 156)}
for y in range(112, 147):
    out[y, 741:981] = prof[y]
for y in range(147, 152):
    out[y, 741:967] = prof[y]

# ── 3) 흰 헤더 위 아이콘 잔상 제거 (그 영역은 순백) ────────────────────────
out[90:118, 758:826] = [255, 255, 255]
out[100:118, 893:952] = [255, 255, 255]

# ── 4) 카드 둥근 모서리: 왼쪽(대칭) 모서리를 미러링해 흠집 제거 ────────────
orig = a.astype(np.float32)
out[145:153, 963:982] = orig[145:153, 98:117][:, ::-1]

Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
print("saved", OUT)
