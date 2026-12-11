# -*- coding: utf-8 -*-
"""从用户截图里量「废片」字幕相对小窗上沿的位置，换算回 1080x1920 画布的 transform.y。
只用 Pillow（环境里没有 numpy）。截图 469x831 是 1080x1920 画布的等比缩小。"""
from PIL import Image

P = r"D:\微信缓存\xwechat_files\<你的微信ID>\temp\InputTemp\<截图文件名>.png"
im = Image.open(P).convert("L")
w, h = im.size
k = h / 1920.0                      # 图 -> 画布的换算系数
print("size:", w, h, "ratio:", round(w / h, 4), "k(canvas/px):", round(k, 5))

px = list(im.getdata())
rows = [px[y * w:(y + 1) * w] for y in range(h)]

# 1) 相邻行平均差 -> 小窗上下边界
d = [sum(abs(a - b) for a, b in zip(rows[y], rows[y + 1])) / w for y in range(h - 1)]
tops = sorted(range(h - 1), key=lambda y: -d[y])[:8]
print("strong edges (y, delta):", [(y + 1, round(d[y], 1)) for y in sorted(tops)])
WIN_TOP, WIN_BOT = 571, 777
print("window top/bottom in canvas px:", round(WIN_TOP / k, 1), round(WIN_BOT / k, 1))

# 2) 四个小窗各自范围内，逐行统计中灰像素（灰字 ~150-160，白底 ~240）
edges = [(0, 117), (117, 234), (234, 352), (352, 469)]
for i, (x0, x1) in enumerate(edges, 1):
    prof = [(y, sum(1 for v in rows[y][x0:x1] if 120 <= v <= 195))
            for y in range(WIN_TOP, WIN_TOP + 70)]
    peak = max(p[1] for p in prof)
    hit = [y for y, c in prof if c >= peak * 0.45 and c > 12]
    if hit:
        y0, y1 = min(hit), max(hit)
        cy = (y0 + y1) / 2.0
        cy_canvas = cy / k
        ty = -(cy_canvas - 960) / 960
        print("win%d: gray peak=%d rows=%d..%d center_img=%.1f center_canvas=%.1f "
              "transform.y=%.4f  |  word top canvas=%.1f (win top %.1f, inside=%+.1fpx)"
              % (i, peak, y0, y1, cy, cy_canvas, ty, cy_canvas - 57.5 / 2,
                 WIN_TOP / k, (cy_canvas - 57.5 / 2) - WIN_TOP / k))
    else:
        print("win%d: no text detected, peak=%d" % (i, peak))
    print("   profile:", [(y, c) for y, c in prof if c > 12][:40])

# 2b) 中央窄带 + 白底阈值(<205) 精测文字行上下界，避开窗内深色人物与边框
print("---- narrow-band text rows ----")
for i, (x0, x1) in enumerate(edges, 1):
    cx0, cx1 = x0 + 22, x1 - 22
    prof = [(y, sum(1 for v in rows[y][cx0:cx1] if v < 205))
            for y in range(575, 635)]
    peak = max(c[1] for c in prof)
    hit = [y for y, c in prof if c >= peak * 0.35 and c > 8]
    if hit:
        y0, y1 = min(hit), max(hit)
        cy = (y0 + y1) / 2.0
        cy_canvas = cy / k
        ty = -(cy_canvas - 960) / 960
        print("win%d: rows=%d..%d center_img=%.1f center_canvas=%.1f transform.y=%.4f "
              "word_top=%.1f inside_win=%+.1fpx"
              % (i, y0, y1, cy, cy_canvas, ty, cy_canvas - 28.75,
                 (cy_canvas - 28.75) - WIN_TOP / k))

# 3) v5 旧值对照
old = -0.378
old_cy = 960 - old * 960
print("OLD v5 -0.378: center_canvas=%.1f word_top=%.1f (win top %.1f, OVERFLOW=%+.1fpx)"
      % (old_cy, old_cy - 57.5 / 2, WIN_TOP / k, WIN_TOP / k - (old_cy - 57.5 / 2)))
