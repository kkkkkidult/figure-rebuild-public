# Figure Rebuild Public

独立编写的科研插图重建 Skill 工作流原型：帮助把用户提供的科研示意图拆成可审阅对象，并指导制作可编辑 PowerPoint。重点是科研文字、箭头与化学符号的保真复核。

> **状态：0.4.0 标注转换原型。** 两个命令行入口均先核对本地原图、独立参考清单和工作标注。检查限定在写入前，不自动识别、生成或验证 PPTX；保存后仍须人工核对成品。

## 先绑定本次图像

安装 Python 3.9+ 及兼容版本的 Pillow。运行 `python3 -B scripts/source_guard.py source.png` 读取原始文件指纹和尺寸。仅使用单帧、朝向已规范化的图片。在独立的新目录内按此图建立参考清单，逐个核实条目，另备工作标注。示例仅展示对象结构，实际执行前需在两份文件顶层写入本图真实 `source_sha256` 和 `pixels`，每个已确认的 `items`、`paths` 条目写入 `reviewed: true` 和 `reviewed_on`（该图指纹）。有未决项时使用非空顶层 `pending` 列表，命令会停止。禁止直接给旧图数据批量换指纹。

锁定参考清单后按 ID 比对工作标注，允许数组重排，不允许擅改条目；原图字节、画布、条目、路径或复核状态不符时，命令以非零状态退出，不输出计划。即使只改了图片元数据，也应复核。不要沿用上次生成的文件。仅 `source_guard.checked` 和两个命令行入口执行绑定核对，`place`、`compile_plan` 不执行。程序不能证明参考清单本身正确、完整或独立，不能发现两份清单共同遗漏或同时写错的对象；生成后按 SKILL.md 另行验收。

## 反应路径和上下标

按下列合成示例准备 `reaction.json`，补齐绑定与复核字段后运行 `python3 -B scripts/reactions.py reaction.json --image source.png --reference reference.json`。按源图填写起止节点或锚点 `from_id`、`to_id`，逐条明确 `arrowhead` 与 `dash` 布尔值。顶点按顺序连接，仅在 `arrowhead` 为真时给末段加箭尖。无箭头虚线设 `arrowhead: false`、`dash: true`。指定正值 `outline_px` 时生成闭合空心轮廓（单位：原图像素），不再额外附加箭尖。

```json
{"pixels":[100,80],"slide_pt":[300,200],"items":[{"id":"a","edges_px":[5,5,25,16],"parts":[["H","base"],["2","sub"],["O","base"]],"reviewed":true}],"paths":[{"id":"p","points_px":[[28,10],[65,10]],"outline_px":3,"from_id":"a","to_id":"target-anchor","arrowhead":false,"dash":false,"reviewed":true}]}
```

文字 `ranges` 为 UTF-16 半开区间和 `base/sub/sup` 基线。调用方应使用原生文本、线段及必要的组合。`reviewed` 仅由原图核对者明确赋值，未核记录阻止命令输出。程序不猜测电荷、化学意义或交叉处是否连通。测试：`python3 -B -m unittest discover -s scripts`。

## 坐标试跑

按照以下示例准备 `regions.json` 并补齐绑定与复核字段，输入边界为左、上、右、下（像素，右下不含），目标画布及安全边距单位为 pt。

```json
{"pixels":[120,80],"slide_pt":[340,180],"inset_pt":10,"items":[{"id":"label","edges_px":[15,10,30,42]}]}
```

运行 `python3 -B scripts/coordinates.py regions.json --image source.png --reference regions-reference.json`，示例结果的 `rect_pt` 为 `[80,30,30,64]`（左、上、宽、高）。换算使用统一比例，剩余空间两侧均分。保留输入标签属性，拒绝越界、零面积、非法尺寸和重复 ID。`max_roundtrip_px` 仅表示数值舍入误差，不等于识别精度。运行 `python3 -B scripts/test_coordinates.py` 自测。

## 能做什么

- 指导将科研图分解为文字、简单形状、箭头和独立插图区域。
- 要求保留原始读数，区分自动识别、建议与人工确认。
- 对低清标签、化学式、上下标、电荷、自由基点和箭头关系执行显式复核。
- 要求披露编辑对象、位图裁片、未决项和实际视觉检查状态。

## 暂不提供

- OCR、化学结构识别或自动纠错实现。
- PPT/PPTX 自动生成脚本或跨平台渲染器。
- 对科学含义正确性、图像权利或特定输出效果的保证。

## 使用

将 `figure-rebuild-public/` 目录作为 Skill 安装到兼容的 Agent/Skill 宿主，或直接阅读其中的 `SKILL.md` 按步骤执行。具体安装入口因宿主而异。本项目不包含宿主运行时、第三方包或外部 API 配置。

触发示例：

- “把这张科研机制图拆成可编辑 PPT，逐项核对标签和箭头。”
- “这张低清反应图的化学符号不确定，请先列出待确认项。”
- “保留分子结构原图区域，把其余流程重建为可编辑对象。”

## 科研与隐私边界

- 不凭学科常识补写模糊标签、反应路径或结论。
- 不把用户论文图、图片裁片、私人演示文稿或本机路径提交到公开仓库。
- 不默认向外部服务发送输入图；如需外部处理，先征得用户明确同意。
- 对不能可靠重建的区域保留独立原图裁片，并说明范围和限制；不得用整页贴图冒充可编辑重建。

## 目录

```text
figure-rebuild-public/
├── SKILL.md
├── README.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md
├── CONTRIBUTING.md
├── CHANGELOG.md
└── scripts/
    ├── coordinates.py
    ├── test_coordinates.py
    ├── reactions.py
    ├── test_reactions.py
    ├── source_guard.py
    └── test_source_guard.py
```

## 许可

本仓库原创内容按仓库根目录 `LICENSE` 中的 MIT License 发布。该许可仅适用于本仓库贡献者有权许可的内容，不授予用户输入图片、论文素材、第三方软件、字体或依赖的权利。第三方内容政策见 `THIRD_PARTY_NOTICES.md`。

## 贡献

欢迎以独立实现方式贡献文档、代码和合成测试。请先读 `CONTRIBUTING.md`。请将坐标换算测试与图像识别、导出质量测试分开报告。
