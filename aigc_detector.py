#!/usr/bin/env python3
"""
AI图片检测工具
用于检测图片是否为AI生成/合成
后端接口：basicai.shuanzhineng.com
"""

import requests
import json
import os
from typing import Optional, Dict, Union

BASE_URL = "http://basicai.shuanzhineng.com"

# AI检测结果类型说明
AIGC_TYPES = {
    "ps": "P图/后期处理",
    "gan": "GAN网络生成图片",
    "real": "真实未经模型生成图片",
    "stablediffusion": "Stable Diffusion生成",
    "wenxinyige": "文心一格生成",
    "midjourney": "Midjourney生成",
    "others": "其他AIGC模型",
    "Dlle3": "DALL-E 3模型",
    "facefusion": "人脸融合模型",
    "deepfake": "DeepFake换脸模型",
    "facefusion_political": "特定版人脸融合模型",
    "Runway_genx": "Runway生成"
}


def detect_aigc_by_url(img_url: str, timeout: int = 60) -> Optional[Dict]:
    """
    通过URL检测图片是否为AI生成
    
    Args:
        img_url: 图片URL
        timeout: 请求超时时间(秒)
    
    Returns:
        检测结果字典，失败返回None
    """
    uri = "/aigc/url/generative_ai_pic"
    request_url = f"{BASE_URL}{uri}"
    
    data = {"img_url": img_url}
    
    try:
        response = requests.post(request_url, json=data, timeout=timeout)
        response.raise_for_status()
        result = response.json()
        return result
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析失败: {e}")
        return None


def check_file_size(img_path: str, max_size_mb: float = 4.0) -> tuple[bool, str]:
    """
    检查文件大小
    
    Args:
        img_path: 图片路径
        max_size_mb: 最大允许大小(MB)，默认4MB
    
    Returns:
        (是否通过检查, 提示信息)
    """
    if not os.path.exists(img_path):
        return False, f"❌ 文件不存在: {img_path}"
    
    file_size = os.path.getsize(img_path)
    file_size_mb = file_size / (1024 * 1024)
    
    if file_size_mb >= max_size_mb:
        return False, f"⚠️ 文件太大！当前大小: {file_size_mb:.2f}MB，最大允许: {max_size_mb}MB"
    
    return True, f"✅ 文件大小检查通过: {file_size_mb:.2f}MB"


def detect_aigc_by_file(img_path: str, timeout: int = 60, max_size_mb: float = 4.0) -> Optional[Dict]:
    """
    通过本地文件检测图片是否为AI生成
    
    Args:
        img_path: 本地图片路径
        timeout: 请求超时时间(秒)
        max_size_mb: 最大允许文件大小(MB)，默认4MB
    
    Returns:
        检测结果字典，失败返回None
    """
    uri = "/aigc/generative_ai_pic"
    request_url = f"{BASE_URL}{uri}"
    
    # 检查文件大小
    size_ok, size_msg = check_file_size(img_path, max_size_mb)
    print(size_msg)
    
    if not size_ok:
        return None
    
    if not os.path.exists(img_path):
        print(f"❌ 文件不存在: {img_path}")
        return None
    
    try:
        with open(img_path, "rb") as f:
            files = {"file": (os.path.basename(img_path), f, "image/png")}
            response = requests.post(request_url, files=files, timeout=timeout)
            response.raise_for_status()
            result = response.json()
            return result
    except requests.exceptions.RequestException as e:
        print(f"❌ 请求失败: {e}")
        return None
    except json.JSONDecodeError as e:
        print(f"❌ JSON解析失败: {e}")
        return None


def format_detection_result(result: Dict) -> str:
    """
    格式化检测结果为可读文本
    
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
    
    # 获取详细结果列表
    details = result.get("details", {})
    result_list = details.get("result", [])
    
    if not result_list:
        return "❌ 未获取到详细检测结果"
    
    # 解析各类型的置信度
    scores = {}
    for item in result_list:
        for key, value in item.items():
            scores[key] = value
    
    # 找出最高置信度的类型
    max_type = max(scores, key=scores.get)
    max_score = scores[max_type]
    
    # 判断结果类型
    result_type = AIGC_TYPES.get(max_type, f"未知类型({max_type})")
    
    # 构建输出
    output = []
    output.append("=" * 50)
    output.append("🖼️ AI图片检测结果")
    output.append("=" * 50)
    
    # 显示主要结果
    if max_type == "real":
        output.append(f"✅ 最可能结果: {result_type}")
        output.append(f"📊 置信度: {max_score * 100:.2f}%")
        if max_score > 0.7:
            output.append("💡 结论: 该图片看起来是真实的，未经AI生成")
        else:
            output.append("⚠️ 结论: 真实性存疑，可能存在处理痕迹")
    else:
        output.append(f"⚠️ 最可能结果: {result_type}")
        output.append(f"📊 置信度: {max_score * 100:.2f}%")
        output.append("💡 结论: 该图片可能是AI生成或经过处理")
    
    # 显示所有类型的置信度（TOP 5）
    output.append("-" * 50)
    output.append("📊 各类型置信度排名:")
    sorted_scores = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:5]
    for i, (type_code, score) in enumerate(sorted_scores, 1):
        type_name = AIGC_TYPES.get(type_code, type_code)
        bar = "█" * int(score * 20) + "░" * (20 - int(score * 20))
        output.append(f"  {i}. {type_name:20s} | {bar} {score*100:5.1f}%")
    
    return "\n".join(output)


def detect_image(image_source: Union[str, bytes], is_url: bool = False) -> str:
    """
    通用图片检测接口
    
    Args:
        image_source: 图片URL或本地路径
        is_url: 是否为URL
    
    Returns:
        格式化后的检测结果
    """
    if is_url:
        result = detect_aigc_by_url(image_source)
    else:
        result = detect_aigc_by_file(image_source)
    
    return format_detection_result(result)


# 便捷函数，供直接调用
def check_image_url(url: str) -> str:
    """检测URL图片"""
    return detect_image(url, is_url=True)


def check_image_file(path: str, max_size_mb: float = 4.0) -> str:
    """检测本地图片文件"""
    # 先检查文件大小
    size_ok, size_msg = check_file_size(path, max_size_mb)
    if not size_ok:
        return f"{'=' * 50}\n🖼️ AI图片检测结果\n{'=' * 50}\n{size_msg}\n{'=' * 50}"
    return detect_image(path, is_url=False)


if __name__ == '__main__':
    # 测试示例
    print("=" * 60)
    print("AI图片检测工具 - 测试")
    print("=" * 60)
    
    # 测试URL检测
    test_url = "http://basicai.shuanzhineng.com/images/aigc/classification/aigc04.jpg"
    print(f"\n🧪 测试URL检测: {test_url}")
    result = check_image_url(test_url)
    print(result)
    
    print("\n" + "=" * 60)
    print("使用说明:")
    print("=" * 60)
    print("1. 检测URL图片: check_image_url('图片URL')")
    print("2. 检测本地图片: check_image_file('/path/to/image.png')")
    print("3. 或直接调用: detect_image(source, is_url=True/False)")
