"""Read-only preflight for this template's electronic submission sources."""

import argparse
from pathlib import Path, PureWindowsPath
import re
import sys
from typing import NamedTuple


class Finding(NamedTuple):
    line: int
    message: str


# Match the example wording, not arbitrary student names, data or conclusions.
PAPER_EXAMPLES = (
    (r"\\title\s*\{\s*(?:论文题目)?\s*\}", "请填写论文题目"),
    (r"用一段完整文字概括问题背景|关键词\s*[1-4]", "请替换摘要或关键词示例"),
    (r"根据赛题准确概括|将赛题要求转化为可求解", "请替换问题重述提示"),
    (r"(?:问题[一二三]|假设\s*[123])\s*[:：]\s*……", "请补全问题或假设"),
    (r"说明各问的已知条件|先定义变量和参数|说明算法流程、输入数据", "请替换分析或建模提示"),
    (r"给出主要数值结果|替换为实际结果|&\s*--\s*&\s*--\s*&\s*--", "请核对结果表及其说明"),
    (r"说明问题二对前述模型|按“模型—方法—结果—解释”", "请替换分问求解提示"),
    (r"从残差、约束满足情况|说明可补充的数据", "请替换检验或推广提示"),
    (r"若确实没有支撑材料|使用 AI 时保留|附录须包含建模所用", "请移除附录填写提示"),
    (r"\\texttt\{(?:problem[12]\.py|data\.xlsx)\}", "请核对示例文件名与实际清单"),
    (r"替换为完整可运行代码|请粘贴完整可运行程序", "请检查附录代码示例"),
)
AI_EXAMPLES = (
    (r"填写实际使用|填写版本号", "请填写工具、版本和使用日期"),
    (r"逐项说明 AI 用于|用于第\s*X\s*节|用于定位程序报错", "请按实际情况说明使用环节"),
    (r"说明主要提示策略|给出问题背景与已有公式|针对具体报错询问", "请替换提示过程示例"),
    (r"逐项说明哪些输出|未采纳无法解释的改写|复现论文图表；", "请核对采纳及人工验证记录"),
)
LITERAL = re.compile(
    r"\\begin\{(lstlisting|verbatim\*?|minted)\}.*?\\end\{\1\}"
    r"|\\verb\*?([^a-zA-Z\s])[^\n]*?\2",
    re.S,
)


def without_comments(line):
    """A percent sign starts a comment after an even number of backslashes."""
    if "%" not in line:
        return line
    index = 0
    while index < len(line):
        if line[index] == "%":
            return line[:index]
        if line[index] == "\\":
            # A percent inside \verb|...| must not hide subsequent commands.
            literal = LITERAL.match(line, index)
            index = literal.end() if literal else index + 2
        else:
            index += 1
    return line


def check(source, *, details=False):
    """Return line-numbered findings and whether the AI-used macro is active."""
    lines = [without_comments(line) for line in source.splitlines()]
    rules = AI_EXAMPLES if details else PAPER_EXAMPLES
    findings = [
        Finding(number, message)
        for number, line in enumerate(lines, 1)
        for pattern, message in rules
        if re.search(pattern, line)
    ]
    if details:
        return findings, False

    # Listings may contain literal LaTeX commands. Preserve the line numbers.
    text = LITERAL.sub(lambda m: "\n" * m.group().count("\n"), "\n".join(lines))

    def report(position, message):
        findings.append(Finding(text.count("\n", 0, position) + 1, message))

    doc = re.search(r"\\documentclass\s*(?:\[([^]]*)\]\s*)?\{cumcmthesis\}", text)
    options = (doc.group(1) or "").split(",") if doc else []
    if "withoutpreface" not in {opt.strip() for opt in options}:
        report(doc.start() if doc else 0, "请核对电子版文档类的 withoutpreface 选项")
    for cmd in re.finditer(r"\\tableofcontents\b", text):
        report(cmd.start(), "电子版请核对是否误加了目录")
    fields = r"\\(?:baominghao|schoolname|member[abc]|supervisor)\s*\{\s*[^}\s]"
    for field in re.finditer(fields, text):
        report(field.start(), "身份字段非空，请核对源文件和成品的匿名性")

    declarations = list(re.finditer(r"\\CumcmAI(NotUsed|Used)\b", text))
    references = re.search(
        r"\\(?:begin\s*\{thebibliography\}|(?:printbibliography|bibliography)\b)", text
    )
    if len(declarations) != 1:
        report(
            declarations[1].start() if len(declarations) > 1 else 0,
            "请核对 AI 声明，应只启用一个模板声明命令",
        )
    if not references:
        report(0, "未识别参考文献入口，请人工核对声明位置")
    elif declarations and declarations[0].start() > references.start():
        report(declarations[0].start(), "请把 AI 声明放在参考文献之前")
    for match in re.finditer(r"\\CumcmAIUsed\s*\{\s*(?:语言润色、代码调试)?\s*\}", text):
        report(match.start(), "请按实际使用情况核对 AI 用途")
    return sorted(findings), any(m.group(1) == "Used" for m in declarations)


