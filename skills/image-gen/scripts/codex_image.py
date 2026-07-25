#!/usr/bin/env python3
"""
调用 codex CLI 内置的 image_gen 工具生成图片（本技能的首选渠道）。

与 generate_image.py（Gemini 渠道）保持相同的命令行参数，可直接互换：
    python3 codex_image.py --prompt "图片描述" --output "out.png" --aspect-ratio "16:9"

原理：
    codex 的内置工具 `image_gen` 只接受一个 `prompt` 参数，不支持 size /
    aspect_ratio / seed 等选项，也不会自己落盘。本脚本通过 `codex exec`
    非交互模式驱动它生成图片，并让 codex 把结果复制到 --output 指定的路径，
    最后校验文件确实存在且是合法图片。

    宽高比只能写进提示词里"建议"，模型不保证严格遵守。脚本会读出实际
    尺寸，偏差超过阈值时给出警告（不会自动裁剪，以免破坏画面内容）。

退出码：
    0  生成成功，图片已保存到 --output
    1  生成失败（codex 不可用 / 模型不可用 / 未产出图片）
       调用方应据此回退到 generate_image.py（Gemini 渠道）
"""

import argparse
import os
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

# 模型尝试顺序：先用 ~/.codex/config.toml 里的默认模型（None 表示不传 -m），
# 失败再依次退到这些显式候选。
# 这样既跟着用户配置走，又能扛住"配置的模型超出本地 codex 版本支持范围"的情况
# —— 例如 codex 0.142 配 gpt-5.6-sol 会返回 400 requires a newer version of Codex。
FALLBACK_MODELS = [None, "gpt-5.5", "gpt-5.4"]

# 表示"模型本身不可用"的错误特征，命中则换下一个模型重试
MODEL_ERROR_MARKERS = [
    "requires a newer version of Codex",
    "model_not_found",
    "does not exist or you do not have access",
    "unsupported_model",
]

# 宽高比 -> (宽, 高) 参考像素，仅用于写进提示词和事后校验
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

ASPECT_RATIO_CN = {
    "1:1": "正方形构图",
    "16:9": "宽屏横构图",
    "21:9": "超宽横幅构图",
    "9:16": "竖屏构图",
    "4:3": "横构图",
    "3:4": "竖构图",
    "3:2": "横构图",
    "2:3": "竖构图",
}


def read_image_size(path: Path):
    """读 PNG / JPEG / WebP 文件头，返回 (格式, 宽, 高)；无法识别返回 (None, 0, 0)"""
    with open(path, "rb") as f:
        head = f.read(32)

    if head[:8] == b"\x89PNG\r\n\x1a\n" and head[12:16] == b"IHDR":
        w, h = struct.unpack(">II", head[16:24])
        return "PNG", w, h

    if head[:2] == b"\xff\xd8":
        with open(path, "rb") as f:
            f.read(2)
            while True:
                marker = f.read(2)
                if len(marker) < 2 or marker[0] != 0xFF:
                    break
                if 0xC0 <= marker[1] <= 0xCF and marker[1] not in (0xC4, 0xC8, 0xCC):
                    f.read(3)
                    h, w = struct.unpack(">HH", f.read(4))
                    return "JPEG", w, h
                (seg_len,) = struct.unpack(">H", f.read(2))
                f.seek(seg_len - 2, os.SEEK_CUR)
        return "JPEG", 0, 0

    if head[:4] == b"RIFF" and head[8:12] == b"WEBP":
        return "WebP", 0, 0

    return None, 0, 0


def build_prompt(user_prompt: str, aspect_ratio: str, output: Path) -> str:
    """把画面描述、比例要求和落盘指令拼成给 codex 的一段任务指令"""
    ref_w, ref_h = ASPECT_RATIO_SIZES[aspect_ratio]
    ratio_cn = ASPECT_RATIO_CN[aspect_ratio]

    return f"""用你内置的 image_gen 工具生成一张图片。

画面描述：
{user_prompt}

画面比例：{aspect_ratio}（{ratio_cn}，参考尺寸约 {ref_w}x{ref_h} 像素）。请在构图时严格按这个比例来。

生成完成后，把图片文件复制到这个绝对路径（覆盖已有文件）：
{output}

要求：
- 只生成一张图，不要生成多个版本
- 不要向我提问，不要等待确认，直接完成
- 不要修改除目标文件以外的任何文件
- 完成后只回复一行：图片的绝对路径
"""


