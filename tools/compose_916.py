"""화면2_목록 / 화면3_상세 — 9:16 휴대폰 화면(756×1344)으로 규격 통일 후가공.

- 아이콘 제거를 마친 카드(둥근 사각형)만 잘라내고, 바깥 여백(#F9F9F9)은 정리.
- 카드의 모서리 바깥(흰 여백)을 헤더 색(화면2=크림 / 화면3=흰색)으로 이어 붙여
  화면 가장자리까지 채움(full-bleed).
- 화면2·화면3의 원본 비율(약 3:4)은 9:16보다 짧으므로, 남는 세로 공간은
  하단 CTA 버튼을 화면 맨 아래로 고정(스티키 버튼)하고 그 위 여백을 흰색 시트로 채워
  화면1(메인)과 같은 9:16 목업 프레임(베이지 배경 + 둥근 화면 + 그림자)에 얹음.
- 상단 상태바(9:41 / 신호·와이파이·배터리)는 화면1의 것을 그대로 추출해 합성.

사용: python3 tools/compose_916.py
산출: ui/화면2_목록.png, ui/화면3_상세.png
"""
from pathlib import Path
import numpy as np
import cv2
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
DRAFTS = ROOT / "drafts"
UI = ROOT / "ui"
UI.mkdir(exist_ok=True)

CANVAS_W, CANVAS_H = 756, 1344
SCR_X, SCR_Y, SCR_W, SCR_H = 39, 39, 678, 1266   # 화면1 목업의 화면 영역
RADIUS = 40
BEIGE = (244, 227, 201)

# ── 화면1에서 상태바 매트(검은 잉크의 알파) 추출 ───────────────────────────
v1 = np.asarray(Image.open(DRAFTS / "v1_메인.png").convert("RGB")).astype(np.float32)
sb_x0, sb_x1, sb_y0, sb_y1 = 30, 690, 12, 58     # 화면 좌표(39,39 기준) 상대 영역
v1screen = v1[SCR_Y:SCR_Y + SCR_H, SCR_X:SCR_X + SCR_W]
sb_crop = v1screen[sb_y0:sb_y1, sb_x0:sb_x1]
v1_bg = np.array([250, 243, 225], np.float32)
sb_alpha = np.clip(1 - (sb_crop / v1_bg).mean(axis=2), 0, 1)
sb_alpha[sb_alpha < 0.03] = 0


def fill_corners(card: Image.Image, top_color, bottom_color, tol=3, grow=1,
                 top_rows=300) -> Image.Image:
    """카드 모서리 바깥의 #F9F9F9 여백(+옅은 그림자)을 헤더/바닥 색으로 채운다.

    FIXED_RANGE 로 고정해 시드(모서리 여백색)와 비슷한 픽셀만 따라간다.
    (흰색 255 / 크림색은 범위 밖이라 카드 내용은 건드리지 않는다.)
    """
    arr = np.asarray(card).astype(np.uint8).copy()
    h, w = arr.shape[:2]
    mask = np.zeros((h + 2, w + 2), np.uint8)
    for seed in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)]:
        cv2.floodFill(arr.copy(), mask, seed, 0, (tol,) * 3, (tol,) * 3,
                      flags=4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8))
    filled = mask[1:-1, 1:-1] > 0
    # 모서리 주변의 옅은 그림자(무채색 회색, 225~252)도 함께 정리
    aa = arr.astype(np.int16)
    grayish = ((aa.max(axis=2) - aa.min(axis=2)) <= 10) & (aa.min(axis=2) >= 222)
    near = cv2.dilate(filled.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=12) > 0
    filled = filled | (near & grayish)
    if grow:
        filled = cv2.dilate(filled.astype(np.uint8), np.ones((3, 3), np.uint8), iterations=grow) > 0
    out = arr.astype(np.float32)
    rows = np.arange(h)[:, None]
    top = rows < top_rows
    out[filled & top] = top_color
    out[filled & ~top] = bottom_color
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def whiten_sheet_margins(card: Image.Image, start_row: int, side=24) -> Image.Image:
    """흰 바텀시트 좌우의 크림색 여백(모서리 둥근 구간 아래)을 흰색으로 펴서
    시트가 화면 좌우 끝까지 이어지도록 정리한다."""
    arr = np.asarray(card).astype(np.float32).copy()
    h, w = arr.shape[:2]
    arr[start_row:, :side] = 255
    arr[start_row:, w - side:] = 255
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))


