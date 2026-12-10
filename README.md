# 润泽说 道可道之增广贤文

三百四十八则、五十八课的蒙学读本：六则一课，一句一句讲世情。

- 在线阅读：https://q1z2q3-debug.github.io/daokedao-zengguangxianwen/
- 课次表：https://q1z2q3-debug.github.io/daokedao-zengguangxianwen/课次表.html
- 安卓安装包（离线全卷 · 零权限）：https://q1z2q3-debug.github.io/daokedao-zengguangxianwen/dl/daokedao-zengguangxianwen-v0.4.0.apk
- 合册（单文件 · 离线可读）：https://q1z2q3-debug.github.io/daokedao-zengguangxianwen/book.html

## 体例

底本用中国孔子网《古训增广贤文》全文（三百四十八则，按「。」切则）。六则一课，全卷五十八课；卷上 001–029（则 1–174），卷下 030–058（则 175–348）。

每课三层：一幅六格句图（一格一则，左为上句、右为下句）＋一份拼音声调线谱（五条横线为五度高低，红线为字调走向）＋儿童版（这六则在说什么、做三件事、认三个字）＋家长版（为什么排在这里、一句一句读、读法与用韵、三个词、四问）＋男女对读朗诵音轨（报题一遍，六则一组一组读）。

异文不径改底本，随文注明。

## 仓库结构

- `scripts/`｜底本 `zg_source.py`（348 则）、课骨架 `outline.py`、课页数据 `data_*.py`、六格句图 `dui_paint.py`、装配 `build_zgw.py`、音频装配 `assemble.py`、合册 `build_book.py`
- `book/`｜母本 `润泽说 道可道之增广贤文·通释.md`（全书正文）＋ `增广贤文·阅读版.html`（单文件自包含，零外链、零脚本）
- `docs/`｜线上站点（Pages 走 `main:/docs`）：58 课页、`book.html` 合册、`img/` 压缩句图、`fig/` 线谱
- `配图/`｜1328×1776 六格句图原图；`音频/`｜58 条朗诵音轨
