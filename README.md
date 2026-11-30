# programming-exercises

<p align="center">
  <img src="https://img.shields.io/badge/C-gcc-A8B9CC" alt="C" />
  <img src="https://img.shields.io/badge/C%2B%2B-g%2B%2B-00599C" alt="C++" />
  <img src="https://img.shields.io/badge/JavaScript-node.js-F7DF1E" alt="JavaScript" />
  <img src="https://img.shields.io/badge/Python-3-3776AB" alt="Python" />
  <img src="https://img.shields.io/badge/core__tests-162%20cases-brightgreen" alt="162 个原有核心断言" />
  <img src="https://img.shields.io/badge/exercises-8%2F8-brightgreen" alt="8 个现有练习均已覆盖四件套" />
  <img src="https://img.shields.io/badge/learning__tests-86%20tests-brightgreen" alt="86 个学习者合约与工具体系测试" />
  <img src="https://img.shields.io/badge/CI-GitHub%20Actions-brightgreen" alt="CI 自动编译校验" />
  <img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT License" />
</p>

面向初学者的多语言编程练习仓库。每个目录是一类语言的入门示例，覆盖最基础的输入输出、控制流、字符处理与算法小练习。

## 学习者快速上手

现有 **8 个练习源文件全部有独立题面、三级提示、stub 和逐题测试（8/8）**。`benchmark/` 与 `starter-template/` 是基准和项目骨架，不计入练习数；学习者只修改 `exercises/<id>/stub.*`，原目录中的参考实现保持不动。

![八题四件套学习闭环与练习覆盖矩阵](docs/learning-workflow.svg)

### 1. 选题并阅读题面

在仓库根目录运行（Windows 与类 Unix 均使用 `python`）：

```bash
python run_exercise.py --list
```

| 练习 ID | 语言 | 难度 | 题面 |
| --- | --- | --- | --- |
| `c-hello` | C | 入门 | [问候程序](exercises/c-hello/README.md) |
| `c-char-counter` | C | 基础 | [字符分类统计](exercises/c-char-counter/README.md) |
| `cpp-hello` | C++ | 入门 | [流式输出](exercises/cpp-hello/README.md) |
| `cpp-base-converter` | C++ | 进阶 | [任意进制转换](exercises/cpp-base-converter/README.md) |
| `js-hello` | JavaScript | 入门 | [控制台问候](exercises/js-hello/README.md) |
| `js-base-converter` | JavaScript | 进阶 | [任意进制转换](exercises/js-base-converter/README.md) |
| `python-hello` | Python | 入门 | [函数入口与问候](exercises/python-hello/README.md) |
| `python-base-converter` | Python | 进阶 | [任意进制转换](exercises/python-base-converter/README.md) |

题面明确给出输入输出、示例、约束与考察点。C/C++ 练习需要 `gcc`/`g++`，JavaScript 练习需要 `node`；所有测试工具只使用 Python 标准库，无需安装额外测试包。

### 2. 在 stub 中完成实现

以 `python-hello` 为例，编辑 `exercises/python-hello/stub.py`，根据函数文档字符串和 `TODO` 补全代码。每题都有独立学习者目录：

```text
exercises/
├── manifest.json                  # 题目索引与答案目录映射
├── c-hello/
│   ├── README.md                  # 完整题面
│   ├── hints.md                   # 三个独立折叠提示，逐级展开
│   └── stub.c                     # 学习者起步骨架
├── test_c_hello.py                # 单题合约测试
└── ...                            # 其余七题同构
```

### 3. 运行单题或全部测试

```bash
python run_exercise.py python-hello                  # 推荐：统一入口运行单题
python -m unittest exercises.test_python_hello -v    # 等价的独立测试文件入口
python run_exercise.py --all                         # 运行全部学习者 stub
```

测试默认指向学习者 stub；尚未实现时失败是正常现象。C/C++ 测试会编译到临时目录，不会污染仓库。维护者可用 `python run_exercise.py --all --reference` 验证测试与参考实现一致，该模式不用于学习者进度标记。

### 4. 卡住时逐级查看提示

打开对应题目的 `hints.md`，先展开“第 1 级：思路方向”，再按需查看“第 2 级：算法/实现要点”和“第 3 级：伪代码”。三级提示分离折叠，不会一打开就展示参考实现。

### 5. 记录完成并查看进度

```bash
python progress.py --mark python-hello  # 自动重跑该题，通过后才记录 UTC 时间
python progress.py --status            # 查看 8 题状态与完成数
python progress.py --unmark python-hello
```

进度保存在本地 `.exercise-progress.json`（已加入 `.gitignore`），同时保留首次与最近通过时间；损坏的进度文件会报错，不会被静默覆盖。

