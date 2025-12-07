# Project-to-Context 🚀

**Project-to-Context** 是一个轻量级、零依赖的 Python 工具，专为 LLM（大语言模型，如 ChatGPT、Claude、Kimi）交互而设计。

它可以快速将整个工程目录的代码文件合并为一个 Markdown 格式的上下文文件 (`context.md`)。AI 读取该文件后，能够精准理解你的项目结构和代码逻辑，从而提供更优质的回答。

![License](https://img.shields.io/badge/license-GPLv3-red.svg)
![Python](https://img.shields.io/badge/python-3.6+-blue.svg)

## ✨ 核心特性

- **零依赖 (Zero-dependency)**：仅使用 Python 标准库 (`os`, `tkinter`, `sys` 等)，无需 `pip install` 任何第三方包。
- **双模式交互**：
  - 🤖 **全自动模式 (Full Mode)**：基于预设规则，一键打包整个项目。
  - 🖥️ **精细模式 (Detail Mode)**：提供 **GUI 图形界面**，支持复选框选择文件。
- **智能三态选择 (Tri-state Logic)**：
  - 文件夹支持 **全选 [x]** / **全不选 [ ]** / **半选 [-]**。
  - 父子节点状态双向联动，操作符合主流 IDE 直觉。
- **智能过滤**：
  - 自动识别并忽略二进制文件（如图片、视频、PDF），仅保留路径信息，防止乱码撑爆 Token。
  - 内置常见忽略规则（`.git`, `node_modules`, `__pycache__` 等）。
- **生成目录树**：在 `context.md` 头部自动生成清晰的项目文件树状图。

## 📦 安装与运行

确保你的电脑上安装了 Python 3.6 或更高版本。

1. **下载脚本**
   将 `project_to_context.py` 下载到你的项目根目录下。

2. **运行工具**
   在终端（Terminal/CMD）中运行：
   ```bash
   python project_to_context.py