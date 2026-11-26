# 评审指南

本文件定义本仓库的评审优先级与可跳过范围。

仓库由四个语言的入门示例、三语进制转换器、`benchmark/` 三语算法基准和 `starter-template/` 项目骨架组成。核心约束不是代码规模，而是"同一功能在三种语言里必须表现一致"：参数解析、退出码、数值精度、测试断言各自独立实现，任何一处单独改动都可能破坏这个约束。

## 最可能失效的地方

1. **三语进制参数解析的严格性被放松。** 三份实现各自把命令行进制参数收紧为“只接受纯 ASCII 数字串，非法进制一律输出 `ERROR: Invalid base!` 并退出码 2”：`python/base_converter.py:157-166`（`isascii()` + `isdigit()`）、`js/base_converter.js:175`（`/^\d+$/`）、`cpp/base_converter.cpp:298-303`（`strspn` 全数字校验）。`.github/workflows/ci.yml:78-129` 的 “CLI error semantics agree across three languages” 步骤逐语言锁定 5 个非法进制参数与 8 个非法数字。任何一处换回 `int()`、`Number()` 或直接 `strtol`，三语就会重新分叉。
2. **小数精度靠三份精确有理数实现维持。** Python 用 `Fraction`（`python/base_converter.py:55-61`），JavaScript 用 BigInt 分子/分母（`js/base_converter.js:58-65`），C++ 用自行实现的 `BigUint`（`cpp/base_converter.cpp:46-115`，解析见 `169-176`，输出见 `198-219`）。循环小数与极小数已进入三语断言：各语言 `--test`（`0.1` 转 2/3 进制、`0.0000000000001`）、`exercises/_support.py` 的 `BaseConverterContract`、以及 CI 的 `agree` 段（`ci.yml:118-127`）。风险点从“浮点漂移”变成“有人把 C++ 小数改回 `double`”或“`BigUint` 的比较/相减写错”——后者只在余数贴近分母时才暴露，必须保留这些断言。
3. **C++ 的 `long long` 边界窄于另外两版。** 溢出守卫在 `cpp/base_converter.cpp:166`，超过 2^63-1 直接判 `ERROR: Invalid input!`；Python 与 JavaScript 仍能正常转换。这是有意保留的 C++ 限制（题面与 `exercises/test_cpp_base_converter.py:11-20` 都写明）；新增三语断言时只能用 2^53 量级的大整数。
4. **`benchmark/` 的转换语义与转换器不是同一套。** `benchmark/benchmark.cpp:105-116` 对十进制输入单独接受科学计数法（`1e5` 可解析），Python 与 JavaScript 会把 `e` 当非法数位；`benchmark/benchmark.py:7-11` 只允许整数转出，而 JavaScript 版可以输出小数。README 中“三语一致”只针对转换器，基准目录不要照搬这个承诺。
5. **CI 判定基准结果的方式。** `.github/workflows/ci.yml:138-161` 只看三语基准的退出码与 `--json` 结构化报告，由 `benchmark/check_reports.py` 校验 `language/total/passed/failed`；改输出措辞、大小写或日志行数都不会影响结论。新的约束是：增删基准断言必须同步 `benchmark/check_reports.py:15` 的 `EXPECTED_TOTAL = 23`（漏跑会因此变红），报告字段名三语必须同改。C++ 标准已统一为 `c++17`（`ci.yml:139`）。
6. **`c/char_counter.c` 的输入处理是教学级简化。** `fgets` 返回值已检查（`c/char_counter.c:6-8`），EOF/读取错误退出 1 由 `ci.yml:130-136` 覆盖。剩余问题：101 字节定长缓冲会静默截断长行；`isspace` 会把 CRLF 中的 `\r` 计入空格（第 19 行），Windows 本地与 Linux CI 对同一行文本可能得到相差 1 的统计。C++ 交互模式（`cpp/base_converter.cpp:317-326`）不区分 EOF 与解析失败，一律按非法进制退出 2。

## 重点看

- `python/base_converter.py`、`js/base_converter.js`、`cpp/base_converter.cpp` —— 同一语义改动必须三份同改，重点核对参数校验、退出码、负数与小数路径；C++ 小数依赖自行实现的 `BigUint`，改动后必须重跑三语差分。
- `.github/workflows/ci.yml` —— 所有一致性承诺最终由这里的步骤兜底，改测试步骤等同于改可合并标准。
- `benchmark/benchmark.cpp`（断言 23 项）、`benchmark/benchmark.py`、`benchmark/benchmark.js` —— 与转换器不是同一套语义；输出措辞不再参与判定，但 JSON 报告的字段与断言总数是 CI 的直接输入。
- `benchmark/check_reports.py` —— 结构化判定的唯一入口，增删断言时同步 `EXPECTED_TOTAL`。
- `c/char_counter.c` —— 固定缓冲区、字符分类与跨平台换行。
- `.gitignore` —— 第 10 行的 `benchmark` 规则依赖 `!benchmark/` 反选；新增同名产物（尤其是编译输出）会被静默忽略，改动后确认 `git status` 与 `git check-ignore -v` 的实际结果。

## 可以跳过

无自动生成目录，仍需看全量 diff。

以下真实存在的简单文件可略读：四个语言的 hello 入口 `c/hello.c`、`cpp/hello.cpp`、`js/hello.js`、`python/hello.py`，`starter-template/src/` 下四个仅打印问候语的入口，以及 `benchmark/benchmark.svg`（静态图表，仅当基准数据变化时需要重看）。

## 校验入口

仓库没有 `package.json`、`pyproject.toml`、`Makefile`，也没有独立的 lint/typecheck 配置；实际检查全部由 `.github/workflows/ci.yml` 执行。本地等价命令：

```bash
python python/base_converter.py --test
node js/base_converter.js --test
g++ -O2 -std=c++17 -Wall -Wextra cpp/base_converter.cpp -o base_converter && ./base_converter --test
python -m unittest discover -s starter-template/tests -v
```

基准的三语结构化校验与 CI 相同：分别以 `--json` 运行三份基准，再用
`python benchmark/check_reports.py <cpp.json> <py.json> <js.json>` 校验报告内容
（退出码由 shell 单独检查）。

## 评审规则

- 每条发现必须带 `file:line` 证据，不接受凭命名或猜测。
- 标严重度：Important / Nit / Pre-existing；区分本次引入与既有问题。
- 先报真实 bug，再报可读性；最多 3 条 nit。
- 已提过的发现不重复；第 3 轮起只审新增 diff，并请作者重新考虑方案。
- 每条发现必须被处理：修复，或在回复中说明为何不修。
- 安全类发现未解决前不得合并。
