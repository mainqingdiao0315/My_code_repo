# Music to MIDI for Apple Silicon

本项目是仅面向 Apple Silicon Mac 的本地 AI 音频转 MIDI 工具，基于
[mason369/music-to-midi](https://github.com/mason369/music-to-midi) 继续开发。

主模型推理只使用 PyTorch Apple Metal（MPS）。项目不包含 Windows、Linux、
NVIDIA/AMD GPU、容器或云端运行入口，也不会把主模型静默回退到 CPU。

## 功能

- 多乐器转写：YourMT3+、MuScriptor Large / Medium / Small。
- 钢琴转写：TransKun、TransKun V2 Aug、Aria-AMT、ByteDance Piano Pedal。
- 音频分离：Leap XE + PolarFormer 人声/伴奏分离、BS-RoFormer SW 六声部分离。
- 桌面 GUI，以及仅供本机使用的 Web/API 界面。
- MIDI 量化、速度编辑、SoundFont 试听和逐轨导出。

## 系统要求

- Apple Silicon（arm64）Mac。
- macOS 13 或更高版本。
- Python 3.11 或 3.12。
- Homebrew 提供的 FFmpeg 与 FluidSynth。
- 足够的磁盘空间存放模型文件。

说明：PolarFormer 使用 ONNX Runtime。macOS 官方 ONNX Runtime 没有 MPS
Execution Provider，因此这一辅助模型在 CPU Provider 上运行；FFmpeg、FluidSynth
和 CoreML/ONNX 辅助工作同样可能使用 CPU。这些都不是可选的主模型 CPU 后端。

## 安装

```bash
brew install python@3.12 ffmpeg fluidsynth
./install_macos.sh
```

安装器会创建仓库内隔离的 `.venv-macos`，安装固定版本的 MPS PyTorch 和运行依赖。
它不会自动下载或删除模型权重。

按需准备模型：

```bash
.venv-macos/bin/python download_sota_models.py
```

也可以单独运行对应的 `download_*_model.py`。受访问许可限制的模型仍需先在上游
完成授权。

## 启动

桌面端：

```bash
./run_macos.sh
```

本机 Web/API：

```bash
./run_macos.sh --web
```

运行时自检：

```bash
./run_macos.sh --self-test-no-load
./run_macos.sh --self-test-gui-runtime
```

启动器会验证 macOS、arm64、固定虚拟环境、模型源码身份和真实 MPS 张量执行。
MPS 不可用时会停止运行。

## 目录

```text
src/                 应用、转写、分离与本机 Web/API
YourMT3/             精简后的 YourMT3 推理源码
web/                 本机 Web 前端
models/              本地模型缓存（不纳入 Git）
install_macos.sh     Apple Silicon 环境安装器
run_macos.sh         唯一受支持的启动器
```

第三方源码、模型和运行库的许可与固定版本见
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。
