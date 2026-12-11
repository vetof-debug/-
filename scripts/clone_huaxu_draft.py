"""
把「法拉利黑马」工程整包复制成一个新草稿「法拉利黑马_花絮」。
- 原工程只读，不做任何写入
- 保留三条时间线，timeline_layout 激活花絮
- 跳过 185MB 的 matting 抠像缓存（不影响时间线/素材，剪映需要时会重建）
- 索引 root_meta_info.json 先备份，再追加新条目
"""
import os, shutil, json, io, uuid, time

SRC = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马'
DST = r'Y:\剪映素材勿动！！！\JianyingPro Drafts\法拉利黑马_花絮'
INDEX = r'C:\Users\<你的用户名>\AppData\Local\JianyingPro\User Data\Projects\com.lveditor.draft\root_meta_info.json'
INDEX_BAK = INDEX + '.bak_before_huaxu_clone'

SKIP_DIRS = {'matting'}  # 抠像缓存，剪映按需重建

def log(*a):
    print(*a, flush=True)

def copy_project():
    if os.path.exists(DST):
        log('目标已存在，先检查是否为空壳')
        return False
    os.makedirs(DST, exist_ok=False)
    total = 0
    n = 0
    for root, dirs, files in os.walk(SRC):
        rel = os.path.relpath(root, SRC)
        # 过滤要跳过的目录
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        dstroot = DST if rel == '.' else os.path.join(DST, rel)
        if not os.path.isdir(dstroot):
            os.makedirs(dstroot, exist_ok=True)
        for f in files:
            s = os.path.join(root, f)
            d = os.path.join(dstroot, f)
            try:
                shutil.copy2(s, d)
                total += os.path.getsize(s)
                n += 1
            except Exception as e:
                log('  COPY FAIL', f, str(e)[:80])
    log(f'复制完成: {n} 文件, {total/1024/1024:.1f} MB')
    return True

def register():
    if not os.path.exists(INDEX_BAK):
        shutil.copy2(INDEX, INDEX_BAK)
        log('索引已备份 ->', INDEX_BAK)
    d = json.load(io.open(INDEX, encoding='utf-8'))
    # 幂等检查
    for e in d.get('all_draft_store', []):
        if e.get('draft_name') == '法拉利黑马_花絮':
            log('索引条目已存在，跳过注册')
            return
    src_entry = None
    for e in d.get('all_draft_store', []):
        if e.get('draft_name') == '法拉利黑马':
            src_entry = e
            break
    if not src_entry:
        raise RuntimeError('找不到原草稿索引条目')
    import copy
    e = copy.deepcopy(src_entry)
    new_id = str(uuid.uuid4()).upper()
    e['draft_name'] = '法拉利黑马_花絮'
    e['draft_id'] = new_id
    e['draft_root_path'] = 'Y:/剪映素材勿动！！！/JianyingPro Drafts'
    e['draft_fold_path'] = 'Y:/剪映素材勿动！！！/JianyingPro Drafts/法拉利黑马_花絮'
    e['draft_json_file'] = 'Y:/剪映素材勿动！！！/JianyingPro Drafts/法拉利黑马_花絮/draft_content.json'
    e['draft_cover'] = 'Y:/剪映素材勿动！！！/JianyingPro Drafts/法拉利黑马_花絮/draft_cover.jpg'
    e['tm_draft_modified'] = int(time.time() * 1_000_000)
    e['tm_draft_create'] = int(time.time() * 1_000_000)
    e['draft_timeline_materials_size'] = 0
    d['all_draft_store'].append(e)
    d['draft_ids'] = len(d['all_draft_store'])
    with io.open(INDEX, 'w', encoding='utf-8') as f:
        json.dump(d, f, ensure_ascii=False)
    log('已注册索引条目, 新 draft_id =', new_id)

def verify():
    log('\n=== 校验新草稿 ===')
    for f in ['draft_content.json', 'draft_meta_info.json', 'draft_cover.jpg',
              'timeline_layout.json', 'Timelines/project.json']:
        p = os.path.join(DST, f)
        log(f'  {f:28s} exists={os.path.exists(p)}', os.path.getsize(p) if os.path.exists(p) else '')
    # 三条时间线
    tp = os.path.join(DST, 'Timelines', 'project.json')
    d = json.load(io.open(tp, encoding='utf-8'))
    log('  时间线:', [(t['name'], t['id']) for t in d['timelines']])
    lay = json.load(io.open(os.path.join(DST, 'timeline_layout.json'), encoding='utf-8'))
    log('  激活时间线:', lay.get('activeTimeline'))
    # 花絮加密时间线是否完整复制
    h1 = os.path.join(SRC, 'Timelines', 'E706C5EF-FC41-4aad-A8E3-FDEB470542DD', 'draft_content.json')
    h2 = os.path.join(DST, 'Timelines', 'E706C5EF-FC41-4aad-A8E3-FDEB470542DD', 'draft_content.json')
    import hashlib
    h = lambda p: hashlib.md5(open(p, 'rb').read()).hexdigest()
    log('  花絮时间线 MD5 原/副本:', h(h1), h(h2), '一致' if h(h1) == h(h2) else '不一致!')

if __name__ == '__main__':
    log('开始复制:', SRC)
    log('目标:', DST)
    if copy_project():
        register()
        verify()
