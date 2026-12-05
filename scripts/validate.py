# -*- coding: utf-8 -*-
"""Obsidian 知识库全量校验。

用法: python validate.py <知识库文件夹路径>

检查项:
1. 双链 0 断链 (文件存在 / 标题存在 / 块锚点存在)
2. 知识点小节结构齐全：无①②③④四级标题、有易混点/知识点/本节词汇 callout、知识点含记忆口诀
3. 易混点每节非空、无空词汇块（本节无独立词汇）、英文条目有中文对照
4. 记忆卡格式与块锚点连续编号
5. Callout 无紧邻合并
6. 表格分隔行正确
7. 音标无 ? 或原词回退
8. 图片嵌入（准则二）目标文件存在（含 attachments/）
9. 英文资产底线：00/98 文件齐全（v20 起不要求 99 提示词模板）；每章（含英文术语）至少 1 个本节词汇反链框且指向 98 块锚点

退出码: 0 = 全部通过, 1 = 有错误
"""
import sys, re
from pathlib import Path

# 章节 01-97；00/98 是工具页（v20 起不要求 99），不按知识点结构校验
CHAPTER_PREFIXES = tuple('%02d' % i for i in range(1, 98))
# v17: 不再使用四块标题；每节必须有易混点+知识点 callout、知识点含记忆口诀。
# 本节词汇为可选：按用户要求，无独立词汇的节整块不显示。
REQUIRED_CALLOUTS = ['[!warning] ⚠️ 易混点', '[!tip] 💡 知识点']
OPTIONAL_CALLOUT = '[!tip] 🔤 本节词汇'


def collect(files):
    anchors, titles = set(), {}
    for f in files:
        txt = re.sub(r'```.*?```', '', f.read_text(encoding='utf-8'), flags=re.S)
        anchors.update(re.findall(r'\^w\d+', txt))
        titles[f.stem] = set(m.strip() for m in re.findall(r'^#{1,6}\s+(.+)$', txt, re.M))
    return anchors, titles


def check_links(files, base, anchors, titles):
    broken, total = [], 0
    for f in files:
        txt = re.sub(r'```.*?```', '', f.read_text(encoding='utf-8'), flags=re.S)
        for lk in re.findall(r'\[\[([^\]]+)\]\]', txt):
            total += 1
            target = lk.replace('\\|', '|').split('|')[0].strip()
            # v16.0 准则二：图片嵌入 ![[x.png]] 按图片文件校验，支持 attachments/ 子目录
            if re.search(r'\.(png|jpe?g|gif|webp|svg|bmp)$', target, re.I):
                # 99 提示词模板里的 ![[图片名.png]] 是写法示例，不是真实附件
                if f.name.startswith('99-'):
                    continue
                if not (base / target).exists() and not (base / 'attachments' / target).exists():
                    broken.append((f.name, target, 'no image'))
                continue
            if '#' in target:
                name, sub = target.split('#', 1)
            else:
                name, sub = target, ''
            name = name.strip() or f.stem
            if not (base / (name + '.md')).exists():
                broken.append((f.name, target, 'no file'))
                continue
            if sub.startswith('^'):
                if sub not in anchors:
                    broken.append((f.name, target, 'no anchor'))
            elif sub and sub not in titles.get(name, set()):
                broken.append((f.name, target, 'no heading'))
    return total, broken


def check_sections(files):
    """v17: 每节结构 = 无四块标题 + 三类 callout 齐全 + 知识点含口诀 + 易混点非空 + 无空词汇块。"""
    total, bad, empty_mix, empty_word, no_mnem, no_cn = 0, [], [], [], [], []
    for f in files:
        if f.name[:2] not in CHAPTER_PREFIXES:
            continue
        txt = f.read_text(encoding='utf-8')
        # 全局：禁止四块四级标题、费曼讲透旧称、空词汇块
        for i, l in enumerate(txt.splitlines(), 1):
            if re.match(r'^#### [①②③④] ', l):
                bad.append((f.name, 'L%d' % i, 'old ①②③④ heading'))
            if '费曼讲透' in l:
                bad.append((f.name, 'L%d' % i, 'old 费曼讲透 wording'))
            if '本节无独立词汇' in l:
                empty_word.append((f.name, 'L%d' % i))
        for b in re.split(r'(?=^### )', txt, flags=re.M):
            if not b.startswith('### '):
                continue
            title = b.split('\n', 1)[0][4:].strip()
            total += 1
            for c in REQUIRED_CALLOUTS:
                if c not in b:
                    bad.append((f.name, title, 'missing ' + c))
            # 空词汇块判定：若出现词汇 callout，则必须含双链（不能是"本节无独立词汇"占位）
            if OPTIONAL_CALLOUT in b:
                vseg = b.split(OPTIONAL_CALLOUT, 1)[1].split('[!', 1)[0]
                if '[[98-' not in vseg:
                    empty_word.append((f.name, title, 'vocab block has no links'))
            seg = b.split('[!warning] ⚠️ 易混点', 1)[1].split('[!tip]', 1)[0] if '[!warning] ⚠️ 易混点' in b else ''
            if not re.findall(r'^> - ', seg, re.M):
                empty_mix.append((f.name, title))
            kp = b.split('[!tip] 💡 知识点', 1)[1].split('[!tip]', 1)[0] if '[!tip] 💡 知识点' in b else ''
            if '**记忆口诀**' not in kp:
                no_mnem.append((f.name, title))
            # 英文条目必须有中文对照：统计 ① 区（callout 之前）的英文行
            body = b.split('> [!warning]', 1)[0]
            for l in body.splitlines():
                if not (l.startswith('- ') or l.startswith('> - ')):
                    continue
                if not re.search(r'[A-Za-z]{4,}', l):
                    continue
                if '[[' in l or re.search(r'[\u4e00-\u9fff]', l):
                    continue
                no_cn.append((f.name, title, l[:60]))
    return total, bad, empty_mix, empty_word, no_mnem, no_cn


