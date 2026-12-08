"""Kho dãy "Quy luật nào đây": 5 mức, mỗi mức nhiều họ quy luật khác nhau, đáp án tự tính.
Mỗi phần tử: (dãy hiển thị, đáp án, mô tả quy luật, mức). Trong một mức, các họ xen kẽ nhau (liên tiếp không cùng họ).
Số không lớn (<= 800), quy luật có ý nghĩa, đáp án duy nhất theo quy luật được mô tả."""
import random

PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97]
EN = [chr(65 + i) for i in range(26)]
VN = ['A', 'Ă', 'Â', 'B', 'C', 'D', 'Đ', 'E', 'Ê', 'G', 'H', 'I', 'K', 'L', 'M', 'N', 'O', 'Ô', 'Ơ', 'P', 'Q', 'R', 'S', 'T', 'U', 'Ư', 'V', 'X', 'Y']
MAXV = 800


def _ok(vals): return all(isinstance(v, str) or 0 <= v <= MAXV for v in vals)


def _mk(full, n_show, rule, lv):
    """full = toàn bộ dãy, hiển thị n_show số đầu, đáp án là số tiếp theo."""
    if len(full) <= n_show or not _ok(full[:n_show + 1]): return None
    return (full[:n_show], full[n_show], rule, lv)


def _dsum(n): return sum(int(c) for c in str(n))


def _level1():
    F = {k: [] for k in 'abcde'}
    for m in range(3, 10):
        for st in range(1, 7):
            F['a'].append(_mk([m * (st + i) for i in range(6)], 5, f'các bội của {m}: mỗi số hơn số trước {m}', 1))
    for a in range(40, 100, 7):
        for d in (4, 6, 7, 8, 9):
            F['b'].append(_mk([a - d * i for i in range(6)], 5, f'giảm {d} mỗi lần', 1))
    for a in (1, 2, 3, 4, 5):
        for q in (2, 3):
            F['c'].append(_mk([a * q ** i for i in range(7)], 5, f'nhân {q} mỗi lần', 1))
    for st in range(0, 10):
        for d in (2, 3):
            F['d'].append(_mk([EN[st + d * i] for i in range(6) if st + d * i < 26], 4, f'chữ cái cách nhau {d - 1} chữ trong bảng A, B, C…', 1))
    for a in range(5, 40, 6):
        F['e'].append(_mk([a, a + 1, a + 3, a + 6, a + 10, a + 15], 5, 'cộng thêm 1, 2, 3, 4, 5…', 1))
    return F


