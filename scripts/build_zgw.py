# -*- coding: utf-8 -*-
"""《润泽说 道可道之增广贤文》课页装配器。

数据：scripts/data_*.py，暴露 LESSONS = [dict, ...]。
课次：scripts/outline.py，OUTLINE 为全卷七十课骨架（六则一课）。
产物：docs/lessonNNN.html、docs/index.html、docs/课次表.html、docs/fig/线谱-NNN.svg。
版式沿用唐诗、宋诗、笠翁三卷的 base.css + theme.css，另加「则行」一层样式。
"""
import os, re, glob, importlib.util, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DOCS = os.path.join(ROOT, "docs")
sys.path.insert(0, os.path.join(ROOT, "scripts"))
from pinyin_tone_score import build as build_score  # noqa
from outline import OUTLINE  # noqa
from pypinyin import lazy_pinyin, Style

BOOK = "润泽说 道可道之增广贤文 · 蒙学"
CN = "〇一二三四五六七八九"


def cn_num(n, width=3):
    s = "".join(CN[int(c)] for c in str(n))
    return "〇" * (width - len(s)) + s


def load_lessons():
    out = []
    for f in sorted(glob.glob(os.path.join(ROOT, "scripts", "data_*.py"))):
        spec = importlib.util.spec_from_file_location(os.path.basename(f)[:-3], f)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        out.extend(m.LESSONS)
    out.sort(key=lambda d: d["no"])
    return out


def clauses_of(lines):
    out = []
    for line in lines:
        for c in re.findall(r"[^，。？！；、]+[，。？！；]?", line):
            c = c.strip()
            if c:
                out.append(c)
    return out


