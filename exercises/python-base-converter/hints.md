# 分层提示：Python 进制转换

<details>
<summary>第 1 级：思路方向</summary>

分别实现“源进制文本到数值”和“数值到目标进制文本”。整数使用 `int`，小数使用 `Fraction`，可以让每位小数都保持精确。
</details>

<details>
<summary>第 2 级：实现要点</summary>

整数解析采用 `value = value * base + digit`。第 `i` 个小数位的值是 `Fraction(digit, base**i)`。输出小数时乘目标进制，取整数部分作为下一位，再减去该部分。CLI 进制参数同时检查 `isascii()` 与 `isdigit()`，避免 `int()` 的宽松规则。
</details>

<details>
<summary>第 3 级：伪代码</summary>

```text
parse_number(text, base):
    去掉首尾空白，读取可选符号，拆分整数与小数串
    若两部分均为空则失败；整数串为空时视作 0
    int_part = 0
    逐位验证并执行 int_part = int_part*base + digit
    frac_part = Fraction(0)
    对位置 i 的小数位：frac_part += Fraction(digit, base**i)
    返回 ok、sign、int_part、frac_part

format_number(sign, int_part, frac_part, base):
    反复取余、整除以生成整数部分，零特殊处理
    若 frac_part 非零，加小数点并最多执行 15 次：
        frac_part *= base
        digit = int(frac_part)
        输出 digit 对应字符
        frac_part -= digit
        若 frac_part 为零则提前停止
    规范化负零并添加符号

base_to_base 先检查进制，再组合解析与格式化；CLI 将两类错误映射到退出码 2 和 1。
```
</details>
