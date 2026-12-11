"""
只保留「法拉利黑马_花絮」草稿里的花絮时间线，移出另外两条时间线。
- 完整备份到 .backup/pre_delete_<timestamp>/
- Timelines/project.json 只留花絮，main_timeline_id 指向花絮
- timeline_layout.json 只留一个 dock，activeTimeline 指向花絮
- 顶层 draft_content.json / template-2.tmp 同步为花絮时间线
"""
import io
import json
import os
import shutil
import time

DST = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马_花絮'
HX = 'E706C5EF-FC41-4aad-A8E3-FDEB470542DD'
T01 = '8FA986B3-6B88-4342-8BEB-26B89E6FE955'
T02 = '963E7882-9DDA-4464-B19B-30F45E48A151'
TL = os.path.join(DST, 'Timelines')


def load(path):
    with io.open(path, encoding='utf-8') as f:
        return json.load(f)


def dump(path, obj):
    with io.open(path, 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, separators=(',', ':'))


def main():
    stamp = time.strftime('%Y%m%d_%H%M%S')
    bdir = os.path.join(DST, '.backup', 'pre_delete_' + stamp)
    os.makedirs(bdir, exist_ok=True)

    # 1. 备份关键文件 + 两条待移出的时间线目录
    for name in ('draft_content.json', 'template-2.tmp', 'timeline_layout.json',
                 'draft_meta_info.json', 'draft_cover.jpg'):
        p = os.path.join(DST, name)
        if os.path.exists(p):
            shutil.copy2(p, os.path.join(bdir, name))
    shutil.copy2(os.path.join(TL, 'project.json'), os.path.join(bdir, 'project.json'))
    for tid in (T01, T02):
        src = os.path.join(TL, tid)
        if os.path.isdir(src):
            shutil.copytree(src, os.path.join(bdir, tid))
    print('备份完成:', bdir)

    # 2. 备份后把两条时间线目录移出活动区（移入备份目录的子目录）
    moved = os.path.join(bdir, 'moved_out')
    os.makedirs(moved, exist_ok=True)
    for tid in (T01, T02):
        src = os.path.join(TL, tid)
        if os.path.isdir(src):
            shutil.move(src, os.path.join(moved, tid))
            print('已移出时间线目录:', tid)

    # 3. 改 project.json：只留花絮
    pj_path = os.path.join(TL, 'project.json')
    pj = load(pj_path)
    before = [(t['id'], t['name']) for t in pj['timelines']]
    print('修改前时间线:', before)
    huaxu = None
    for t in pj['timelines']:
        if t['id'] == HX:
            huaxu = t
            break
    if huaxu is None:
        raise SystemExit('ERROR: 找不到花絮时间线')
    huaxu['name'] = '花絮'
    huaxu['is_marked_delete'] = False
    pj['timelines'] = [huaxu]
    pj['main_timeline_id'] = HX
    pj['update_time'] = 0
    pj['version'] = pj.get('version', 0) + 1
    dump(pj_path, pj)
    print('修改后时间线:', [(t['id'], t['name']) for t in pj['timelines']])
    print('main_timeline_id:', pj['main_timeline_id'])

    # 4. 改 timeline_layout.json：只留花絮
    lp = os.path.join(DST, 'timeline_layout.json')
    lay = load(lp)
    lay['activeTimeline'] = HX
    lay['dockItems'] = [{
        'dockIndex': 0,
        'ratio': 1.0,
        'timelineIds': [HX],
        'timelineNames': ['花絮'],
    }]
    lay['layoutOrientation'] = 1
    dump(lp, lay)
    print('布局已改为单时间线:', json.dumps(lay, ensure_ascii=False))

    # 5. 顶层内容同步为花絮
    hx_content = os.path.join(TL, HX, 'draft_content.json')
    top = os.path.join(DST, 'draft_content.json')
    shutil.copy2(hx_content, top)
    t2 = os.path.join(DST, 'template-2.tmp')
    shutil.copy2(hx_content, t2)
    print('顶层 draft_content.json 已同步为花絮:', os.path.getsize(top), 'bytes')

    # 6. 校验
    import hashlib
    def md5(p):
        return hashlib.md5(open(p, 'rb').read()).hexdigest()
    print('顶层 == 花絮时间线:', md5(top) == md5(hx_content))
    print('当前时间线目录:', [d for d in os.listdir(TL) if os.path.isdir(os.path.join(TL, d))])


if __name__ == '__main__':
    main()