# 多音字校订：键（课号, 字）→（拼音, 调号）。每课只改第一次出现。
PYFIX = {
    # 一东三段
    (1, "穹"): ("qióng", 2),
    (1, "霁"): ("jì", 4),
    (1, "戍"): ("shù", 4),
    (1, "朔"): ("shuò", 4),
    (1, "参"): ("shēn", 1),   # 参商：参读 shēn
    (1, "曜"): ("yào", 4),
    (2, "叆"): ("ài", 4),
    (2, "叇"): ("dài", 4),
    (2, "曈"): ("tóng", 2),
    (2, "曚"): ("méng", 2),
    (2, "屐"): ("jī", 1),
    (2, "挹"): ("yǐ", 3),
    (3, "牖"): ("yǒu", 3),
    (3, "曝"): ("pù", 4),
    (3, "嵩"): ("sōng", 1),
    (3, "华"): ("huà", 4),   # 华对嵩：华读 huà（华山）
    (3, "兆"): ("zhào", 4),
    (3, "箫"): ("xiāo", 1),
    # 二冬三段
    (4, "饷"): ("xiǎng", 3),
    (4, "舂"): ("chōng", 1),
    (4, "螭"): ("chī", 1),
    (4, "萼"): ("è", 4),
    (4, "顷"): ("qǐng", 3),
    (5, "菡"): ("hàn", 4),
    (5, "萏"): ("dàn", 4),
    (5, "绮"): ("qǐ", 3),
    (5, "饔"): ("yōng", 1),
    (6, "慵"): ("yōng", 1),
    (6, "灼"): ("zhuó", 2),
    (6, "茸"): ("róng", 2),
    (6, "殛"): ("jí", 2),
    # 三江 / 四支（首段）
    (7, "釭"): ("gāng", 1),
    (7, "槛"): ("jiàn", 4),
    (7, "尨"): ("máng", 2),
    (7, "逄"): ("páng", 2),
    (8, "辇"): ("niǎn", 3),
    (8, "杠"): ("gāng", 1),
    (8, "艭"): ("shuāng", 1),
    (8, "幢"): ("chuáng", 2),
    (8, "酡"): ("tuó", 2),
    (8, "颊"): ("jiá", 2),
    (8, "湡"): ("yú", 2),
    (9, "榭"): ("xiè", 4),
    (9, "鸬"): ("lú", 2),
    (9, "鹚"): ("cí", 2),
    (9, "卮"): ("zhī", 1),
    (9, "干"): ("gàn", 4),
    # 四支中
    (10, "菹"): ("zū", 1),
    (10, "醢"): ("hǎi", 3),
    (10, "璠"): ("fán", 2),
    (10, "簪"): ("zān", 1),
    (10, "占"): ("zhān", 1),
    (10, "应"): ("yìng", 4),
    # 四支下
    (11, "箴"): ("zhēn", 1),
    (11, "缶"): ("fǒu", 3),
    (11, "炤"): ("zhào", 4),
    (11, "裾"): ("jū", 1),
    (11, "桔"): ("jié", 2),
    (11, "柚"): ("yòu", 4),
    (11, "茨"): ("cí", 2),
    (11, "玳"): ("dài", 4),
    (11, "瑁"): ("mào", 4),
    # 四支末
    (12, "栀"): ("zhī", 1),
    (12, "椎"): ("chuí", 2),
    (12, "干"): ("gān", 1),
    (12, "乞"): ("qǐ", 3),
    (12, "囊"): ("náng", 2),
    # 五微上
    (13, "雉"): ("zhì", 4),
    (13, "扉"): ("fēi", 1),
    (13, "参"): ("cān", 1),
    (13, "觉"): ("jué", 2),
    # 五微中
    (14, "幄"): ("wò", 4),
    (14, "帏"): ("wéi", 2),
    (14, "貔"): ("pí", 2),
    (14, "貅"): ("xiū", 1),
    (14, "喑"): ("yīn", 1),
    (14, "咤"): ("zhà", 4),
    # 五微下
    (15, "闱"): ("wéi", 2),
    (15, "矶"): ("jī", 1),
    (15, "窈"): ("yǎo", 3),
    (15, "窕"): ("tiǎo", 3),
    (15, "阙"): ("què", 4),
    (15, "谪"): ("zhé", 2),
    (15, "霸"): ("bà", 4),
    # 六鱼上
    (16, "裾"): ("jū", 1),
    (16, "蕖"): ("qú", 2),
    (16, "匡"): ("kuāng", 1),
    (16, "庐"): ("lú", 2),
    (16, "蕊"): ("ruǐ", 3),
    # 六鱼中
    (17, "耒"): ("lěi", 3),
    (17, "耜"): ("sì", 4),
    (17, "耰"): ("yōu", 1),
    (17, "阀"): ("fá", 2),
    (17, "闾"): ("lǘ", 2),
    (17, "乘"): ("shèng", 4),
    (17, "蹇"): ("jiǎn", 3),
    (17, "婕"): ("jié", 2),
    (17, "妤"): ("yú", 2),
    (17, "沮"): ("jù", 4),
    (17, "溺"): ("nì", 4),
    # 六鱼下
    (18, "欹"): ("qī", 1),
    (18, "橐"): ("tuó", 2),
    (18, "苞"): ("bāo", 1),
    (18, "苴"): ("jū", 1),
    (18, "峤"): ("qiáo", 2),
    (18, "纡"): ("yū", 1),
    (18, "骖"): ("cān", 1),
    (18, "桀"): ("jié", 2),
    (18, "樵"): ("qiáo", 2),
    # 七虞上
    (19, "椎"): ("zhuī", 1),
    (19, "鹧"): ("zhè", 4),
    (19, "鸪"): ("gū", 1),
    (19, "麋"): ("mí", 2),
    (19, "胪"): ("lú", 2),
    (19, "脍"): ("kuài", 4),
    (19, "沽"): ("gū", 1),
    # 七虞中
    (20, "绮"): ("qǐ", 3),
    (20, "茗"): ("míng", 2),
    (20, "巳"): ("sì", 4),
    (20, "牖"): ("yǒu", 3),
    (20, "鸾"): ("luán", 2),
    (20, "鬓"): ("bìn", 4),
    # 七虞下
    (21, "婢"): ("bì", 4),
    (21, "凫"): ("fú", 2),
    (21, "瑟"): ("sè", 4),
    (21, "饔"): ("yōng", 1),
    (21, "垆"): ("lú", 2),
    (21, "歆"): ("xīn", 1),
    (21, "酉"): ("yǒu", 3),
    (21, "饯"): ("jiàn", 4),
    (21, "荷"): ("hè", 4),
    # 七虞末
    (22, "苣"): ("jù", 4),
    (22, "菖"): ("chāng", 1),
    (22, "裒"): ("póu", 2),
    (22, "羝"): ("dī", 1),
    (22, "质"): ("zhì", 4),
    (22, "燕"): ("yān", 1),
    # 八齐上
    (23, "鸾"): ("luán", 2),
    (23, "旄"): ("máo", 2),
    (23, "倪"): ("ní", 2),
    (23, "圭"): ("guī", 1),
    (23, "荑"): ("tí", 2),
    (23, "鹪"): ("jiāo", 1),
    (23, "鹩"): ("liáo", 2),
    (23, "甪"): ("lù", 4),
    (23, "绅"): ("shēn", 1),
    (23, "纑"): ("lú", 2),
    # 八齐中
    (24, "蠡"): ("lí", 2),
    (24, "犀"): ("xī", 1),
    (24, "蹊"): ("xī", 1),
    (24, "浣"): ("huàn", 4),
    (24, "阙"): ("què", 4),
    # 八齐下
    (25, "蝀"): ("dōng", 1),
    (25, "霓"): ("ní", 2),
    (25, "畦"): ("qí", 2),
    (25, "麑"): ("ní", 2),
    (25, "辔"): ("pèi", 4),
    # 九佳上
    (26, "荄"): ("gāi", 1),
    (26, "麈"): ("zhǔ", 3),
    (26, "髻"): ("jì", 4),
    (26, "钗"): ("chāi", 1),
    (26, "岫"): ("xiù", 4),
    (26, "窦"): ("dòu", 4),
    # 九佳中
    (27, "履"): ("lǚ", 3),
    (27, "俎"): ("zǔ", 3),
    (27, "皑"): ("ái", 2),
    (27, "斋"): ("zhāi", 1),
    (27, "琊"): ("yá", 2),
    (27, "槐"): ("huái", 2),
    # 九佳下
    (28, "榭"): ("xiè", 4),
    (28, "漏"): ("lòu", 4),
    (28, "诙"): ("huī", 1),
    (28, "籁"): ("lài", 4),
    (28, "筛"): ("shāi", 1),
    (28, "贮"): ("zhù", 4),
    (28, "锸"): ("chā", 1),
    # 九佳末
    (29, "梓"): ("zǐ", 3),
    (29, "桧"): ("guì", 4),
    (29, "楷"): ("jiē", 1),
    (29, "袂"): ("mèi", 4),
    (29, "兕"): ("sì", 4),
    (29, "豺"): ("chái", 2),
    (29, "黉"): ("hóng", 2),
    (29, "畤"): ("zhì", 4),
    (29, "燔"): ("fán", 2),
    (29, "缆"): ("lǎn", 3),
    (29, "簪"): ("zān", 1),
    # 十灰上
    (30, "曜"): ("yào", 4),
    (30, "魋"): ("tuí", 2),
    (30, "阆"): ("làng", 4),
    (30, "蝗"): ("huáng", 2),
    # 十灰中
    (31, "癖"): ("pǐ", 3),
    (31, "隈"): ("wēi", 1),
    (31, "醅"): ("pēi", 1),
    (31, "蘖"): ("niè", 4),
    (31, "庾"): ("yǔ", 3),
    (31, "羯"): ("jié", 2),
    # 十灰下
    (32, "咎"): ("jiù", 4),
    (32, "箸"): ("zhù", 4),
    (32, "蓓"): ("bèi", 4),
    (32, "蕾"): ("lěi", 3),
    (32, "荄"): ("gāi", 1),
    (32, "藓"): ("xiǎn", 3),
    (32, "剜"): ("wān", 1),
    (32, "茵"): ("yīn", 1),
    (32, "茸"): ("róng", 2),
    (32, "幄"): ("wò", 4),
    # 十一真上
    (33, "豸"): ("zhì", 4),
    (33, "椿"): ("chūn", 1),
    (33, "啭"): ("zhuàn", 4),
    (33, "烁"): ("shuò", 4),
    (33, "粼"): ("lín", 2),
    (33, "庐"): ("lú", 2),
    # 十一真中
    (34, "绶"): ("shòu", 4),
    (34, "翡"): ("fěi", 3),
    (34, "翠"): ("cuì", 4),
    (34, "屐"): ("jī", 1),
    (34, "漉"): ("lù", 4),
    (34, "筠"): ("yún", 2),
    (34, "槛"): ("jiàn", 4),
    # 十一真下
    (35, "薪"): ("xīn", 1),
    (35, "嫔"): ("pín", 2),
    (35, "钧"): ("jūn", 1),
    (35, "冉"): ("rǎn", 3),
    (35, "绅"): ("shēn", 1),
    (35, "笃"): ("dǔ", 3),
    (35, "爵"): ("jué", 2),
    # 十二文上
    (36, "馥"): ("fù", 4),
    (36, "迩"): ("ěr", 3),
    (36, "偃"): ("yǎn", 3),
    (36, "蕡"): ("fén", 2),
    # 十二文中
    (37, "欹"): ("qī", 1),
    (37, "曛"): ("xūn", 1),
    (37, "燧"): ("suì", 4),
    (37, "垆"): ("lú", 2),
    (37, "韫"): ("yùn", 4),
    (37, "顷"): ("qǐng", 3),
    # 十二文下
    (38, "蕡"): ("fén", 2),
    (38, "坟"): ("fén", 2),
    (38, "射"): ("yè", 4),
    (38, "洵"): ("xún", 2),
    # 十三元上
    (39, "喧"): ("xuān", 1),
    (39, "甑"): ("zèng", 4),
    (39, "诣"): ("yì", 4),
    (39, "阙"): ("què", 4),
    (39, "轩"): ("xuān", 1),
    # 十三元中
    (40, "邃"): ("suì", 4),
    (40, "匏"): ("páo", 2),
    (40, "埙"): ("xūn", 1),
    (40, "萋"): ("qī", 1),
    (40, "驿"): ("yì", 4),
    (40, "馥"): ("fù", 4),
    # 十五删上
    (41, "菅"): ("jiān", 1),
    (41, "潺"): ("chán", 2),
    (41, "镮"): ("huán", 2),
    (41, "岂"): ("qǐ", 3),
    (41, "灞"): ("bà", 4),
    # 十五删下
    (42, "悭"): ("qiān", 1),
    (42, "鹇"): ("xián", 2),
    (42, "窈"): ("yǎo", 3),
    (42, "窕"): ("tiǎo", 3),
    (42, "鬓"): ("bìn", 4),
    # 41–43 十四寒
    (41, "踞"): ("jù", 4),
    (41, "漙"): ("tuán", 2),
    (41, "毂"): ("gǔ", 3),
    (41, "倏"): ("shū", 1),
    (42, "毡"): ("zhān", 1),
    (42, "鄏"): ("rǔ", 3),
    (42, "蟾"): ("chán", 2),
    (42, "澄"): ("chéng", 2),
    (43, "阑"): ("lán", 2),
    (43, "辟"): ("bì", 4),
    (43, "般"): ("bān", 1),
    (43, "湛"): ("zhàn", 4),

    # 46–49 一先
    (46, "鄏"): ("rǔ", 3),
    (46, "杪"): ("miǎo", 3),
    (47, "妍"): ("yán", 2),
    (47, "磬"): ("qìng", 4),
    (47, "芰"): ("jì", 4),
    (47, "鸢"): ("yuān", 1),
    (48, "壑"): ("hè", 4),
    (48, "熳"): ("màn", 4),
    (48, "婵"): ("chán", 2),
    (48, "娟"): ("juān", 1),
    (49, "冢"): ("zhǒng", 3),
    (49, "筠"): ("yún", 2),
    (49, "鹧"): ("zhè", 4),
    (49, "鸪"): ("gū", 1),

    # 50–52 二箫
    (50, "釜"): ("fǔ", 3),
    (50, "缣"): ("jiān", 1),
    (50, "绡"): ("xiāo", 1),
    (50, "弩"): ("nǔ", 3),
    (51, "悴"): ("cuì", 4),
    (51, "彝"): ("yí", 2),
    (51, "濩"): ("hù", 4),
    (51, "镳"): ("biāo", 1),
    (51, "舸"): ("gě", 3),
    (51, "奕"): ("yì", 4),
    (52, "桡"): ("ráo", 1),
    (52, "嬴"): ("yíng", 2),
    (52, "牖"): ("yǒu", 3),
    (52, "篆"): ("zhuàn", 4),

    # 53–55 三肴
    (53, "爻"): ("yáo", 2),
    (53, "馔"): ("zhuàn", 4),
    (53, "獒"): ("áo", 2),
    (53, "荇"): ("xìng", 4),
    (53, "琏"): ("liǎn", 3),
    (53, "筲"): ("shāo", 1),
    (53, "蔺"): ("lìn", 4),
    (53, "刎"): ("wěn", 3),
    (54, "豕"): ("shǐ", 3),
    (54, "獭"): ("tǎ", 3),
    (54, "鸾"): ("luán", 2),
    (54, "绨"): ("tí", 2),
    (54, "柰"): ("nài", 4),
    (55, "廪"): ("lǐn", 3),
    (55, "庖"): ("páo", 2),
    (55, "铙"): ("náo", 2),
    (55, "鲛"): ("jiāo", 1),
    (55, "蛩"): ("qióng", 2),
    (55, "嘐"): ("jiāo", 1),

    # 56–58 四豪
    (56, "茭"): ("jiāo", 1),
    (56, "茨"): ("cí", 2),
    (56, "荻"): ("dí", 2),
    (56, "皋"): ("gāo", 1),
    (56, "骐"): ("qí", 2),
    (56, "骥"): ("jì", 4),
    (56, "褒"): ("bāo", 1),
    (56, "蠹"): ("dù", 4),
    (56, "薏"): ("yì", 4),
    (56, "苡"): ("yǐ", 3),
    (56, "亹"): ("wěi", 3),
    (56, "牍"): ("dú", 2),
    (57, "棫"): ("yù", 4),
    (57, "旄"): ("máo", 2),
    (57, "膏"): ("gāo", 1),
    (57, "拙"): ("zhuō", 1),
    (58, "袂"): ("mèi", 4),
    (58, "艚"): ("cáo", 2),
    (58, "箸"): ("zhù", 4),
    (58, "醪"): ("láo", 2),
    (58, "篑"): ("kuì", 4),
    (58, "羔"): ("gāo", 1),
    (58, "谪"): ("zhé", 2),
    (58, "鹏"): ("péng", 2),
    (58, "谗"): ("chán", 2),
    # 59–62 五歌
    (59, "柯"): ("kē", 1),
    (59, "蓑"): ("suō", 1),
    (59, "酡"): ("tuó", 2),
    (59, "葛"): ("gé", 2),
    (59, "靖"): ("jìng", 4),
    (59, "羿"): ("yì", 4),
    (59, "盗"): ("dào", 4),
    (59, "窃"): ("qiè", 4),
    (59, "梭"): ("suō", 1),
    (60, "苛"): ("kē", 4),
    (60, "缥"): ("piāo", 1),
    (60, "缈"): ("miǎo", 3),
    (60, "娑"): ("suō", 1),
    (60, "莎"): ("shā", 1),
    (60, "挽"): ("wǎn", 3),
    (60, "诏"): ("zhào", 4),
    (60, "鹅"): ("é", 2),
    (60, "调"): ("diào", 4),
    (60, "瀑"): ("pù", 4),
    (61, "荇"): ("xìng", 4),
    (61, "薜"): ("bì", 4),
    (61, "荔"): ("lì", 4),
    (61, "萝"): ("luó", 2),
    (61, "樵"): ("qiáo", 2),
    (61, "雉"): ("zhì", 4),
    (61, "冶"): ("yě", 3),
    (61, "昆"): ("kūn", 1),
    (61, "琉"): ("liú", 2),
    (61, "璃"): ("lí", 2),
    (61, "芰"): ("jì", 4),
    (62, "槛"): ("jiàn", 4),
    (62, "科"): ("kē", 1),
    (62, "擒"): ("qín", 2),
    (62, "泚"): ("cǐ", 3),
    (62, "笏"): ("hù", 4),
    (62, "鲲"): ("kūn", 1),
    (62, "娥"): ("é", 2),
    (62, "牧"): ("mù", 4),
    (62, "沧"): ("cāng", 1),
    # 74–75 九青
    (74, "阙"): ("què", 4),
    (74, "箔"): ("bó", 2),
    (74, "汀"): ("tīng", 1),
    (74, "鹡"): ("jí", 2),
    (74, "鸰"): ("líng", 2),
    (74, "桂"): ("guì", 4),
    (74, "馀"): ("yú", 2),
    (74, "彤"): ("tóng", 2),
    (74, "槛"): ("jiàn", 4),
    (75, "箸"): ("zhù", 4),
    (75, "梗"): ("gěng", 3),
    (75, "萍"): ("píng", 2),
    (75, "豕"): ("shǐ", 3),
    (75, "颖"): ("yǐng", 3),
    (75, "馨"): ("xīn", 1),
    (75, "筵"): ("yán", 2),
    (75, "娉"): ("pīng", 1),
    (75, "婷"): ("tíng", 2),
    (75, "圃"): ("pǔ", 3),

    # 71–73 八庚
    (71, "磬"): ("qìng", 4),
    (71, "舂"): ("chōng", 1),
    (71, "杵"): ("chǔ", 3),
    (71, "茎"): ("jīng", 1),
    (71, "缑"): ("gōu", 1),
    (71, "笙"): ("shēng", 1),
    (71, "卿"): ("qīng", 1),
    (71, "贾"): ("gǔ", 3),
    (71, "括"): ("kuò", 4),
    (72, "阆"): ("làng", 4),
    (72, "瀛"): ("yíng", 2),
    (72, "隋"): ("suí", 2),
    (72, "耆"): ("qí", 2),
    (72, "劭"): ("shào", 4),
    (73, "蕡"): ("fén", 2),
    (73, "蓼"): ("liǎo", 3),
    (73, "晦"): ("huì", 4),
    (73, "叟"): ("sǒu", 3),
    (73, "榻"): ("tà", 4),
    (73, "犁"): ("lí", 2),
    (73, "庸"): ("yōng", 1),

    # 67–70 七阳
    (67, "沼"): ("zhǎo", 3),
    (67, "肇"): ("zhào", 4),
    (67, "啸"): ("xiào", 4),
    (67, "纲"): ("gāng", 1),
    (67, "琼"): ("qióng", 2),
    (68, "缆"): ("lǎn", 3),
    (68, "樯"): ("qiáng", 2),
    (68, "弁"): ("biàn", 4),
    (68, "鳄"): ("è", 4),
    (68, "凰"): ("huáng", 2),
    (68, "觞"): ("shāng", 1),
    (68, "徙"): ("xǐ", 3),
    (69, "御"): ("yù", 4),
    (69, "辘"): ("lù", 4),
    (69, "轳"): ("lu", 2),
    (69, "牖"): ("yǒu", 3),
    (69, "粱"): ("liáng", 2),
    (69, "艳"): ("yàn", 4),
    (70, "椒"): ("jiāo", 1),
    (70, "薰"): ("xūn", 1),
    (70, "筒"): ("tǒng", 3),
    (70, "绣"): ("xiù", 4),
    (70, "廊"): ("láng", 2),
    (70, "茅"): ("máo", 2),

    # 63–66 六麻
    (63, "矜"): ("jīn", 1),
    (63, "槎"): ("chá", 2),
    (63, "笳"): ("jiā", 1),
    (63, "檐"): ("yán", 2),
    (63, "锡"): ("xī", 1),
    (64, "衙"): ("yá", 2),
    (64, "蒹"): ("jiān", 1),
    (64, "葭"): ("jiā", 1),
    (64, "辇"): ("niǎn", 3),
    (64, "琰"): ("yǎn", 3),
    (64, "榭"): ("xiè", 4),
    (64, "珊"): ("shān", 1),
    (64, "筝"): ("zhēng", 1),
    (65, "咨"): ("zī", 1),
    (65, "嗟"): ("jiē", 1),
    (65, "鬓"): ("bìn", 4),
    (65, "笋"): ("sǔn", 3),
    (65, "碛"): ("qì", 4),
    (65, "履"): ("lǚ", 3),
    (65, "迢"): ("tiáo", 2),
    (65, "渺"): ("miǎo", 3),
    (66, "鹘"): ("hú", 2),
    (66, "苎"): ("zhù", 4),
    (66, "叉"): ("chā", 1),
    (66, "铛"): ("chēng", 1),
    (66, "啜"): ("chuò", 4),
    (66, "狐"): ("hú", 2),
    (66, "蒸"): ("zhēng", 1),
    (66, "党"): ("dǎng", 3),
    (66, "陶"): ("táo", 2),



    # 十蒸二段
    (76, "苹"): ("píng", 2),
    (76, "蓼"): ("liǎo", 3),
    (76, "莆"): ("pú", 2),
    (76, "菱"): ("líng", 2),
    (76, "弋"): ("yì", 4),
    (76, "罾"): ("zēng", 1),
    (76, "纨"): ("wán", 2),
    (76, "绮"): ("qǐ", 3),
    (76, "绫"): ("líng", 2),
    (76, "聘"): ("pìn", 4),
    (76, "贾"): ("jiǎ", 3),   # 贾岛：姓读 jiǎ
    (76, "履"): ("lǚ", 3),
    (76, "斤"): ("jīn", 1),
    (76, "舫"): ("fǎng", 3),
    (77, "冉"): ("rǎn", 3),
    (77, "闵"): ("mǐn", 3),
    (77, "嬴"): ("yíng", 2),
    (77, "嚭"): ("pǐ", 3),
    (77, "逖"): ("tì", 4),
    (77, "纻"): ("zhù", 4),
    (77, "趋"): ("qū", 1),
    (77, "蝇"): ("yíng", 2),
    (77, "浣"): ("huàn", 3),
    (77, "凝"): ("níng", 2),
    (77, "丞"): ("chéng", 2),

    # 十一尤三段
    (78, "缱"): ("qiǎn", 3),
    (78, "绻"): ("quǎn", 3),
    (78, "缪"): ("móu", 2),
    (78, "娃"): ("wá", 1),
    (78, "鸥"): ("ōu", 1),
    (78, "莘"): ("shēn", 1),   # 莘野：读 shēn
    (78, "耜"): ("sì", 4),
    (78, "渭"): ("wèi", 4),
    (78, "羲"): ("xī", 1),
    (78, "卦"): ("guà", 4),
    (78, "畴"): ("chóu", 2),
    (79, "舄"): ("xì", 4),
    (79, "裘"): ("qiú", 2),
    (79, "膝"): ("xī", 1),
    (79, "嶂"): ("zhàng", 4),
    (79, "屿"): ("yǔ", 3),
    (79, "讴"): ("ōu", 1),
    (79, "莺"): ("yīng", 1),
    (79, "蛩"): ("qióng", 2),
    (79, "蝉"): ("chán", 2),
    (79, "谪"): ("zhé", 2),
    (79, "悠"): ("yōu", 1),
    (80, "鹡"): ("jí", 2),
    (80, "鸠"): ("jiū", 1),
    (80, "辟"): ("bì", 4),   # 列辟：读 bì
    (80, "鹦"): ("yīng", 1),
    (80, "鹉"): ("wǔ", 3),
    (80, "隋"): ("suí", 2),
    (80, "麟"): ("lín", 2),
    (80, "洲"): ("zhōu", 1),
    (80, "猎"): ("liè", 4),
    (80, "牧"): ("mù", 4),

    # 十二侵二段
    (81, "啸"): ("xiào", 4),
    (81, "浦"): ("pǔ", 3),
    (81, "岑"): ("cén", 2),
    (81, "卞"): ("biàn", 4),
    (81, "砧"): ("zhēn", 1),
    (81, "鸾"): ("luán", 2),
    (81, "绣"): ("xiù", 4),
    (81, "针"): ("zhēn", 1),
    (82, "眺"): ("tiào", 4),
    (82, "涉"): ("shè", 4),
    (82, "霖"): ("lín", 2),
    (82, "擒"): ("qín", 2),
    (82, "槛"): ("kǎn", 3),
    (82, "骎"): ("qīn", 1),
    (82, "虹"): ("hóng", 2),
    (82, "屈"): ("qū", 1),
    (82, "扁"): ("piān", 1),   # 扁舟：读 piān

    # 十三覃二段
    (83, "龛"): ("kān", 1),
    (83, "蜃"): ("shèn", 4),
    (83, "遴"): ("lín", 2),
    (83, "杞"): ("qǐ", 3),
    (83, "楩"): ("pián", 2),
    (83, "楠"): ("nán", 2),
    (83, "函"): ("hán", 2),
    (83, "珊"): ("shān", 1),
    (83, "瑚"): ("hú", 2),
    (83, "玳"): ("dài", 4),
    (83, "瑁"): ("mào", 4),
    (83, "簪"): ("zān", 1),
    (83, "卢"): ("lú", 2),
    (83, "拟"): ("nǐ", 3),
    (83, "濡"): ("rú", 2),
    (83, "酣"): ("hān", 1),
    (84, "谙"): ("ān", 1),
    (84, "柑"): ("gān", 1),
    (84, "叟"): ("sǒu", 3),
    (84, "岚"): ("lán", 2),
    (84, "哕"): ("huì", 4),
    (84, "眈"): ("dān", 1),
    (84, "聃"): ("dān", 1),
    (84, "盟"): ("méng", 2),

    # 十四盐三段
    (85, "蠡"): ("lǐ", 3),   # 范蠡：读 lǐ
    (85, "髯"): ("rán", 2),
    (85, "谏"): ("jiàn", 4),
    (85, "拈"): ("niān", 1),
    (85, "泰"): ("tài", 4),
    (86, "恬"): ("tián", 2),
    (86, "袅"): ("niǎo", 3),
    (86, "纤"): ("xiān", 1),
    (86, "占"): ("zhān", 1),
    (86, "粟"): ("sù", 4),
    (86, "煮"): ("zhǔ", 3),
    (86, "艺"): ("yì", 4),
    (86, "跨"): ("kuà", 4),
    (87, "嫌"): ("xián", 2),
    (87, "瞻"): ("zhān", 1),
    (87, "獭"): ("tǎ", 3),
    (87, "奁"): ("lián", 2),
    (87, "笺"): ("jiān", 1),
    (87, "索"): ("suǒ", 3),
    (87, "淹"): ("yān", 1),

    # 十五咸三段
    (88, "芟"): ("shān", 1),
    (88, "麌"): ("yǔ", 3),
    (88, "毚"): ("chán", 2),
    (88, "牍"): ("dú", 2),
    (88, "缄"): ("jiān", 1),
    (88, "睍"): ("xiàn", 4),
    (88, "睆"): ("huǎn", 3),
    (88, "篱"): ("lí", 2),
    (88, "飙"): ("biāo", 1),
    (88, "冽"): ("liè", 4),
    (89, "濩"): ("hù", 4),
    (89, "瀍"): ("chán", 2),
    (89, "溱"): ("zhēn", 1),
    (89, "洧"): ("wěi", 3),
    (89, "崤"): ("xiáo", 2),
    (89, "羯"): ("jié", 2),
    (89, "挝"): ("zhuā", 1),
    (89, "浑"): ("hún", 2),
    (89, "瑊"): ("jiān", 1),
    (89, "谗"): ("chán", 2),
    (90, "笏"): ("hù", 4),
    (90, "镌"): ("juān", 1),
    (90, "镵"): ("chán", 2),
    (90, "卮"): ("zhī", 1),
    (90, "夔"): ("kuí", 2),
    (90, "咄"): ("duō", 1),

}


