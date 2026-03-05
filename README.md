# AIGC Detector

🤖 **AI生成内容检测工具**

用于检测图片和视频是否为 AI 生成/合成/伪造的 Python 工具集。

## ✨ 功能特性

### 🖼️ 图片检测 (`aigc_detector.py`)
- 检测图片是否为 AI 生成
- 支持 URL 和本地文件
- 识别多种 AI 生成工具（Stable Diffusion、Midjourney、DALL-E 等）
- 文件大小检查（默认 4MB 限制）

### 🎬 视频检测 (`aigc_video_detector.py`)
- 检测视频是否为 AI 生成/DeepFake
- 支持多种视频格式
- 文件大小检查（默认 30MB 限制）
- 识别 Sora、Runway、DeepFake 等

## 🚀 快速开始

### 安装依赖
```bash
pip install requests
```

### 图片检测
```python
from aigc_detector import check_image_url, check_image_file

# 检测 URL 图片
result = check_image_url("https://example.com/image.jpg")
print(result)

# 检测本地图片
result = check_image_file("/path/to/image.png")
print(result)
```

### 视频检测
```python
from aigc_video_detector import check_video

# 检测视频（自动检查 30MB 限制）
result = check_video("/path/to/video.mp4")
print(result)

# 自定义大小限制
result = check_video("video.mp4", max_size_mb=50.0)
```

## 📊 检测结果类型

| 类型 | 说明 |
|:---|:---|
| `real` | 真实未经模型生成 |
| `ps` | P图/后期处理 |
| `gan` | GAN 网络生成 |
| `stablediffusion` | Stable Diffusion |
| `midjourney` | Midjourney |
| `wenxinyige` | 文心一格 |
| `Dlle3` | DALL-E 3 |
| `deepfake` | DeepFake 换脸 |
| `facefusion` | 人脸融合 |
| `sora` | OpenAI Sora |
| `runway` | Runway Gen |

## 📋 输出示例

### 图片检测结果
```
==================================================
🖼️ AI图片检测结果
==================================================
⚠️ 最可能结果: Midjourney生成
📊 置信度: 88.60%
💡 结论: 该图片可能是AI生成
--------------------------------------------------
📊 各类型置信度排名:
  1. Midjourney生成         | 88.6%
  2. 真实未经模型生成图片   | 14.2%
  3. GAN网络生成图片        | 2.3%
```

### 视频检测结果
```
==================================================
🎬 AI视频检测结果
==================================================
⚠️ 最可能结果: DeepFake换脸模型
📊 置信度: 85.40%
🚨 警告: 检测到人脸合成痕迹！
--------------------------------------------------
📊 各类型置信度排名:
  1. DeepFake换脸模型  | 85.4%
  2. 人脸融合模型      | 72.1%
  3. 真实视频          | 18.5%
```

## 🔧 高级用法

### 自定义检测接口
```python
from aigc_detector import detect_image

# 使用自定义后端
result = detect_image("image.jpg", is_url=False, base_url="http://your-api.com")
```

### 批量检测
```python
from aigc_detector import check_image_file
import os

image_dir = "./images"
for filename in os.listdir(image_dir):
    if filename.endswith((".jpg", ".png")):
        result = check_image_file(os.path.join(image_dir, filename))
        print(f"{filename}: {result}")
```

## ⚠️ 注意事项

- 检测服务需要网络连接
- 大文件会自动拦截（可配置）
- 检测结果仅供参考，非绝对准确
- 请合法合规使用，尊重隐私

## 📄 许可证

MIT License - 详见 [LICENSE](LICENSE) 文件

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
