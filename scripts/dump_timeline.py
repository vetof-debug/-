"""
把剪映 timline template.json（明文）解析成可读的时间线侧视清单。
只读原工程，不做任何写入。
"""
import json, io, os, sys

BASE = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马\Timelines'
TIMELINES = {
    '时间线01': '8FA986B3-6B88-4342-8BEB-26B89E6FE955',
    '时间线02': '963E7882-9DDA-4464-B19B-30F45E48A151',
}

def load(p):
    return json.load(io.open(p, encoding='utf-8'))

def fmt_time(us):
    sec = us / 1_000_000
    return f'{int(sec//60):02d}:{sec%60:05.2f}'

def short_path(p):
    if not p:
        return ''
    return os.path.basename(str(p).replace('\\', '/').rstrip('/'))

def main():
    d = load(os.path.join(BASE, TIMELINES['时间线02'], 'template.json'))
    mats = d.get('materials', {})
    out = []
    W = out.append

    W('=' * 78)
    W('剪映工程「法拉利黑马」— 时间线02 明文侧视清单')
    W('（此时间线是"花絮"的原型：花絮 = 它 + 后半成片重放 + 更多变速废片）')
    W('=' * 78)
    W(f'总时长: {fmt_time(d["duration"])}  ({d["duration"]} us)')
    cc = d.get('canvas_config', {})
    W(f'画布: {cc.get("width")}x{cc.get("height")}  fps={d.get("fps")}')
    W(f'轨道数: {len(d.get("tracks", []))}')
    W('')

    # build id lookup tables
    lut = {}
    for cat, items in mats.items():
        for m in items or []:
            mid = m.get('id')
            if not mid:
                continue
            info = {}
            nm = m.get('name') or m.get('material_name') or ''
            if nm:
                info['name'] = nm
            path = m.get('path') or m.get('file_Path') or ''
            if path:
                info['file'] = short_path(path)
            if cat == 'texts':
                try:
                    c = json.loads(m.get('content', '{}'))
                    info['text'] = c.get('text', '').replace('\n', ' / ')
                except Exception:
                    info['text'] = str(m.get('content', ''))[:80]
            if cat == 'videos':
                if m.get('width') and m.get('height'):
                    info['size'] = f'{m["width"]}x{m["height"]}'
            if cat == 'speeds':
                info['speed'] = m.get('speed')
            lut[mid] = (cat, info)

    # material id -> speed mapping via segment speed id
    for ti, t in enumerate(d.get('tracks', [])):
        ttype = t.get('type', '?')
        segs = t.get('segments', [])
        W(f'{("-"*78)}')
        W(f'轨道 {ti}  type={ttype}  片段数={len(segs)}  name={t.get("name","")}')
        W(f'{("-"*78)}')
        for si, s in enumerate(segs):
            tr = s.get('target_timerange', {}) or {}
            st, du = tr.get('start', 0), tr.get('duration', 0)
            src = s.get('source_timerange', {}) or {}
            line = f'  [{si}] {fmt_time(st)} → {fmt_time(st+du)}  时长 {fmt_time(du)}'
            # speed
            sp = s.get('speed')
            if not sp:
                for m in (mats.get('speeds') or []):
                    if m.get('id') == s.get('speed_id'):
                        sp = m.get('speed')
                        break
            if sp and abs(float(sp) - 1.0) > 0.001:
                line += f'  变速 {float(sp):.2f}x'
            # material id
            mid = s.get('material_id')
            if mid and mid in lut:
                cat, info = lut[mid]
                line += f'\n       素材[{cat}] ' + ' | '.join(f'{k}={v}' for k, v in info.items())
            else:
                extra = s.get('extra_material_refs') or []
                refs = []
                for r in extra:
                    if r in lut:
                        cat, info = lut[r]
                        refs.append(f'{cat}:' + ','.join(f'{k}={v}' for k, v in info.items()))
                if refs:
                    line += '\n       关联 ' + ' ; '.join(refs[:4])
            if src.get('start') is not None:
                line += f'\n       源起点 {fmt_time(src.get("start",0))}'
            W(line)
        W('')

    # dump all texts
    W('=' * 78)
    W('文字素材清单（逐字）')
    W('=' * 78)
    for i, m in enumerate(mats.get('texts') or []):
        try:
            c = json.loads(m.get('content', '{}'))
            txt = c.get('text', '').replace('\n', ' / ')
        except Exception:
            txt = str(m.get('content', ''))[:120]
        W(f'  [{i}] {txt}')

    W('')
    W('=' * 78)
    W('音频素材清单')
    W('=' * 78)
    for i, m in enumerate(mats.get('audios') or []):
        W(f'  [{i}] {short_path(m.get("path") or m.get("file_Path") or "")}  dur={fmt_time(m.get("duration",0))}')

    path = r'C:\Users\<你的用户名>\WorkBuddy\2026-12-04-14-30-33\时间线02_侧视清单.txt'
    with io.open(path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(out))
    print('written', path, len(out), 'lines')

if __name__ == '__main__':
    main()
