// 任意进制转换器：支持负数与小数，2-36 进制，仅用 C++ 标准库。
//
// 设计要点：
// - 整数部分用 long long 承载（超出范围视为非法输入）；
// - 小数部分用分子/分母两个大整数精确表示，与 Python 的 Fraction、JavaScript
//   的 BigInt 分子分母一一对应，逐位乘基取整时不会产生浮点误差累积；
// - 错误处理使用 bool 返回值与输出参数，不再用 -1 同时充当"值"与"错误码"。
//
// 编译运行：
//   g++ -O2 -std=c++17 base_converter.cpp -o base_converter
//   ./base_converter              # 交互模式
//   ./base_converter 255 10 16    # 命令行模式
//   ./base_converter --test       # 内置测试
// （Windows / MSVC 需额外加 /utf-8，否则中文注释会被按本地代码页误读）
//
// 示例：
//   ./base_converter 255 10 16     -> FF
//   ./base_converter -123 10 2      -> -1111011
//   ./base_converter 10.5 10 16     -> A.8
//   ./base_converter 0.5 10 2       -> 0.1

#include <algorithm>
#include <cctype>
#include <chrono>
#include <climits>
#include <cstdint>
#include <cstdlib>
#include <cstring>
#include <iostream>
#include <string>
#include <vector>

using namespace std;

static const string DIGITS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ";

namespace {

/**
 * 小数部分的无符号大整数：小端 32 位 limb（低位在前，无前导零）。
 *
 * 进制转换只用到"乘一个小整数、加一个小整数、比较、相减"四种运算，
 * 因此不需要第三方大整数库；用 double 逐位乘基会把误差按基数放大，
 * 十几位之后就会出现末位漂移，与 Python/JS 版的精确有理数结果不一致。
 */
class BigUint {
public:
    BigUint() = default;

    explicit BigUint(unsigned value) {
        if (value != 0) limbs_.push_back(value);
    }

    bool isZero() const { return limbs_.empty(); }

    void mulSmall(unsigned factor) {
        if (factor == 0 || limbs_.empty()) {
            limbs_.clear();
            return;
        }
        unsigned long long carry = 0;
        for (uint32_t& limb : limbs_) {
            unsigned long long cur = (unsigned long long)limb * factor + carry;
            limb = (uint32_t)(cur & 0xffffffffULL);
            carry = cur >> 32;
        }
        while (carry != 0) {
            limbs_.push_back((uint32_t)(carry & 0xffffffffULL));
            carry >>= 32;
        }
    }

    void addSmall(unsigned value) {
        unsigned long long carry = value;
        for (size_t i = 0; i < limbs_.size() && carry != 0; ++i) {
            unsigned long long cur = (unsigned long long)limbs_[i] + carry;
            limbs_[i] = (uint32_t)(cur & 0xffffffffULL);
            carry = cur >> 32;
        }
        if (carry != 0) limbs_.push_back((uint32_t)carry);
    }

    /** 返回 -1 / 0 / 1，语义同 strcmp。 */
    int compare(const BigUint& other) const {
        if (limbs_.size() != other.limbs_.size()) {
            return limbs_.size() < other.limbs_.size() ? -1 : 1;
        }
        for (size_t i = limbs_.size(); i-- > 0;) {
            if (limbs_[i] != other.limbs_[i]) {
                return limbs_[i] < other.limbs_[i] ? -1 : 1;
            }
        }
        return 0;
    }

    /** *this -= other；调用方需保证 *this >= other。 */
    void sub(const BigUint& other) {
        long long borrow = 0;
        for (size_t i = 0; i < limbs_.size(); ++i) {
            long long cur = (long long)limbs_[i] - borrow -
                            (i < other.limbs_.size() ? (long long)other.limbs_[i] : 0);
            if (cur < 0) {
                cur += 1LL << 32;
                borrow = 1;
            } else {
                borrow = 0;
            }
            limbs_[i] = (uint32_t)cur;
        }
        while (!limbs_.empty() && limbs_.back() == 0) limbs_.pop_back();
    }

private:
    vector<uint32_t> limbs_;
};

}  // namespace

/** 解析结果：符号、整数部分与精确的小数部分 fracNum / fracDen。 */
struct ParsedNumber {
    int sign = 1;
    long long intPart = 0;
    BigUint fracNum;     // 小数部分分子
    BigUint fracDen{1};  // 小数部分分母 = 源进制的小数位数次幂
};

/**
 * 解析任意进制的字符串。
 * @param number 输入字符串（可带正负号与小数点）
 * @param base   源进制（2-36）
 * @param out    输出参数：符号、整数部分与精确的小数部分
 * @return 解析是否成功
 */
