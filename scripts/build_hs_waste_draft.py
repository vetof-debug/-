# -*- coding: utf-8 -*-
"""
「红色权利」花絮草稿 v3
  = 复刻用户 12/8 18:57 在剪映里的手动改稿
  + 按「法拉利黑马_花絮」(D:\\成品\\花絮.m4v) 的样式加「废片」「成片」字幕

用户手动改稿（已用 GUI 逐点核实）：
  * 删掉前半花絮段末尾的品牌卡段 L9（12.45–18.04s）
  * 前半花絮 0–12.45s（8 个镜头 + 黑白废片小窗），后半 12.45–30.49s 直接接
    一整段干净成片重放（18.04s，含片尾品牌卡）
  * 总长 36.08s → 30.49s（00:00:30:15）；小窗数量/位置/变速一律未动

字幕（参照骑马花絮抽帧实测）：
  * 「废片」：每个黑白小窗底部居中的白色小字，距小窗底边约 60px
  * 「成片」：画面顶部居中的白色小字，整段成片重放期间常驻（y≈130px / 1920）

时间线结构：
  主轨 flag0   : 8 段镜头 + 1 段成片重放
  画中画 flag2 : 4 轨、8 组、25 个小窗（L4=4 窗，其余=3 窗）
  文字轨 type=text : 5 轨（4 条「废片」+ 1 条「成片」），26 个文字片段
"""
import json, io, os, shutil, uuid, time

FPS = 30
CANVAS_W, CANVAS_H = 1080, 1920

FILM = r"D:\成品\红色权利.m4v"
FILM_DUR = 18040000                 # 18.04s
HUAXU_END = 12450000                # 用户把花絮段截到 12.45s（删掉 L9 品牌卡）
TOTAL_DUR = HUAXU_END + FILM_DUR    # 30.49s

ASSETS = r"C:\Users\<你的用户名>\WorkBuddy\2026-12-04-14-30-33\hs_assets\waste3"
ASSETS2 = r"C:\Users\<你的用户名>\WorkBuddy\2026-12-04-14-30-33\hs_assets\waste2"

# 原剪辑镜头切点（前 8 个镜头；L9 品牌卡段已按用户改稿删除）
SHOTS = [
    (0,        1450000),   # L1 手部滴管特写
    (1450000,  2950000),   # L2 俯视俯拍
    (2950000,  4030000),   # L3 背影 / 侧背
    (4030000,  5850000),   # L4 面部 / 上半身正面
    (5850000,  7780000),   # L5 俯拍躺姿
    (7780000,  9170000),   # L6 沙发扶手手部
    (9170000,  11370000),  # L7 侧躺肩颈
    (11370000, 12450000),  # L8 趴姿大手
]

GROUPS = [
    ["F19", "F11", "F02"],           # L1 手部特写组
    ["F14", "F16", "F18"],           # L2 俯拍组
    ["F20", "F10", "F07"],           # L3 侧向组
    ["F01", "F03", "F04", "F08"],    # L4 正面半身组（4 窗）
    ["F09", "F16", "F21"],           # L5 躺姿组
    ["F11", "F20", "F22"],           # L6 扶手手部组
    ["F09", "F10", "F07"],           # L7 侧躺组
    ["3109bot", "F19", "F20"],       # L8 趴姿大手组
]

SPECIAL = {"3109bot": (ASSETS2, "w10_3109bot.mp4", 3040000)}
SPEEDS = [1.2, 0.9, 1.1, 1.3]

PIP_Y = -0.60
LAYOUT = {
    # 中列不能写 0.0：剪映会当成「未设置」把这一段丢掉
    3: (0.28, [-0.575, 0.006, 0.575]),
    4: (0.24, [-0.734, -0.245, 0.245, 0.734]),
}

