"""Run with Python 3 and Pillow to rebuild the GitHub profile animation."""
from pathlib import Path
from PIL import Image, ImageDraw

assets = Path(__file__).resolve().parents[1] / "assets"
scene = Image.open(assets / "vizorcat-v.png").convert("RGB")
scene.thumbnail((720, 720), Image.Resampling.LANCZOS)

# 프레임마다 팔레트가 달라지면 고양이와 배경까지 일렁인다.
palette = scene.quantize(252)
GOLD, CREAM, WHITE, INK = range(252, 256)
palette.putpalette(palette.getpalette()[:756] + [
    255, 181, 46, 255, 234, 146, 255, 255, 255, 23, 14, 22
])
base = scene.quantize(palette=palette)
letters = scene.convert("L").point(lambda v: 255 if v > 130 else 0)


def sparkle(draw, x, y, radius):
    for size, color in [(radius + 1, INK), (radius, GOLD), (radius - 1, CREAM), (1, WHITE)]:
        for row in range(-size, size + 1):
            span = max(0, size // (abs(row) + 1) - abs(row) // 2)
            draw.rectangle((x - span * 3, y + row * 3, x + span * 3 + 2, y + row * 3 + 2), color)


def render(t):
    frame = base.copy()
    draw = ImageDraw.Draw(frame)
    for start, x, y, peak in [(1, 346, 124, 4), (4, 402, 67, 6), (8, 487, 87, 3),
                              (15, 615, 304, 8), (18, 548, 358, 4), (22, 590, 421, 3)]:
        radius = peak - abs(t - start - 4) * 2
        if radius >= (5 if peak == 8 else 2):
            sparkle(draw, x, y, radius)

    # 정지 미리보기에서도 문장이 온전히 읽히도록 원문 위에 강조색만 입힌다.
    for i, (left, right) in enumerate([(321, 354), (354, 389), (389, 424), (424, 461),
                                       (500, 532), (532, 568), (568, 601), (601, 638), (638, 663)]):
        age = t - 13 - i
        if age >= 0:
            box = (left, 612, right, 648)
            frame.paste(CREAM if age < 2 else GOLD, box, letters.crop(box))
    if t >= 23:
        y = 624 + [0, 3, 6, 3, 0, 0][((t - 23) // 2) % 6]
        for row in range(4):
            draw.rectangle((676 + row * 3, y + row * 3, 696 - row * 3, y + row * 3 + 2), CREAM)
    return frame


frames = [render(t) for t in range(48)]
frames[0].save(assets / "vizorcat-v.gif", save_all=True, append_images=frames[1:],
               duration=90, disposal=1, optimize=False)
