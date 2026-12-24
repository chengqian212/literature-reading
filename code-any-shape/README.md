# Code Any Shape · 双语逐段精读

覆盖 26 页用户提供的 PDF：正文与附录 A–K，共 93 个非空文本段落的英文、中文翻译与独立总结，13 幅图、19 张表的双语图注与详细解析，5 个编号公式及说明，83 条原始参考文献。公式前后的短续句分别保留，空排版段落不计数。

[在线阅读](https://chengqian212.github.io/literature-reading/code-any-shape/) · [本地阅读](index.html) · [原文 PDF](source/paper.pdf)

- 论文：Code Any Shape: Feedforward 3D Program Generation from a Single Image
- 论文版本：https://arxiv.org/abs/2612.11712v1
- 官方项目：https://dyfcalid.github.io/code-any-shape/
- 官方代码：https://github.com/dyfcalid/code-any-shape
- 目标仓库：https://github.com/chengqian212/literature-reading
- 目标在线阅读地址：https://chengqian212.github.io/literature-reading/code-any-shape/

## 目录

- `index.html`：完整阅读页，样式与交互内嵌，无外部字体或脚本依赖。
- `assets/`：32 张原始图表的高清裁剪。
- `source/paper.pdf`：用户提供的原文。
- `source/arxiv.html`：同版 HTML 原文，用于保留公式排版。
- `source/paper-text.txt`：按 PDF 页面提取的文本。
- `source/extracted.json`：原始段落、表格与图注。
- `source/coverage.json`：逐段英文、译文、总结、章节与 PDF 页码。
- `source/manifest.json`：来源、哈希、覆盖记录、裁剪坐标与 GitHub 素材网址。
- `content.py`：人工编写的译文与段落总结。
- `media.py`：人工编写的图表译文、解析与裁剪位置。
- `build.py`：阅读页与素材生成脚本。
- `verify.py`：内容完整性与桌面、手机浏览器检查。
- `reader-extra.css`：补充样式。
- `prepare.py`：原文准备脚本，读取仓库上层用户提供的 PDF。

## 阅读功能

1. 桌面端每段左英文原文、右中文翻译；窄屏逐段上下对应。
2. 每段配置独立总结，保留章节与原文位置。
3. 逐张图表解释阅读顺序、图例、坐标、颜色、数据与结论边界；支持点击放大。
4. 覆盖正文、附录、公式、图注、表格；参考文献保留原文。
5. 原文、译文与原创分析明确区分。
6. HTML 的素材使用本仓库 GitHub Raw 绝对链接；样式与交互内嵌，无外部字体或脚本依赖。
7. 搜索、章节导航、大小字号、隐藏解读、图表放大与打印；原表另提供带双语表头的可搜索数值版。
8. 内容及桌面、手机浏览器检查已完成；检查截图保留在本地，不提交仓库。

## 素材地址规则

`https://raw.githubusercontent.com/chengqian212/literature-reading/main/code-any-shape/assets/<filename>`

图片与 PDF 均优先使用本仓库 GitHub Raw 绝对链接，网络不可用时图片回退至同目录本地素材。样式、交互内嵌，公式使用原生 MathML。

## 黄色标记与 Bohrium 实时问答

选中英文、中文或解读文字后，浮动工具栏可“黄色标记”或“问 AI”。高亮在当前浏览器自动保存，支持定位、删除和 JSON 导入导出。快捷键 Ctrl+Shift+H 可标记选文；问答输入框用 Enter 发送、Shift+Enter 换行，中文输入法选词时不发送。在线网址、本地文件、本地服务属于不同存储来源，需通过导出导入迁移标记。

问答默认网关为 `https://open.bohrium.com/openapi/model-gateway/v1`，使用 `Authorization: Bearer`。网关对 GitHub 网页的浏览器预检实测返回 403，因此默认采用本地连接服务：

1. 双击本目录中的 `start-reader.cmd`（Windows，需要已有 Python），会在后台启动服务并打开本地阅读页。
2. 或运行 `python code-any-shape/serve.py --open`，打开 `http://127.0.0.1:8765/code-any-shape/`。
3. 在阅读页的“AI 问答 → API 设置”填写 Bohrium AccessKey，点“保存并收起”；首次会自动获取模型，随后将设置折叠为一行，点“修改”可重新展开。也可手动选择模型；地址、鉴权等选项位于默认折叠的“高级设置”。

本地服务仅绑定 `127.0.0.1`，支持流式转发，不存储或记录密钥。启动器重复运行会打开已有服务。使用终端启动时可 Ctrl+C 停止。若端口被其他程序占用，可加 `--port 8766`，本地页会使用当前服务端口。

API Key 默认仅留在页面内存，刷新需重填；只有主动勾选“将 Key 保存在此浏览器”才写入本机浏览器存储，可点“清除 Key”删除。不要把真实 Key 放进源文件或 GitHub。对话记录和高亮保存在浏览器，标记导出不包含 Key。

问答支持选文、自动检索相关段落及图表文字、当前章节三种上下文方式；发送前可展开查看附带的论文内容。支持连续追问、流式 / 非流式、停止生成、错误重试与可点击出处。图像像素不发送给模型，图表问题使用双语图注、数值表和解读作为依据。问题、上下文及最近对话将发送到用户配置的网关，可能消耗该账户 API 额度。

`kimi-k3.2-flash` 使用专用兼容配置：默认 `reasoning_effort=low`、`max_completion_tokens=16384`，其他模型默认 `max_tokens=8192`。预算与推理强度可在高级设置调整。按 [Kimi 官方说明](https://platform.kimi.ai/docs/guide/kimi-k3-2-flash-quickstart)，K3.2 始终开启推理，需分别处理 `reasoning_content` 与正文，并在追问中传回完整助手消息。完整协议消息仅留在当前页面内存，不显示推理内容或写入浏览器存储；刷新后旧对话仍可阅读，Kimi 从新的协议会话开始。

响应解析支持标准及常见包装 JSON、文本内容块、SSE 与误标响应头。输出不足、过滤、工具调用或断流会给出具体原因；“本次响应信息”仅显示模型、结束原因、字段名及计数，不包含 Key 或推理正文。不自动重发付费请求。

`reader-tools.html`、`reader-tools.css`、`reader-tools.js` 在构建时内嵌进 HTML。`serve.py` 仅用 Python 标准库。`verify_reader_tools.py` 用本地模拟 API 验证持久化、模型列表、跨字节 UTF-8 / SSE 流、连续追问、停止、错误、断流、手机排版及转发来源限制；不使用真实 Key、不产生模型费用。对实际 Bohrium 已核对无密钥鉴权响应和 CORS，真实授权问答需用户在页面输入 Key 后使用。

## 重建命令

在仓库根目录执行 `python code-any-shape/build.py` 和 `python code-any-shape/verify.py`。需要 Python 3.10+、PyMuPDF、BeautifulSoup4、Pillow；浏览器检查另需 Playwright 与 Chromium。构建复用已有 `tools/style.css` 和 `tools/reader.js`，不修改其他论文。

英文以同版 arXiv HTML 整理，图表由用户 PDF 高清裁剪。部分 HTML 自动交叉引用将表错标为章节，关键位置已依 PDF 校正并记入清单；文献编号沿用 HTML，与 PDF 少数编号顺序有别。所有实验数字为作者报告，未重训或复现。原文与图表版权归原作者，此阅读辅助材料不改变原作品或数据集的许可。