def _plain(py):
    import unicodedata
    out = []
    for ch in py:
        if ch == "ü":
            out.append("v")
            continue
        out.append(unicodedata.normalize("NFD", ch)[0])
    return "".join(out)


def phrases_of(lines, no=None):
    rows = []
    for line in lines:
        text = re.sub(r"[，。？！、；：“”‘’《》（）·]", "", line)
        py = lazy_pinyin(text, style=Style.TONE3, neutral_tone_with_five=False)
        row = []
        for ch, p in zip(text, py):
            tone = 0
            m = re.search(r"([1-5])$", p)
            if m:
                tone = int(m.group(1))
                tone = 0 if tone == 5 else tone
                p = p[:-1]
            fix = PYFIX.get((no, ch))
            if fix:
                p, tone = _plain(fix[0]), fix[1]
            row.append((ch, p, tone))
        for i, (ch, p, tone) in enumerate(row[:-1]):
            nxt = row[i + 1][2]
            if ch == "一" and tone == 1 and nxt == 4:
                row[i] = (ch, "yi", 2)
            elif ch == "不" and tone == 4 and nxt == 4:
                row[i] = (ch, "bu", 2)
        rows.append(row)
    return rows


HEAD = """<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="stylesheet" href="base.css">
<link rel="stylesheet" href="theme.css">
<style>
/* 对句层：一段里句长从三字到十一字，字号随行长收放 */
.dui{{text-align:center;margin:2px 0;line-height:2.15;letter-spacing:.06em}}
.dui.s{{font-size:clamp(21px,4.8vw,26px)}}
.dui.m{{font-size:clamp(17px,4vw,21px)}}
.dui.l{{font-size:clamp(15px,3.4vw,18px)}}
.dui.xl{{font-size:clamp(13.5px,3vw,16px)}}
@media(max-width:560px){{.page thead{{display:none}}.page table td:first-child{{white-space:normal}}}}
.dui .p{{color:#8a2f22}}
/* 自绘播放条 */
.audwrap{{display:flex;align-items:center;gap:14px;height:46px;padding:0 16px;border-radius:23px;
background:#f2f1ee;border:1px solid #e3ddd0}}
.audbtn{{flex:0 0 30px;width:30px;height:30px;border:0;border-radius:15px;background:#a6362c;
display:flex;align-items:center;justify-content:center;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}}
.audbtn svg{{width:12px;height:12px;fill:#fdfaf4;display:block}}
.audbtn:active{{transform:scale(.94)}}
.audbar{{position:relative;flex:1 1 auto;height:4px;border-radius:2px;background:#ddd6c7;cursor:pointer}}
.audbar i{{position:absolute;left:0;top:0;bottom:0;width:0;border-radius:2px;background:#a6362c}}
.audbar::after{{content:"";position:absolute;left:0;right:0;top:-10px;bottom:-10px}}
.audtime{{flex:0 0 auto;font:13px/1 -apple-system,"PingFang SC",sans-serif;color:#6b6459;font-variant-numeric:tabular-nums}}
.audiorow audio{{display:none}}
</style>
</head>"""