# Resolve only static TeX source paths. Never invoke TeX or expand macros here.
INPUT = re.compile(r"\\(?:include|input)(?![a-zA-Z@])\s*(?:\{([^{}]*)\}|([^\s{}]+))?")
MAX_DEPTH = 24
MAX_FILES = 256
MAX_BYTES = 8 * 1024 * 1024


class SourceError(Exception):
    """A file cannot be checked completely, so never report a clean result."""


def load_document(entry):
    """Flatten included chapters in TeX order, keeping each original line location."""
    root = entry.resolve().parent
    pieces, origins, visited = [], [], set()
    total = loads = 0

    def append(fragment, path, line):
        pieces.append(fragment)
        origins.append((path, line))

    def visit(path, stack, caller):
        nonlocal total, loads
        try:
            real = path.resolve()
            name = real.relative_to(root).as_posix()
        except (ValueError, OSError, RuntimeError) as error:
            raise SourceError(f"{caller} 引用超出项目目录或无法解析。") from error
        if real in stack:
            raise SourceError(f"{caller} 检测到循环引用。")
        if len(stack) >= MAX_DEPTH or loads >= MAX_FILES:
            raise SourceError(f"{caller} 引用层级或文件数量超过检查上限。")
        loads += 1
        try:
            if not real.is_file():
                raise SourceError(f"{caller} 无法读取 {name}，请核对文件路径。")
            with real.open("rb") as stream:
                raw = stream.read(MAX_BYTES - total + 1)
            total += len(raw)
            if total > MAX_BYTES:
                raise SourceError(f"{caller} 源码总量超过 8 MiB。")
            source = raw.decode("utf-8-sig")
        except (OSError, UnicodeError) as error:
            raise SourceError(f"{name} 无法读取，请检查路径、权限与 UTF-8 编码。") from error
        visited.add(real)
        lines = [without_comments(s) for s in source.splitlines()]
        # Mask code samples at equal width only when looking for includes.
        visible = LITERAL.sub(
            lambda m: re.sub(r"[^\n]", " ", m.group()), "\n".join(lines)
        ).split("\n")
        for number, (line, masked) in enumerate(zip(lines, visible), 1):
            # A line break followed by the word "input" is not a TeX command.
            masked = masked.replace("\\\\", "  ")
            start = 0
            for token in INPUT.finditer(masked):
                append(line[start:token.start()], name, number)
                location = f"{name}:{number}"
                # Read the exact path from the original source, never a masked value.
                left, right = token.span(1 if token.group(1) is not None else 2)
                target = line[left:right].strip()
                relative = Path(target)
                if (not target or PureWindowsPath(target).anchor
                        or any(ch in target for ch in "\\#~$%:\x00")
                        or relative.suffix.lower() not in ("", ".tex")):
                    raise SourceError(f"{location} 仅支持项目内的静态 .tex 引用，请人工核对。")
                if not relative.suffix:
                    relative = Path(target + ".tex")
                visit(root / relative, stack + (real,), location)
                start = token.end()
            append(line[start:], name, number)

    visit(entry, (), entry.name)
    return "\n".join(pieces), origins, visited


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="本地检查模板示例、匿名字段和 AI 声明，不修改文件。"
    )
    parser.add_argument("paper", type=Path, nargs="?", default=Path("paper.tex"), help="论文主文件")
    parser.add_argument("--ai-details", type=Path, help="指定并检查 AI 使用详情源文件")
    args = parser.parse_args(argv)
    paper = args.paper

    seen = set()

    def inspect(path, details=False):
        source, origins, files = load_document(path)
        seen.update(files)
        findings, used = check(source, details=details)
        for item in findings:
            name, line = origins[item.line - 1] if item.line and origins else (path.name, 0)
            print(f"{name}:{line}  {item.message}")
        return len(findings), used

    try:
        count, used = inspect(paper)
        if used or args.ai_details:
            path = args.ai_details or paper.parent / "templates" / "AI工具使用详情.tex"
            extra, _ = inspect(path, details=True)
            count += extra
    except SourceError as error:
        print(error, file=sys.stderr)
        return 2
    except (ValueError, OSError, RuntimeError):
        print("无法解析源文件路径，请检查目录和链接。", file=sys.stderr)
        return 2
    print(
        f"已检查 {len(seen)} 个源文件，发现 {count} 处待核对。"
        "请另查动态引用、成品 PDF、文件属性和支撑材料。"
    )
    return 1 if count else 0


if __name__ == "__main__":
    raise SystemExit(main())
