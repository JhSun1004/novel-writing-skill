# 在本地比较两版章稿

可选工具 [chapters.py](../scripts/chapters.py) 适合核对旧章改写、标题变化和相对顺序。它只读指定的本地输入，在你指定的位置新建清单，不联网，不替你判定情节或修改档案。以下用 Python 3.9 或更高版本，在技能目录执行。实际使用时把输入与输出路径换成私有写作目录下的路径，勿把这些材料放进技能仓库。

## 按章文件

准备 UTF-8 的 `catalog.json`，顺序就是本版阅读顺序。每个文件只包含该章正文，文件位置相对于清单。用稳定的文档标识作为 id，标识与标题、显示顺序分开保存。

```json
[
  {"id": "leaf-a", "title": "闭馆", "file": "chapters/a.txt"},
  {"id": "leaf-b", "title": "清点", "file": "chapters/b.txt"}
]
```

```sh
python scripts/chapters.py snapshot --book demo-main --catalog private/v1/catalog.json --out private/before.json
python scripts/chapters.py snapshot --book demo-main --catalog private/v2/catalog.json --out private/after.json
python scripts/chapters.py diff private/before.json private/after.json
```

若文件内也有标题，该行仍属于文件内容，改动时会报正文变化。需独立识别标题时，使用只含正文的副本和清单中的 title。不要为整理输入去改原稿。

## 单个有标题的导出稿

标题形如 `[leaf-a] 闭馆` 时，可给出下列规则。表达式按整行匹配，名为 id 的捕获组需要跨版本保持稳定。先对照目录核验分章总数和边界，正文中形似标题的行可能被误识别。

```sh
python scripts/chapters.py snapshot --book demo-main --text private/export.txt --heading '^\[(?P<id>[^\]]+)\] .+$' --out private/export-scan.json
```

若没有稳定标识，特别是插入章节会导致后续全部重编号时，优先人工匹配并使用按章清单。重复编号、首个标题之前存在未归类内容、没有识别出章节或输出文件已存在时，工具会停下。空章会单列，不能算精读完成。

## 解释差异

| 输出 | 需要核对 |
|---|---|
| added / missing | 新版出现或本次未见的标识。缺失不自动等于删除。 |
| body_changed / heading_changed | 正文与标题独立比较，能同时命中。同字数替换也会显示。忽略文件开头的 UTF-8 BOM 和换行制式差异，保留空格、标点和末尾空行。 |
| order_changed / order_review | 只比较两版共有章节的相对次序。列出相对位置有变化的标识，包含受其他章节移动牵连的章节。 |
| possible_id_changes | 新旧标识不同但非空正文完全相同的候选，核实后再合并映射。 |
| blank | 当前空白篇目，核实是否为占位或导出缺页。 |

清单只保存版本、作品分支代号、章节标识、标题和正文的指纹及空白标记。请使用不含私密内容的简短标识。它无法检查未导出的改动、推断拆章或恢复旧文。保留可回查的旧版本，处理差异后再更新已核读范围。