TABS = """<div class="tabs">
  <button data-v="kid" class="on">儿童版</button>
  <button data-v="parent">家长版</button>
  <button data-v="both">对读</button>
  <button data-v="print" onclick="window.print()">打印</button>
</div>"""

JS = """<script>
(function(){
  var b=document.body;
  document.querySelectorAll('.tabs button').forEach(function(btn){
    btn.addEventListener('click',function(){
      var v=btn.dataset.v; if(v==='print') return;
      b.className='v-'+v;
      document.querySelectorAll('.tabs button').forEach(function(x){x.classList.remove('on')});
      btn.classList.add('on');
      window.scrollTo({top:0,behavior:'smooth'});
    });
  });
  var pad=function(n){return n<10?'0'+n:''+n};
  var mmss=function(t){if(!isFinite(t)||t<0)t=0;return Math.floor(t/60)+':'+pad(Math.floor(t%60))};
  document.querySelectorAll('.audiorow').forEach(function(row){
    var a=row.querySelector('audio'), btn=row.querySelector('.audbtn'),
        bar=row.querySelector('.audbar'), fill=row.querySelector('.audbar i'),
        time=row.querySelector('.audtime'), icon=btn.querySelector('svg');
    var PLAY='<path d="M2 1.2v9.6L10.4 6z"/>', PAUSE='<path d="M1.6 1.2h3.1v9.6H1.6zM7.3 1.2h3.1v9.6H7.3z"/>';
    var setIcon=function(p){icon.innerHTML=p};
    var refresh=function(){
      if(a.duration&&isFinite(a.duration)) time.textContent=mmss(a.currentTime)+' / '+mmss(a.duration);
      fill.style.width=(a.duration? (a.currentTime/a.duration*100):0)+'%';
    };
    btn.addEventListener('click',function(e){
      e.preventDefault();
      document.querySelectorAll('audio').forEach(function(x){if(x!==a){x.pause()}});
      if(a.paused){a.play().catch(function(){time.textContent='点播放'})}else{a.pause()}
    });
    a.addEventListener('play',function(){setIcon(PAUSE)});
    a.addEventListener('pause',function(){setIcon(PLAY)});
    a.addEventListener('ended',function(){setIcon(PLAY);a.currentTime=0;refresh()});
    a.addEventListener('timeupdate',refresh);
    a.addEventListener('loadedmetadata',function(){refresh()});
    bar.addEventListener('click',function(e){
      if(!a.duration) return;
      var r=bar.getBoundingClientRect();
      a.currentTime=(e.clientX-r.left)/r.width*a.duration; refresh();
    });
  });
})();
</script>"""


