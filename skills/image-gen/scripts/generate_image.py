#!/usr/bin/env python3
"""
微信公众号文章配图生成脚本

使用 Google AI Studio (Gemini API) 生成图片。
支持通过本地代理访问 Google API。

使用方法：
    python generate_image.py --prompt "图片描述" --output "output.png" --aspect-ratio "16:9"

参数：
    --prompt: 图片生成 prompt（必需）
    --output: 输出文件路径（必需）
    --aspect-ratio: 宽高比，支持 16:9, 4:3, 1:1, 9:16 等（默认 4:3）
    --model: 模型名称（默认 gemini-3.1-flash-image-preview）
    --proxy: 代理地址（默认 http://127.0.0.1:7890）
    --no-proxy: 禁用代理

配置要求：
    ~/.claude/config.json 中需包含 google_ai_api_key
"""

import argparse
import base64
import json
import os
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("错误：需要安装 requests 库")
    print("请运行：pip install requests")
    sys.exit(1)


# Google AI Studio API 配置
GOOGLE_AI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models"
DEFAULT_MODEL = "gemini-3.1-flash-image-preview"
DEFAULT_PROXY = "http://127.0.0.1:7890"

# 支持的宽高比 -> 分辨率映射
ASPECT_RATIO_SIZES = {
    "1:1": (1024, 1024),
    "16:9": (1536, 864),
    "21:9": (1536, 658),
    "9:16": (864, 1536),
    "4:3": (1344, 1008),
    "3:4": (1008, 1344),
    "3:2": (1344, 896),
    "2:3": (896, 1344),
}

SUPPORTED_ASPECT_RATIOS = list(ASPECT_RATIO_SIZES.keys())


def load_api_key() -> str:
    """从 ~/.claude/config.json 加载 Google AI API Key"""
    config_path = Path.home() / ".claude" / "config.json"

    if not config_path.exists():
        print(f"错误：配置文件不存在：{config_path}")
        print("请创建配置文件并添加 google_ai_api_key")
        print('示例：{"google_ai_api_key": "AIzaSy..."}')
        sys.exit(1)

    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
    except json.JSONDecodeError as e:
        print(f"错误：配置文件 JSON 格式错误：{e}")
        sys.exit(1)

    api_key = config.get("google_ai_api_key")
    if not api_key:
        print("错误：配置文件中未找到 google_ai_api_key")
        sys.exit(1)

    return api_key


def generate_image(prompt: str, aspect_ratio: str, api_key: str, model: str, proxy: str | None) -> bytes:
    """
    调用 Google AI Studio API 生成图片

    Args:
        prompt: 图片生成 prompt
        aspect_ratio: 宽高比
        api_key: Google AI API Key
        model: 模型名称
        proxy: 代理地址，None 表示不使用代理

    Returns:
        图片的二进制数据
    """
    url = f"{GOOGLE_AI_API_URL}/{model}:generateContent?key={api_key}"

    headers = {
        "Content-Type": "application/json",
    }

    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseModalities": ["TEXT", "IMAGE"],
        },
    }

    print(f"正在生成图片...")
    print(f"模型：{model}")
    print(f"宽高比：{aspect_ratio}")
    print(f"代理：{proxy or '无'}")
    print(f"Prompt：{prompt[:100]}..." if len(prompt) > 100 else f"Prompt：{prompt}")

    session = requests.Session()
    if proxy:
        session.proxies = {"http": proxy, "https": proxy}

    try:
        response = session.post(
            url,
            headers=headers,
            json=payload,
            timeout=300,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout:
        print("错误：API 请求超时，请重试")
        sys.exit(1)
    except requests.exceptions.RequestException as e:
        print(f"错误：API 请求失败：{e}")
        if hasattr(e, "response") and e.response is not None:
            try:
                err_data = e.response.json()
                print(f"错误详情：{json.dumps(err_data, indent=2, ensure_ascii=False)[:1000]}")
            except Exception:
                print(f"响应内容：{e.response.text[:500]}")
        sys.exit(1)

    result = response.json()

    # 检查是否有错误
    if "error" in result:
        print(f"错误：API 返回错误：{json.dumps(result['error'], indent=2, ensure_ascii=False)}")
        sys.exit(1)

    # 提取图片数据
    try:
        candidates = result.get("candidates", [])
        if not candidates:
            print("错误：API 响应中没有 candidates")
            print(f"完整响应：{json.dumps(result, indent=2, ensure_ascii=False)[:2000]}")
            sys.exit(1)

        parts = candidates[0].get("content", {}).get("parts", [])
        for part in parts:
            if "inlineData" in part:
                mime_type = part["inlineData"].get("mimeType", "image/png")
                b64_data = part["inlineData"]["data"]
                image_data = base64.b64decode(b64_data)
                print(f"图片类型：{mime_type}")
                return image_data
            elif "text" in part:
                print(f"模型文本回复：{part['text'][:200]}")

        print("错误：API 响应中没有找到图片数据")
        print(f"响应 parts：{json.dumps(parts, indent=2, ensure_ascii=False)[:1000]}")
        sys.exit(1)

    except (KeyError, IndexError) as e:
        print(f"错误：解析 API 响应失败：{e}")
        print(f"响应内容：{json.dumps(result, indent=2, ensure_ascii=False)[:1000]}")
        sys.exit(1)


def save_image(image_data: bytes, output_path: str) -> None:
    """保存图片到文件"""
    output = Path(output_path)

    # 创建目录（如果不存在）
    output.parent.mkdir(parents=True, exist_ok=True)

    with open(output, "wb") as f:
        f.write(image_data)

    print(f"图片已保存：{output}")
    print(f"文件大小：{len(image_data) / 1024:.1f} KB")


def main():
    parser = argparse.ArgumentParser(
        description="使用 Google AI Studio (Gemini) 生成微信公众号配图"
    )
    parser.add_argument(
        "--prompt",
        required=True,
        help="图片生成 prompt",
    )
    parser.add_argument(
        "--output",
        required=True,
        help="输出文件路径",
    )
    parser.add_argument(
        "--aspect-ratio",
        default="4:3",
        choices=SUPPORTED_ASPECT_RATIOS,
        help="宽高比（默认 4:3）",
    )
    parser.add_argument(
        "--model",
        default=DEFAULT_MODEL,
        help=f"模型名称（默认 {DEFAULT_MODEL}）",
    )
    parser.add_argument(
        "--proxy",
        default=DEFAULT_PROXY,
        help=f"代理地址（默认 {DEFAULT_PROXY}）",
    )
    parser.add_argument(
        "--no-proxy",
        action="store_true",
        help="禁用代理",
    )

    args = parser.parse_args()

    proxy = None if args.no_proxy else args.proxy

    # 加载 API Key
    api_key = load_api_key()

    # 生成图片
    image_data = generate_image(args.prompt, args.aspect_ratio, api_key, args.model, proxy)

    # 保存图片
    save_image(image_data, args.output)

    print("完成！")


if __name__ == "__main__":
    main()
