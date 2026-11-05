# C：第一个问候程序

## 题目描述

补全 `stub.c` 中的 `main` 函数，让程序向标准输出打印一行固定的 C 语言问候语。这个练习用于确认你能独立完成编辑、编译和运行的最小闭环。

## 输入

无命令行参数，也不读取标准输入。

## 输出

标准输出必须恰好为：

```text
Hello, C!
```

末尾保留一个换行符，不要增加其他文字。

## 示例

```bash
gcc -std=c11 -Wall -Wextra exercises/c-hello/stub.c -o c_hello
./c_hello
# Hello, C!
```

Windows 可将输出文件命名为 `c_hello.exe`，再运行 `./c_hello.exe`。

## 约束

- 使用 C11 及标准库，不依赖第三方库。
- `main` 正常结束时返回 `0`。
- 只修改本题目录下的 `stub.c`，不要修改测试文件。

## 考察点

- `main` 函数与程序退出状态。
- `printf` 的标准输出与换行。
- `gcc` 编译、运行命令。
