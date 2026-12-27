# -*- coding: utf-8 -*-
"""跨源交叉榜：把多个数据源里报道同一件事的词条聚成一簇。

思路：标题归一化后做相似度匹配（difflib 序列匹配 + 包含关系判定），
词条与已有簇代表相似、且与簇内成员没有关键信息冲突（性别、涨跌、编号、地名）
即归入该簇。簇按「命中源数量 → 最高热度」排序。
"""
import re
from difflib import SequenceMatcher

_PUNCT = re.compile(r"[\s\W_【】《》「」『』·—～！？。，：；""'']+", re.UNICODE)

# 相似度阈值：中文标题普遍较短且带后缀修饰，0.55 能聚合同事件不同措辞
THRESHOLD = 0.55
MIN_CLUSTER = 2  # 至少命中几个不同源才算交叉热点


def normalize_title(title: str) -> str:
    return _PUNCT.sub("", str(title)).lower()


def _similar(a: str, b: str) -> bool:
    if not a or not b:
        return False
    if a in b or b in a:  # 短标题被长标题包含，视为同一事件
        return True
    return SequenceMatcher(None, a, b).ratio() >= THRESHOLD


# 字面很像、但这些信息不同就是两件事：「中国女排夺冠」≠「中国男排夺冠」。
# 每类单独比较；国家/省/市分开，避免「广东暴雨」与「广州暴雨」被当成冲突。
_FACET_WORDS = tuple(re.compile("|".join(words.split())) for words in (
    "男 女",
    "涨 跌",
    "中国 美国 日本 韩国 朝鲜 俄罗斯 乌克兰 英国 法国 德国 意大利 西班牙 葡萄牙 荷兰 "
    "比利时 瑞士 瑞典 挪威 丹麦 芬兰 波兰 土耳其 希腊 以色列 伊朗 伊拉克 叙利亚 沙特 "
    "埃及 印度尼西亚 印尼 印度 巴基斯坦 阿富汗 越南 泰国 缅甸 柬埔寨 老挝 菲律宾 "
    "马来西亚 新加坡 澳大利亚 新西兰 加拿大 墨西哥 巴西 阿根廷 智利 委内瑞拉 古巴 南非",
    "河北 山西 辽宁 吉林 黑龙江 江苏 浙江 安徽 福建 江西 山东 河南 湖北 湖南 广东 海南 "
    "四川 贵州 云南 陕西 甘肃 青海 台湾 内蒙古 广西 西藏 宁夏 新疆",
    "北京 上海 天津 重庆 香港 澳门 广州 深圳 杭州 南京 苏州 武汉 成都 西安 郑州 长沙 "
    "合肥 福州 厦门 南昌 济南 青岛 沈阳 大连 哈尔滨 长春 石家庄 太原 昆明 贵阳 南宁 "
    "海口 三亚 兰州 西宁 银川 乌鲁木齐 拉萨 呼和浩特 台北",
))
_NUMBER = re.compile(r"\d+(?:\.\d+)?")
# 伤亡、金额、比例等数字会随报道更新，不能用来区分事件
_QUANTITY = re.compile(r"\d+(?:\.\d+)?\s*[余多]?\s*[死伤人名例万亿元%％]")


def _facets(title: str) -> tuple:
    text = str(title)
    numbers = frozenset(_NUMBER.findall(_QUANTITY.sub(" ", text)))
    return (numbers, *(frozenset(p.findall(text)) for p in _FACET_WORDS))


def _conflict(a: tuple, b: tuple) -> bool:
    """同一类信息双方都提到、却没有任何交集，说明是两件事。"""
    return any(x and y and x.isdisjoint(y) for x, y in zip(a, b))


def build_clusters(all_items: list, min_sources: int = MIN_CLUSTER) -> list:
    """all_items: [{"source": 源key, "source_name": 展示名, "rel": 榜内相对热度0-1, ...}, ...]

    返回簇列表，每簇：
    {"title", "url", "desc", "sources": [源名...]（命中源数 = len(sources)）,
     "strength": 榜内相对热度最强值(0-1), "max_heat": 原始最大热度,
     "members": [(源名, 词条)]}
    另含内部字段 norm/rank（代表词条的归一化标题与榜内排名）、facets（各成员关键信息）。
    排序：命中源数优先，同源数下按 strength（排序键 = 源数 + strength 的
    单一标量，保证第一名 ≥ 第二名）。
    """
    clusters = []
    for it in all_items:
        norm = normalize_title(it.get("title", ""))
        facets = _facets(it.get("title", ""))
        rel = it.get("rel") or 0.0
        hit = None
        for c in clusters:
            # 冲突要查全部成员：否则「中国队夺冠」当代表时，男排女排仍会并到一起
            if (_similar(norm, c["norm"])
                    and not any(_conflict(facets, f) for f in c["facets"])):
                hit = c
                break
        if hit is None:
            clusters.append({
                "norm": norm,
                "facets": [facets],
                "title": it.get("title", ""),
                "url": it.get("url", ""),
                "desc": it.get("desc", ""),
                "rank": it.get("rank", 99),
                "sources": [it["source_name"]],
                "strength": rel,
                "max_heat": it.get("heat"),
                "members": [(it["source_name"], it)],
            })
            continue
        hit["members"].append((it["source_name"], it))
        hit["facets"].append(facets)
        if it["source_name"] not in hit["sources"]:
            hit["sources"].append(it["source_name"])
        if rel > hit["strength"]:
            hit["strength"] = rel
        if it.get("heat") and (hit["max_heat"] or 0) < it["heat"]:
            hit["max_heat"] = it["heat"]
        # 用榜上排名更靠前的词条当代表（跨源时即取最显眼的提法）
        if it.get("rank", 99) < hit.get("rank", 99):
            hit["title"] = it.get("title", hit["title"])
            hit["url"] = it.get("url", hit["url"])
            hit["norm"] = norm
            hit["rank"] = it.get("rank", 99)
        if len(it.get("desc", "")) > len(hit.get("desc", "")):
            hit["desc"] = it["desc"]

    cross = [c for c in clusters if len(c["sources"]) >= min_sources]
    cross.sort(key=lambda c: (len(c["sources"]) + c["strength"], c["max_heat"] or 0),
               reverse=True)
    return cross
