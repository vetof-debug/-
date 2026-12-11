# -*- coding: utf-8 -*-
"""校验重建后的明文草稿：字幕落位 / 长度 / 颜色 / 6 处同步。"""
import hashlib, io, json, os

D = r"C:\Users\<你的用户名>\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft\红色权利-花絮_废片测试"
SHOTS = [(0, 1450000), (1450000, 2950000), (2950000, 4030000), (4030000, 5850000),
         (5850000, 7780000), (7780000, 9170000), (9170000, 11370000), (11370000, 12450000)]

targets = [os.path.join(D, f) for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp")]
tdir = os.path.join(D, "Timelines")
for sub in os.listdir(tdir):
    p = os.path.join(tdir, sub)
    if os.path.isdir(p):
        targets += [os.path.join(p, f) for f in ("draft_content.json", "draft_content.json.bak", "template-2.tmp")]
hs = [hashlib.sha256(io.open(f, "rb").read()).hexdigest()[:12] for f in targets]
print("plaintext locations:", len(targets), "all identical:", len(set(hs)) == 1, hs[0])

d = json.load(io.open(targets[0], encoding="utf-8"))
print("duration:", d["duration"] / 1e6, "s | canvas:", d["canvas_config"], "| fps:", d["fps"])
print("tracks:", len(d["tracks"]), "| texts:", len(d["materials"]["texts"]), "| videos:", len(d["materials"]["videos"]))

main = d["tracks"][0]
print("main segs:", [(s["target_timerange"]["start"], s["target_timerange"]["duration"]) for s in main["segments"]])

text_tracks = [t for t in d["tracks"] if t["type"] == "text"]
waste = [s for t in text_tracks[:4] for s in t["segments"]]
finish = text_tracks[4]["segments"]
ys = sorted(set(round(s["clip"]["transform"]["y"], 6) for s in waste))
xs = sorted(set(round(s["clip"]["transform"]["x"], 6) for s in waste))
scales = sorted(set(s["clip"]["scale"]["x"] for s in waste))
print("waste segs:", len(waste), "| y:", ys, "| x:", xs, "| scale:", scales)
print("finish:", [(s["target_timerange"]["start"], s["target_timerange"]["duration"],
                   s["clip"]["transform"]["x"], s["clip"]["transform"]["y"]) for s in finish])

# 与镜头等长校验：每个废片片段的 (start, end) 必须命中某镜头边界
bad = [s for s in waste if (s["target_timerange"]["start"],
                            s["target_timerange"]["start"] + s["target_timerange"]["duration"])
       not in SHOTS]
print("waste segments matching shot bounds:", len(waste) - len(bad), "/", len(waste), "| mismatches:", len(bad))

colors = {}
for t in d["materials"]["texts"]:
    colors[t["text_color"]] = colors.get(t["text_color"], 0) + 1
print("text colors:", colors)

ok = (len(set(hs)) == 1 and d["duration"] == 30490000 and len(d["tracks"]) == 10
      and len(waste) == 25 and ys == [-0.43] and scales == [0.62] and not bad
      and colors.get("#999999") == 25 and colors.get("#FFFFFF") == 1
      and finish[0]["clip"]["transform"]["y"] == -0.576)
print("VERIFY:", "PASS" if ok else "FAIL")