def rounded_mask(w, h, r, ss=4):
    """안티앨리어싱된 둥근 사각형 마스크."""
    m = Image.new("L", (w * ss, h * ss), 0)
    from PIL import ImageDraw
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w * ss - 1, h * ss - 1], radius=r * ss, fill=255)
    return np.asarray(m.resize((w, h), Image.LANCZOS)).astype(np.float32) / 255


def build_screen(card: Image.Image, s: float, top_offset: int, top_color,
                 cut_rel: int, btn_top_rel: int, btn_bottom_rel: int, bottom_margin: int = 52):
    """카드 → 678×1266 화면. 하단 CTA만 화면 바닥에 고정하고 나머지를 재배치."""
    W, H = SCR_W, SCR_H
    new_h = round(card.height * s)
    scaled = card.resize((W, new_h), Image.LANCZOS)
    cut = round(cut_rel * s)
    part_a = scaled.crop((0, 0, W, cut))
    part_b = scaled.crop((0, cut, W, new_h))

    canvas = Image.new("RGB", (W, H), (255, 255, 255))
    arr = np.asarray(canvas).copy()
    arr[:top_offset] = top_color                     # 상단 여백(헤더 색)
    canvas = Image.fromarray(arr)
    canvas.paste(part_a, (0, top_offset))
    btn_bottom_in_b = round((btn_bottom_rel - cut_rel) * s)
    by = H - bottom_margin - btn_bottom_in_b
    canvas.paste(part_b, (0, by))

    # 상태바 합성 (검은 잉크)
    c = np.asarray(canvas).astype(np.float32)
    h_a, w_a = sb_alpha.shape
    region = c[sb_y0:sb_y0 + h_a, sb_x0:sb_x0 + w_a]
    a3 = sb_alpha[..., None]
    c[sb_y0:sb_y0 + h_a, sb_x0:sb_x0 + w_a] = region * (1 - a3) + 0 * a3
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))


def place_on_canvas(screen: Image.Image) -> Image.Image:
    """화면을 화면1과 같은 베이지 목업 프레임 위에 얹는다."""
    base = Image.new("RGB", (CANVAS_W, CANVAS_H), BEIGE)
    # 그림자(아래로 살짝)
    sh = rounded_mask(SCR_W, SCR_H, RADIUS)
    shadow = np.zeros((CANVAS_H, CANVAS_W), np.float32)
    dy = 10
    shadow[SCR_Y + dy:SCR_Y + dy + SCR_H, SCR_X:SCR_X + SCR_W] = sh
    shadow = cv2.GaussianBlur(shadow, (0, 0), 16)
    b = np.asarray(base).astype(np.float32)
    ink = np.array([150, 122, 82], np.float32)
    a = (shadow * 0.42)[..., None]
    b = b * (1 - a) + ink * a
    base = Image.fromarray(np.clip(b, 0, 255).astype(np.uint8))
    mask = rounded_mask(SCR_W, SCR_H, RADIUS)
    base.paste(screen, (SCR_X, SCR_Y), Image.fromarray((mask * 255).astype(np.uint8)))
    return base


# ── 화면2: 목록(하늘공원 길찾기 안내) ───────────────────────────────────────
s2_src = Image.open(DRAFTS / "v3_화면2_아이콘제거.png").convert("RGB")
card2 = s2_src.crop((57, 516, 889, 1604))                      # 832×1088
card2 = fill_corners(card2, top_color=(251, 244, 225), bottom_color=(255, 255, 255))
card2 = whiten_sheet_margins(card2, start_row=785, side=34)
screen2 = build_screen(card2, s=SCR_W / card2.width, top_offset=110,
                       top_color=(251, 244, 225),
                       cut_rel=1530 - 516, btn_top_rel=1541 - 516, btn_bottom_rel=1595 - 516)
place_on_canvas(screen2).save(UI / "화면2_목록.png")

# ── 화면3: 상세(하늘휴게소 & 카페) ─────────────────────────────────────────
s3_src = Image.open(DRAFTS / "v3_화면3_아이콘제거.png").convert("RGB")
card3 = s3_src.crop((66, 32, 1014, 1293))                      # 948×1261
card3 = fill_corners(card3, top_color=(255, 255, 255), bottom_color=(255, 255, 255))
screen3 = build_screen(card3, s=SCR_W / card3.width, top_offset=110,
                       top_color=(255, 255, 255),
                       cut_rel=1189 - 32, btn_top_rel=1194 - 32, btn_bottom_rel=1264 - 32)
place_on_canvas(screen3).save(UI / "화면3_상세.png")

for f in ["화면2_목록.png", "화면3_상세.png"]:
    print(f, Image.open(UI / f).size)