# ---- 字幕位置 ----
# v4: 「废片」贴小窗底部、纯白；「成片」画面顶部
# 12/9 09:48 用户改稿（只改第一个镜头，本次按相同标准统一到全部 8 组）：
#   * 废片片段/文字长度：a+0.15s ~ b-0.12s  ->  a ~ b（与镜头等长）
#   * 「废片」文字从窗底移到窗顶：实测画布 y≈1323 -> transform.y=-0.378
#   * 「废片」文字调淡（不透明度≈60%）：等效 RGB 0.6 灰，白底/深底均可见
#   * 「成片」文字从顶部 y≈129 移到下部 y≈1513 -> transform.y=-0.576
#   * 字体/字号/片段缩放仍为 系统 / 15 / 0.62，未动
# 12/9 10:29 用户再次改稿（发截图强调「这三个字我降低了，之前超出小画面了」）：
#   * -0.378 让字顶超出小窗上沿约 25px，字跑到窗外主画面里 -> 用户手动把字降低
#   * 硬规则：「废片」必须完整落在小窗内部，窗顶留余量；从 469x831 截图实测
#     窗顶 y=571（画布 1319）、文字行 y=584..605、中心 y=594.5（画布 1374）
#   * 新落位 transform.y = -0.43（字顶≈1345，距窗顶≈25px），比 -0.378 下移约 51px
SUB_WASTE_Y = -0.43
SUB_FINISH_X = 0.0001      # 不能写 0.0，剪映会判为未设置
SUB_FINISH_Y = -0.576      # 画面下部：y_pixel = 960 - (-0.576)*960 = 1513
WASTE_GRAY = 0.6           # 「废片」调淡后的等效灰度（用户称「透明度」）
# 与范本「法拉利黑马_花絮」精确对齐（在剪映里选中范本「废片」实测）：
#   字体 = 「系统」，字号 = 15  → 与 _text_material() 完全一致
#   范本字高 57.5px / 1080x1920 画布；v3 初版渲染 93.8px，差 1.63 倍
#   故文字片段整体缩放 0.62（clip.scale），属性面板仍显示 系统 / 15，视觉与范本一致
TEXT_SCALE = 0.62

DRAFT_NAME = "红色权利-花絮_废片测试"
OUT_ROOT = r"C:\Users\<你的用户名>\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft"
OUT_DIR = os.path.join(OUT_ROOT, DRAFT_NAME)
VID_DIR = os.path.join(OUT_DIR, "assets", "video")


def uid():
    return str(uuid.uuid4()).upper()


def _refs(buckets, speed=1.0):
    out = []
    for bucket, typ in buckets:
        i = uid()
        base = {"id": i, "type": typ}
        if typ == "canvas_color":
            base.update({"album_image": "", "blur": 0, "color": "", "image": "",
                         "image_id": "", "image_name": "", "source_platform": 0, "team_id": ""})
        elif typ == "speed":
            base.update({"speed": speed, "mode": 0, "curve_speed": None})
        elif typ == "placeholder_info":
            base.update({"error_path": "", "error_text": "", "meta_type": "none",
                         "res_path": "", "res_text": ""})
        elif typ == "none":
            base.update({"audio_channel_mapping": 0, "is_config_open": False})
        elif typ == "vocal_separation":
            base.update({"choice": 0, "enter_from": "", "final_algorithm": "",
                         "production_path": "", "removed_sounds": [], "time_range": None})
        elif typ == "material_color":
            base.update({"gradient_angle": 90, "gradient_colors": [], "gradient_percents": [],
                         "height": 0, "is_color_clip": False, "is_gradient": False,
                         "solid_color": "", "width": 0})
        bucket.append(base)
        out.append(i)
    return out


def _video_material(path, name, dur, has_audio, w=CANVAS_W, h=CANVAS_H):
    return {
        "id": uid(), "path": path, "material_name": name,
        "type": "video", "duration": dur, "width": w, "height": h,
        "category_id": "", "category_name": "local", "check_flag": 7,
        "crop": {"lower_left_x": 0, "lower_left_y": 1, "lower_right_x": 1, "lower_right_y": 1,
                 "upper_left_x": 0, "upper_left_y": 0, "upper_right_x": 1, "upper_right_y": 0},
        "has_audio": has_audio, "extra_type_option": 0, "formula_id": "", "freeze": None,
        "intensifies_audio_path": "", "intensifies_path": "",
        "is_ai_generate_content": False, "is_copyright": False,
        "is_text_edit_overdub": False, "is_unified_beauty_mode": False,
        "local_id": "", "local_material_id": uid(),
        "material_url": "", "media_path": "", "object_locked": None,
        "origin_material_id": "", "request_id": "", "reverse_path": "", "source_platform": 0,
        "stable": {"matrix_path": "", "stable_level": 0, "time_range": {"duration": 0, "start": 0}},
        "team_id": "",
        "video_algorithm": {"algorithms": [], "deflicker": None, "motion_blur_config": None,
                            "noise_reduction": None, "path": "", "quality_enhance": None,
                            "time_range": None},
    }