def check_english_assets(files, base):
    """英文资产底线：00/98 齐全（不要求 99）+ 每章必须有本节词汇框（含英文术语时）。"""
    missing = []
    names = [f.name for f in files]
    for prefix in ('00-', '98-'):
        if not any(n.startswith(prefix) for n in names):
            missing.append((prefix + '文件', 'missing'))
    for f in files:
        if f.name[:2] not in CHAPTER_PREFIXES:
            continue
        raw = f.read_text(encoding='utf-8')
        txt = re.sub(r'```.*?```', '', raw, flags=re.S)
        if not re.search(r'[A-Za-z]{3,}', txt):
            continue
        if '[!tip] 🔤 本节词汇' not in raw:
            missing.append((f.name, 'no 本节词汇 callout'))
        elif not re.search(r'\[\[98-必备单词总表#\^w\d+\|', raw):
            missing.append((f.name, '本节词汇 no 98 anchor link'))
    return missing


def check_cards(base):
    p = base / '98-必备单词总表.md'
    if not p.exists():
        return None
    t = p.read_text(encoding='utf-8')
    card_re = re.compile(
        r'^- \*\*(.+?)\*\* (/.+?/)( ⭐)?<br>中文：(.+?)<br>记忆：(.+?)<br>章节：(.+?)<br>出现：(.+?) (\^w\d+)$', re.M)
    cards = card_re.findall(t)
    bad = [l for l in t.splitlines() if l.startswith('- **') and '^w' in l and not card_re.match(l)]
    nums = sorted(int(m.group(8)[2:]) for m in card_re.finditer(t))
    gap = [n for i, n in enumerate(nums, 1) if i != n]  # 应等于序号
    ipa_bad = [m.group(2) for m in card_re.finditer(t) if '?' in m.group(2)]
    return len(cards), bad, gap[:10], ipa_bad[:10]


def check_callout_table(files):
    adj, tb = [], []
    for f in files:
        lines = f.read_text(encoding='utf-8').splitlines()
        for i in range(1, len(lines)):
            if re.match(r'^>\s*\[!', lines[i]) and re.match(r'^>\s*\[!', lines[i - 1]):
                adj.append((f.name, i + 1))
        inb, cnt = False, 0
        for i, l in enumerate(lines):
            if l.strip().startswith('|'):
                if not inb:
                    inb, cnt = True, 0
                cnt += 1
                if cnt == 2 and not re.match(r'^\|[\s\-:|]+\|$', l.strip()):
                    tb.append((f.name, i + 1))
            else:
                inb = False
    return adj, tb


