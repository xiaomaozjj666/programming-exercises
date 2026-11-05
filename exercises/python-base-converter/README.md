# Python：任意进制转换器

## 题目描述

实现 `base_to_base(number, src_base, dst_base)` 及命令行入口，将 `2..36` 进制的数字字符串互转，支持正负号、小数和任意精度整数。

## 输入

```bash
python exercises/python-base-converter/stub.py <数字> <源进制> <目标进制>
```

- 进制参数只接受纯 ASCII 十进制数字串，范围为 `2..36`；拒绝 `0x10`、`16.0`、`1_6`、尾随字符和空白。
- 数字字符串可带一个前导 `+` 或 `-`，可含一个小数点；`.5` 和 `5.` 合法。
- 数字中的字母不区分大小写，每个数字值必须小于源进制。
- 函数接收的 `src_base`、`dst_base` 为整数；命令行入口负责把字符串严格解析为整数。

## 输出

- 成功：返回并打印目标进制字符串，字母大写；负值带 `-`，零规范化为 `0`。
- 小数最多输出 15 位，达到上限截断而非四舍五入；余数为零时提前结束，不补尾零。
- 非法进制：输出 `ERROR: Invalid base!`，命令行退出码 `2`。
- 非法数字：输出 `ERROR: Invalid input!`，命令行退出码 `1`。
- 成功退出码为 `0`。

## 示例

```bash
python exercises/python-base-converter/stub.py 255 10 16   # FF
python exercises/python-base-converter/stub.py -123 10 2   # -1111011
python exercises/python-base-converter/stub.py 10.5 10 16  # A.8
python exercises/python-base-converter/stub.py .5 10 2     # 0.1
python exercises/python-base-converter/stub.py 9007199254740993 10 16  # 20000000000001
```

## 约束

- 仅使用 Python 标准库。
- 整数部分利用任意精度 `int`；小数部分使用 `fractions.Fraction` 等精确有理数方式，避免二进制浮点累积误差。
- 拒绝空串、仅符号、仅小数点、重复符号和重复小数点。
- 保留 `base_to_base` 函数签名，命令行严格解析不能直接依赖会放行空白或下划线的宽松转换。

## 考察点

- 按位求值、取余和乘基取整。
- `int` 任意精度与 `Fraction` 精确小数。
- 严格输入校验、错误语义和退出码。