def _text_material(text, size=15, gray=None):
    """剪映原生文字材料，格式抄自 法拉利黑马/Timelines/963E7882/template.json。
    无描边无阴影、系统默认字体；gray 不为 None 时按等效灰度渲染（调淡）。"""
    color = [gray, gray, gray] if gray is not None else [1.0, 1.0, 1.0]
    hexc = "#FFFFFF" if gray is None else "#%02X%02X%02X" % ((int(round(gray * 255)),) * 3)
    styles = [{
        "fill": {"content": {"render_type": "solid", "solid": {"color": color}}},
        "size": size, "useLetterColor": True, "range": [0, len(text)],
    }]
    return {
        "id": uid(), "type": "text",
        "content": json.dumps({"text": text, "styles": styles}, ensure_ascii=False),
        "text_color": hexc,
        "font_path": "", "font_resource_id": "", "font_source_platform": 0,
        "fonts": [], "words": {}, "current_words": {}, "combo_info": {},
        "lyrics_template": {"resource_id": "", "path": ""},
        "caption_template_info": {"resource_id": "", "path": ""},
        "line_spacing": 0.02, "letter_spacing": 0.0,
        "border_width": 0.0, "shadow_distance": 0.0, "shadow_alpha": 0.0,
        "shadow_angle": -45.0,
        "shadow_point": {"x": 0.636396103067893, "y": -0.636396103067893},
        "shadow_smoothing": 0.45,
        "initial_scale": 1, "force_apply_line_max_width": True,
        "use_effect_default_color": False, "layer_weight": 1,
    }


def _seg(mat_id, tgt_start, tgt_dur, src_start, src_dur, speed, scale, x, y,
         ridx, tridx, volume=0.0, refs=None):
    return {
        "id": uid(), "material_id": mat_id, "raw_segment_id": uid(),
        "target_timerange": {"start": tgt_start, "duration": tgt_dur},
        "source_timerange": {"start": src_start, "duration": src_dur},
        "speed": speed, "volume": volume, "visible": True, "reverse": False,
        "clip": {"alpha": 1.0, "rotation": 0,
                 "scale": {"x": scale, "y": scale},
                 "transform": {"x": x, "y": y},
                 "flip": {"horizontal": False, "vertical": False}},
        "render_index": ridx, "track_render_index": tridx, "track_attribute": 0,
        "extra_material_refs": refs or [],
        "common_keyframes": [], "keyframe_refs": [],
    }


def _text_seg(mat_id, tgt_start, tgt_dur, x, y, ridx, tridx):
    """文字轨片段（无 flag / 无 source_timerange，与剪映原生 text 轨一致）"""
    return {
        "id": uid(), "material_id": mat_id,
        "target_timerange": {"start": tgt_start, "duration": tgt_dur},
        "render_index": ridx, "track_render_index": tridx,
        "visible": True,
        "clip": {"scale": {"x": TEXT_SCALE, "y": TEXT_SCALE},
                 "transform": {"x": x, "y": y}, "flip": {}},
        "extra_material_refs": [],
        "source": "segmentsourcenormal",
        "responsive_layout": {}, "render_timerange": {},
        "enable_adjust": False, "enable_adjust_mask": False,
        "enable_lut": False, "enable_hsl": False,
    }


