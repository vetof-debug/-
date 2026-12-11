"""把用户截图里读到的素材编号，与磁盘上的真实文件一一对应。"""
import os

BASE = r'E:\美甲\AI短剧\人与马'
IDS = ['4387', '4421', '4492', '4542', '4640', '4713', '4835', '4894',
       '3585', '3778', '4250', '4359', '4466', '9a4157c5']

files = os.listdir(BASE)
vids = [f for f in files if f.lower().endswith('.mov')]
print('目录中 mov 共 %d 个\n' % len(vids))

out = []
for i in IDS:
    if i == '9a4157c5':
        hits = [f for f in files if f.startswith('9a4157c5')]
    else:
        hits = [f for f in vids if i in f]
    if hits:
        for h in hits:
            line = '%s -> %s' % (i, h)
            print(line)
            out.append(line)
    else:
        line = '%s -> [未找到]' % i
        print(line)
        out.append(line)

with open(r'C:\Users\<你的用户名>\WorkBuddy\2026-12-04-14-30-33\花絮使用素材_磁盘路径.txt', 'w', encoding='utf-8') as f:
    f.write('花絮工程使用的素材 —— 磁盘路径对照\n')
    f.write('所在目录: ' + BASE + '\n')
    f.write('=' * 70 + '\n')
    for line in out:
        f.write(line + '\n')
print('\n清单已写出')
