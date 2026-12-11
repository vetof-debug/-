"""解析花絮草稿 subdraft 里的明文复合片段：素材路径、特效、滤镜、调色参数。"""
import io
import json
import os

BASE = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马_花絮\subdraft'


def load(p):
    with io.open(p, encoding='utf-8') as f:
        return json.load(f)


def short(p):
    return os.path.basename(str(p or '').replace('\\', '/').rstrip('/'))


def main():
    for sid in sorted(os.listdir(BASE)):
        p = os.path.join(BASE, sid, 'draft_content.json')
        if not os.path.exists(p):
            continue
        d = load(p)
        print('=' * 80)
        print('复合片段', sid, ' 时长', d.get('duration'), 'us  轨道数', len(d.get('tracks', [])))
        mats = d.get('materials', {}) or {}
        # 素材
        for cat in ('videos', 'images', 'audios', 'texts', 'effects', 'filters', 'adjusts'):
            items = mats.get(cat) or []
            if not items:
                continue
            print('  [%s] %d 个' % (cat, len(items)))
            for m in items:
                info = {k: v for k, v in m.items() if k in (
                    'name', 'path', 'material_name', 'effect_id', 'filter_id',
                    'adjust_params', 'value', 'intensity', 'speed')}
                if 'path' in info:
                    info['path'] = short(info['path'])
                s = json.dumps(info, ensure_ascii=False)
                print('     ', s[:400])
        # 轨道片段
        for ti, t in enumerate(d.get('tracks', [])):
            segs = t.get('segments', []) or []
            print('  轨%d type=%s 片段数=%d' % (ti, t.get('type'), len(segs)))
            for s in segs:
                tr = s.get('target_timerange', {}) or {}
                print('     %s-%s  material=%s  extra=%s' % (
                    tr.get('start'), (tr.get('start', 0) or 0) + (tr.get('duration', 0) or 0),
                    s.get('material_id'), s.get('extra_material_refs')))


if __name__ == '__main__':
    main()
