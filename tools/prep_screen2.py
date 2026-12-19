"""화면2_목록 — 사용자가 Gemini 모바일에서 캡처한 '하늘공원 길찾기 안내' 스크린샷 정리.

1) 제목('다람·아람의 하늘공원 길찾기 안내') 위에 겹쳐 있던 Gemini 편집 도구
   (연필 아이콘 + '...' 아이콘)와 그 뒤의 반투명 흰색 원형 하이라이트를 제거.
   - 원형 하이라이트는 반투명(알파 약 0.57)이라, 알파를 역산해 원래 색을 복원(un-blend).
   - 연필/점 아이콘은 검은 획만 마스크로 잡아 주변에서 메우고(inpaint),
     연필에 가려져 있던 '안' 글자의 ㅇ 받침과 ㄴ 가로획 일부는 도형으로 재구성.
2) 결과: drafts/v3_화면2_아이콘제거.png (945×2048, 스크린샷 원본 크기 그대로)

사용: python3 tools/prep_screen2.py
"""
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT.parents[1] / "attachments/2026-12-19/b39c8b47-ee42-46e0-a786-67bf60f16ccc-1_all_31552-f35b2a6b91c843a8b991524767fba105.jpg"
OUT = ROOT / "drafts/v3_화면2_아이콘제거.png"

# ── 1) 반투명 원형 하이라이트 역산(un-blend) ─────────────────────────────
# 두 원의 중심·반지름, 그리고 반지름에 따른 투명도(실측).
#   원1(연필) 중심 (694.4, 589.4) / 원2(...) 중심 (812.5, 590.0)
CIRCLES = [(694.4, 589.4), (812.5, 590.0)]
KNOTS_R = np.array([0, 43.5, 43.9, 44.3, 44.7, 45.1, 45.45, 46.0], np.float32)
KNOTS_A = np.array([0.57, 0.57, 0.50, 0.34, 0.21, 0.11, 0.0, 0.0], np.float32)
BG = np.array([251, 244, 225], np.float32)   # 헤더 크림색

img = Image.open(SRC).convert("RGB")
a = np.asarray(img).astype(np.float32)
H, W = a.shape[:2]
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)

alpha = np.zeros((H, W), np.float32)
for cx, cy in CIRCLES:
    d = np.hypot(xx - cx, yy - cy)
    alpha = np.maximum(alpha, np.interp(d, KNOTS_R, KNOTS_A).astype(np.float32))

un = np.clip((a - alpha[..., None] * 255) / (1 - alpha[..., None] + 1e-6), 0, 255)
un[np.abs(un - BG).max(axis=2) < 9] = BG          # 배경 크림색 보정

# ── 2) 연필·점 아이콘 제거 ────────────────────────────────────────────────
mx = un.max(axis=2)
dark = (mx < 95) & ((un[:, :, 0] - un[:, :, 2]) < 28)   # 검은 중성색(아이콘)만
pm = np.zeros((H, W), bool); pm[560:612, 668:722] = dark[560:612, 668:722]   # 연필
dm = np.zeros((H, W), bool); dm[583:606, 782:842] = dark[583:606, 782:842]   # ...
k = np.ones((3, 3), np.uint8)
mask = (cv2.dilate(pm.astype(np.uint8), k) | cv2.dilate(dm.astype(np.uint8), k)) * 255
res = cv2.inpaint(un.astype(np.uint8), mask, 4, cv2.INPAINT_TELEA).astype(np.float32)

# ── 3) 연필에 가려졌던 '안' 글자 복원 ─────────────────────────────────────
#   ㅇ : 중심 (708.5, 578.3), 바깥 r=9.8 / 안쪽 r=4.5  (오른쪽 획 실측값 기준)
#   ㄴ : 가로획이 지나가는 구간(x 716~720, y 601~605)을 갈색으로 메움
cx, cy, r_in, r_out = 708.5, 578.3, 4.5, 9.8
brown = np.array([100, 64, 42], np.float32)   # 제목 갈색
white = np.array([254, 252, 246], np.float32) # 글자 흰 테두리
out = res.copy()
SS = 8
for y in range(560, 612):
    for x in range(690, 730):
        if mask[y, x] == 0:
            continue
        rc = np.hypot(x - cx, y - cy)
        if rc < r_out + 1.6:
            acc = np.zeros(3, np.float32)
            for sy in range(SS):
                for sx in range(SS):
                    px = x + (sx + 0.5) / SS - 0.5
                    py = y + (sy + 0.5) / SS - 0.5
                    r = np.hypot(px - cx, py - cy)
                    ring = min(max(r - r_in + 0.5, 0), 1) * min(max(r_out - r + 0.5, 0), 1)
                    acc += ring * brown + (1 - ring) * white
            out[y, x] = acc / (SS * SS)
        elif 713 <= x <= 723 and 599 <= y <= 607:
            out[y, x] = brown

Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(OUT)
print("saved", OUT)
