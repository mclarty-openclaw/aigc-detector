#!/usr/bin/env python3
"""
AI视频检测工具
用于检测视频是否为AI生成/合成/伪造
后端接口：basicai.shuanzhineng.com
"""

import requests
import json
import os
from typing import Optional, Dict, Union

BASE_URL = "http://basicai.shuanzhineng.com"
MAX_VIDEO_SIZE_MB = 30.0  # 视频文件大小限制

# AI检测结果类型说明
AIGC_VIDEO_TYPES = {
    "ps": "P图/后期处理",
    "gan": "GAN网络生成视频",
    "real": "真实未经模型生成视频",
    "stablediffusion": "Stable Diffusion生成",
    "wenxinyige": "文心一格生成",
    "midjourney": "Midjourney生成",
    "others": "其他AIGC模型",
    "Dlle3": "DALL-E 3模型",
    "facefusion": "人脸融合模型",
    "deepfake": "DeepFake换脸模型",
    "facefusion_political": "特定版人脸融合模型",
    "Runway_genx": "Runway生成",
    "sora": "Sora生成",
    "heygen": "HeyGen生成",
    "d_id": "D-ID生成",
}


def check_video_file_size(video_path: str, max_size_mb: float = MAX_VIDEO_SIZE_MB) -> tuple[bool, str]:
    """
    检查视频文件大小
    
    Args:
        video_path: 视频文件路径
        max_size_mb: 最大允许大小(MB)，默认30MB
    
    Returns:
        (是否通过检查, 提示信息)
    """
    if not os.path.exists(video_path):
        return False, f"❌ 文件不存在: {video_path}"
    
    file_size = os.path.getsize(video_path)
    file_size_mb = file_size / (1024 * 1024)
    
    if file_size_mb >= max_size_mb:
        return False, f"⚠️ 视频文件太大！当前大小: {file_size_mb:.2f}MB，最大允许: {max_size_mb}MB\n💡 建议：压缩视频或截取片段后再检测"
    
    return True, f"✅ 视频文件大小检查通过: {file_size_mb:.2f}MB"


def detect_aigc_video(video_path: str, timeout: int = 120, max_size_mb: float = MAX_VIDEO_SIZE_MB) -> Optional[Dict]:
    """
    检测视频是否为AI生成
    
    Args:
        video_path: 本地视频文件路径
        timeout: 请求超时时间(秒)，视频检测需要更长时间
        max_size_mb: 最大允许文件大小(MB)，默认30MB
    
    Returns:
        检测结果字典，失败返回None
    """
    uri = "/aigc/generative_ai_video"
    request_url = f"{BASE_URL}{uri}"
    
    # 检查文件大小
    size_ok, size_msg = check_video_file_size(video_path, max_size_mb)
    print(size_msg)
    
    if not size_ok:
        return None
    
    if not os.path.exists(video_path):
        print(f"❌ 文件不存在: {video_path}")
        return None
    
    # 获取文件MIME类型
    file_ext = os.path.splitext(video_path)[1].lower()
    mime_type = "video/mp4"  # 默认
    if file_ext == ".mp4":
        mime_type = "video/mp4"
    elif file_ext == ".avi":
        mime_type = "video/avi"
    elif file_ext == ".mov":
        mime_type = "video/quicktime"
    elif file_ext == ".mkv":
        mime_type = "video/x-matroska"
    elif file_ext == ".webm":
        mime_type = "video/webm"
    
    try:
        print(f"📤 正在上传视频进行检测，请稍候...")
        with open(video_path, "rb") as f:
            files = {"file": (os.path.basename(video_path), f, mime_type)}
            response = requests.post(request_url, files=files, timeout=timeout)
            response.raise_for_status()
            result = response.json()
            return result
    except requests.exceptions.Timeout:
        print(f"❌ 请求超时，视频检测可能需要更长时间")
        return None
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析失败: {e}")
        return None


