"use strict";

/**
 * 将数字字符串从源进制转换为目标进制。
 * @param {string} number 可带符号和小数点的数字文本。
 * @param {number} srcBase 源进制，范围 2..36。
 * @param {number} dstBase 目标进制，范围 2..36。
 * @returns {string} 转换结果或题面规定的错误文本。
 */
function baseToBase(number, srcBase, dstBase) {
  // TODO: 使用 BigInt 表示整数及小数分子/分母，完成解析与格式化。
  return "";
}

/** 实现三参数命令行接口，并返回进程退出码。 */
function main() {
  // TODO: 严格校验参数，调用 baseToBase，输出结果并返回 0、1 或 2。
  return 0;
}

if (require.main === module) {
  process.exitCode = main();
}

module.exports = { baseToBase };
