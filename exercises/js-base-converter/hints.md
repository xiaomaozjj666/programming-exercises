# 分层提示：JavaScript 进制转换

<details>
<summary>第 1 级：思路方向</summary>

拆成解析与格式化两个纯函数。所有整数运算使用 `BigInt`，小数用一对 `BigInt` 分子和分母，避免中间经过 `Number`。
</details>

<details>
<summary>第 2 级：实现要点</summary>

解析整数时累乘源进制；解析小数时可把整段小数看作分子、把源进制的位数次幂看作分母。格式化小数时让分子乘目标进制，再除以分母得到下一位，保留余数。只有获取字符表索引或转换命令行进制参数时才使用 `Number`。
</details>

<details>
<summary>第 3 级：伪代码</summary>

```text
parseNumber(text, base):
    校验并移除可选符号，拆分整数串、小数串
    intPart = 0n
    逐位：intPart = intPart * BigInt(base) + BigInt(digitValue)
    fracNum = 0n，fracDen = 1n
    逐个小数位：
        fracNum = fracNum * BigInt(base) + BigInt(digitValue)
        fracDen = fracDen * BigInt(base)
    返回 negative、intPart、fracNum、fracDen

formatNumber(parsed, base):
    用取余和除法生成整数字符串，零单独处理
    若 fracNum 非零，添加小数点并最多循环 15 次：
        fracNum 乘 BigInt(base)
        输出 fracNum / fracDen 对应的字符
        fracNum 更新为 fracNum % fracDen
        若余数为零则提前停止
    规范化负零并添加符号

CLI 用 /^\d+$/ 严格验证进制参数，再转换并检查 2..36。
```
</details>
