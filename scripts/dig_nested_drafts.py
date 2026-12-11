"""递归挖出 subdraft -> materials.drafts[].draft 里的真实素材/特效/调色。"""
import io
import json
import os

BASE = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马_花絮\subdraft'


def load(p):
    with io.open(p, encoding='utf-8') as f:
        return json.load(f)


def short(p):
    return os.path.basename(str(p or '').replace('\\', '/').rstrip('/'))


def scan(d, tag):
    mats = d.get('materials', {}) or {}
    print('  --- %s  时长=%s 轨道=%d' % (tag, d.get('duration'), len(d.get('tracks', []))))
    for cat in ('videos', 'images', 'audios', 'effects', 'video_effects', 'filters',
                'adjusts', 'hsl', 'speeds', 'texts'):
        items = mats.get(cat) or []
        if not items:
            continue
        print('    [%s] %d' % (cat, len(items)))
        for m in items:
            path = m.get('path') or m.get('file_Path') or ''
            nm = m.get('material_name') or m.get('name') or ''
            eid = m.get('effect_id') or m.get('filter_id') or ''
            extra = []
            for k in ('adjust_params', 'intensity', 'value', 'speed', 'color', 'brightness'):
                if k in m and m[k] not in (None, '', 0, 0.0):
                    extra.append('%s=%s' % (k, str(m[k])[:60]))
            if path or nm or eid or extra:
                print('       %s | %s | %s | %s' % (
                    short(path), nm[:40], str(eid)[:40], ' '.join(extra)))
    for ti, t in enumerate(d.get('tracks', [])):
        segs = t.get('segments', []) or []
        if segs:
            print('    轨%d %s 片段=%d' % (ti, t.get('type'), len(segs)))
            for s in segs[:12]:
                tr = s.get('target_timerange', {}) or {}
                print('       %s +%s  mid=%s extra=%s' % (
                    tr.get('start'), tr.get('duration'), s.get('material_id'),
                    (s.get('extra_material_refs') or [])[:5]))
    # 递归
    for i, nd in enumerate(mats.get('drafts') or []):
        inner = nd.get('draft')
        if isinstance(inner, dict):
            scan(inner, tag + '/draft[%d]' % i)


def main():
    for sid in sorted(os.listdir(BASE)):
        p = os.path.join(BASE, sid, 'draft_content.json')
        if not os.path.exists(p):
            continue
        print('=' * 84)
        print('复合片段', sid)
        scan(load(p), 'root')


if __name__ == '__main__':
    main()
