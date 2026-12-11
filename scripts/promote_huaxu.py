"""
把新草稿「法拉利黑马_花絮」的顶层主时间线切换为花絮时间线。
剪映打开草稿时读顶层 draft_content.json，所以要把花絮的加密时间线整文件复制过去。
- 原工程只读
- 先备份新草稿顶层文件
- 顶层 draft_content.json <- 花絮时间线 draft_content.json
- 顶层 draft_cover.jpg 保持原样（剪映会重新生成）
"""
import os, shutil, hashlib, time

DST = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马_花絮'
SRC = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马'
HX = os.path.join(SRC, 'Timelines', 'E706C5EF-FC41-4aad-A8E3-FDEB470542DD', 'draft_content.json')
TOP = os.path.join(DST, 'draft_content.json')

def h(p):
    return hashlib.md5(open(p, 'rb').read()).hexdigest()

def main():
    print('花絮时间线:', os.path.getsize(HX), 'bytes', h(HX))
    print('当前顶层  :', os.path.getsize(TOP), 'bytes', h(TOP))

    # 备份当前顶层
    bak = TOP + '.bak_' + time.strftime('%H%M%S')
    shutil.copy2(TOP, bak)
    print('已备份当前顶层 ->', os.path.basename(bak))

    # 覆盖：花絮 -> 顶层
    shutil.copy2(HX, TOP)
    print('已将花絮时间线复制到顶层')

    # 校验
    print('校验顶层 == 花絮时间线:', h(TOP) == h(HX), h(TOP))

    # 同步 template-2.tmp（剪映有时从这里恢复）
    t2 = os.path.join(DST, 'template-2.tmp')
    if os.path.exists(t2):
        shutil.copy2(t2, t2 + '.bak_' + time.strftime('%H%M%S'))
        shutil.copy2(HX, t2)
        print('已同步 template-2.tmp')

    # timeline_layout 保持激活花絮
    import json, io
    lp = os.path.join(DST, 'timeline_layout.json')
    lay = json.load(io.open(lp, encoding='utf-8'))
    lay['activeTimeline'] = 'E706C5EF-FC41-4aad-A8E3-FDEB470542DD'
    with io.open(lp, 'w', encoding='utf-8') as f:
        json.dump(lay, f, ensure_ascii=False)
    print('激活时间线:', lay['activeTimeline'])

if __name__ == '__main__':
    main()
