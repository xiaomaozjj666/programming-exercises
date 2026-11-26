# 分层提示：C++ 进制转换

<details>
<summary>第 1 级：思路方向</summary>

把任务拆成“严格解析源进制数字”和“格式化到目标进制”两步。整数部分与小数部分分别处理，最后按符号拼接。
</details>

<details>
<summary>第 2 级：实现要点</summary>

整数解析使用 Horner 累乘：当前值乘源进制再加新数字，并在累乘前检查 `long long` 上限。输出整数时反复取余、除法，再反转数字。小数不要用 `double` 累加：逐位乘基会放大浮点误差；把小数保存成“分子/分母”两个整数（分母是源进制的小数位数次幂），输出时分子反复乘目标进制，除以分母得到的商就是下一位、余数继续。分数长度不受限，分子分母需要用自行实现的小整数数组承载。命令行进制参数先验证每个字符都是 ASCII 数字，再检查范围。
</details>

<details>
<summary>第 3 级：伪代码</summary>

```text
解析(text, source_base):
    去除数字文本首尾空白，读取可选符号
    按第一个小数点拆分整数串和小数串
    若两侧都为空则失败
    整数 = 0
    对整数串每位：
        转为数字值并验证 0 <= value < source_base
        若 integer*source_base + value 会溢出则失败
        integer = integer*source_base + value
    分子 = 0，分母 = 1（均为大整数）
    对小数串每位：
        转为数字值并验证 0 <= value < source_base
        分子 = 分子*source_base + value
        分母 = 分母*source_base
    返回符号、整数、分子、分母

格式化(sign, integer, 分子, 分母, target_base):
    整数部分反复对 target_base 取余并整除，反向拼接（零特判为 "0"）
    分子非零时加小数点，最多重复 15 次：
        分子 = 分子 * target_base
        从 target_base-1 向下找到最大的 d 使 d*分母 <= 分子
        输出 d，分子 = 分子 - d*分母
        分子为零时提前结束
    若结果为零则去掉负号，否则按 sign 添加负号

主入口分别处理非法进制（退出 2）与非法数字（退出 1）
```
</details>
