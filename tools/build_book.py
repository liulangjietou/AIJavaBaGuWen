"""按人工编排的学习顺序合订分章原稿。仅依赖 Python 3.10+ 标准库。"""

import argparse
import base64
import re
from collections import Counter
from dataclasses import dataclass, field
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ORDER = Path(__file__).with_name("reading_order.txt")
BOOK = ROOT / "纯八股文-从校招到资深.md"
GUIDE = ROOT / "纯八股文-学习目录.md"
QUESTION = re.compile(r"### (S?\d{2}-\d{2}) (.+)")
LABEL = re.compile(r"^> (★+) ｜ [^｜\n]+?(?: ｜ (.+))?$", re.M)
LINK = re.compile(r'(!?)\[([^\[\]\n]*)\]\(([^)\s]+)\)|<a href="([^"]+)">([^<\n]+)</a>')
FENCE = re.compile(r"(^ {0,3}```[^\n]*\n.*?^ {0,3}```[ \t]*$)", re.M | re.S)

# 每一步都用同一条下单链路自测。题号只做导航，不决定难度。
PRACTICE = [
    ("写出反例", "先读题干，预测输出，再看短答。能讲清一个例子后再钻进源码。",
     "两次请求各自构造了一个订单对象。为什么放进 HashSet 后可能还有两条？",
     "区分引用相同与订单号相同。用同一订单号构造两个对象，验证相等关系、哈希值和集合大小。", "01-01 02-12"),
    ("交付一个接口", "把输入、落库结果和失败返回都写成可验证的测试，至少做一次重复提交。",
     "客户端点了两次下单，怎样让数据库只接受一笔？",
     "明确幂等键的业务范围，建立唯一约束。并发提交两次后核对行数和返回的订单号，再测同一键传入不同参数。", "05-12 15-51 31-08"),
    ("追踪跨服务状态", "画调用时序，标出事务提交点、超时点和可以重试的边界。",
     "数据库已经提交，客户端却超时了。重试时能直接再发一次扣款吗？",
     "沿同一业务号查询已有结果，区分成功、失败和未知。对未决状态给出查询或补偿路径，并说明消息重复到达时的处理。", "09-17 20-04 20-09"),
    ("用数据排障", "从现象提出两个可区分的假设，选一个能证伪假设的指标。变更前先定回退条件。",
     "只有一个租户查最近订单很慢。请求耗时上升就该扩数据库吗？",
     "先分解链路耗时，再对比相同查询的扫描行数、数据分布与执行计划。用同一批参数验证结果集和尾延迟。", "33-13 15-38 37-18"),
    ("独立做设计评审", "先限时画图，再让同伴改一条约束。重算容量，说明哪些保证仍成立。",
     "秒杀扣减成功，订单创建结果未知，随后关单和支付回调同时到达。怎样证明没有多卖或多退？",
     "列出库存、订单、资金的不变量与权威记录。按事件顺序推演重复、乱序与延迟，给出差异检测、修复和演练方式。", "S01-09 S08-01 S04-01"),
]


@dataclass
class Topic:
    number: str
    title: str
    ids: list[str] = field(default_factory=list)


@dataclass
class Stage:
    name: str
    goal: str
    topics: list[Topic] = field(default_factory=list)

    @property
    def count(self):
        return sum(len(t.ids) for t in self.topics)


def read_order(questions):
    """两位数字开头的行列出该章题号后缀。S 行按场景整组展开。"""
    stages = []
    for line in ORDER.read_text(encoding="utf-8").splitlines():
        if line.startswith("# "):
            stages.append(Stage(*line[2:].split(" · ", 1)))
        elif line.startswith("## "):
            stages[-1].topics.append(Topic(*line[3:].split(" ", 1)))
        elif line.startswith("S"):
            for scene in line.split():
                ids = [k for k in questions if k.startswith(scene + "-")]
                if not ids:
                    raise ValueError(f"Unknown scenario {scene}")
                stages[-1].topics[-1].ids.extend(ids)
        elif line.strip():
            chapter, *numbers = line.split()
            stages[-1].topics[-1].ids.extend(f"{chapter}-{n}" for n in numbers)

    topics = [topic for stage in stages for topic in stage.topics]
    if [t.number for t in topics] != [f"{i:02}" for i in range(1, len(topics) + 1)]:
        raise ValueError("Topics must be consecutive")
    counts = Counter(k for t in topics for k in t.ids)
    missing = sorted(questions.keys() - counts.keys())
    invalid = sorted(k for k in counts if k not in questions or counts[k] != 1)
    if missing or invalid:
        raise ValueError(f"Missing {missing}, repeated or unknown {invalid}")
    return stages


