#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LaTeX 样式命令清理器
自动识别并移除 LaTeX 公式中的样式命令，保留纯内容

依赖：pip install pylatexenc

使用方法：
from latex_cleaner import clean_latex_formula

result = clean_latex_formula(r"\\textbf{粗体} $\\mathbf{F} = \\boldsymbol{\\alpha}$")
print(result)  # 输出: 粗体 $F = \\alpha$
"""

try:
    from pylatexenc.latexwalker import (
        LatexWalker, LatexMacroNode, LatexGroupNode, LatexCharsNode, 
        LatexMathNode, LatexEnvironmentNode, LatexSpecialsNode
    )
    HAS_PYLATEXENC = True
except ImportError:
    HAS_PYLATEXENC = False

import re
from typing import List

# 占位符样式命令名称（使用不太可能冲突的名称）
PLACEHOLDER_STYLE = "STYLEPLACEHOLDER"

def clean_latex_formula(latex_text: str) -> str:
    """
    清理LaTeX公式中的样式命令，保留纯内容
    
    Args:
        latex_text (str): 包含样式命令的LaTeX文本
    
    Returns:
        str: 清理后的纯内容文本
        
    Examples:
        >>> clean_latex_formula(r"\\textbf{粗体文字}")
        '粗体文字'
        
        >>> clean_latex_formula(r"$\\mathbf{F} = \\boldsymbol{\\alpha}$")
        '$F = \\alpha$'
    """
    if not latex_text or not isinstance(latex_text, str):
        return latex_text
    
    if HAS_PYLATEXENC:
        try:
            # 步骤1: 使用 AST 将已知样式命令替换为占位符
            walker = LatexWalker(latex_text)
            nodes, pos, len_ = walker.get_latex_nodes()
            placeholder_text = _replace_styles_with_placeholder(nodes)
            
            # 步骤2: 用正则表达式删除占位符样式
            clean_text = _remove_placeholder_styles(placeholder_text)
            return clean_text
            
        except Exception:
            # AST解析失败时降级到正则表达式
            pass
    
    # 降级方案：直接使用正则表达式
    return _regex_clean(latex_text)

def _replace_styles_with_placeholder(nodes: List, add_spaces: bool = True) -> str:
    """将已知样式命令替换为占位符，保留其他所有命令的原始结构"""
    parts = []
    i = 0
    
    while i < len(nodes):
        node = nodes[i]
        
        if isinstance(node, LatexCharsNode):
            # 完整保留字符节点中的所有内容，包括空格
            parts.append(node.chars)
            i += 1
            
        elif isinstance(node, LatexSpecialsNode):
            # 保留特殊字符（如单引号、双引号等）
            parts.append(node.specials_chars)
            i += 1
            
        elif isinstance(node, LatexMacroNode):
            if _is_style_command(node.macroname):
                # 已知样式命令：替换为占位符样式
                style_content = _extract_style_content(node)
                
                # 如果样式命令没有参数，检查下一个节点是否是其参数
                if not style_content and (i + 1 < len(nodes) and 
                                        isinstance(nodes[i + 1], LatexGroupNode)):
                    # 下一个组节点作为样式命令的参数
                    next_node = nodes[i + 1]
                    style_content = _replace_styles_with_placeholder(next_node.nodelist, add_spaces=True)
                    parts.append(f"\\{PLACEHOLDER_STYLE}{{{style_content}}}")
                    i += 2  # 跳过样式命令和其参数组
                else:
                    parts.append(f"\\{PLACEHOLDER_STYLE}{{{style_content}}}")
                    i += 1
            else:
                # 未知命令：检查是否紧跟一个组节点
                macro_part = f"\\{node.macroname}"
                
                if node.nodeargs:
                    # 命令有明确参数，处理这些参数
                    for arg in node.nodeargs:
                        if arg and hasattr(arg, 'nodelist'):
                            # 非样式命令的参数内部保留空格
                            arg_content = _replace_styles_with_placeholder(arg.nodelist, add_spaces=True)
                            macro_part += "{" + arg_content + "}"
                        elif arg and hasattr(arg, 'chars'):
                            macro_part += "{" + arg.chars + "}"
                        elif arg is not None:
                            macro_part += "{}"
                    parts.append(macro_part)
                    i += 1
                else:
                    # 命令无参数，检查下一个节点是否是组（可能是隐式参数）
                    if (i + 1 < len(nodes) and 
                        isinstance(nodes[i + 1], LatexGroupNode)):
                        # 下一个是组节点，将其作为该命令的参数处理
                        next_node = nodes[i + 1]
                        # 组内容保留空格
                        group_content = _replace_styles_with_placeholder(next_node.nodelist, add_spaces=True)
                        macro_part += "{" + group_content + "}"
                        parts.append(macro_part)
                        i += 2  # 跳过下一个组节点
                    else:
                        # 独立的命令
                        parts.append(macro_part)
                        i += 1
                            
        elif isinstance(node, LatexGroupNode):
            # 独立的组节点：递归处理但保持花括号
            # 组内容保留空格
            group_content = _replace_styles_with_placeholder(node.nodelist, add_spaces=True)
            parts.append("{" + group_content + "}")
            i += 1
            
        elif isinstance(node, LatexMathNode):
            # 保持数学环境结构，递归处理内容
            left_delim, right_delim = node.delimiters
            # 数学环境内容添加空格
            math_content = _replace_styles_with_placeholder(node.nodelist, add_spaces=True)
            parts.append(left_delim + math_content + right_delim)
            i += 1
            
        elif isinstance(node, LatexEnvironmentNode):
            # 保持环境结构，递归处理内容
            # 环境内容添加空格
            env_content = _replace_styles_with_placeholder(node.nodelist, add_spaces=True)
            parts.append(f"\\begin{{{node.environmentname}}}{env_content}\\end{{{node.environmentname}}}")
            i += 1
        else:
            # 其他类型的节点，直接跳过
            i += 1
    
    # 根据add_spaces参数决定是否用空格连接
    if add_spaces:
        return " ".join(parts)
    else:
        return "".join(parts)

def _remove_placeholder_styles(text: str) -> str:
    """删除占位符样式命令"""
    # 支持嵌套的占位符清理
    for _ in range(5):  # 最多5层嵌套
        old_text = text
        
        # 删除占位符样式，保留内容
        pattern = rf'\\{re.escape(PLACEHOLDER_STYLE)}\{{([^{{}}]*(?:\{{[^{{}}]*\}}[^{{}}]*)*)\}}'
        text = re.sub(pattern, r'\1', text)
        
        if text == old_text:
            break
    
    # 清理多余的空格，但要小心数学环境
    # 将多个连续空格替换为单个空格
    text = re.sub(r' +', ' ', text)
    
    # 清理特定位置的不需要的空格
    # 在数学环境内，某些地方不需要空格
    text = re.sub(r'\$\s+', '$', text)  # $ 后面不要空格
    text = re.sub(r'\s+\$', '$', text)  # $ 前面不要空格  
    text = re.sub(r'\\([a-zA-Z]+)\s*\(', r'\\\1(', text)  # \sin ( -> \sin(
    text = re.sub(r'([a-zA-Z0-9])\s*([a-zA-Z])\s*(?=\$)', r'\1\2', text)  # ma 在$前 -> ma
    
    # 移除连续标点符号之间的空格
    text = re.sub(r"(\w)\s+(''+)", r'\1\2', text)  # y '' -> y''
    text = re.sub(r"(''+)\s+(\w)", r'\1\2', text)  # '' y -> ''y  
    text = re.sub(r"~\s+", '~', text)  # ~ p -> ~p
    text = re.sub(r"\s+~", '~', text)  # , ~ -> ,~
    text = re.sub(r"(''+)\s*\(", r'\1(', text)  # f'' ( -> f''(
    
    # 处理下标和上标周围的空格
    text = re.sub(r'_\s+\{', '_{', text)  # V_ {t/2} -> V_{t/2}
    text = re.sub(r'\}\s+_', '}_{', text)  # } _{t/2} -> }_{t/2}
    text = re.sub(r'\^\s+\{', '^{', text)  # x^ {2} -> x^{2}
    text = re.sub(r'\}\s+\^', '}^{', text)  # } ^{2} -> }^{2}
    
    # 处理简单下标和上标（支持多字符内容，自动添加花括号）
    text = re.sub(r'(\w+)_\s+([^=\s]{2,})', r'\1_{\2}', text)  # UQ_ 电量 -> UQ_{电量} (多字符)
    text = re.sub(r'(\w+)_\s+([^=\s]{1})', r'\1_\2', text)     # UQ_ x -> UQ_x (单字符)
    text = re.sub(r'(\w+)\^\s+([^=\s]{2,})', r'\1^{\2}', text)  # x^ 电量 -> x^{电量} (多字符)
    text = re.sub(r'(\w+)\^\s+([^=\s]{1})', r'\1^\2', text)     # x^ 2 -> x^2 (单字符)
    
    # 处理单字符的情况（向后兼容，检测多字符并添加花括号）
    text = re.sub(r'(\w)\s+_\s+([^=\s]{2,})', r'\1_{\2}', text)  # Q _ 电量 -> Q_{电量} (多字符)
    text = re.sub(r'(\w)\s+_\s+(\w)', r'\1_\2', text)            # Q _ x -> Q_x (单字符)
    text = re.sub(r'(\w)\s+\^\s+([^=\s]{2,})', r'\1^{\2}', text)  # x ^ 电量 -> x^{电量} (多字符)
    text = re.sub(r'(\w)\s+\^\s+(\w)', r'\1^\2', text)            # x ^ 2 -> x^2 (单字符)
    
    return text.strip()

def _is_style_command(command_name: str) -> bool:
    """判断是否为已知样式命令"""
    style_commands = {
        # 字体样式
        'textbf', 'textit', 'textrm', 'texttt', 'textsc', 'textsf', 'emph', 'text',
        # 数学字体
        'mathbf', 'mathrm', 'mathit', 'mathtt', 'mathcal', 'mathfrak',
        'mathbb', 'mathscr', 'mathsf', 'mathds', 'boldsymbol', 'bm', 'pmb',
        # 数学运算符和装饰
        'mathop', 'mathring', 'mathbin',
        # 大小
        'tiny', 'scriptsize', 'footnotesize', 'small', 'normalsize',
        'large', 'Large', 'LARGE', 'huge', 'Huge',
        # 颜色
        'color', 'textcolor', 'colorbox',
        # 装饰
        'underline', 'overline', 'hat', 'tilde', 'bar', 'vec'
    }
    return command_name in style_commands

def _extract_style_content(node) -> str:
    """从样式命令节点中提取内容"""
    if not node.nodeargs:
        return ""
    
    # 对于多参数命令（如 \textcolor{color}{text}），取最后一个参数
    last_arg = node.nodeargs[-1]
    
    if last_arg and hasattr(last_arg, 'nodelist'):
        # 样式内容需要保留空格，特别是数学运算符周围的空格
        return _replace_styles_with_placeholder(last_arg.nodelist, add_spaces=True)
    elif last_arg and hasattr(last_arg, 'chars'):
        return last_arg.chars
    
    return ""

def _regex_clean(latex_text: str) -> str:
    """降级方案：使用正则表达式清理已知样式命令"""
    text = latex_text
    
    # 已知样式命令列表
    style_commands = [
        'textbf', 'textit', 'textrm', 'texttt', 'textsc', 'textsf', 'emph', 'text',
        'mathbf', 'mathrm', 'mathit', 'mathtt', 'mathcal', 'mathfrak',
        'mathbb', 'mathscr', 'mathsf', 'mathds', 'boldsymbol', 'bm', 'pmb',
        'mathop', 'mathring', 'mathbin',
        'underline', 'overline',
        'tiny', 'scriptsize', 'footnotesize', 'small', 'normalsize',
        'large', 'Large', 'LARGE', 'huge', 'Huge'
    ]
    
    # 支持嵌套的正则表达式处理
    for _ in range(5):  # 最多5层嵌套
        old_text = text
        
        # 只处理明确的样式命令，保留其他所有命令的花括号
        for cmd in style_commands:
            pattern = rf'\\{re.escape(cmd)}\{{([^{{}}]*(?:\{{[^{{}}]*\}}[^{{}}]*)*)\}}'
            text = re.sub(pattern, r'\1', text)
        
        # 处理特殊的多参数颜色命令
        text = re.sub(r'\\textcolor\{[^{}]*\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', r'\1', text)
        text = re.sub(r'\\colorbox\{[^{}]*\}\{([^{}]*(?:\{[^{}]*\}[^{}]*)*)\}', r'\1', text)
        text = re.sub(r'\\color\{[^{}]*\}', '', text)
        
        if text == old_text:
            break
            
    return text.strip()

if __name__ == "__main__":
    # 演示新方案的工作流程
    examples = [
        r"\textbf{粗体文字}",
        r"$\mathbf{F} = \boldsymbol{\alpha}$",
        r"\textbf{粗体\textit{斜体}内容}",
        r"\textcolor{blue}{\mathbf{蓝色粗体}}",
        r"\unknown{内容}",  # 测试未知命令
        r"$\sin{x} + \cos{y}$",  # 测试数学函数
        r"\textbf{已知} 和 \unknown{未知}",  # 混合测试
        r"y''+py'+qy=f(x),~p,q"
    ]
    
    print("LaTeX 样式清理器演示（新方案）")
    print("=" * 50)
    
    for example in examples:
        result = clean_latex_formula(example)
        print(f"输入: {example}")
        print(f"输出: {result}")
        
        # 演示中间步骤（仅当有pylatexenc时）
        if HAS_PYLATEXENC:
            try:
                walker = LatexWalker(example)
                nodes, pos, len_ = walker.get_latex_nodes()
                placeholder_text = _replace_styles_with_placeholder(nodes)
                if PLACEHOLDER_STYLE in placeholder_text:
                    print(f"中间: {placeholder_text}")
            except:
                pass
        print() 