### 目录与校验入口

```text
run_exercise.py         # 单题/多题/全部测试 runner
progress.py             # 本地进度 CLI
validate_exercises.py   # 四件套、三级提示与 stub 留白校验
tests/                  # runner、进度、清单和校验器自检测试
c/ cpp/ js/ python/     # 原参考实现，不是学习者工作区
```

维护者执行以下三项即可检查学习体系；CI 也会执行相同命令：

```bash
python validate_exercises.py
python run_exercise.py --all --reference
python -m unittest discover -s tests -v
```

本仓库先后于 2026-08-22 与 2026-08-29 合并了三个仓库：
- **programming-exercises**（原仓库）
- **code-practice** → 并入 [`starter-template/`](starter-template/)（多语言项目骨架 + 真实测试）
- **base-conversion** 的进制转换 → 并入 `python/base_converter.py`、`js/base_converter.js`、`cpp/base_converter.cpp`（三语一致，支持负数与小数），其算法基准另于 2026-08-29 并入 [`benchmark/`](benchmark/)

## 仓库总览

```mermaid
flowchart LR
    subgraph EXAMPLES["入门示例"]
        C["c/ · hello.c + char_counter.c"]
        CPP["cpp/ · hello.cpp + base_converter.cpp"]
        JS["js/ · hello.js + base_converter.js"]
        PY["python/ · hello.py + base_converter.py"]
    end
    subgraph TEMPLATE["项目骨架"]
        ST["starter-template/<br/>四语言入口 + 真实测试"]
    end
    BM["benchmark/ · 三语算法基准"]
    C --> CI["CI 自动校验<br/>编译 / 语法检查 / 测试"]
    CPP --> CI
    JS --> CI
    PY --> CI
    ST --> CI
    BM --> CI
```

## 进制转换器（三语一致 · 支持负数与小数）

三份实现共用同一套函数与语义：任意进制互转（2-36）、负数、小数（最多 15 位）、`--test` 内置测试，并在 CI 中自动执行。

| 语言 | 文件 | 精度策略 |
| --- | --- | --- |
| Python | [`python/base_converter.py`](python/base_converter.py) | `int` 任意精度整数 + `Fraction` 精确小数 |
| JavaScript | [`js/base_converter.js`](js/base_converter.js) | `BigInt` 整数（避免 2^53 丢失）+ 有理数小数 |
| C++ | [`cpp/base_converter.cpp`](cpp/base_converter.cpp) | `long long` 整数 + 分子/分母大整数精确小数 |

```bash
# 三语用法一致
python python/base_converter.py 255 10 16     # -> FF
node    js/base_converter.js -123 10 2          # -> -1111011
./cpp/base_converter 10.5 10 16                 # -> A.8（先编译）

# 内置测试（30+30+30 = 90 个断言，含循环小数与极小数）
python python/base_converter.py --test
node    js/base_converter.js --test
./cpp/base_converter --test
```

错误语义三语一致 · 退出码便于脚本感知：

- 非法进制（源或目标进制不在 2-36，或命令行参数不是数字）→ 输出 `ERROR: Invalid base!` · 退出码 `2`
- 非法输入（数字含超出该进制的字符，C++ 版还包括超出 `long long` 范围）→ 输出 `ERROR: Invalid input!` · 退出码 `1`
- 转换成功 · `--test` 全部通过 → 退出码 `0`；`--test` 有失败 → 退出码 `1`

```bash
python python/base_converter.py 255 10 99     # -> ERROR: Invalid base!（退出码 2）
python python/base_converter.py 255 0x10 2    # -> ERROR: Invalid base!（不接受十六进制字面量）
node    js/base_converter.js 12G 16 10          # -> ERROR: Invalid input!（退出码 1）
./cpp/base_converter 255 16abc 2               # -> ERROR: Invalid base!（不接受尾部垃圾字符）
```

## 算法基准测试（benchmark/）

三语一致的算法耗时实测（线性查找 / 二分查找 / 冒泡排序），同时包含进制转换断言与内置测试，并在 CI 中自动执行。下表为 2026-08-21 本机实测数据（C++ 列为 MSVC /O2 实测，Python 3.14、Node.js 24）：

| 算法 | C++ | Python 3.14 | Node.js 24 |
| --- | --- | --- | --- |
| 线性查找 O(n)，n = 10 000 | ≈0 ms* | 0.2112 ms | 0.0897 ms |
| 二分查找 O(log n)，n = 10 000 | ≈0 ms* | 0.0030 ms | 0.0073 ms |
| 冒泡排序 O(n²)，n = 1 000 | 0.4 ms | 19.30 ms | 5.14 ms |

