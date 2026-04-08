---
name: gemini-image-gen
description: |
  使用 Google Gemini API (Nano Banana / Nano Banana Pro) 生成图片。
  支持文生图，可选模型：Flash(Nano Banana)、Flash 2(Nano Banana 2)、Pro(Nano Banana Pro)。
  需要配置 GEMINI_API_KEY 环境变量。
  Keywords: 生图, AI绘画, Gemini, Nano Banana, image generation, generate image, 画图.
---

# Gemini Image Generation Skill 🎨🍌

通过 Google Gemini API 调用 Nano Banana 系列模型生成图片。

## 模型选择

| 别名 | 模型 ID | 说明 | 速度 | 质量 |
|------|---------|------|------|------|
| `flash` / `nano-banana` | `gemini-2.0-flash-exp` | 初代 Nano Banana | ⚡⚡⚡ | ★★★ |
| `nano-banana-2` / `flash-2` | `gemini-2.5-flash-preview-04-17` | Nano Banana 2（升级版） | ⚡⚡ | ★★★★ |
| `pro` / `nano-banana-pro` | `gemini-3-pro-image-preview` | Nano Banana Pro（最高质量） | ⚡ | ★★★★★ |

**推荐默认**: `nano-banana-2` — 速度与质量的最佳平衡。

## 前置要求

1. **API Key**: 从 [Google AI Studio](https://aistudio.google.com/) 获取免费的 Gemini API Key
2. **网络**: 需要能访问 Google API（国内可能需要代理）
3. **Python**: ≥ 3.9（脚本自动安装 `google-genai` SDK）

### 配置 API Key

```powershell
# PowerShell（永久生效）
[Environment]::SetEnvironmentVariable("GEMINI_API_KEY", "你的API Key", "User")

# 或临时设置
$env:GEMINI_API_KEY = "你的API Key"
```

## 使用方式

### 基本用法

```bash
python "<SKILL_DIR>/scripts/generate.py" "一只可爱的小猫咪坐在窗台上，阳光洒进来"
```

### 指定模型

```bash
# 使用 Pro 模型（最高质量）
python "<SKILL_DIR>/scripts/generate.py" "赛博朋克风格的城市夜景" --model pro

# 使用 Flash 模型（最快速度）
python "<SKILL_DIR>/scripts/generate.py" "水彩画风格的花园" --model flash
```

### 指定输出路径和尺寸

```bash
# 宽屏 16:9
python "<SKILL_DIR>/scripts/generate.py" "科幻场景" -o "D:\output\scene.png" --size 16:9

# 正方形 1024x1024
python "<SKILL_DIR>/scripts/generate.py" "动漫角色" -o "character.png" --size 1024x1024

# 竖屏 9:16（适合手机壁纸）
python "<SKILL_DIR>/scripts/generate.py" "日落海滩" --size 9:16
```

### JSON 输出（便于程序解析）

```bash
python "<SKILL_DIR>/scripts/generate.py" "山水画" --json
```

返回示例：
```json
{
  "success": true,
  "model": "gemini-2.5-flash-preview-04-17",
  "prompt": "山水画",
  "output": "D:\\output\\gemini_xxx.png",
  "size_bytes": 1234567,
  "text": ""
}
```

## 支持的尺寸

### 像素尺寸
`256x256`, `512x512`, `768x768`, `1024x1024`, `1536x1536`, `2048x2048`

### 宽高比
`1:1`, `16:9`, `9:16`, `4:3`, `3:4`, `3:2`, `2:3`

## 完整参数列表

```
usage: generate.py [-h] prompt [--model MODEL] [--output OUTPUT] 
                   [--size SIZE] [--api-key KEY] [--json] [--timeout SECS]

positional arguments:
  prompt                文本提示词

optional arguments:
  -m, --model           模型别名: flash, nano-banana-2, pro (默认: nano-banana-2)
  -o, --output          输出文件路径 (默认: 自动生成)
  -s, --size            尺寸 WxH 或比例 如 16:9 (默认: 1024x1024)
  --api-key             API Key (或用 GEMINI_API_KEY 环境变量)
  --json                以 JSON 格式输出结果
  --timeout             超时秒数 (默认: 120)
```

## 免费账号 vs 付费账号的区别

### 免费账号（Free Tier）
- ✅ 可以使用所有 Nano Banana 系列模型
- ✅ **每分钟 15 次**请求（RPM）
- ✅ **每天 1500 次**请求（RPD）
- ✅ 图片输出有 SynthID 水印
- ❌ 在高负载时段可能被限流
- ❌ 输出图片分辨率可能有上限

### 付费账号（Pay-as-you-go / Gemini Advanced）
- ✅ **每分钟 1000 次**请求（RPM）
- ✅ **每天 15000 次**请求（RPD）
- ✅ 无 SynthID 水印（可关闭）
- ✅ 优先级队列，高峰期不排队
- ✅ 支持最高 4K 分辨率输出
- 💰 按 token 计费（图像输入/输出 token 有对应价格）

### 生成一张照片的核心流程差异

| 环节 | 免费账号 | 付费账号 |
|------|---------|---------|
| 请求速率 | 15 RPM / 1500 RPD | 1000 RPM / 15000 RPD |
| 排队等待 | 高峰期可能排队 | 优先通道，几乎无等待 |
| 图片分辨率 | 可能有上限 | 最高 4K |
| 水印 | 始终嵌入 SynthID | 可配置关闭 |
| 数据用途 | 数据可能用于模型改进 | 数据不用于训练 |
| 输出格式 | image/png | image/png, 支持更多格式 |

> **简单来说**: 免费账号完全够日常使用（每天 1500 张），付费账号适合批量生产、商用或需要高分辨率的场景。

## 错误处理

| 错误 | 原因 | 解决方案 |
|------|------|---------|
| `Rate limited / quota exceeded` | 超出免费配额 | 等待后重试，或升级付费 |
| `API key issue` | Key 无效或过期 | 重新生成 API Key |
| `Connection error` | 网络不通 | 检查代理/VPN 设置 |
| `No image data in response` | 模型返回文本而非图片 | 调整 prompt，确保是图像生成请求 |

## 代理设置

国内用户如需代理访问 Google API：

```powershell
# PowerShell
$env:https_proxy = "http://127.0.0.1:7890"
$env:http_proxy = "http://127.0.0.1:7890"

# CMD
set https_proxy=http://127.0.0.1:7890
set http_proxy=http://127.0.0.1:7890
```

## License

MIT