def mark_dui(line):
    """「对」字标红：念到它停半拍，眼睛先看见。"""
    return line.replace("对", '<span class="p">对</span>')


def dui_class(line):
    n = len(line)
    return "s" if n <= 10 else ("m" if n <= 14 else ("l" if n <= 20 else "xl"))


def lesson_page(d, svg):
    no = d["no"]
    tag_html = "".join(f'<span class="tag">{t}</span>' for t in d.get("tags", [d["vol"], "六则一课"]))
    rows = []
    for l in d["lines"]:
        for part in [x for x in re.split(r"(?<=；)", l) if x]:
            rows.append(part)
    poem = "".join(f'<div class="dui {dui_class(r)}">{mark_dui(r)}</div>' for r in rows)
    what = "\n".join(f"  <p>{p}</p>" for p in d["kid"]["what"])
    steps = "\n".join(f'    <li><b>{a}</b>{b}</li>' for a, b in d["kid"]["steps"])
    zis = "\n".join(
        f'    <div class="zibox"><span class="z">{c}</span><span class="s">{s}</span></div>'
        for c, s in d["kid"]["zi"])
    why = "\n".join(f"  <p>{p}</p>" for p in d["par"]["why"])
    struct = "\n".join(
        f'  <tr><td class="sj">{a}</td><td class="xj">{b}</td><td class="df">{c}</td></tr>' for a, b, c in d["par"]["struct"])
    yun = "\n".join(f"  <p>{p}</p>" for p in d["par"]["yun"])
    dian = "\n".join(
        f'    <div class="gloss"><b>{a}</b>　{b}</div>' for a, b in d["par"]["dian"])
    qs = "\n".join(f'  <li>{q}<span class="ans">要点：{a}</span></li>' for q, a in d["par"]["questions"])
    hero = ""
    _p = os.path.join(DOCS, "img", f"lesson{no:03d}.jpg")
    if os.path.exists(_p):
        hero = (f'<figure class="hero"><img src="img/lesson{no:03d}.jpg" alt="{d["title"]}" loading="lazy">'
                f'<figcaption>图 · 六则六景</figcaption></figure>\n')
    note = ""
    if d["par"].get("note"):
        note = f'  <h2>给家长的一句</h2>\n  <div class="gloss">{d["par"]["note"]}</div>'
    audio_block = ""
    if glob.glob(os.path.join(ROOT, "音频", f"第{no:03d}课-*-朗诵.mp3")):
        audio_block = """  <div class="audiorow"><div class="audlab">朗 诵 · 报题起头，上句一顿，下句一顿</div>
    <div class="audwrap">
      <button class="audbtn" type="button" aria-label="播放"><svg viewBox="0 0 12 12"><path d="M2 1.2v9.6L10.4 6z"/></svg></button>
      <div class="audbar"><i></i></div>
      <span class="audtime">--:--</span>
    </div>
    <audio preload="metadata"></audio></div>
"""

    return f"""{HEAD.format(title=f'第{no:03d}课 {d["title"]} · 儿童版／家长版 · 润泽说 道可道之增广贤文',
                        desc=f'{d["title"]}。拼音声调线谱、逐则读解与用韵说明。')}
<body class="v-kid"><div class="page">

<div class="top"><span>{BOOK}</span><span>第{cn_num(no)}课</span></div>
<h1 style="font-size:min(31px, calc(300px / {max(len(d["title"]),4)}));letter-spacing:.16em">{d["title"]}</h1>
<div class="byline">{d["side"]} · 第{cn_num(no)}课　｜　清 · 佚名《增广贤文》</div>
<div class="tags">{tag_html}</div>

{TABS}

<div class="wrap2">

<!-- ================= 儿童版 ================= -->
<section class="v-kid kid">
  <div class="kk">儿 童 版</div>
  <div class="poem">{poem}</div>
{hero}
  <div class="scorebox">
{svg}
  </div>
{audio_block}
  <h2>这六则在说什么</h2>
{what}
  <h2>现在做三件事</h2>
  <ul class="steps">
{steps}
  </ul>
  <h2>认三个字</h2>
  <div class="zirow">
{zis}
  </div>
</section>

<!-- ================= 家长版 ================= -->
<section class="v-parent par">
  <div class="pp">家 长 版 · 讲 义</div>
  <h2>为什么第{cn_num(no)}课是这一段</h2>
{why}
  <h2>一句一句读</h2>
  <table>
    <thead><tr><th>上句</th><th>下句</th><th>读法</th></tr></thead>
    <tbody>
{struct}
    </tbody>
  </table>
  <h2>读法与用韵</h2>
{yun}
  <h2>三个词</h2>
{dian}
  <h2>四问与答案要点</h2>
  <ol>
{qs}
  </ol>
{note}
</section>

</div>

<footer><span>{BOOK} · 第{no:03d}课</span><span>六则一课 · 儿童版与家长版对读</span></footer>
</div>
{JS}
</body></html>
"""