def _level2():
    F = {k: [] for k in 'abcdef'}
    for a in range(1, 10):
        for d in (1, 2, 3):
            s = [a]
            for i in range(6): s.append(s[-1] + d + i)
            F['a'].append(_mk(s, 5, f'cộng thêm {d}, {d + 1}, {d + 2}, {d + 3}… (số cộng tăng dần 1 mỗi lần)', 2))
    for a, m, c in [(1, 2, 1), (2, 2, 1), (1, 2, -1), (3, 2, -1), (1, 3, 1), (2, 3, -1), (1, 3, -1), (4, 2, -2), (2, 3, 1), (1, 4, 1)]:
        s = [a]
        for i in range(6): s.append(s[-1] * m + c)
        F['b'].append(_mk(s, 5, f'nhân {m} rồi {"cộng" if c > 0 else "trừ"} {abs(c)}', 2))
    for i0 in range(0, 12):
        F['c'].append(_mk(PRIMES[i0:i0 + 7], 5, 'các số nguyên tố liên tiếp', 2))
    for a in range(1, 8): F['d'].append(_mk([(a + i) ** 2 for i in range(7)], 5, 'các số chính phương liên tiếp', 2))
    for a in range(1, 4): F['d'].append(_mk([(a + i) ** 3 for i in range(7)], 4, 'các số lập phương liên tiếp', 2))
    for a in range(1, 8): F['d'].append(_mk([(a + i) * (a + i + 1) // 2 for i in range(7)], 5, 'các số tam giác (1, 3, 6, 10…)', 2))
    for c in (1, 2, 3, -1, -2, 0):
        for a in range(1, 4): F['e'].append(_mk([(a + i) ** 2 + c for i in range(7)], 5, f'số thứ n bằng n² {"+" if c > 0 else "−"} {abs(c)} (tính từ n = {a})' if c else f'n² (tính từ n = {a})', 2))
    for a in range(1, 6): F['f'].append(_mk([(a + i) * (a + i + 1) for i in range(7)], 5, 'tích hai số liên tiếp: 1×2, 2×3, 3×4…', 2))
    return F


def _level3():
    F = {k: [] for k in 'abcde'}
    for x in range(1, 5):
        for y in range(2, 9):
            if x != y:
                s = [x, y]
                while len(s) < 8: s.append(s[-1] + s[-2])
                F['a'].append(_mk(s, 6, 'mỗi số bằng tổng hai số đứng trước', 3))
    for a in (1, 2, 3, 4, 5, 6):
        for d1 in (2, 3, 4):
            for b, d2 in ((30, -3), (25, -2), (40, -4), (12, 3), (50, -5)):
                s = []
                for i in range(4): s += [a + d1 * i, b + d2 * i]
                F['b'].append(_mk(s, 6, f'hai dãy đan xen: số đứng ở vị trí lẻ tăng {d1}, số ở vị trí chẵn {"giảm" if d2 < 0 else "tăng"} {abs(d2)}', 3))
    for a, o1, o2 in [(1, ('x', 2), ('+', 1)), (2, ('x', 2), ('-', 1)), (1, ('x', 3), ('+', 2)), (3, ('+', 2), ('x', 2)), (2, ('+', 3), ('x', 2)), (1, ('+', 2), ('x', 3)),
                      (4, ('-', 1), ('x', 2)), (2, ('x', 2), ('+', 3)), (1, ('x', 2), ('+', 2)), (5, ('+', 1), ('x', 3))]:
        s = [a]
        for i in range(7):
            op, v = o1 if i % 2 == 0 else o2
            s.append(s[-1] * v if op == 'x' else s[-1] + v if op == '+' else s[-1] - v)
        nm = lambda o: f'nhân {o[1]}' if o[0] == 'x' else f'cộng {o[1]}' if o[0] == '+' else f'trừ {o[1]}'
        F['c'].append(_mk(s, 6, f'lần lượt {nm(o1)}, rồi {nm(o2)}, cứ thế lặp lại', 3))
    for a in range(1, 30, 2):
        s = [a]
        for i in range(7): s.append(s[-1] + _dsum(s[-1]))
        F['d'].append(_mk(s, 6, 'mỗi số bằng số trước cộng với tổng các chữ số của số trước', 3))
    for st in range(0, 18, 2):
        for d in (2, 3):
            L = [VN[st + d * i] for i in range(6) if st + d * i < len(VN)]
            F['e'].append(_mk(L, 4, f'các chữ cái cách nhau {d - 1} chữ trong bảng chữ cái tiếng Việt (A, Ă, Â, B, C, D, Đ…)', 3))
    return F


def _level4():
    F = {k: [] for k in 'abcdef'}
    for a in range(2, 7):
        s = [a]; d = 1
        for i in range(7): s.append(s[-1] + d); d *= 2
        F['a'].append(_mk(s, 6, 'cộng thêm 1, 2, 4, 8… (số cộng nhân đôi mỗi lần)', 4))
    for st in [(1, 1, 1), (0, 1, 1), (1, 1, 2), (1, 2, 3), (2, 1, 1), (1, 0, 1), (0, 0, 1), (1, 2, 2), (2, 2, 1), (0, 1, 2), (1, 3, 2)]:
        s = list(st)
        while len(s) < 9: s.append(s[-1] + s[-2] + s[-3])
        F['b'].append(_mk(s, 6, 'mỗi số bằng tổng ba số đứng trước', 4))
    for a in range(1, 6):
        for q in (2, 3):
            for b, d in ((40, -3), (30, -2), (60, -5), (9, 4)):
                s = []
                for i in range(4): s += [a * q ** i, b + d * i]
                F['c'].append(_mk(s, 6, f'hai dãy đan xen: vị trí lẻ nhân {q}, vị trí chẵn {"giảm" if d < 0 else "tăng"} {abs(d)}', 4))
    for a in (2, 3, 4, 5, 6, 7):
        s = [a]
        for i in range(1, 7): s.append(s[-1] * 2 - i)
        F['d'].append(_mk(s, 5, 'nhân 2 rồi lần lượt trừ 1, trừ 2, trừ 3…', 4))
    for a in range(1, 7):
        F['e'].append(_mk([(a + i) ** 3 - (a + i) for i in range(7)], 5, 'số thứ n bằng n³ − n (tính từ n = ' + str(a) + ')', 4))
        F['e'].append(_mk([(a + i) ** 3 + 1 for i in range(7)], 5, 'số thứ n bằng n³ + 1 (tính từ n = ' + str(a) + ')', 4))
    for st in range(0, 12):
        a = PRIMES[st]
        F['f'].append(_mk([x for i in range(5) for x in (PRIMES[st + i], PRIMES[st + i] * 2)][:7], 6, 'xen kẽ: số nguyên tố liên tiếp, và gấp đôi của nó', 4))
    return F


def _level5():
    F = {k: [] for k in 'abcdefg'}
    F['a'].append(_mk([1, 1, 2, 6, 24, 120, 720], 5, 'nhân lần lượt với 1, 2, 3, 4, 5… (giai thừa)', 5))
    F['a'].append(_mk([1, 2, 6, 24, 120, 720], 4, 'nhân lần lượt với 2, 3, 4, 5… (giai thừa)', 5))
    F['a'].append(_mk([2, 2, 4, 12, 48, 240], 5, 'nhân lần lượt với 1, 2, 3, 4, 5…', 5))
    F['a'].append(_mk([3, 3, 6, 18, 72, 360], 5, 'nhân lần lượt với 1, 2, 3, 4, 5…', 5))
    for a in range(1, 5):
        F['b'].append(_mk([sum((a + j) ** 2 for j in range(i + 1)) for i in range(7)], 5, 'cộng dồn các số chính phương liên tiếp'.replace('liên tiếp', f'liên tiếp bắt đầu từ {a}²'), 5))
    F['b'].append(_mk([sum((1 + j) ** 3 for j in range(i + 1)) for i in range(6)], 4, 'cộng dồn các số lập phương 1³, 2³, 3³…', 5))
    F['b'].append(_mk([sum((j + 1) * (j + 2) // 2 for j in range(i + 1)) for i in range(7)], 5, 'cộng dồn các số tam giác 1, 3, 6, 10…', 5))
    for c in (1, 2, 3):
        F['c'].append(_mk([2 ** i - c * i for i in range(1, 9)] if c < 3 else [2 ** i - c * i for i in range(4, 12)], 5, f'số thứ n bằng 2ⁿ − {c}n' if c < 3 else 'số thứ n bằng 2ⁿ − 3n (tính từ n = 4)', 5))
        F['c'].append(_mk([2 ** i + c * i for i in range(1, 9)], 5, f'số thứ n bằng 2ⁿ + {c}n', 5))
    for k in range(1, 7):
        F['d'].append(_mk([f'{(k + i)}{EN[k - 1 + i]}' for i in range(6)], 4, 'số tăng 1 và chữ cái đi tiếp theo bảng A, B, C… (cả hai cùng tăng)', 5))
        F['d'].append(_mk([f'{EN[k - 1 + 2 * i]}{2 * (k + i)}' for i in range(6) if k - 1 + 2 * i < 26], 4, 'chữ cái cách nhau 1 chữ, số đi kèm tăng 2', 5))
    for s0 in range(1, 7):
        for a, b, c in ((2, 3, 1), (3, 2, 1), (1, 2, 1), (4, 2, 3)):
            s = [s0]
            for i in range(8):
                s.append(s[-1] + a if i % 3 == 0 else s[-1] * b if i % 3 == 1 else s[-1] - c)
            F['e'].append(_mk(s, 7, f'lần lượt cộng {a}, nhân {b}, trừ {c}, rồi lặp lại', 5))
    for a in range(1, 6):
        for d in (1, 2):
            s = [a]
            for i in range(7): s.append(s[-1] + (i + 1) ** 2 * d)
            F['f'].append(_mk(s, 6, f'cộng thêm ' + ', '.join(str((i + 1) ** 2 * d) for i in range(4)) + '… (các số chính phương' + (' gấp đôi)' if d == 2 else ')'), 5))
    for st in range(0, 6):
        F['g'].append(_mk([PRIMES[st + i] + (i + 1) for i in range(7)], 5, 'các số nguyên tố liên tiếp, cộng lần lượt thêm 1, 2, 3, 4…', 5))
    return F


_BUILD = {0: _level1, 1: _level2, 2: _level3, 3: _level4, 4: _level5}


_CACHE = {}
PATTERN = [2, 3, 1, 4, 3, 5, 4, 2]  # mức hiển thị theo lượt (1..5): mức 1 ít nhất, mức 3-4 nhiều


def pool(k):
    if not _CACHE:
        seen = set()
        for kk in range(5): _CACHE[kk] = _pool(kk, seen)
    return _CACHE[k]


def _pool(k, gseen):
    """Kho mức k (0..4): các họ xen kẽ nhau, mỗi họ xáo cố định; không trùng (dãy, đáp án)."""
    F = _BUILD[k]()
    rnd = random.Random(7000 + k)
    fam = []
    for name in sorted(F):
        L = [x for x in F[name] if x]; seen = set(); U = []
        for x in L:
            key = (str(x[0][0]), str(x[1]))
            k2 = ('L', str(x[0][-1]), str(x[1]))
            if key not in seen and key not in gseen and k2 not in gseen: seen.add(key); seen.add(k2); U.append(x)
        rnd.shuffle(U); fam.append(U)
    for U in fam:
        for x in U: gseen.add((str(x[0][0]), str(x[1]))); gseen.add(('L', str(x[0][-1]), str(x[1])))
    out = []
    while any(fam):
        for U in sorted([u for u in fam if u], key=lambda u: -len(u)):
            out.append(U.pop())
    # tránh hai dãy liền nhau cùng số đầu
    for i in range(1, len(out)):
        if str(out[i][0][0]) == str(out[i - 1][0][0]):
            for j in range(i + 1, len(out)):
                if str(out[j][0][0]) != str(out[i - 1][0][0]): out[i], out[j] = out[j], out[i]; break
    return out