def anchor(name):
    return f'<a id="{name}"></a>'


def target(key):
    return "q-" + key.lower()


def jump(key):
    return f"[{key}](#{target(key)})"


def section_id(path):
    # 三个章节分成基础篇与进阶篇，不能只用前两位编号作锚点。
    return "source-" + path.stem.lower()


def localize(text, path, chapters):
    """重定位分章链接，仅处理正文，代码块中的示例原样保留。"""
    def convert(match):
        image, label, url, href, caption = match.groups()
        if href:
            label, url = caption, href
        if "://" in url or url.startswith("mailto:"):
            return match[0]
        file, _, fragment = url.partition("#")
        dest = (path.parent / file).resolve() if file else path
        if image:
            # IDEA 会把过长的图片引用定义显示成正文。保留离线图，并提供仓库原图入口。
            data = base64.b64encode(dest.read_bytes()).decode("ascii")
            return (f'<img alt="{escape(label)}" src="data:image/svg+xml;base64,{data}">\n\n'
                    f'[打开 SVG 原图]({dest.relative_to(ROOT).as_posix()})')
        if dest not in chapters:
            # 专项手册在合订范围之外，仍从仓库根目录跳转。
            link = dest.relative_to(ROOT).as_posix() + ("#" + fragment if fragment else "")
            if fragment:
                return f'<a href="{escape(link)}">{label}</a>'
            return f"[{label}]({link})"
        q = re.match(r"(S?\d\d-\d\d)\b", label, re.I) or re.match(r"(s?\d\d-\d\d)-", fragment)
        if q:
            name = target(q[1])
        elif re.fullmatch(r"q\d\d", fragment):
            name = target(f"{dest.name[:2]}-{fragment[1:]}")
        else:
            name = section_id(dest) + ("-" + fragment if fragment else "")
        return f"[{label}](#{name})"

    parts = FENCE.split(text)
    for i in range(0, len(parts), 2):
        parts[i] = LINK.sub(convert, parts[i])
    return "".join(parts)


def check_chapter_index(path, original):
    """合订时会丢弃原章索引，先核实每个题号的去向和顺序。"""
    # IDEA 跨文件定位后加载图表，可能把索引推离视口。
    marker = "\n## 题目索引\n"
    before = original.partition(marker)[0]
    if re.search(r"^ {0,3}(?:```mermaid\b|!\[|<img\b)", before, re.M):
        raise ValueError(f"Place the question index before diagrams in {path}")
    prose = FENCE.sub("", original)
    index = prose.partition(marker)[2]
    table = re.split(r"^#{1,3} ", index, maxsplit=1, flags=re.M)[0]
    entries = re.findall(r"^\| \[(S?\d\d-\d\d)\]\(#([^)]+)\) \|", table, re.M)
    questions = re.findall(r"^" + QUESTION.pattern, prose, re.M)
    expected = [(key, heading_id(f"{key} {title}")) for key, title in questions]
    if not expected or entries != expected:
        raise ValueError(f"Question index does not match headings in {path}")


def read_sources():
    chapters = sorted(ROOT.glob("[01][0-9]-*/*.md"))
    questions, notes = {}, {}
    code_blocks = Counter()
    for path in chapters:
        original = path.read_text(encoding="utf-8")
        check_chapter_index(path, original)
        code_blocks.update(FENCE.findall(original))
        text = localize(original, path, chapters)
        title, body = text.split("\n", 1)
        notes[path] = [anchor(section_id(path)), "### " + title.removeprefix("# ")]
        # 原章题目索引由分专题目录代替。保留知识地图、共享题干和复现实验。
        for block in re.split(r"(?=^#{2,3} )", body, flags=re.M):
            block = re.sub(r'^<a (?:id|name)="[^"]+"></a>\s*$', '', block, flags=re.M)
            block = block.strip().removesuffix("\n---").strip()
            if not block or block == "---":
                continue
            heading, _, content = block.partition("\n")
            question = QUESTION.fullmatch(heading)
            if question:
                key, name = question.groups()
                if key in questions or not LABEL.search(content):
                    raise ValueError(f"Duplicate ID or missing difficulty in {path}: {key}")
                questions[key] = path, name, content.strip()
            elif heading == "## 题目索引":
                extra = re.sub(r"^\n?(?:\|[^\n]+\n?)+", "", content).strip()
                if extra:
                    notes[path].append(extra)
            elif heading.startswith("##"):
                # 分组的短导读也随资料保留，空分组不再产生标题。
                if content.strip():
                    label = heading.lstrip("# ")
                    tag = re.sub(r"\s+", "-", label.replace("，", ""))
                    notes[path].append(anchor(section_id(path) + "-" + tag))
                    notes[path].append("##" + block)
            else:
                notes[path].append(block)
    return questions, notes, code_blocks