bool parseNumber(const string& number, int base, ParsedNumber& out) {
    out = ParsedNumber{};
    if (base < 2 || base > 36) return false;

    string text = number;
    // 去掉首尾空白
    size_t b = text.find_first_not_of(" \t\r\n");
    if (b == string::npos) return false;
    size_t e = text.find_last_not_of(" \t\r\n");
    text = text.substr(b, e - b + 1);
    if (text.empty()) return false;

    if (text[0] == '-' || text[0] == '+') {
        out.sign = (text[0] == '-') ? -1 : 1;
        text = text.substr(1);
    }

    string intStr = text, fracStr;
    size_t dot = text.find('.');
    if (dot != string::npos) {
        intStr = text.substr(0, dot);
        fracStr = text.substr(dot + 1);
    }
    // 小数点两侧至少一侧必须有数字；拒绝空串、仅符号、仅小数点等输入。
    // 仍保留 ".5" 与 "5." 这两种合法小数写法。
    if (intStr.empty() && fracStr.empty()) return false;
    if (intStr.empty()) intStr = "0";

    // 整数部分：Horner 求值（超出 long long 范围视为非法输入，避免有符号溢出 UB）
    for (char c : intStr) {
        size_t pos = DIGITS.find((char)toupper((unsigned char)c));
        if (pos == string::npos || (int)pos >= base) return false;
        if (out.intPart > (LLONG_MAX - (long long)pos) / base) return false;
        out.intPart = out.intPart * base + (long long)pos;
    }
    // 小数部分：分子按 Horner 累乘累加，分母同步乘以源进制，保留所有输入位
    for (char c : fracStr) {
        size_t pos = DIGITS.find((char)toupper((unsigned char)c));
        if (pos == string::npos || (int)pos >= base) return false;
        out.fracNum.mulSmall((unsigned)base);
        out.fracNum.addSmall((unsigned)pos);
        out.fracDen.mulSmall((unsigned)base);
    }
    return true;
}

/**
 * 把解析结果格式化为目标进制字符串。
 */
string formatNumber(const ParsedNumber& parsed, int base) {
    if (base < 2 || base > 36) return "ERROR: Invalid base!";

    string digits;
    long long n = parsed.intPart;
    if (n == 0) {
        digits = "0";
    } else {
        while (n > 0) {
            digits += DIGITS[n % base];
            n /= base;
        }
        reverse(digits.begin(), digits.end());
    }

    // 小数部分：分子反复乘目标进制，商即下一位数字，余数继续。
    // 与 Python/JS 版完全相同：余数为零提前结束，最多输出 15 位。
    BigUint num = parsed.fracNum;
    if (!num.isZero()) {
        digits += '.';
        int precision = 15;  // 小数位输出上限
        while (!num.isZero() && precision > 0) {
            num.mulSmall((unsigned)base);
            int digit = 0;
            for (int d = base - 1; d >= 1; --d) {
                BigUint scaled = parsed.fracDen;
                scaled.mulSmall((unsigned)d);
                if (scaled.compare(num) <= 0) {
                    digit = d;
                    num.sub(scaled);
                    break;
                }
            }
            digits += DIGITS[digit];
            --precision;
        }
    }
    if (digits == "0") return "0";  // -0 规范化为 0
    return (parsed.sign < 0 ? "-" : "") + digits;
}

/**
 * 任意进制互转（2-36），支持负数与小数。
 */
string baseToBase(const string& number, int srcBase, int dstBase) {
    if (srcBase < 2 || srcBase > 36 || dstBase < 2 || dstBase > 36) {
        return "ERROR: Invalid base!";
    }
    ParsedNumber parsed;
    if (!parseNumber(number, srcBase, parsed)) return "ERROR: Invalid input!";
    return formatNumber(parsed, dstBase);
}