def embed(no):
    """把朗诵 mp3 内嵌进页面（base64），手机断网也能播。"""
    import base64, glob
    hits = glob.glob(os.path.join(ROOT, "音频", f"第{no:03d}课-*-朗诵.mp3"))
    page = os.path.join(DOCS, f"lesson{no:03d}.html")
    if not hits or not os.path.exists(page):
        return False
    b64 = base64.b64encode(open(hits[0], "rb").read()).decode()
    html = open(page, encoding="utf-8").read()
    if "data:audio/mpeg;base64" in html:
        return True
    html = html.replace('<audio preload="metadata"></audio>',
                        f'<audio preload="metadata" src="data:audio/mpeg;base64,{b64}"></audio>')
    open(page, "w", encoding="utf-8").write(html)
    return "data:audio/mpeg;base64" in open(page, encoding="utf-8").read()


def verify(no):
    page = os.path.join(DOCS, f"lesson{no:03d}.html")
    html = open(page, encoding="utf-8").read()
    return dict(hero="lesson{0:03d}.jpg".format(no) in html,
                audio="data:audio/mpeg;base64" in html,
                score='class="tonefig"' in html)


def build_lesson(d):
    phrases = phrases_of(clauses_of(d["lines"]), d["no"])
    svgpath = os.path.join(DOCS, "fig", f'线谱-{d["no"]:03d}.svg')
    build_score(d["title"], f'{d["no"]:03d}', phrases, svgpath, embed=True)
    s = open(svgpath, encoding="utf-8").read()
    s = re.sub(r"^<\?xml[^>]*\?>\s*", "", s).replace("<svg ", '<svg class="tonefig" ', 1)
    open(os.path.join(DOCS, f'lesson{d["no"]:03d}.html'), "w", encoding="utf-8").write(lesson_page(d, s))
    return svgpath