def introduction(stages, count, scenes):
    out = [
        "# 纯八股文 · 从校招到资深",
        f"**{count:,} 道主问题 · {scenes} 道场景子题 · {sum(len(s.topics) for s in stages)} 个专题**",
        f"[本书目录](#contents) · [按相同顺序阅读分章]({GUIDE.name})",
        "五次阶段自测沿一笔订单展开。先判断两个对象是否相等，再处理重复提交、调用超时和慢查询，最后设计可核对的库存与资金链路。",
        "第一次读，从自己想练习的任务开始。每道题先答 30 秒，再看原理和追问。阶段表示首次学习的顺序，星级表示这道题可以追问到多深。校招遇到高星题，先完成本阶段的自测即可。",
        anchor("contents"), "## 学习目录",
        "| 阶段 | 目标 | 题数 | 过关任务 |\n| --- | --- | ---: | --- |\n" + "\n".join(
            f"| [第 {i} 阶段 · {s.name}](#stage-{i}) | {s.goal} | {s.count} | [{task[0]}](#test-{i}) |"
            for i, (s, task) in enumerate(zip(stages, PRACTICE, strict=True), 1)),
        "### 按问题串起来练",
        "- **重复下单**　[对象相等](#q-01-01) → [唯一约束](#q-15-51) → [接口幂等](#q-09-17) → [库存竞争](#q-24-12) → [可靠下单](#q-s01-09)\n"
        "- **查询变慢**　[索引顺序](#q-15-03) → [执行计划](#q-15-05) → [缓存一致性](#q-17-14) → [租户间差异](#q-15-38) → [在线扩容](#q-16-11)\n"
        "- **客服查订单**　[访问权限](#q-39-06) → [工具调用](#q-44-03) → [混合检索](#q-45-09) → [回答排错](#q-45-17) → [客服平台](#q-s24-01)",
        "### 专题速查",
    ]
    for stage in stages:
        out.append(f"**{stage.name}**　" + " · ".join(f"[{t.number} {t.title}](#topic-{t.number})" for t in stage.topics))
    out.append("[分章速查、版本说明和实验](#references) · [手撕公用代码](#source-42-编程题高频手撕-公用代码) · [索引共用题干](#source-15-mysql索引进阶-共用题干)")
    return out


def render_topic(stage, topic, questions):
    """专题给出逐题目录。连续的场景题保留原场景名和答题时间分配入口。"""
    out = [anchor("topic-" + topic.number), f"### 专题 {topic.number} · {topic.title}"]
    index = []
    previous = None
    for key in topic.ids:
        path, title, _ = questions[key]
        if path != previous:
            label = path.stem.partition("-")[2]
            if key.startswith("S"):
                index.append(f"\n**{key[:3]} {label}** · [答题提纲](#{section_id(path)})\n")
            elif label == "编程题高频手撕":
                index.append(f"\n[手撕公用代码](#{section_id(path)}-公用代码)\n")
            elif label == "MySQL索引进阶":
                index.append(f"\n[共用题干](#{section_id(path)}-共用题干) · [复现实验](#{section_id(path)}-复现实验)\n")
            previous = path
        index.append(f"- {jump(key)} {title}")
    out.append("\n".join(index).strip())
    for key in topic.ids:
        path, title, answer = questions[key]
        label = LABEL.search(answer)
        frequency = f" · {label[2]}" if label[2] else ""
        metadata = (f"> {stage} · 追问 {label[1]}{frequency} · [专题 {topic.number}](#topic-{topic.number})"
                    f" · [{path.stem.partition('-')[2]}](#{section_id(path)}) · [总目录](#contents)")
        out.extend([anchor(target(key)), f"#### {key} {title}", LABEL.sub(metadata, answer, count=1)])
    return out


def heading_id(title):
    """仅处理本库的纯文本题名和行内代码，保留连续短横线。"""
    return "".join(c for c in title.lower() if c.isalnum() or c in "-_ ").replace(" ", "-")


