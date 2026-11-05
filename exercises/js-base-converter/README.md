# JavaScript：任意进制转换器

## 题目描述

实现 `baseToBase(number, srcBase, dstBase)` 及命令行入口，将 `2..36` 进制的数字字符串互转，支持正负号和小数，输出字母统一大写。

## 输入

```bash
node exercises/js-base-converter/stub.js <数字> <源进制> <目标进制>
```

- 进制参数只接受纯 ASCII 十进制数字串，范围为 `2..36`；拒绝 `0x10`、`16.0`、`1e1`、`1_6`、尾随字符和空白。
- 数字字符串可带一个前导 `+` 或 `-`，可含一个小数点；`.5` 与 `5.` 合法。
- 数字字符不区分大小写，但其值必须小于源进制。
- 为保持大整数精度，整数部分不能使用可能丢失精度的普通 `Number` 运算，应使用 `BigInt`；小数也采用整数分子、分母表示。

## 输出

- 成功：打印转换结果，负值带 `-`，零规范化为 `0`，退出码 `0`。
- 小数最多输出 15 位，达到上限直接截断；余数变为零时提前结束，不补尾零。
- 非法进制：输出 `ERROR: Invalid base!`，退出码 `2`。
- 非法数字：输出 `ERROR: Invalid input!`，退出码 `1`。

## 示例

```bash
node exercises/js-base-converter/stub.js 255 10 16   # FF
node exercises/js-base-converter/stub.js -123 10 2   # -1111011
node exercises/js-base-converter/stub.js 10.5 10 16  # A.8
node exercises/js-base-converter/stub.js .5 10 2     # 0.1
node exercises/js-base-converter/stub.js 9007199254740993 10 16  # 20000000000001
```

## 约束

- 使用 Node.js 内置能力，无第三方依赖。
- 拒绝空串、仅符号、仅小数点、重复符号和重复小数点。
- 不将大整数先转成 `Number`，避免超过 `2^53` 后失真。
- 保留 `baseToBase` 导出，便于直接进行函数级测试。

## 考察点

- `BigInt` 与有理数分子/分母运算。
- 进制解析、格式化和严格命令行校验。
- 错误文本与进程退出状态。
