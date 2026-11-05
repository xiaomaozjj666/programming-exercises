# Python：函数入口与问候

## 题目描述

补全 `stub.py` 中的 `main` 函数，打印一行固定问候语，并理解 Python 脚本入口守卫的作用。

## 输入

无命令行参数，也不读取标准输入。

## 输出

标准输出必须恰好为：

```text
Hello, project!
```

末尾有一个换行符，不要输出其他文字。

## 示例

```bash
python exercises/python-hello/stub.py
# Hello, project!
```

## 约束

- 仅使用 Python 标准库。
- 保留可导入的 `main()` 函数。
- 只有直接执行脚本时才自动调用 `main()`，导入模块时不应打印。

## 考察点

- 函数定义与 `print`。
- `if __name__ == "__main__"` 入口守卫。
- 脚本执行与模块导入的区别。