def book_block():
    """合册阅读版入口；docs/book.html 存在才出块。"""
    f = os.path.join(DOCS, "book.html")
    if not os.path.exists(f):
        return ""
    size = os.path.getsize(f) / 1048576.0
    return f"""<!-- book:start -->
<div class="bookdl">
  <p class="t">合册阅读版（单文件 · 离线可读）</p>
  <p class="f"><a href="book.html">润泽说 道可道之增广贤文 · 合册</a> · {size:.1f} MB · 封面 · 扉页 · 前言 · 凡例 · 全卷五十八课</p>
  <p class="s">一次打开，从头读到尾：六格句图内嵌，零外链、零脚本。</p>
</div>
<!-- book:end -->
"""


def apk_block():
    """安卓安装包下载块；包不存在则返回空串（重灌资产时会剥掉标记段）。"""
    import glob, hashlib
    files = sorted(glob.glob(os.path.join(DOCS, "dl", "daokedao-zengguangxianwen-v*.apk")))
    if not files:
        return ""
    f = files[-1]
    name = os.path.basename(f)
    size = os.path.getsize(f) / 1048576.0
    h = hashlib.sha256(open(f, "rb").read()).hexdigest()
    return f"""<!-- apk-dl:start -->
<div class="apkdl">
  <p class="t">安卓安装包（离线全卷 · 随身可读）</p>
  <p class="f"><a href="dl/{name}">{name}</a> · {size:.1f} MB · 零权限、断网可读</p>
  <p class="s">SHA-256 {h}</p>
</div>
<!-- apk-dl:end -->
"""