def build():
    old_id = None
    mp = os.path.join(OUT_DIR, "draft_meta_info.json")
    if os.path.exists(mp):
        try:
            old_id = json.load(io.open(mp, encoding="utf-8")).get("draft_id")
        except Exception:
            old_id = None
    if not old_id:
        # 草稿被剪映接管后 draft_meta_info.json 会加密，改从索引里取原 draft_id
        try:
            root = json.load(io.open(os.path.join(OUT_ROOT, "root_meta_info.json"), encoding="utf-8"))
            for e in root.get("all_draft_store", []):
                if os.path.normcase(e.get("draft_fold_path", "")) == os.path.normcase(OUT_DIR):
                    old_id = e.get("draft_id")
                    break
        except Exception:
            pass
    draft_id = old_id or uid()
    now_us = int(time.time() * 1_000_000)
    os.makedirs(VID_DIR, exist_ok=True)

    canvases, speeds, placeholders, scms, vocs, mcolors = [], [], [], [], [], []
    buckets = ((canvases, "canvas_color"), (speeds, "speed"),
               (placeholders, "placeholder_info"), (scms, "none"),
               (vocs, "vocal_separation"), (mcolors, "material_color"))
    videos, texts, tracks = [], [], []

    # ---------- 主轨：8 个镜头片段 + 1 段干净成片重放 ----------
    main_vid = _video_material(FILM, os.path.basename(FILM), FILM_DUR, True)
    videos.append(main_vid)
    main_segs = []
    for a, b in SHOTS:
        main_segs.append(_seg(main_vid["id"], a, b - a, a, b - a, 1.0, 1.0, 0, 0,
                              0, 0, volume=1.0, refs=_refs(buckets, 1.0)))
    # 用户改稿：成片重放从 HUAXU_END 开始，整段 18.04s
    main_segs.append(_seg(main_vid["id"], HUAXU_END, FILM_DUR, 0, FILM_DUR, 1.0, 1.0, 0, 0,
                          0, 0, volume=1.0, refs=_refs(buckets, 1.0)))
    tracks.append({"id": uid(), "type": "video", "name": "video", "attribute": 0,
                   "segments": main_segs, "is_default_name": False, "flag": 0})

    # ---------- 画中画：8 组同类型废片小窗 ----------
    mat_cache = {}
    for grp in GROUPS:
        for key in grp:
            if key in mat_cache:
                continue
            if key in SPECIAL:
                base, fname, dur = SPECIAL[key]
            else:
                base, fname, dur = ASSETS, key + ".mp4", 4000000
            src = os.path.join(base, fname)
            if not os.path.exists(src):
                raise SystemExit("missing source asset: " + src)
            dst = os.path.join(VID_DIR, key + ".mp4")
            shutil.copyfile(src, dst)
            mat_cache[key] = (dst, key + ".mp4", dur)
    for key, (dst, fname, dur) in mat_cache.items():
        videos.append(_video_material(dst, fname, dur, False))
    mats = {v["path"]: v for v in videos}

    pip_tracks = [{"id": uid(), "type": "video", "name": "video", "attribute": 0,
                   "segments": [], "is_default_name": False, "flag": 2} for _ in range(4)]
    ridx = 0
    for gi, grp in enumerate(GROUPS):
        a, b = SHOTS[gi]
        n = len(grp)
        scale, xs = LAYOUT[n]
        start, end = a, b          # 12/9 用户改稿：废片与镜头等长（不再留前后空档）
        tgt = end - start
        for k, key in enumerate(grp):
            dst, fname, dur = mat_cache[key]
            spd = SPEEDS[(gi + k) % len(SPEEDS)]
            need = int(tgt * spd)
            if need > dur:
                spd = round(dur / float(tgt), 3)
                need = int(tgt * spd)
            ridx += 1
            pip_tracks[k]["segments"].append(
                _seg(mats[dst]["id"], start, tgt, 0, need, spd, scale, xs[k], PIP_Y,
                     ridx, k + 1, volume=0.0, refs=_refs(buckets, spd)))
    tracks.extend(pip_tracks)

    # ---------- 文字轨：「废片」×N + 「成片」 ----------
    # 4 条「废片」轨，按组内窗口序号落轨；同轨不同片段各自设 transform.x
    sub_tracks = [{"id": uid(), "type": "text", "name": "text",
                   "segments": [], "is_default_name": False} for _ in range(4)]
    rx = 14000
    for gi, grp in enumerate(GROUPS):
        a, b = SHOTS[gi]
        n = len(grp)
        _, xs = LAYOUT[n]
        start, end = a, b          # 12/9 用户改稿：废片与镜头等长（不再留前后空档）
        tgt = end - start
        y = SUB_WASTE_Y
        for k in range(n):
            tm = _text_material("废片", gray=WASTE_GRAY)
            texts.append(tm)
            rx += 1
            sub_tracks[k]["segments"].append(
                _text_seg(tm["id"], start, tgt, xs[k], y, rx, 5 + k))
    tracks.extend(sub_tracks)

    # 「成片」：整段成片重放期间常驻，画面顶部居中
    tm = _text_material("成片")
    texts.append(tm)
    rx += 1
    tracks.append({"id": uid(), "type": "text", "name": "text",
                   "segments": [_text_seg(tm["id"], HUAXU_END, FILM_DUR,
                                          SUB_FINISH_X, SUB_FINISH_Y, rx, 9)],
                   "is_default_name": False})

    draft = {
        "id": draft_id, "name": DRAFT_NAME, "duration": TOTAL_DUR, "fps": FPS,
        "canvas_config": {"width": CANVAS_W, "height": CANVAS_H, "ratio": "9:16"},
        "platform": {"app_source": "lv", "app_version": "11.9.3", "os": "windows"},
        "tracks": tracks,
        "materials": {
            "videos": videos, "audios": [], "texts": texts, "stickers": [],
            "video_effects": [], "transitions": [], "masks": [], "chromas": [],
            "audio_fades": [], "audio_effects": [],
            "canvases": canvases, "speeds": speeds,
            "sound_channel_mappings": scms, "vocal_separations": vocs,
            "placeholders": [], "common_mask": [], "placeholder_infos": placeholders,
            "material_colors": mcolors, "material_animations": [],
        },
        "extra_info": {"created_via": "build_hs_waste_draft_v3",
                       "mode": "user-edited(8 shots + clean replay) + waste/finish captions"},
    }

    plain = json.dumps(draft, ensure_ascii=False)
    # 剪映可能读顶层 / 时间线目录 / 备份，全部同步为明文，避免它拿旧的加密内容覆盖
    targets = [
        os.path.join(OUT_DIR, "draft_content.json"),
        os.path.join(OUT_DIR, "draft_content.json.bak"),
        os.path.join(OUT_DIR, "template-2.tmp"),
    ]
    tdir = os.path.join(OUT_DIR, "Timelines")
    if os.path.isdir(tdir):
        for sub in os.listdir(tdir):
            p = os.path.join(tdir, sub)
            if os.path.isdir(p):
                for fn in ("draft_content.json", "draft_content.json.bak", "template-2.tmp"):
                    targets.append(os.path.join(p, fn))
    for f in targets:
        with io.open(f, "w", encoding="utf-8") as fh:
            fh.write(plain)

    cover = os.path.join(OUT_DIR, "draft_cover.jpg")
    meta = {
        "draft_cover": "draft_cover.jpg" if os.path.exists(cover) else "",
        "draft_fold_path": OUT_DIR, "draft_id": draft_id,
        "draft_is_ai_shorts": False, "draft_is_invisible": False,
        "draft_json_file": os.path.join(OUT_DIR, "draft_content.json"),
        "draft_name": DRAFT_NAME, "draft_new_version": "", "draft_root_path": OUT_ROOT,
        "draft_timeline_materials_size": 0,
        "tm_draft_create": now_us, "tm_draft_modified": now_us, "tm_draft_removed": 0,
        "tm_duration": TOTAL_DUR,
        "draft_materials": [{"type": 0, "value": [
            {"ai_group_type": "", "create_time": -1, "duration": v["duration"],
             "enter_from": 0, "extra_info": v["material_name"], "file_Path": v["path"],
             "height": v["height"], "id": v["local_material_id"],
             "import_time": -1, "import_time_ms": -1, "item_source": 1,
             "material_color_tag": "", "md5": "", "metetype": "video",
             "roughcut_time_range": {"duration": -1, "start": -1},
             "sub_time_range": {"duration": -1, "start": -1},
             "type": 0, "width": v["width"]}
            for v in videos]}],
    }
    with io.open(mp, "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False)

    print("OK:", OUT_DIR)
    print("duration", TOTAL_DUR / 1e6, "s  tracks", len(tracks),
          "segments", sum(len(t["segments"]) for t in tracks),
          "texts", len(texts), "videos", len(videos))
    for t in tracks:
        print("  track", t["type"], "flag", t.get("flag"), "segs", len(t["segments"]))
    print("plaintext written to", len(targets), "locations")


def register():
    rp = os.path.join(OUT_ROOT, "root_meta_info.json")
    root = json.load(io.open(rp, encoding="utf-8"))
    meta = json.load(io.open(os.path.join(OUT_DIR, "draft_meta_info.json"), encoding="utf-8"))
    store = root.setdefault("all_draft_store", [])
    for e in store:
        if os.path.normcase(e.get("draft_fold_path", "")) == os.path.normcase(OUT_DIR):
            for k in ("draft_name", "draft_id", "tm_duration", "draft_cover",
                      "tm_draft_modified", "draft_fold_path", "draft_json_file"):
                e[k] = meta.get(k, e.get(k))
            break
    else:
        store.insert(0, {"draft_cover": meta["draft_cover"], "draft_fold_path": OUT_DIR,
                         "draft_id": meta["draft_id"], "draft_name": DRAFT_NAME,
                         "draft_json_file": meta["draft_json_file"],
                         "draft_root_path": OUT_ROOT, "tm_duration": meta["tm_duration"],
                         "tm_draft_create": meta["tm_draft_create"],
                         "tm_draft_modified": meta["tm_draft_modified"],
                         "tm_draft_removed": 0})
    json.dump(root, io.open(rp, "w", encoding="utf-8"), ensure_ascii=False)
    print("registered in root_meta_info.json")


if __name__ == "__main__":
    build()
    register()
