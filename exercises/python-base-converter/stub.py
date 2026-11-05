"""任意进制转换练习：仅补全本文件，不修改逐题测试。"""

import sys


def base_to_base(number: str, src_base: int, dst_base: int) -> str:
    """把数字文本从源进制转为目标进制。

    成功时返回目标进制字符串；非法进制或数字分别返回题面规定的错误文本。
    整数应保持任意精度，小数应使用精确有理数运算。
    """
    # TODO: 分别实现严格解析、整数格式化与最多 15 位的小数格式化。
    raise NotImplementedError("请先阅读 hints.md 并完成 base_to_base")


def main() -> int:
    """处理三个命令行参数，输出结果并返回精确退出码。"""
    # TODO: 严格解析纯 ASCII 十进制进制参数，再调用 base_to_base。
    raise NotImplementedError("请先完成命令行入口")


if __name__ == "__main__":
    sys.exit(main())