def check_layout(files, base):
    """v14.0 顶部布局：PPT 表折叠、98 速记卡在前、00 顶部双链知识地图（无 Canvas）。"""
    bad = []
    for f in files:
        if f.name[:2] not in CHAPTER_PREFIXES:
            continue
        lines = f.read_text(encoding='utf-8').splitlines()
        idx = next((i for i, l in enumerate(lines) if l.startswith('## 📋 PPT 页码对照表')), None)
        if idx is None:
            bad.append((f.name, 'no PPT table heading'))
            continue
        end = next((i for i in range(idx + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
        seg = [l for l in lines[idx + 1:end] if l.strip()]
        if not seg or not seg[0].startswith('> [!note]-'):
            bad.append((f.name, 'PPT table not folded'))
        if sum(1 for l in seg if l.startswith('> |')) < 3:
            bad.append((f.name, 'folded table rows missing > prefix'))

    p97 = next((f for f in files if f.name.startswith('98-')), None)
    if p97:
        lines = p97.read_text(encoding='utf-8').splitlines()
        def pos(prefix):
            return next((i for i, l in enumerate(lines) if l.startswith(prefix)), -1)
        c, a = pos('## 🎯 考前英文速记卡'), pos('## 📖 快速跳到某个字母')
        if not (0 <= c < a):
            bad.append((p97.name, 'top order should be card < A-Z'))
        if any(l.startswith('## 🗺️ 知识地图') for l in lines):
            bad.append((p97.name, 'tree mindmap must be in MOC, not in 98'))

    p00 = next((f for f in files if f.name.startswith('00-')), None)
    if p00:
        lines = p00.read_text(encoding='utf-8').splitlines()
        h1 = next((i for i, l in enumerate(lines) if l.startswith('# ')), -1)
        mp = next((i for i, l in enumerate(lines) if l.startswith('## 🗺️ 知识地图')), -1)
        if not (0 <= h1 < mp):
            bad.append((p00.name, 'link mindmap must come right after H1'))
        else:
            end = next((i for i in range(mp + 1, len(lines)) if lines[i].startswith('## ')), len(lines))
            nodes = [l for l in lines[mp + 1:end] if '[[' in l]
            if len(nodes) < 30:
                bad.append((p00.name, 'link mindmap too few nodes: %d' % len(nodes)))
            if not any(l.startswith('- ') for l in nodes):
                bad.append((p00.name, 'link mindmap lacks bullet nodes'))
        if any('.canvas' in l for l in lines):
            bad.append((p00.name, 'canvas embed/reference should be removed'))
        # v15.0: 地图中每章的 ### 具体知识点节点 = 章内全部 ### 标题
        for f in files:
            if f.name[:2] not in CHAPTER_PREFIXES:
                continue
            heads = set(re.findall(r'^### ([^\n]+)', f.read_text(encoding='utf-8'), re.M))
            seg2 = [l for l in lines if l.startswith('    - [[' + f.stem + '#')]
            got = set()
            for l in seg2:
                m = re.search(r'#([^|\]]+)\|', l)
                if m:
                    got.add(m.group(1))
            if heads != got:
                bad.append((p00.name, f.name + ' map ### mismatch: missing ' + str(sorted(heads - got)[:3])))
    # v15.0: 每章「本章导航」必须展开到全部 ### 具体知识点
    for f in files:
        if f.name[:2] not in CHAPTER_PREFIXES:
            continue
        txt = f.read_text(encoding='utf-8')
        heads = set(re.findall(r'^### ([^\n]+)', txt, re.M))
        nav = txt.split('## 📖 本章导航', 1)[1].split('\n## ', 1)[0] if '## 📖 本章导航' in txt else ''
        got = set(re.findall(r'^  - \[\[#([^|\]]+)\|', nav, re.M))
        if heads != got:
            bad.append((f.name, 'nav ### mismatch: missing ' + str(sorted(heads - got)[:3])))
    if list(base.glob('*.canvas')):
        bad.append(('canvas', 'v14.0 forbids .canvas files; use link mindmap'))
    return bad


def main():
    if len(sys.argv) < 2:
        print('用法: python validate.py <知识库文件夹路径>')
        sys.exit(2)
    base = Path(sys.argv[1])
    if not base.is_dir():
        print('目录不存在:', base)
        sys.exit(2)
    files = sorted(base.glob('*.md'))
    print('文件数:', len(files), [f.name for f in files])

    anchors, titles = collect(files)
    print('块锚点数:', len(anchors))

    total_lk, broken = check_links(files, base, anchors, titles)
    print('双链:', total_lk, '断链:', len(broken))
    for b in broken[:15]:
        print('  断链', b)

    sec_n, bad4, empty, empty_word, no_mnem, no_cn = check_sections(files)
    if sec_n:
        print('知识点小节:', sec_n, '结构错误:', len(bad4), '易混点空:', len(empty),
              '空词汇块:', len(empty_word), '无口诀:', len(no_mnem), '英文缺中文:', len(no_cn))
        for x in bad4[:8]:
            print('  结构', x)
        for x in empty[:8]:
            print('  易混空', x)
        for x in empty_word[:8]:
            print('  空词汇', x)
        for x in no_mnem[:8]:
            print('  无口诀', x)
        for x in no_cn[:8]:
            print('  缺中文', x)

    assets = check_english_assets(files, base)
    print('英文资产缺失:', len(assets))
    for x in assets[:10]:
        print('  英文资产', x)

    card = check_cards(base)
    if card:
        n, bad, gap, ipa_bad = card
        print('记忆卡:', n, '格式错:', len(bad), '编号不连续:', len(gap), '音标含?:', len(ipa_bad))
        for x in bad[:5]:
            print('  卡格式', x[:80])
        if gap:
            print('  编号断点示例', gap)

    adj, tb = check_callout_table(files)
    layout = check_layout(files, base)
    print('Callout 紧邻:', len(adj), '表格分隔错:', len(tb))
    for x in adj[:5]:
        print('  Callout', x)
    print('顶部布局错误:', len(layout))
    for x in layout[:5]:
        print('  布局', x)

    ok = (not broken and not bad4 and not empty and not empty_word and not no_mnem
          and not no_cn and not adj and not tb and not layout and not assets)
    if card:
        ok = ok and not card[1] and not card[2] and not card[3]
    print('\n结果:', '全部通过 ✅' if ok else '存在错误 ❌')
    sys.exit(0 if ok else 1)


if __name__ == '__main__':
    main()