def index_page(lessons):
    done = {d["no"]: d for d in lessons}
    vols = {}
    for o in OUTLINE:
        vols.setdefault(o["vol"], []).append(o)
    blocks = []
    for vol, items in vols.items():
        cells = "".join(
            (f'<a class="seg done" href="lesson{o["no"]:03d}.html">{o["tag"]}<i>{o["no"]:03d}</i></a>'
             if o["no"] in done else
             f'<span class="seg todo">{o["tag"]}<i>{o["no"]:03d}</i></span>')
            for o in items)
        blocks.append(f'  <div class="sec"><h2>{vol}（{len(items)} 课 · 则 {items[0]["rng"][0]}–{items[-1]["rng"][1]}）</h2>\n'
                      f'  <div class="yunlist">\n<div class="yunrow"><span class="segs">{cells}</span></div>\n  </div></div>')
    total = len(OUTLINE)
    html = f"""{HEAD.format(title="润泽说 道可道之增广贤文 · 蒙学读本",
                        desc="五十八课：六则一课，拼音声调线谱、逐则读解、用韵说明。")}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>五十八课 · 三百四十八则</span></div>
<h1>增 广 贤 文</h1>
<div class="sub">润 泽 说 · 道 可 道 · 蒙 学 读 本</div>

<style>
.yunlist{{margin:6px 0 26px}}
.yunrow{{display:flex;align-items:center;gap:10px;padding:5px 0}}
.segs{{display:flex;gap:8px;flex-wrap:wrap}}
.seg{{display:flex;align-items:baseline;gap:5px;font-size:14px;padding:3px 10px;border-radius:2px}}
.seg i{{font-style:normal;font-size:11px;color:#a89e8c;letter-spacing:.04em}}
.seg.done{{background:#f4f1e6;color:#1f2328;border:1px solid #d8d2c4}}
.seg.todo{{color:#c0b8a8;border:1px dashed #e0d9c9}}
.bookdl{{margin:26px 0 10px;padding:14px 16px;background:#f7f4ee;border:1px solid #d8d2c4;border-left:3px solid #994433}}
.bookdl .t{{margin:0 0 6px;font-size:13px;letter-spacing:.14em;color:#994433}}
.bookdl .f{{margin:4px 0;font-size:14px}}
.bookdl .s{{margin:4px 0;font-size:12px;color:#7c6d5c}}
</style>

<div class="lead">
<p>《增广贤文》不是对韵，是一句一句的世情话：前一句说人情，后一句说世事，句短、话狠、记得住。旧时塾童先背这一卷，再去读经——因为它教的不是字，是看人看事的眼力。</p>
<p>本卷六则一课，共五十八课。每课三层：一张拼音声调线谱（五条横线是五度高低，红线是字调走向）；儿童版只认「这句话在说什么、什么时候用得上」；家长版逐则读解——上句、下句、这一则的骨在哪，并点三个词、答四问。</p>
<p>底本用中国孔子网《古训增广贤文》全文（三百四十八则）。此本与他本互有出入处（如「集韵增文」通行作「集韵增广」、「根深不怕风爷」作「风摇」），页内随文注明，不径改底本。</p>
</div>

<div class="meta chips">
  <span class="chip-label">进度</span>
  <button class="chip on">已刊 {len(lessons)} / {total} 课</button>
</div>

{''.join(blocks)}

<h2>怎么用这一卷</h2>
<table>
  <tr><th>次序</th><th>做什么</th><th>要点</th></tr>
  <tr><td class="k">一</td><td>先听一遍</td><td>不看字，只听：一句落下，一句接住。</td></tr>
  <tr><td class="k">二</td><td>照线谱念</td><td>手指点格，一字一顿，逗号停半拍，句号停一拍。</td></tr>
  <tr><td class="k">三</td><td>接下半句</td><td>家长说上句，孩子接下句；接不上就翻回去看。</td></tr>
  <tr><td class="k">四</td><td>说一件自己的事</td><td>这句话在你身上应过没有？说得出一件，才算读过。</td></tr>
</table>

{book_block()}
{apk_block()}
<footer><span>{BOOK}</span><span>五十八课 · 六则一课 · 三百四十八则</span></footer>
</div>
</body></html>
"""
    open(os.path.join(DOCS, "index.html"), "w", encoding="utf-8").write(html)


def plan_page(lessons):
    done = {d["no"] for d in lessons}
    rows = []
    for o in OUTLINE:
        st = "已刊" if o["no"] in done else "待刊"
        rows.append(f'<tr><td class="k">{o["no"]:03d}</td><td>{o["vol"]}</td><td>{o["tag"]}</td>'
                    f'<td class="k">{o["rng"][0]}–{o["rng"][1]}</td><td>{st}</td></tr>')
    html = f"""{HEAD.format(title="课次表 · 润泽说 道可道之增广贤文", desc="五十八课全卷课次表。")}
<body><div class="page">
<div class="top"><span>{BOOK}</span><span>课次表</span></div>
<h1>课 次 表</h1>
<div class="byline">五十八课 · 六则一课 · 三百四十八则</div>
<table>
<thead><tr><th>课</th><th>卷</th><th>课名（首则）</th><th>则次</th><th>状态</th></tr></thead>
<tbody>
{chr(10).join(rows)}
</tbody>
</table>
<footer><span>{BOOK}</span><span><a href="index.html">回首页</a></span></footer>
</div>
</body></html>
"""
    open(os.path.join(DOCS, "课次表.html"), "w", encoding="utf-8").write(html)


def main():
    lessons = load_lessons()
    for d in lessons:
        o = next(x for x in OUTLINE if x["no"] == d["no"])
        d.setdefault("title", o["tag"])
        d.setdefault("vol", o["vol"])
        d.setdefault("side", o["vol"])
        build_lesson(d)
        embed(d["no"])
        print("ok", d["no"], d["title"], verify(d["no"]))
    index_page(lessons)
    plan_page(lessons)
    print("index:", len(lessons), "课 / 全卷", len(OUTLINE))


if __name__ == "__main__":
    main()
