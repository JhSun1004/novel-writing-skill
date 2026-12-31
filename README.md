# Novel Writing Skill 2.0

给长篇小说作者使用的中文 Codex 技能。可以用它整理前文、核对人物与伏笔、规划下一段、接写半章，或对照两版稿子找出改动的影响。

**一处改动，后文该改多少？** 假设旧稿写“她读完换角单”，定稿只写“信封从门缝滑了进来”。换角决定仍有效，她是否读过却要另查。接写时，角色能根据当时掌握的消息行动，作者也能看到哪些旧安排需要重想。

## 安装与升级

将 [skills/novel-writing](skills/novel-writing) 整个目录放到个人技能目录 `~/.codex/skills/`，或写作项目的 `.agents/skills/` 下。最终应有 `novel-writing/SKILL.md`。打开新会话，用 `$novel-writing` 调用。

旧版用户保留原作品目录和档案，更新技能目录即可。若曾自行改过技能，先备份自己的改动。技能可独立使用，无需安装 Novel Agent。可以提供本地导出稿、按章文件，或已连接并授权读取的写作库。

## 试一条指令

| 目标 | 示例 |
| --- | --- |
| 整理长稿 | 用 $novel-writing 核对分卷和目录，按完整事件分批建档，留下下次能继续的位置。 |
| 核对更新 | 我补完了上章，又把前面的会面删了。请找出仍依赖那次会面的判断和细纲。 |
| 拆分同名人物 | 两位同姓师傅被合并了。请逐处核对他们做过什么，无法判断的先留空。 |
| 构思下一卷 | 把后台换角和前场退票两条线安排到首演当晚相遇。只给大事件顺序。 |
| 接写半章 | 从我保留的末句接起。她还没读信，只交新增正文。 |
| 学习作者文风 | 比较这几份试稿和我的定稿，把只适用于这一场的改动和反复出现的偏好分开。 |
| 审稿与修订 | 先只查动机和知情范围。等我选定问题后，只修对应段落，保留原来的笑点。 |
| 换新对话 | 留一页交接，区分正文断点、已定但未写的安排和未采纳试稿。 |

## 2.0 指南

[技能入口](skills/novel-writing/SKILL.md) 按任务选择材料。新版将容易误判的六类问题拆成独立指南，写一句对白时不必先整理整本书。

- **整理前文**　[建档与更新](skills/novel-writing/references/archive.md) · [档案模板](skills/novel-writing/references/records.md) · [人物辨认](skills/novel-writing/references/identity.md) · [长篇记忆](skills/novel-writing/references/memory.md)
- **准备落笔**　[剧情规划](skills/novel-writing/references/planning.md) · [文风与偏好](skills/novel-writing/references/style.md) · [接写与定稿](skills/novel-writing/references/writing.md)
- **检查改稿**　[审稿与疑点判断](skills/novel-writing/references/review.md) · [修订与复核](skills/novel-writing/references/revision.md) · [本地章稿比对](skills/novel-writing/references/compare.md)

## 隐私与验证

技能本身不保存跨会话记忆。需要长期接续时，把交接页、人物记录和写作偏好保存在自己的私有项目中。不要把手稿、清单、档案、密钥或个人偏好提交到公开仓库。模型和写作库能接触哪些材料，取决于你使用的服务和授权范围。

可选的章稿比对工具只依赖 Python 3.9 及以上版本的标准库，只读原稿，不联网。它能定位文本变化，情节影响仍需结合原文判断。开发者可在仓库根目录运行 `python -m unittest discover -s tests`，再用[独立虚构场景](tests/scenarios.md)检查协作效果。
