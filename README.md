# LaTeX Cleaner

一个智能的LaTeX样式命令清理器，能够自动识别并移除LaTeX公式中的样式命令，保留纯内容。

## 功能特性

- 🧹 **智能清理**: 自动识别并移除LaTeX样式命令，保留纯内容
- 🎯 **精确处理**: 使用AST解析技术，支持复杂嵌套结构
- 🔄 **向后兼容**: 自动降级到正则表达式方案，确保稳定性
- 📐 **数学环境**: 完美支持数学公式环境（$...$、$$...$$等）
- 🌐 **中文友好**: 完整支持中文内容处理
- 🎨 **保留结构**: 只移除样式命令，保留原有的LaTeX结构

## 支持的样式命令

### 字体样式
- `\textbf{}`, `\textit{}`, `\textrm{}`, `\texttt{}`, `\textsc{}`, `\textsf{}`, `\emph{}`, `\text{}`

### 数学字体
- `\mathbf{}`, `\mathrm{}`, `\mathit{}`, `\mathtt{}`, `\mathcal{}`, `\mathfrak{}`
- `\mathbb{}`, `\mathscr{}`, `\mathsf{}`, `\mathds{}`, `\boldsymbol{}`, `\bm{}`, `\pmb{}`

### 数学运算符和装饰
- `\mathop{}`, `\mathring{}`, `\mathbin{}`
- `\underline{}`, `\overline{}`, `\hat{}`, `\tilde{}`, `\bar{}`, `\vec{}`

### 字体大小
- `\tiny`, `\scriptsize`, `\footnotesize`, `\small`, `\normalsize`
- `\large`, `\Large`, `\LARGE`, `\huge`, `\Huge`

### 颜色命令
- `\color{}`, `\textcolor{}`, `\colorbox{}`

## 安装

### 依赖要求
```bash
pip install pylatexenc
```

### 安装LaTeX Cleaner
1. 克隆或下载此项目
2. 将 `latex_cleaner.py` 文件放入您的项目目录
3. 导入并使用

## 使用方法

### 基本用法

```python
from latex_cleaner import clean_latex_formula

# 基础样式清理
result = clean_latex_formula(r"\textbf{粗体文字}")
print(result)  # 输出: 粗体文字

# 数学公式清理
result = clean_latex_formula(r"$\mathbf{F} = \boldsymbol{\alpha}$")
print(result)  # 输出: $F = \alpha$

# 嵌套样式清理
result = clean_latex_formula(r"\textbf{粗体\textit{斜体}内容}")
print(result)  # 输出: 粗体 斜体 内容
```

### 高级用法

```python
# 复杂公式处理
complex_formula = r"\textcolor{blue}{\mathbf{蓝色粗体}} 和 $\boldsymbol{\alpha}_{电量}$"
result = clean_latex_formula(complex_formula)
print(result)  # 输出: 蓝色粗体 和 $\alpha_{电量}$

# 保留未知命令
unknown_cmd = r"\textbf{已知} 和 \unknown{未知命令}"
result = clean_latex_formula(unknown_cmd)
print(result)  # 输出: 已知 和 \unknown{未知命令}
```

## 运行演示

```bash
python3 latex_cleaner.py
```

这将运行内置的演示程序，展示各种清理场景。

## 运行测试

项目包含完整的测试套件：

```bash
python3 test_latex_cleaner_comprehensive.py
```

测试覆盖：
- 基础样式命令移除
- 嵌套样式处理
- 数学环境支持
- 颜色命令处理
- 未知命令保留
- 复杂结构处理
- 边界情况处理

## 技术实现

### 双重处理机制

1. **主要方案**: 使用 `pylatexenc` 库进行AST解析，提供精确的语法分析
2. **降级方案**: 当AST解析失败时，自动降级到正则表达式处理

### 处理流程

1. **AST解析**: 将LaTeX文本解析为抽象语法树
2. **占位符替换**: 将已知样式命令替换为占位符
3. **占位符清理**: 使用正则表达式移除占位符，保留内容
4. **格式优化**: 清理多余空格，优化输出格式

### 关键特性

- **智能识别**: 仅处理已知的样式命令，保留其他LaTeX结构
- **嵌套支持**: 支持最多5层样式命令嵌套
- **空格处理**: 智能处理空格，确保输出格式正确
- **容错机制**: 解析失败时自动降级，确保程序稳定性

## 文件结构

```
latex_cleaner/
├── latex_cleaner.py                    # 主程序文件
├── test_latex_cleaner_comprehensive.py # 综合测试套件
└── README.md                          # 项目说明文档
```

## 贡献

欢迎提交Issue和Pull Request来改进这个项目。

## 许可证

本项目基于MIT许可证开源。

## 更新日志

### v1.0.0
- 实现基本的样式命令清理功能
- 支持AST解析和正则表达式双重机制
- 完整的测试套件覆盖
- 支持中文内容处理
- 完善的文档和示例 