def format_video_detection_result(result: Dict) -> str:
    """
    格式化视频检测结果为可读文本
    
    Args:
        result: API返回的检测结果
    
    Returns:
        格式化后的字符串
    """
    if not result:
        return "❌ 检测失败，无结果返回"
    
    # 检查是否有错误
    if "error" in result:
        return f"❌ 检测出错: {result.get('error', '未知错误')}"
    
    # 获取详细结果
    code = result.get("code", "unknown")
    msg = result.get("msg", "")
    details = result.get("details", {})
    result_list = details.get("result", [])
    
    # 解析各类型的置信度
    scores = {}
    if result_list:
        for item in result_list:
            for key, value in item.items():
                scores[key] = value
    
    if not scores:
        return f"❌ 未获取到详细检测结果\n原始响应: {json.dumps(result, ensure_ascii=False, indent=2)}"
    
    # 找出最高置信度的类型
    max_type = max(scores, key=scores.get)
    max_score = scores[max_type]
    
    # 判断结果类型
    result_type = AIGC_VIDEO_TYPES.get(max_type, f"未知类型({max_type})")
    
    # 构建输出
    output = []
    output.append("=" * 60)
    output.append("🎬 AI视频检测结果")
    output.append("=" * 60)
    
    # 显示主要结果
    if max_type == "real":
        output.append(f"✅ 最可能结果: {result_type}")
        output.append(f"📊 置信度: {max_score * 100:.2f}%")
        if max_score > 0.7:
            output.append("💡 结论: 该视频看起来是真实的，未经AI生成")
        else:
            output.append("⚠️ 结论: 真实性存疑，可能存在处理痕迹")
    else:
        output.append(f"⚠️ 最可能结果: {result_type}")
        output.append(f"📊 置信度: {max_score * 100:.2f}%")
        output.append("💡 结论: 该视频可能是AI生成或经过深度伪造处理")
        
        # DeepFake特殊警告
        if max_type in ["deepfake", "facefusion", "facefusion_political"]:
            output.append("🚨 警告: 检测到人脸合成/换脸痕迹！")
    
    # 显示所有类型的置信度（TOP 5）
    output.append("-" * 60)
    output.append("📊 各类型置信度排名:")
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:5]
    for i, (type_code, score) in enumerate(sorted_scores, 1):
        type_name = AIGC_VIDEO_TYPES.get(type_code, type_code)
        bar = "█" * int(score * 20) + "░" * (20 - int(score * 20))
        output.append(f"  {i}. {type_name:20s} | {bar} {score*100:5.1f}%")
    
    # 添加原始数据（可选，用于调试）
    if "filename" in details:
        output.append("-" * 60)
        output.append(f"📁 文件名: {details['filename']}")
    
    return "\n".join(output)


def detect_video(video_path: str, max_size_mb: float = MAX_VIDEO_SIZE_MB) -> str:
    """
    通用视频检测接口
    
    Args:
        video_path: 本地视频文件路径
        max_size_mb: 最大允许文件大小(MB)，默认30MB
    
    Returns:
        格式化后的检测结果
    """
    # 先检查文件大小
    size_ok, size_msg = check_video_file_size(video_path, max_size_mb)
    if not size_ok:
        return f"{'=' * 60}\n🎬 AI视频检测结果\n{'=' * 60}\n{size_msg}\n{'=' * 60}"
    
    result = detect_aigc_video(video_path, max_size_mb=max_size_mb)
    return format_video_detection_result(result)


# 便捷函数
def check_video(video_path: str, max_size_mb: float = MAX_VIDEO_SIZE_MB) -> str:
    """检测视频文件（带大小限制）"""
    return detect_video(video_path, max_size_mb)


if __name__ == '__main__':
    # 测试示例
    print("=" * 60)
    print("AI视频检测工具 - 测试")
    print("=" * 60)
    
    # 测试文件大小检查
    print("\n🧪 测试文件大小检查:")
    test_path = "/Users/lizhiyong/Downloads/aigc_test.mp4"
    if os.path.exists(test_path):
        result = check_video(test_path)
        print(result)
    else:
        print(f"测试文件不存在: {test_path}")
    
    print("\n" + "=" * 60)
    print("使用说明:")
    print("=" * 60)
    print("1. 检测视频文件: check_video('/path/to/video.mp4')")
    print("2. 自定义大小限制: check_video('video.mp4', max_size_mb=50.0)")
    print(f"3. 默认大小限制: {MAX_VIDEO_SIZE_MB}MB")
