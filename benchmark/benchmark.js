#!/usr/bin/env node
/* 进制转换与算法复杂度基准测试 */
const fs = require("fs");
const DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";

function decimalToBase(n, base) {
  if (!Number.isInteger(base) || base < 2 || base > 36) throw new Error("base must be 2-36");
  if (!Number.isInteger(n)) throw new Error("only integers are supported");
  if (n === 0) return "0";
  const sign = n < 0 ? "-" : "";
  n = Math.abs(n);
  const res = [];
  while (n > 0) {
    res.push(DIGITS[n % base]);
    n = Math.floor(n / base);
  }
  return sign + res.reverse().join("");
}

function baseToDecimal(s, base) {
  if (!Number.isInteger(base) || base < 2 || base > 36) throw new Error("base must be 2-36");
  s = String(s).toUpperCase();
  let sign = 1;
  if (s.startsWith("-")) { sign = -1; s = s.slice(1); }
  else if (s.startsWith("+")) { s = s.slice(1); }
  const digitVal = (ch) => {
    const v = DIGITS.indexOf(ch);
    if (v === -1 || v >= base) throw new Error(`invalid digit '${ch}' for base ${base}`);
    return v;
  };
  const parts = s.split(".");
  if (parts.length > 2) throw new Error(`invalid digit '.' for base ${base}`);
  let n = 0;
  for (const ch of parts[0]) n = n * base + digitVal(ch);
  if (parts.length === 2) {
    let factor = 1 / base;
    for (const ch of parts[1]) { n += digitVal(ch) * factor; factor /= base; }
  }
  return n === 0 ? 0 : sign * n;
}

function decimalToBinary(n) { return decimalToBase(n, 2); }
function binaryToDecimal(s) { return baseToDecimal(s, 2); }
function decimalToHex(n) { return decimalToBase(n, 16); }
function hexToDecimal(s) { return baseToDecimal(s, 16); }

function linearSearch(arr, target) {
  for (let i = 0; i < arr.length; i++) if (arr[i] === target) return i;
  return -1;
}

function binarySearch(arr, target) {
  let lo = 0, hi = arr.length - 1;
  while (lo <= hi) {
    const mid = Math.floor((lo + hi) / 2);
    if (arr[mid] === target) return mid;
    if (arr[mid] < target) lo = mid + 1;
    else hi = mid - 1;
  }
  return -1;
}

function bubbleSort(arr) {
  const a = [...arr];
  for (let i = 0; i < a.length - 1; i++)
    for (let j = 0; j < a.length - i - 1; j++)
      if (a[j] > a[j + 1]) [a[j], a[j + 1]] = [a[j + 1], a[j]];
  return a;
}

let failures = 0;
let checks = 0;
const failureLabels = [];
function test(name, got, expected) {
  checks++;
  const ok = got === expected;
  if (!ok) {
    failures++;
    failureLabels.push(name);
  }
  console.log(`  ${name}: ${got} (expected ${expected}) ${ok ? "PASS" : "FAIL"}`);
}

/** 写出结构化结果：total/passed/failed 与失败标签，CI 只读该文件与退出码。 */
function writeReport(path) {
  const report = {
    language: "js",
    total: checks,
    passed: checks - failures,
    failed: failures,
    failures: failureLabels,
  };
  fs.writeFileSync(path, JSON.stringify(report) + "\n");
}

function runTests(reportPath) {
  console.log("=== 进制转换测试 ===\n");
  console.log("Decimal to Binary:");
  for (const [n, e] of [[0,"0"],[1,"1"],[10,"1010"],[255,"11111111"]]) test(`dec ${n} -> bin`, decimalToBinary(n), e);
  console.log("\nBinary to Decimal:");
  for (const [n, e] of [["0",0],["1",1],["1010",10],["11111111",255]]) test(`bin ${n} -> dec`, binaryToDecimal(n), e);
  console.log("\nDecimal to Hex:");
  for (const [n, e] of [[0,"0"],[1,"1"],[10,"A"],[255,"FF"],[1000,"3E8"]]) test(`dec ${n} -> hex`, decimalToHex(n), e);
  console.log("\nHex to Decimal:");
  for (const [n, e] of [["0",0],["1",1],["A",10],["FF",255],["3E8",1000]]) test(`hex ${n} -> dec`, hexToDecimal(n), e);

  console.log("\n=== 算法测试 ===\n");
  const arr = [1,3,5,7,9,11,13,15,17,19];
  test("LinearSearch: find 11", linearSearch(arr,11), 5);
  test("LinearSearch: find 20", linearSearch(arr,20), -1);
  test("BinarySearch: find 11", binarySearch(arr,11), 5);
  test("BinarySearch: find 20", binarySearch(arr,20), -1);
  const unsorted = [9,3,7,1,5,11,13,2,4,8];
  test("BubbleSort", JSON.stringify(bubbleSort(unsorted)), JSON.stringify([...unsorted].sort((a,b)=>a-b)));

  console.log("\n=== 时间复杂度分析 ===\n");
  const big = Array.from({length:10000}, () => Math.floor(Math.random()*10000));
  const sorted = [...big].sort((a,b)=>a-b);

  let t0 = performance.now(); linearSearch(big, -1); let t1 = performance.now();
  console.log(`LinearSearch O(n):  ${(t1-t0).toFixed(4)}ms (n=10000)`);

  t0 = performance.now(); binarySearch(sorted, -1); t1 = performance.now();
  console.log(`BinarySearch O(logn): ${(t1-t0).toFixed(4)}ms (n=10000)`);

  const small = Array.from({length:1000}, () => Math.floor(Math.random()*1000));
  t0 = performance.now(); bubbleSort(small); t1 = performance.now();
  console.log(`BubbleSort O(n^2):   ${(t1-t0).toFixed(4)}ms (n=1000)`);

  if (reportPath) writeReport(reportPath);
  if (failures > 0) {
    console.log(`\n共 ${failures} 项 FAIL`);
    process.exit(1);
  }
}

const argv = process.argv.slice(2);
const mode = argv[0];
const jsonIndex = argv.indexOf("--json");
let reportPath = null;
if (jsonIndex !== -1) {
  if (jsonIndex + 1 >= argv.length || !argv[jsonIndex + 1]) {
    console.error("错误：--json 需要指定输出文件路径");
    process.exit(2);
  }
  reportPath = argv[jsonIndex + 1];
}
if (mode === "--convert") {
  const num = process.argv[3];
  // 进制参数只接受纯数字串：parseInt("16abc", 10) 会静默当 16 用
  const parseBase = (s) => {
    if (!/^\d+$/.test(s)) throw new Error("base must be digits only");
    const b = Number(s);
    if (b < 2 || b > 36) throw new Error("base must be 2-36");
    return b;
  };
  try {
    if (!num) throw new Error("missing number argument");
    const fromB = parseBase(process.argv[4] || "10");
    const toB = parseBase(process.argv[5] || "10");
    const dec = baseToDecimal(num, fromB);
    console.log(toB === 10 ? dec : decimalToBase(dec, toB));
  } catch(e) { console.error("Error:", e.message); process.exit(1); }
} else {
  runTests(reportPath);
}