/** 内置测试：返回是否全部通过。 */
bool runTests() {
    struct Case { string number; int src; int dst; string expected; };
    vector<Case> cases = {
        {"0", 10, 16, "0"},
        {"255", 10, 16, "FF"},
        {"FF", 16, 10, "255"},
        {"100110", 3, 16, "FF"},
        {"-123", 10, 2, "-1111011"},
        {"-FF", 16, 10, "-255"},
        {"0.5", 10, 2, "0.1"},
        {"10.5", 10, 16, "A.8"},
        {"-0.5", 10, 2, "-0.1"},
        // 小数点边界的合法写法
        {".5", 10, 2, "0.1"},
        {"5.", 10, 2, "101"},
        // 循环小数：必须靠精确有理数才能逐位一致，浮点会放大误差导致末位漂移
        {"0.1", 10, 2, "0.000110011001100"},
        {"-0.1", 10, 2, "-0.000110011001100"},
        {"0.1", 10, 3, "0.002200220022002"},
        // 极小数：15 位截断后为目标进制的 0；十进制目标则保留有效数字
        {"0.0000000000001", 10, 2, "0.000000000000000"},
        {"0.0000000000001", 10, 10, "0.0000000000001"},
        // 超过 2^53 的大整数（long long 仍精确；py/js 版用 int/BigInt）
        {"9007199254740993", 10, 16, "20000000000001"},
        // 超出 long long 范围（2^63）→ 非法输入
        {"9223372036854775808", 10, 10, "ERROR: Invalid input!"},
        {"2", 2, 10, "ERROR: Invalid input!"},
        {"12G", 16, 10, "ERROR: Invalid input!"},
        // 没有数字、重复符号或重复小数点
        {"", 10, 16, "ERROR: Invalid input!"},
        {"+", 10, 16, "ERROR: Invalid input!"},
        {"-", 10, 16, "ERROR: Invalid input!"},
        {".", 10, 16, "ERROR: Invalid input!"},
        {"-.", 10, 16, "ERROR: Invalid input!"},
        {"+.", 10, 16, "ERROR: Invalid input!"},
        {"1..2", 10, 16, "ERROR: Invalid input!"},
        {"++1", 10, 16, "ERROR: Invalid input!"},
        // 进制越界
        {"255", 10, 99, "ERROR: Invalid base!"},
        {"FF", 99, 10, "ERROR: Invalid base!"},
    };
    int failed = 0;
    for (const auto& c : cases) {
        string got = baseToBase(c.number, c.src, c.dst);
        bool ok = got == c.expected;
        if (!ok) ++failed;
        cout << "  [" << (ok ? "PASS" : "FAIL") << "] " << c.number
             << " (" << c.src << "->" << c.dst << "): " << got
             << (ok ? "" : " (expected " + c.expected + ")") << endl;
    }
    cout << "共 " << cases.size() << " 个用例，失败 " << failed << " 个。" << endl;
    return failed == 0;
}

int main(int argc, char* argv[]) {
    if (argc == 2 && string(argv[1]) == "--test") {
        return runTests() ? 0 : 1;
    }
    if (argc == 4) {
        // 进制参数只接受纯数字串：strtol 会放行 "16abc"（尾部垃圾）与
        // " 16"（前导空白），与 Python/JS 版的 CLI 语义不一致
        auto digitsOnly = [](const char* s) {
            return s[0] != '\0' && s[strspn(s, "0123456789")] == '\0';
        };
        if (!digitsOnly(argv[2]) || !digitsOnly(argv[3])) {
            cout << "ERROR: Invalid base!" << endl;
            return 2;
        }
        // 先按 long 校验 2..36 再收窄为 int，避免 64 位 LP64 平台上 2^32+10 截断回绕成 10
        long srcVal = strtol(argv[2], nullptr, 10);
        long dstVal = strtol(argv[3], nullptr, 10);
        if (srcVal < 2 || srcVal > 36 || dstVal < 2 || dstVal > 36) {
            cout << "ERROR: Invalid base!" << endl;
            return 2;
        }
        int srcBase = static_cast<int>(srcVal);
        int dstBase = static_cast<int>(dstVal);
        string result = baseToBase(argv[1], srcBase, dstBase);
        cout << result << endl;
        return result.rfind("ERROR", 0) == 0 ? 1 : 0;
    }

    // 交互模式
    string num;
    int srcBase = 0, dstBase = 0;
    cout << "========== Any Base to Any Base Converter ==========" << endl;
    cout << "Enter number: ";
    if (!(cin >> num)) {
        return 1;
    }
    cout << "Enter source base (2-36): ";
    if (!(cin >> srcBase) || srcBase < 2 || srcBase > 36) {
        cout << "ERROR: Invalid base!" << endl;
        return 2;
    }
    cout << "Enter target base (2-36): ";
    if (!(cin >> dstBase) || dstBase < 2 || dstBase > 36) {
        cout << "ERROR: Invalid base!" << endl;
        return 2;
    }

    auto start = chrono::high_resolution_clock::now();
    string result = baseToBase(num, srcBase, dstBase);
    auto end = chrono::high_resolution_clock::now();
    auto duration = chrono::duration_cast<chrono::nanoseconds>(end - start);

    cout << "\nResult: " << result << endl;
    cout << "Execution time: " << duration.count() << " nanoseconds" << endl;

    cout << "\nTime Complexity Analysis:" << endl;
    cout << "- parseNumber: O(n)  (n = length of input string)" << endl;
    cout << "- formatNumber: O(log_b m)  (m = decimal value, b = target base)" << endl;
    cout << "- Total: O(n + log_b m)" << endl;
    return result.rfind("ERROR", 0) == 0 ? 1 : 0;
}
