# C++：流式输出问候语

## 题目描述

补全 `stub.cpp`，使用 C++ 标准输出流打印一行固定问候语，体验 C++ 程序的编译与运行流程。

## 输入

无命令行参数，也不读取标准输入。

## 输出

标准输出必须恰好为：

```text
Hello, C++!
```

末尾有一个换行符，不要打印提示语或调试信息。

## 示例

```bash
g++ -std=c++17 -Wall -Wextra exercises/cpp-hello/stub.cpp -o cpp_hello
./cpp_hello
# Hello, C++!
```

## 约束

- 使用 C++17 和标准库，不依赖第三方库。
- 使用 `std::cout` 等流式输出方式。
- `main` 正常结束返回 `0`。

## 考察点

- `<iostream>` 与 `std::cout`。
- 换行和程序返回值。
- `g++` 的 C++17 编译流程。
