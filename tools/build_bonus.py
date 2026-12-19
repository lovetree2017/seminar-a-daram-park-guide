"""bonus/index.html 빌더 — 시안 3장을 클릭으로 전환하는 단일 HTML/CSS 프로토타입.

- ui/화면1_메인.png, ui/화면2_목록.png, ui/화면3_상세.png 를 base64 데이터 URI 로 내장해
  외부 파일 없이 index.html 하나만 열어도 동작한다.
- 각 화면 이미지 위에 투명한 '핫스팟'을 얹어 클릭하면 화면이 전환되거나 안내 토스트가 뜬다.
  (좌표는 756×1344 이미지 기준 → CSS % 로 변환)

사용: python3 tools/build_bonus.py
"""
import base64
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "ui"
BONUS = ROOT / "bonus"
BONUS.mkdir(exist_ok=True)
W, H = 756, 1344


def data_uri(p: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode()


def hot(x, y, w, h, label, go=None, toast=None, cls=""):
    style = f"left:{x / W * 100:.2f}%;top:{y / H * 100:.2f}%;width:{w / W * 100:.2f}%;height:{h / H * 100:.2f}%;"
    attrs = f'class="hot {cls}".strip()' if cls else 'class="hot"'
    data = f'data-label="{label}"'
    if go:
        data += f' data-go="{go}"'
    if toast:
        data += f' data-toast="{toast}"'
    return f'<button type="button" {attrs} style="{style}" {data} aria-label="{label}"></button>'


SCREENS = [
    {
        "id": "1",
        "title": "화면 1 · 메인",
        "img": "화면1_메인.png",
        "alt": "다람·아람의 서울 공원 가이드 메인 화면",
        "caption": "메인 — <b>다람·아람의 서울 공원 가이드</b> · 인기 공원 카드(상암동 하늘공원 · 성동구 서울숲공원)와 테마 칩으로 공원을 골라요. "
                   "하늘공원 카드 · 검색창 · 테마 칩을 누르면 <b>길찾기 안내(화면 2)</b>로 이동해요.",
        "hot": [
            hot(70, 296, 592, 56, "검색창 ‘어느 공원으로 떠날까요?’ → 길찾기 안내", go=2),
            hot(74, 462, 601, 200, "상암동 하늘공원 카드 → 길찾기 안내", go=2, cls="primary"),
            hot(74, 698, 601, 206, "성동구 서울숲공원 카드", toast="서울숲 가이드 화면은 다음 업데이트에서 만나요 🐿️ (이번 시안은 하늘공원 길찾기 흐름이에요)"),
            hot(64, 936, 154, 62, "테마 칩 · 피크닉", go=2),
            hot(222, 936, 140, 62, "테마 칩 · 포토존", go=2),
            hot(366, 936, 152, 62, "테마 칩 · 휴게소", go=2),
            hot(522, 936, 170, 62, "테마 칩 · 생태체험", go=2),
            hot(330, 1072, 318, 84, "다람·아람의 추천 한 마디", go=2),
            hot(78, 1196, 140, 108, "하단 탭 · 홈", toast="지금 보고 있는 홈(메인) 화면이에요 🌰"),
            hot(320, 1196, 140, 108, "하단 탭 · 공원", go=2),
            hot(540, 1196, 150, 108, "하단 탭 · 내 산책", toast="내 산책 — 마음에 든 공원을 모아 보는 화면이에요 (시안 준비 중)"),
        ],
    },
    {
        "id": "2",
        "title": "화면 2 · 길찾기 안내(목록)",
        "img": "화면2_목록.png",
        "alt": "다람·아람의 하늘공원 길찾기 안내 화면",
        "caption": "목록 — <b>다람·아람의 하늘공원 길찾기 안내</b> · 추천 경로와 장소 카드 3개(하늘휴게소 & 카페 · 억새길 벤치 쉼터 · 하늘을 담는 그릇)를 보여 줘요. "
                   "‘하늘휴게소 & 카페’ 카드나 <b>길찾기 안내 시작</b> 버튼을 누르면 <b>하늘휴게소 상세(화면 3)</b>로 이동해요.",
        "hot": [
            hot(80, 850, 222, 84, "장소 카드 · 하늘휴게소 & 카페 → 상세", go=3, cls="primary"),
            hot(305, 850, 215, 84, "장소 카드 · 억새길 벤치 쉼터", toast="억새길 벤치 쉼터 — 도보 8분, 520m (시안 예시 카드)"),
            hot(530, 850, 192, 84, "장소 카드 · 하늘을 담는 그릇", toast="하늘을 담는 그릇(전망대) — 도보 12분, 680m (시안 예시 카드)"),
            hot(80, 936, 595, 42, "다람·아람의 꿀팁", toast="다람·아람의 꿀팁: 노을 시간(오후 5시~6시)에 가면 억새가 가장 예뻐요! 🌾"),
            hot(80, 1214, 595, 46, "길찾기 안내 시작 → 상세", go=3, cls="primary"),
        ],
    },
    {
        "id": "3",
        "title": "화면 3 · 하늘휴게소 상세",
        "img": "화면3_상세.png",
        "alt": "하늘휴게소 & 카페 상세 화면",
        "caption": "상세 — <b>하늘휴게소 &amp; 카페</b> · 운영시간 09:00~18:30, 편의시설과 추천 메뉴(아이스 아메리카노 · 옛날 핫도그 · 소프트 아이스크림)를 확인해요. "
                   "왼쪽 <b>뒤로가기(〈)</b>로 목록(화면 2)으로 돌아가고, <b>실시간 길안내 시작</b>을 누르면 안내가 시작돼요.",
        "hot": [
            hot(55, 142, 72, 66, "뒤로가기 → 길찾기 안내", go=2),
            hot(80, 1206, 595, 50, "실시간 길안내 시작", toast="실시간 길안내를 시작합니다 🐿️ (프로토타입이라 실제 안내는 없어요)", cls="primary"),
            hot(80, 925, 595, 44, "다람·아람의 추천", toast="다람·아람의 추천! 야외 테라스에 앉으면 탁 트인 억새밭과 시원한 바람을 즐길 수 있어요 ☕"),
        ],
    },
]

HTML_HEAD = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>다람·아람의 서울 공원 산책 가이드 — HTML 프로토타입</title>
<style>
  :root {
    --beige: #F4E3C9;
    --cream: #FBF4E1;
    --brown: #7A4B2A;
    --brown-dark: #5A3A20;
    --accent: #B5763C;
    --ink: #3B2A1A;
  }
  * { box-sizing: border-box; }
  html, body { margin: 0; padding: 0; }
  body {
    min-height: 100vh;
    background: radial-gradient(1200px 600px at 50% -10%, #FBEFD9 0%, var(--beige) 60%);
    color: var(--ink);
    font-family: "Apple SD Gothic Neo", "Noto Sans KR", "Malgun Gothic", "Nanum Gothic", system-ui, sans-serif;
    display: flex; flex-direction: column; align-items: center;
    padding: 22px 16px 36px;
  }
  header { text-align: center; margin-bottom: 14px; max-width: 760px; }
  header .badge {
    display: inline-block; font-size: 12px; font-weight: 700; letter-spacing: .04em;
    color: #8a5a2e; background: #fff7e8; border: 1px solid #ecd4ae;
    border-radius: 999px; padding: 4px 12px; margin-bottom: 8px;
  }
  header h1 { font-size: 24px; margin: 0 0 6px; color: var(--brown-dark); letter-spacing: -.01em; }
  header p { margin: 0; font-size: 13.5px; color: #7d6147; }
  .stage {
    display: flex; flex-wrap: wrap; gap: 22px; align-items: flex-start; justify-content: center;
  }
  .phone-wrap { position: relative; }
  .phone {
    position: relative; width: min(378px, 86vw); aspect-ratio: 756 / 1344;
    border-radius: 26px; overflow: hidden; background: var(--beige);
    box-shadow: 0 24px 50px rgba(90, 58, 32, .28), 0 4px 12px rgba(90, 58, 32, .18);
  }
  .screen {
    position: absolute; inset: 0; opacity: 0; visibility: hidden;
    transform: translateX(14px) scale(.985);
    transition: opacity .28s ease, transform .28s ease, visibility .28s;
  }
  .screen.active { opacity: 1; visibility: visible; transform: none; z-index: 2; }
  .screen img { display: block; width: 100%; height: 100%; user-select: none; -webkit-user-drag: none; }
  .hot {
    position: absolute; padding: 0; margin: 0; border: 2px dashed transparent; border-radius: 14px;
    background: transparent; cursor: pointer; -webkit-tap-highlight-color: transparent;
    transition: background .15s, border-color .15s, box-shadow .15s;
  }
  .hot:hover, .hot:focus-visible {
    outline: none; background: rgba(255, 196, 92, .22);
    border-color: rgba(181, 118, 60, .85);
    box-shadow: 0 0 0 4px rgba(255, 196, 92, .16);
  }
  .hot:active { background: rgba(255, 196, 92, .34); }
  .hot::after {
    content: attr(data-label); position: absolute; left: 50%; top: 0; transform: translate(-50%, -112%);
    background: var(--brown-dark); color: #fff; font-size: 11px; font-weight: 600; white-space: nowrap;
    padding: 4px 8px; border-radius: 8px; opacity: 0; pointer-events: none; transition: opacity .15s;
  }
  .hot:hover::after, .hot:focus-visible::after { opacity: 1; }
  .hot[data-go]:hover { cursor: pointer; }
  .toast {
    position: fixed; left: 50%; bottom: 26px; transform: translate(-50%, 16px);
    background: rgba(59, 42, 26, .93); color: #fff8ec; font-size: 13.5px; font-weight: 600;
    padding: 11px 18px; border-radius: 999px; box-shadow: 0 8px 24px rgba(59, 42, 26, .35);
    opacity: 0; pointer-events: none; transition: opacity .2s, transform .2s; z-index: 50;
    max-width: min(92vw, 560px); text-align: center;
  }
  .toast.show { opacity: 1; transform: translate(-50%, 0); }
  .panel {
    width: min(340px, 86vw); background: #fffaf0; border: 1px solid #ecd9ba; border-radius: 20px;
    padding: 16px 18px; box-shadow: 0 10px 26px rgba(90, 58, 32, .12);
  }
  .steps { display: flex; gap: 6px; margin-bottom: 12px; }
  .step {
    flex: 1; border: 1px solid #e6cfa9; background: #fff; color: #8a6a48; font-weight: 700;
    font-size: 12.5px; padding: 9px 0; border-radius: 12px; cursor: pointer; transition: all .15s;
  }
  .step:hover { border-color: var(--accent); color: var(--brown-dark); }
  .step.active { background: var(--accent); border-color: var(--accent); color: #fff; }
  .panel h2 { font-size: 16px; margin: 0 0 8px; color: var(--brown-dark); }
  .caption { font-size: 13.5px; line-height: 1.6; color: #5f4a36; margin: 0 0 14px; min-height: 88px; }
  .caption b { color: var(--brown-dark); }
  .navbtns { display: flex; gap: 8px; }
  .navbtn {
    flex: 1; border: none; border-radius: 12px; padding: 10px 0; font-weight: 700; font-size: 13px;
    cursor: pointer; background: #f1dfc2; color: var(--brown-dark); transition: filter .15s;
  }
  .navbtn:hover { filter: brightness(.97); }
  .navbtn.primary { background: var(--accent); color: #fff; }
  .navbtn:disabled { opacity: .45; cursor: default; }
  .hint { margin-top: 12px; font-size: 12px; color: #9a8166; line-height: 1.5; }
  .legend { display: flex; align-items: center; gap: 6px; margin-top: 10px; font-size: 12px; color: #8a6a48; }
  .legend i { display: inline-block; width: 18px; height: 12px; border-radius: 4px; border: 2px dashed rgba(181,118,60,.85); background: rgba(255,196,92,.22); }
  footer { margin-top: 18px; font-size: 12px; color: #9a8166; text-align: center; }
</style>
</head>
<body>
<header>
  <div class="badge">[세미나 A] AI 기반 UI/UX 디자인 시안 · 보너스 HTML/CSS 코드 변환</div>
  <h1>다람·아람의 서울 공원 산책 가이드</h1>
  <p>시안 3장(메인 → 하늘공원 길찾기 안내 → 하늘휴게소 상세)을 클릭으로 전환해 보는 프로토타입 · 단일 HTML 파일</p>
</header>

<div class="stage">
  <div class="phone-wrap">
    <div class="phone" id="phone">
"""

HTML_TAIL = """    </div>
  </div>

  <aside class="panel" aria-live="polite">
    <div class="steps" id="steps"></div>
    <h2 id="screenTitle"></h2>
    <p class="caption" id="caption"></p>
    <div class="navbtns">
      <button type="button" class="navbtn" id="prevBtn">← 이전 화면</button>
      <button type="button" class="navbtn primary" id="nextBtn">다음 화면 →</button>
    </div>
    <div class="legend"><i></i> 표시된 곳(점선 영역)을 눌러 보세요</div>
    <div class="hint">· 메인에서 ‘상암동 하늘공원’ 카드 → 길찾기 안내(화면 2)<br>
      · 안내 화면에서 ‘길찾기 안내 시작’ 또는 ‘하늘휴게소 &amp; 카페’ 카드 → 상세(화면 3)<br>
      · 상세 화면의 왼쪽 화살표(〈) → 다시 길찾기 안내로<br>
      · 키보드 ← / → 키로도 화면을 넘길 수 있어요</div>
  </aside>
</div>

<footer>다람·아람의 서울 공원 산책 가이드 · AI 생성 이미지 3종 + HTML/CSS 프로토타입 (외부 파일·라이브러리 없음)</footer>
<div class="toast" id="toast" role="status"></div>

<script>
(function () {
  var screens = Array.prototype.slice.call(document.querySelectorAll('.screen'));
  var stepsEl = document.getElementById('steps');
  var titleEl = document.getElementById('screenTitle');
  var capEl = document.getElementById('caption');
  var prevBtn = document.getElementById('prevBtn');
  var nextBtn = document.getElementById('nextBtn');
  var toastEl = document.getElementById('toast');
  var toastTimer = null;
  var cur = 0;

  var meta = SCREEN_META;

  meta.forEach(function (m, i) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'step'; b.textContent = (i + 1) + '. ' + m.short;
    b.addEventListener('click', function () { show(i); });
    stepsEl.appendChild(b);
  });

  function show(i, silent) {
    if (i < 0 || i >= screens.length) return;
    cur = i;
    screens.forEach(function (s, k) { s.classList.toggle('active', k === i); });
    Array.prototype.forEach.call(stepsEl.children, function (b, k) { b.classList.toggle('active', k === i); });
    titleEl.textContent = meta[i].title;
    capEl.innerHTML = meta[i].caption;
    prevBtn.disabled = i === 0;
    nextBtn.disabled = i === screens.length - 1;
    if (!silent) hideToast();
  }

  function toast(msg) {
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { toastEl.classList.remove('show'); }, 2400);
  }
  function hideToast() { toastEl.classList.remove('show'); clearTimeout(toastTimer); }

  document.querySelectorAll('.hot').forEach(function (h) {
    h.addEventListener('click', function () {
      if (h.dataset.go) { show(parseInt(h.dataset.go, 10) - 1); }
      else if (h.dataset.toast) { toast(h.dataset.toast); }
    });
  });

  prevBtn.addEventListener('click', function () { show(cur - 1); });
  nextBtn.addEventListener('click', function () { show(cur + 1); });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight') show(cur + 1);
    if (e.key === 'ArrowLeft') show(cur - 1);
  });

  show(0, true);
})();
</script>
</body>
</html>
"""


def main():
    meta_js = ",\n    ".join(
        '{"short": "%s", "title": "%s", "caption": %s}' % (
            s["title"].split(" · ")[1],
            s["title"],
            '"' + s["caption"].replace('"', '\\"').replace("\n", " ") + '"',
        ) for s in SCREENS
    )
    parts = [HTML_HEAD]
    for i, s in enumerate(SCREENS):
        active = " active" if i == 0 else ""
        parts.append(f'      <div class="screen{active}" data-screen="{s["id"]}">\n')
        parts.append(f'        <img src="{data_uri(UI / s["img"])}" alt="{s["alt"]}" width="756" height="1344">\n')
        for h in s["hot"]:
            parts.append("        " + h + "\n")
        parts.append("      </div>\n")
    parts.append(HTML_TAIL.replace("SCREEN_META", "[\n    " + meta_js + "\n  ]"))
    out = BONUS / "index.html"
    out.write_text("".join(parts), encoding="utf-8")
    print("saved", out, f"({out.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()