\* C++ 线性/二分查找耗时低于 0.5 ms 计时精度。复现命令使用 g++，与 MSVC 实测的绝对数值会有差异（编译器不同），但量级与相对关系一致；CI 中的 C++ 一列即以 g++ 编译验证。

![三语算法耗时实测图表](benchmark/benchmark.svg)

```bash
g++ -O2 -std=c++17 -Wall -Wextra benchmark/benchmark.cpp -o benchmark_run && ./benchmark_run
python benchmark/benchmark.py --test
node    benchmark/benchmark.js
```

## 示例总览

```mermaid
flowchart LR
    subgraph C["C 语言（gcc）"]
        C1["hello.c<br/>标准输入输出"]
        C2["char_counter.c<br/>字符统计"]
    end
    subgraph CPP["C++（g++）"]
        P1["hello.cpp<br/>流式输入输出"]
        P2["base_converter.cpp<br/>2-36 进制转换（负数/小数）"]
    end
    subgraph JS["JavaScript（node）"]
        J1["hello.js<br/>控制台输出"]
        J2["base_converter.js<br/>2-36 进制转换（负数/小数）"]
    end
    subgraph PY["Python（python）"]
        Y1["hello.py<br/>打印输出"]
        Y2["base_converter.py<br/>2-36 进制转换（负数/小数）"]
    end
    C --> CHK["CI 自动校验<br/>编译 / 语法检查 / 测试"]
    CPP --> CHK
    JS --> CHK
    PY --> CHK
```

## 如何运行

### C

```bash
gcc c/hello.c -o hello
./hello

gcc c/char_counter.c -o char_counter
echo "Hello 123" | ./char_counter
# 输出：1 4 1 3 0 （大写 小写 空格 数字 其他）
# 注意：单行最多读 100 字符（101 字节缓冲含 '\0'），超长部分截断
```

### C++

```bash
g++ cpp/hello.cpp -o hello
./hello

g++ cpp/base_converter.cpp -o base_converter
./base_converter
# 交互：输入数字、源进制、目标进制，例如：FF / 16 / 10
# 命令行：./base_converter FF 16 10
```

### JavaScript

```bash
node js/hello.js
node js/base_converter.js FF 16 10
```

### Python

```bash
python python/hello.py
python python/base_converter.py FF 16 10
```

### 项目骨架（starter-template）

```bash
cd starter-template
python src/main.py                 # 或 node src/index.js / gcc src/main.c ...
python -m unittest discover -s tests -v   # 运行真实测试
```

> Windows 用户请将编译产物命名为 `.exe`（如 `gcc c/hello.c -o hello.exe`），运行 `.\hello.exe`。

## 校验

仓库通过 GitHub Actions 自动检查：

- C/C++ 示例使用 `gcc`/`g++` 编译（含 `-Wall -Wextra`）
- JS 使用 `node --check` 语法检查
- Python 使用 `python -m py_compile`
- 三语进制转换器各运行 `--test`（90 个断言），并实测三语 CLI 错误语义一致：非法进制参数精确退出码为 2，空串/仅符号/仅小数点等非法数字精确退出码为 1；同时覆盖 `.5`、`5.` 等小数边界写法与循环小数、极小数的逐字一致输出
- `char_counter` 实测正常输入及 EOF：EOF/读取错误退出码为 1，且不访问未初始化缓冲区
- `starter-template` 运行 `python -m unittest`（3 个真实断言）
- `benchmark/` 三语算法基准各运行测试（69 个断言：18 个进制转换 + 5 个查找/排序断言 × 三语），判定只看各语言退出码与 `--json` 结构化报告（`benchmark/check_reports.py` 校验 total/passed/failed），改输出措辞不影响结论
- `validate_exercises.py` 检查 8/8 题四件套、三级折叠提示、Python 文档字符串、源文件覆盖及 stub 答案片段启发式规则
- `run_exercise.py --all --reference` 运行 26 个逐题合约测试（含多组边界子用例），逐一验证参考实现与题面一致
- `tests/` 运行 60 个工具体系自检测试，覆盖 runner 参数、进度持久化、损坏文件、UTF-8 环境、基准报告校验、stub 可编译性和校验器变异场景；合计新增 86 个 `unittest` 测试

## 历史仓库

- [`code-practice`](https://github.com/xiaomaozjj666/code-practice)：已归档；内容并入 [`starter-template/`](starter-template/)
- [`base-conversion`](https://github.com/xiaomaozjj666/base-conversion)：已归档；进制转换并入 `python|js|cpp/base_converter.*`，benchmark 并入 [`benchmark/`](benchmark/)（2026-08-29 迁移）

## 许可证

本项目基于 [MIT License](LICENSE) 开源。