def run_codex(instruction: str, model: str, output: Path, timeout: int, verbose: bool):
    """跑一次 codex exec，返回 (是否成功, 合并后的输出文本)"""
    # 用一个空临时目录当工作区，避免 codex 读到调用方项目里的 AGENTS.md / 代码；
    # 目标目录通过 --add-dir 单独授予写权限。
    with tempfile.TemporaryDirectory(prefix="codex-imagegen-") as workdir:
        cmd = ["codex", "exec"]
        if model:  # None = 用 ~/.codex/config.toml 里的默认模型
            cmd += ["-m", model]
        cmd += [
            "-c", 'model_reasoning_effort="low"',
            "--skip-git-repo-check",
            "--ephemeral",
            "-s", "workspace-write",
            "-C", workdir,
            "--add-dir", str(output.parent),
            instruction,
        ]

        if verbose:
            print(f"[codex] 模型：{model or 'config 默认'}")
            print(f"[codex] 工作区：{workdir}")
            print(f"[codex] 输出：{output}")

        try:
            proc = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
                stdin=subprocess.DEVNULL,
            )
        except FileNotFoundError:
            return False, "codex 命令不存在（未安装或不在 PATH 中）"
        except subprocess.TimeoutExpired:
            return False, f"codex 执行超时（{timeout} 秒）"

        out = (proc.stdout or "") + (proc.stderr or "")
        return proc.returncode == 0, out


def main():
    parser = argparse.ArgumentParser(
        description="通过 codex CLI 内置 image_gen 工具生成图片（image-gen 技能首选渠道）"
    )
    parser.add_argument("--prompt", required=True, help="图片生成 prompt")
    parser.add_argument("--output", required=True, help="输出文件路径")
    parser.add_argument(
        "--aspect-ratio",
        default="4:3",
        choices=SUPPORTED_ASPECT_RATIOS,
        help="宽高比（默认 4:3）。codex 的 image_gen 无尺寸参数，比例只能靠提示词约束",
    )
    parser.add_argument(
        "--model",
        default=None,
        help="指定模型；默认先用 ~/.codex/config.toml 的默认模型，"
             "失败再依次退到 " + " -> ".join(m for m in FALLBACK_MODELS if m),
    )
    parser.add_argument(
        "--timeout", type=int, default=600, help="单次 codex 调用超时秒数（默认 600）"
    )
    parser.add_argument("--verbose", action="store_true", help="打印 codex 完整输出")
    args = parser.parse_args()

    if shutil.which("codex") is None:
        print("错误：找不到 codex 命令，无法使用该渠道", file=sys.stderr)
        print("提示：回退到 generate_image.py（Gemini 渠道）", file=sys.stderr)
        sys.exit(1)

    output = Path(args.output).expanduser().resolve()
    output.parent.mkdir(parents=True, exist_ok=True)

    # 先删掉同名旧文件，避免把上一次的结果误判成本次成功
    if output.exists():
        output.unlink()

    instruction = build_prompt(args.prompt, args.aspect_ratio, output)
    models = [args.model] if args.model else list(FALLBACK_MODELS)

    last_output = ""
    for model in models:
        print(f"正在通过 codex 生成图片（模型 {model or 'config 默认'}）...")
        ok, out = run_codex(instruction, model, output, args.timeout, args.verbose)
        last_output = out

        if args.verbose:
            print(out)

        if output.exists() and output.stat().st_size > 0:
            fmt, w, h = read_image_size(output)
            if fmt is None:
                print(f"错误：{output} 不是可识别的图片文件", file=sys.stderr)
                output.unlink(missing_ok=True)
                continue

            size_kb = output.stat().st_size / 1024
            print(f"图片已保存：{output}")
            print(f"格式：{fmt}    尺寸：{w}x{h}    大小：{size_kb:.1f} KB")

            # 比例只是提示词里的建议，这里做事后校验
            if w and h:
                want_w, want_h = ASPECT_RATIO_SIZES[args.aspect_ratio]
                got = w / h
                want = want_w / want_h
                if abs(got - want) / want > 0.15:
                    print(
                        f"警告：实际比例 {got:.2f} 与目标 {args.aspect_ratio}（{want:.2f}）偏差较大。"
                        f"codex 的 image_gen 不支持尺寸参数，如需精确比例请改用 Gemini 渠道"
                        f"（generate_image.py）或后期裁剪。"
                    )

            print("完成！")
            sys.exit(0)

        # 没出图：判断是模型不可用（换模型重试）还是别的问题（直接失败）
        if any(marker in out for marker in MODEL_ERROR_MARKERS):
            print(f"模型 {model or 'config 默认'} 不可用，尝试下一个候选模型...", file=sys.stderr)
            continue

        print(f"模型 {model or 'config 默认'} 未产出图片文件", file=sys.stderr)
        break

    print("错误：codex 渠道生成失败", file=sys.stderr)
    tail = "\n".join(last_output.strip().splitlines()[-25:])
    if tail:
        print("--- codex 输出（末尾 25 行）---", file=sys.stderr)
        print(tail, file=sys.stderr)
    print("提示：回退到 generate_image.py（Gemini 渠道）", file=sys.stderr)
    sys.exit(1)


if __name__ == "__main__":
    main()