def reading_guide(stages, questions):
    """大文件无法预览时，按合订本顺序直达分章原题，不复制答案。"""
    out = [
        "# 从校招到资深 · 学习目录",
        f"[题库首页](README.md) · [全量合订本]({BOOK.name}) · [按考点查题](纯八股文对照.md)",
        f"共 {len(questions):,} 道题。选择阶段，再点题号打开分章解答。用阅读器的后退功能回到刚才的位置。",
        "在 IDEA 预览里，建议先点专题下的分章索引，再点章内题号。这样能直接看到题目标题，避免跨文件加载图表时预览位置偏移。",
        "## 阶段速查",
        "| 阶段 | 专题 | 题数 | 目标 |\n| --- | --- | ---: | --- |\n" + "\n".join(
            f"| [{s.name}](#{s.name}) | {s.topics[0].number}～{s.topics[-1].number} | {s.count} | {s.goal} |"
            for s in stages),
    ]
    for stage in stages:
        out.append(f"## {stage.name}")
        out.append(" · ".join(f"[{t.number} {t.title}](#{heading_id(t.number + ' ' + t.title)})"
                              for t in stage.topics))
        for topic in stage.topics:
            out.append(f"### {topic.number} {topic.title}")
            chapters = dict.fromkeys(questions[key][0] for key in topic.ids)
            out.append("分章索引　" + " · ".join(
                f'<a href="{escape(path.relative_to(ROOT).as_posix())}#题目索引">{escape(path.stem)}</a>'
                for path in chapters))
            entries = []
            previous = None
            for key in topic.ids:
                path, title, _ = questions[key]
                if key.startswith("S") and previous != path:
                    entries.append(f"\n**{path.stem}**\n")
                previous = path
                # 预览器查找跨文件标题时需要原始中文片段。
                href = path.relative_to(ROOT).as_posix() + "#" + heading_id(f"{key} {title}")
                entries.append(f'- <a href="{escape(href)}">{key}</a> {title}')
            out.append("\n".join(entries).strip())
            out.append(f"[返回{stage.name}专题](#{stage.name}) · [阶段速查](#阶段速查)")
    return "\n\n".join(out) + "\n"


def build():
    questions, notes, code_blocks = read_sources()
    stages = read_order(questions)
    scenes = sum(k.startswith("S") for k in questions)
    out = introduction(stages, len(questions) - scenes, scenes)
    for i, stage in enumerate(stages, 1):
        task, how, prompt, criteria, related = PRACTICE[i - 1]
        out.extend([anchor(f"stage-{i}"), f"## 第 {i} 阶段 · {stage.name} · {stage.goal}", how,
                    " · ".join(f"[{t.number} {t.title}](#topic-{t.number})" for t in stage.topics)])
        for topic in stage.topics:
            out.extend(render_topic(stage.name, topic, questions))
        onward = f"[下一阶段](#stage-{i+1})" if i < len(stages) else "[章节资料](#references)"
        out.extend([anchor(f"test-{i}"), "### 阶段自测 · " + task, "**" + prompt + "**",
                    "**验收要点**　" + criteria, "回看　" + " · ".join(map(jump, related.split())) +
                    "　|　[总目录](#contents) · " + onward])

    out.extend([anchor("references"), "## 分章速查、版本说明和实验",
                "下列资料沿用分章原稿的版本和实验环境说明。点击题号回到对应阶段。"])
    for path, section in notes.items():
        out.append(f"[{section[1][4:]}](#{section_id(path)})")
    for path, section in notes.items():
        ids = [key for key, q in questions.items() if q[0] == path]
        out.extend([*section[:2], "[总目录](#contents) · [分章速查](#references)",
                    " · ".join(map(jump, ids)), *section[2:]])
    text = "\n\n".join(out) + "\n"
    if Counter(FENCE.findall(text)) != code_blocks:
        raise ValueError("Code blocks or diagrams differ from the originals")
    targets = re.findall(r'^<a id="([^"]+)">', text, re.M)
    missing = set(re.findall(r"\]\(#([^\)]+)\)", text)) - set(targets)
    if missing or len(set(targets)) != len(targets) or any(re.search(r"\s", x) for x in targets):
        raise ValueError(f"Invalid anchors, missing {sorted(missing)}")
    return {BOOK: re.sub(r"[ \t]+$", "", text, flags=re.M), GUIDE: reading_guide(stages, questions)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="检查合订本是否与分章一致")
    args = parser.parse_args()
    for output, text in build().items():
        if args.check:
            if not output.exists() or output.read_bytes() != text.encode("utf-8"):
                parser.error(f"{output.name} is out of date. Run python3 tools/build_book.py")
            print(f"{output.name} matches sources")
        else:
            output.write_bytes(text.encode("utf-8"))
            print(f"Wrote {output.name}")
