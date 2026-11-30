#!/usr/bin/env python3
"""
מחולל שאלות לנושאים שאפשר לחשב: סדרות מספרים, בעיות בחשבון, צורות ודפוסים, היגיון.
כל תשובה מחושבת בקוד. המחולל דטרמיניסטי (seed קבוע), כך שהרצה חוזרת נותנת אותן שאלות.

שימוש: python3 gen_bank.py <existing_questions.js> <out.json>
"""
import json, random, re, subprocess, sys, itertools
from fractions import Fraction

R = random.Random(20261130)
DAYS = ['ראשון', 'שני', 'שלישי', 'רביעי', 'חמישי', 'שישי', 'שבת']
BOYS = ['אורי', 'נועם', 'יואב', 'עומר', 'איתי', 'רון', 'גיא', 'דניאל', 'תומר', 'אלון', 'ליאור', 'עידו', 'אריאל', 'יונתן', 'בן', 'אדם']
GIRLS = ['נועה', 'מאיה', 'שירה', 'טל', 'יעל', 'רוני', 'הילה', 'מיכל', 'עדי', 'ליה', 'דנה', 'אביגיל', 'תמר', 'אור']


def neg(x):
    """מספר שלילי כתוב עם המינוס בסוף, כמו בשאר המאגר (מתאים לקריאה מימין לשמאל)."""
    if isinstance(x, float) and x.is_integer():
        x = int(x)
    return f"{-x}-" if x < 0 else str(x)


def opts(ans, cands, fmt=str):
    """בונה 4 תשובות: הנכונה ועוד 3 מסיחים שונים."""
    out = [fmt(ans)]
    for c in cands:
        s = fmt(c)
        if s not in out:
            out.append(s)
        if len(out) == 4:
            return out
    k = 1
    while len(out) < 4:
        for c in (ans + k, ans - k) if isinstance(ans, int) else ():
            s = fmt(c)
            if s not in out and len(out) < 4:
                out.append(s)
        k += 1
        if k > 50:
            break
    assert len(out) == 4, (ans, cands)
    return out


# ============================================================
# סדרות מספרים
# ============================================================
def fits_rule(full):
    """האם סדרה מתאימה לאחד החוקים הנפוצים? משמש לבדוק שמסיח לא מתאים גם הוא לחוק."""
    n = len(full)
    d = [full[k + 1] - full[k] for k in range(n - 1)]
    dd = [d[k + 1] - d[k] for k in range(len(d) - 1)]
    tests = []
    if len(d) >= 3: tests.append(len(set(d)) == 1)
    if len(dd) >= 3: tests.append(len(set(dd)) == 1)
    if n >= 5:
        tests.append(all(full[k] == full[k - 1] + full[k - 2] for k in range(2, n)))
    for a in range(-3, 6):
        for b in range(-6, 7):
            if a == 1 and b == 0: continue
            if n >= 4 and all(full[k + 1] == full[k] * a + b for k in range(n - 1)):
                tests.append(True)
    return any(tests)


def num_items():
    items = []
    seen = set()

    def add(l, seq, ans, e):
        key = tuple(seq)
        if key in seen: return
        full = list(seq) + [ans]
        # מסיחים: טעויות אופייניות
        d = seq[-1] - seq[-2]
        cands = [seq[-1] + d, ans + 1, ans - 1, ans + 2, ans - 2, ans + d, ans - d, ans * 2, ans + 3]
        good = []
        for c in cands:
            if c == ans or c in good: continue
            if fits_rule(list(seq) + [c]): continue
            good.append(c)
        if len(good) < 3: return
        R.shuffle(good)
        seen.add(key)
        items.append(dict(t='num', l=l, q=', '.join(neg(x) for x in seq) + ', ?',
                          a=[neg(ans)] + [neg(x) for x in good[:3]], e=e))

    # --- קל ---
    for _ in range(40):
        a, dd = R.randint(1, 30), R.choice([2, 3, 4, 5, 6, 8, 9, 11, 12, 15])
        s = [a + dd * i for i in range(5)]
        add(1, s, s[-1] + dd, f'מוסיפים {dd} בכל צעד: {s[-1]} + {dd} = {s[-1] + dd}.')
        a = R.randint(60, 120); dd = R.choice([3, 4, 6, 7, 9, 11])
        s = [a - dd * i for i in range(5)]
        add(1, s, s[-1] - dd, f'מורידים {dd} בכל צעד: {s[-1]} − {dd} = {s[-1] - dd}.')
        a, r = R.choice([1, 2, 3, 5]), R.choice([2, 3])
        s = [a * r ** i for i in range(5)]
        add(1, s, s[-1] * r, f'כופלים ב-{r} בכל צעד: {s[-1]} × {r} = {s[-1] * r}.')
    # --- בינוני ---
    for _ in range(60):
        a, d0 = R.randint(1, 20), R.randint(1, 4)
        s = [a]
        for i in range(5): s.append(s[-1] + d0 + i)
        add(2, s, s[-1] + d0 + 5, f'ההפרשים גדלים ב-1: {", ".join(str(d0 + i) for i in range(5))}, ולכן ההפרש הבא הוא {d0 + 5}: {s[-1]} + {d0 + 5} = {s[-1] + d0 + 5}.')
        a, p, m = R.randint(5, 30), R.randint(3, 9), R.randint(1, 5)
        if p == m: continue
        s = [a]
        for i in range(5): s.append(s[-1] + (p if i % 2 == 0 else -m))
        nxt = s[-1] + (p if 5 % 2 == 0 else -m)
        add(2, s, nxt, f'מוסיפים {p}, מורידים {m}, וחוזר חלילה. עכשיו מורידים {m}: {s[-1]} − {m} = {nxt}.')
        a, b = R.randint(1, 6), R.randint(2, 8)
        s = [a, b]
        for i in range(4): s.append(s[-1] + s[-2])
        add(2, s, s[-1] + s[-2], f'כל מספר הוא סכום של שני המספרים שלפניו: {s[-2]} + {s[-1]} = {s[-1] + s[-2]}.')
        a1, d1, a2, d2 = R.randint(1, 10), R.randint(2, 5), R.randint(20, 60), R.choice([-3, -2, 5, 10])
        s = []
        for i in range(3): s += [a1 + d1 * i, a2 + d2 * i]
        nxt = a1 + d1 * 3
        add(2, s, nxt, f'שתי סדרות משתלבות: {", ".join(str(a1 + d1 * i) for i in range(3))} (מוסיפים {d1}) ו-{", ".join(neg(a2 + d2 * i) for i in range(3))}. עכשיו התור של הסדרה הראשונה: {nxt}.')
        c = R.randint(-3, 5); st = R.randint(1, 3)
        s = [n * n + c for n in range(st, st + 5)]
        nn = st + 5
        add(2, s, nn * nn + c, f'אלה מספרים ריבועיים {"ועוד " + str(c) if c > 0 else ("פחות " + str(-c) if c < 0 else "")}: {nn}×{nn}{"+" + str(c) if c > 0 else ("−" + str(-c) if c < 0 else "")} = {nn * nn + c}.'.replace('  ', ' '))
        k, c = 2, R.choice([-1, 1, 2, -2, 3])
        a = R.randint(2, 6)
        s = [a]
        for i in range(4): s.append(s[-1] * k + c)
        add(2, s, s[-1] * k + c, f'כופלים ב-2 ו{"מוסיפים " + str(c) if c > 0 else "מורידים " + str(-c)}: {s[-1]} × 2 {"+" if c > 0 else "−"} {abs(c)} = {s[-1] * k + c}.')
    # --- קשה ---
    for _ in range(80):
        # ההפרשים גדלים ב-2 או 3 (הפרש שני קבוע)
        a, d0, g = R.randint(1, 15), R.randint(1, 5), R.choice([2, 3, 4])
        s = [a]; diffs = []
        for i in range(5): diffs.append(d0 + g * i); s.append(s[-1] + diffs[-1])
        nd = d0 + g * 5
        add(3, s, s[-1] + nd, f'ההפרשים הם {", ".join(map(str, diffs))}: כל הפרש גדול ב-{g} מהקודם. ההפרש הבא הוא {nd}: {s[-1]} + {nd} = {s[-1] + nd}.')
        # ההפרשים מוכפלים
        a, d0, r = R.randint(1, 20), R.randint(1, 3), R.choice([2, 3])
        s = [a]; diffs = []
        for i in range(4): diffs.append(d0 * r ** i); s.append(s[-1] + diffs[-1])
        nd = d0 * r ** 4
        add(3, s, s[-1] + nd, f'ההפרשים הם {", ".join(map(str, diffs))}: כל הפרש מוכפל ב-{r}. ההפרש הבא הוא {nd}: {s[-1]} + {nd} = {s[-1] + nd}.')
        # ×3 ועוד/פחות
        c = R.choice([-2, -1, 1, 2]); a = R.randint(1, 4)
        s = [a]
        for i in range(4): s.append(s[-1] * 3 + c)
        add(3, s, s[-1] * 3 + c, f'כופלים ב-3 ו{"מוסיפים " + str(c) if c > 0 else "מורידים " + str(-c)}: {s[-1]} × 3 {"+" if c > 0 else "−"} {abs(c)} = {s[-1] * 3 + c}.')
        # סכום שלושה קודמים
        a, b, c3 = R.randint(0, 3), R.randint(1, 3), R.randint(1, 4)
        s = [a, b, c3]
        for i in range(3): s.append(s[-1] + s[-2] + s[-3])
        add(3, s, s[-1] + s[-2] + s[-3], f'כל מספר הוא סכום של שלושת המספרים שלפניו: {s[-3]} + {s[-2]} + {s[-1]} = {s[-1] + s[-2] + s[-3]}.')
        # הפרשים ריבועיים
        a, st = R.randint(1, 10), R.randint(1, 2)
        s = [a]; diffs = []
        for i in range(st, st + 4): diffs.append(i * i); s.append(s[-1] + i * i)
        nd = (st + 4) ** 2
        add(3, s, s[-1] + nd, f'ההפרשים הם מספרים ריבועיים: {", ".join(map(str, diffs))}. ההפרש הבא הוא {nd}: {s[-1]} + {nd} = {s[-1] + nd}.')
        # מכפלה בגורם עולה
        a, st = R.randint(1, 3), R.randint(1, 2)
        s = [a]
        for i in range(st, st + 4): s.append(s[-1] * i)
        add(3, s, s[-1] * (st + 4), f'כופלים ב-{st}, ב-{st + 1}, ב-{st + 2}, ב-{st + 3}, ועכשיו ב-{st + 4}: {s[-1]} × {st + 4} = {s[-1] * (st + 4)}.')
        # ×2 ו-+k מתחלפים
        a, k = R.randint(1, 6), R.randint(1, 5)
        s = [a]
        for i in range(5): s.append(s[-1] * 2 if i % 2 == 0 else s[-1] + k)
        nxt = s[-1] * 2
        add(3, s, nxt, f'כופלים ב-2, מוסיפים {k}, וחוזר חלילה. עכשיו כופלים ב-2: {s[-1]} × 2 = {nxt}.')
        # ההפרשים הם מספרים ראשוניים
        a = R.randint(1, 20); pr = [2, 3, 5, 7, 11, 13]
        s = [a]
        for p_ in pr[:5]: s.append(s[-1] + p_)
        add(3, s, s[-1] + 13, f'ההפרשים הם המספרים הראשוניים 2, 3, 5, 7, 11, ולכן ההפרש הבא הוא 13: {s[-1]} + 13 = {s[-1] + 13}.')
    return items


# ============================================================
# בעיות בחשבון
# ============================================================
def math_items():
    items, seen = [], set()

    def add(l, q, ans, cands, e, fmt=str):
        if q in seen: return
        seen.add(q)
        items.append(dict(t='math', l=l, q=q, a=opts(ans, cands, fmt), e=e))

    sh = lambda x: f'{neg(x)} ש"ח'
    # --- קל ---
    for _ in range(25):
        p, base = R.choice([10, 20, 25, 50, 75]), R.choice([40, 60, 80, 120, 160, 200, 240, 400])
        ans = base * p // 100
        if base * p % 100: continue
        add(1, f'כמה זה {p}% מ-{base}?', ans, [ans * 2, ans + 10, base - ans, p], f'{p}% מ-{base} = {base} × {p} : 100 = {ans}.')
        n, d, base = R.choice([2, 3, 3, 4, 5]), R.choice([4, 5, 6, 8, 10]), R.choice([24, 30, 40, 60, 80, 120])
        if n >= d or base % d: continue
        ans = base // d * n
        add(1, f'כמה זה {n}/{d} מ-{base}?', ans, [base // d, ans + base // d, base - ans, n * d], f'{base} : {d} = {base // d}, ועוד כפול {n}: {ans}.')
        a, b = R.randint(3, 15), R.randint(4, 12)
        add(1, f'מלבן שאורכו {a} ס"מ ורוחבו {b} ס"מ. מה השטח שלו?', a * b, [2 * (a + b), a + b, a * b + a, a * b - b],
            f'שטח מלבן = אורך × רוחב: {a} × {b} = {a * b} סמ"ר.', lambda x: f'{x} סמ"ר')
        price, k = R.choice([12, 15, 18, 25, 35, 45]), R.randint(3, 7)
        add(1, f'מחברת עולה {price} ש"ח. כמה יעלו {k} מחברות?', price * k, [price * (k - 1), price * (k + 1), price + k], f'{price} × {k} = {price * k}.', sh)
        x, y = R.randint(5, 30), R.randint(10, 40)
        add(1, f'כמה זה ‎({x}-) + {y}?', y - x, [x - y, x + y, -(x + y)], f'מתחילים ב-{x}- ומוסיפים {y}: התוצאה {neg(y - x)}.', neg)
        a1, a2 = R.choice([30, 40, 45, 50, 60, 70]), R.choice([35, 40, 55, 65, 80])
        if a1 + a2 >= 170: continue
        add(1, f'במשולש יש זווית של {a1}° וזווית של {a2}°. מה הזווית השלישית?', 180 - a1 - a2, [360 - a1 - a2, a1 + a2, 90, 180 - a1], f'סכום הזוויות במשולש הוא 180°: 180 − {a1} − {a2} = {180 - a1 - a2}°.', lambda x: f'{x}°')
    # --- בינוני ---
    for _ in range(40):
        old = R.choice([40, 50, 60, 80, 100, 120, 150, 200, 250])
        pc = R.choice([10, 20, 25, 30, 40, 50])
        new = old + old * pc // 100
        if old * pc % 100: continue
        add(2, f'מחיר עלה מ-{old} ש"ח ל-{new} ש"ח. בכמה אחוזים עלה?', pc, [new - old, pc + 10, pc - 5 if pc > 5 else pc + 5, 100 - pc], f'המחיר עלה ב-{new - old} ש"ח. {new - old} מתוך {old} זה {pc}%.', lambda x: f'{x}%')
        a, x, b = R.randint(2, 9), R.randint(2, 15), R.randint(1, 20)
        c = a * x + b
        add(2, f'פתרו: {a}x + {b} = {c}', x, [x + 1, c - b, (c + b) // a, x - 1], f'מורידים {b} משני הצדדים: {a}x = {c - b}, ולכן x = {x}.', lambda v: f'x = {v}')
        a, x, b = R.randint(2, 6), R.randint(4, 15), R.randint(1, 4)
        c = a * (x - b)
        add(2, f'פתרו: {a}(x − {b}) = {c}', x, [c // a, x - 2 * b, x + 1, c - b], f'מחלקים ב-{a}: x − {b} = {c // a}, ולכן x = {x}.', lambda v: f'x = {v}')
        v, t = R.choice([40, 45, 50, 60, 70, 80, 90]), R.choice([2, 3, 4, 5])
        add(2, f'רכב נסע {v * t} ק"מ ב-{t} שעות. מה המהירות הממוצעת?', v, [v * t * t, v + 10, v - 10, v * 2], f'מהירות = מרחק : זמן: {v * t} : {t} = {v}.', lambda x: f'{x} קמ"ש')
        p, q, k = R.randint(2, 5), R.randint(2, 7), R.randint(2, 8)
        if p == q: continue
        add(2, f'היחס בין בנים לבנות בחוג הוא {p}:{q}. בחוג יש {(p + q) * k} ילדים. כמה בנות?', q * k, [p * k, (p + q) * k - p, q * k + k, q + k], f'{p} + {q} = {p + q} חלקים, וכל חלק הוא {(p + q) * k} : {p + q} = {k}. לבנות {q} חלקים: {q * k}.')
        vals = [R.randint(60, 100) for _ in range(3)]
        tgt = R.choice([80, 85, 90])
        need = tgt * 4 - sum(vals)
        if not (50 <= need <= 100): continue
        add(2, f'הציונים של רוני הם {vals[0]}, {vals[1]} ו-{vals[2]}. איזה ציון צריך במבחן הרביעי כדי שהממוצע יהיה {tgt}?', need, [tgt, need + 4, need - 4, sum(vals) // 3], f'צריך סכום של 4 × {tgt} = {tgt * 4}. עכשיו הסכום {sum(vals)}, ולכן חסר {need}.')
        w, l_ = R.randint(3, 12), R.randint(4, 15)
        if w == l_: continue
        add(2, f'השטח של מלבן הוא {w * l_} סמ"ר, והרוחב שלו {w} ס"מ. מה ההיקף?', 2 * (w + l_), [w + l_, w * l_, 2 * w + l_, 4 * l_], f'האורך הוא {w * l_} : {w} = {l_}. ההיקף: 2 × ({l_} + {w}) = {2 * (w + l_)}.', lambda x: f'{x} ס"מ')
        n = R.randint(10, 40); m = 3 * n + 3
        add(2, f'הסכום של שלושה מספרים שלמים עוקבים הוא {m}. מהו הקטן שבהם?', n, [n + 1, n + 2, m // 3 - 2], f'האמצעי הוא {m} : 3 = {n + 1}, ולכן המספרים הם {n}, {n + 1}, {n + 2}.')
        a, b = R.choice([4, 6, 8, 9, 10, 12]), R.choice([6, 9, 10, 14, 15, 16])
        from math import gcd
        if a == b: continue
        lcm = a * b // gcd(a, b)
        add(2, f'אוטובוס אחד יוצא כל {a} דקות ואוטובוס אחר כל {b} דקות. שניהם יצאו יחד עכשיו. בעוד כמה דקות ייצאו שוב יחד?', lcm, [a * b if a * b != lcm else lcm * 2, a + b, max(a, b), lcm // 2 if lcm % 2 == 0 and lcm // 2 not in (a, b) else lcm + a], f'מחפשים את המספר הקטן ביותר שמתחלק גם ב-{a} וגם ב-{b}: {lcm}.')
        price, pc = R.choice([80, 120, 150, 200, 240, 300]), R.choice([10, 15, 20, 25, 30])
        if price * pc % 100: continue
        newp = price - price * pc // 100
        add(2, f'חולצה עולה {price} ש"ח, ויש עליה הנחה של {pc}%. כמה משלמים?', newp, [price * pc // 100, price - pc, newp + 10, price + price * pc // 100], f'{pc}% מ-{price} זה {price * pc // 100}. משלמים {price} − {price * pc // 100} = {newp}.', sh)
    # --- קשה ---
    rates = [(6, 3, 2), (12, 6, 4), (10, 15, 6), (20, 30, 12), (12, 4, 3), (8, 24, 6), (9, 18, 6), (30, 15, 10), (20, 5, 4), (12, 12, 6), (14, 35, 10), (21, 42, 14)]
    for a, b, t in rates:
        add(3, f'צינור אחד ממלא בריכה ב-{a} שעות, וצינור אחר ממלא אותה ב-{b} שעות. כמה זמן ייקח לשניהם יחד?', t, [(a + b) // 2, a + b, min(a, b) - 1 if min(a, b) - 1 != t else t + 1], f'בשעה אחת הראשון ממלא 1/{a} והשני 1/{b}. יחד הם ממלאים 1/{t} בשעה, ולכן {t} שעות.', lambda x: f'{x} שעות')
    speeds = [(60, 40, 48), (30, 60, 40), (20, 30, 24), (90, 60, 72), (45, 90, 60), (40, 10, 16), (80, 120, 96), (12, 6, 8), (100, 25, 40), (70, 30, 42)]
    for v1, v2, avg in speeds:
        d = v1 * v2 // 2 if (v1 * v2) % 2 == 0 else v1 * v2
        d = v1 * v2 // __import__('math').gcd(v1, v2)
        add(3, f'מכונית נסעה {d} ק"מ במהירות {v1} קמ"ש, וחזרה את אותה דרך במהירות {v2} קמ"ש. מה המהירות הממוצעת בכל הדרך?', avg, [(v1 + v2) // 2, v1 + v2, avg + 2], f'הלוך {d // v1} שעות וחזור {d // v2} שעות. {2 * d} ק"מ ב-{d // v1 + d // v2} שעות: {avg} קמ"ש. זה לא הממוצע הפשוט של שתי המהירויות.', lambda x: f'{x} קמ"ש')
    for p1, p2 in [(20, 20), (10, 10), (50, 50), (25, 20), (20, 25), (10, 20), (30, 10), (40, 25)]:
        f = Fraction(100 - p1, 100) * Fraction(100 + p2, 100)
        res = f * 100 - 100
        if res.denominator != 1: continue
        r = int(res)
        desc = 'שווה למחיר המקורי' if r == 0 else (f'גבוה ב-{r}%' if r > 0 else f'נמוך ב-{-r}%')
        q = f'מחיר ירד ב-{p1}%, ואחר כך עלה ב-{p2}%. מה המחיר הסופי בהשוואה למחיר המקורי?'
        wrong = ['שווה למחיר המקורי', f'גבוה ב-{p2 - p1}%' if p2 > p1 else f'נמוך ב-{p1 - p2 + 5}%', f'נמוך ב-{p1}%', f'גבוה ב-{abs(r) + 5}%', f'נמוך ב-{abs(r) + 2}%']
        if q in seen: continue
        seen.add(q)
        o = [desc] + [w for w in wrong if w != desc]
        o = list(dict.fromkeys(o))[:4]
        items.append(dict(t='math', l=3, q=q, a=o, e=f'נניח מחיר 100. אחרי ירידה של {p1}%: {100 - p1}. אחרי עלייה של {p2}%: {float(f * 100):g}. כלומר {desc}.'))
    for _ in range(30):
        k = R.randint(3, 12); p, q = R.choice([(2, 3), (3, 5), (1, 2), (2, 5), (3, 4)]); add_ = (q - p) * k
        add(3, f'בקופסה יש כדורים אדומים וכחולים ביחס {p}:{q}. הוסיפו {add_} כדורים אדומים, ועכשיו יש אותו מספר מכל צבע. כמה כדורים היו בהתחלה?', (p + q) * k, [(p + q) * k + add_, q * k, p * k * 2, (p + q) * k - k], f'נניח {p}×k אדומים ו-{q}×k כחולים. {p}k + {add_} = {q}k, ולכן k = {k}. בהתחלה היו {p * k} + {q * k} = {(p + q) * k}.')
        son = R.randint(4, 14); m = R.choice([2, 3, 4]); yrs = R.choice([2, 3, 5, 6])
        tot = son * (m + 1) + 2 * yrs
        add(3, f'אמא מבוגרת פי {m} מבנה. בעוד {yrs} שנים, סכום הגילים שלהם יהיה {tot}. בן כמה הבן היום?', son, [son + yrs, son * m, (tot - yrs) // (m + 1), son - 1], f'היום סכום הגילים הוא {tot} − {2 * yrs} = {tot - 2 * yrs}. הבן חלק אחד והאם {m} חלקים, ביחד {m + 1}: {tot - 2 * yrs} : {m + 1} = {son}.')
        a, b = R.randint(3, 9), R.randint(1, 3); x = R.randint(2, 12); c = R.randint(1, 20)
        if a == b: continue
        d = a * x - c - b * x
        if d <= 0: continue
        add(3, f'פי {a} מהמספר פחות {c} שווה לפי {b} מהמספר ועוד {d}. מהו המספר?', x, [x + 1, (c + d) // a, x * 2, c + d], f'{a}x − {c} = {b}x + {d}, ולכן {a - b}x = {c + d} ו-x = {x}.')
        n, avg, newavg = R.randint(4, 7), R.randint(10, 20), None
        newavg = avg + R.randint(1, 3)
        sixth = newavg * (n + 1) - avg * n
        add(3, f'הממוצע של {n} מספרים הוא {avg}. הוסיפו מספר נוסף, והממוצע עלה ל-{newavg}. מהו המספר שהוסיפו?', sixth, [newavg, newavg + avg, sixth - (newavg - avg), sixth + n], f'הסכום היה {n} × {avg} = {n * avg}, ועכשיו {n + 1} × {newavg} = {(n + 1) * newavg}. המספר הנוסף: {sixth}.')
        v1, v2 = R.choice([40, 50, 60, 70, 80]), R.choice([30, 40, 50, 60, 90]); t = R.choice([2, 3, 4])
        dist = (v1 + v2) * t
        add(3, f'שתי מכוניות יוצאות באותו זמן משתי ערים שהמרחק ביניהן {dist} ק"מ, ונוסעות זו לקראת זו. אחת במהירות {v1} קמ"ש והשנייה במהירות {v2} קמ"ש. אחרי כמה שעות ייפגשו?', t, [t + 1, dist // max(v1, v2) if dist // max(v1, v2) != t else t * 2, t * 2 if t * 2 != t + 1 else t + 2], f'יחד הן מתקרבות ב-{v1 + v2} ק"מ בכל שעה. {dist} : {v1 + v2} = {t}.', lambda x: f'{x} שעות')
        tot = R.choice([120, 180, 240, 360, 600])
        f1, f2 = R.choice([(3, 4), (2, 3), (4, 5), (3, 5)]), None
        spent1 = tot // f1[0]
        rem = tot - spent1
        if rem % f1[1]: continue
        spent2 = rem // f1[1]
        left = rem - spent2
        add(3, f'לנועה היו {tot} ש"ח. היא הוציאה שליש{"" if f1[0] == 3 else ""} מהכסף, ואחר כך רבע מהכסף שנשאר. כמה נשאר לה?'.replace('שליש', {2: 'חצי', 3: 'שליש', 4: 'רבע'}[f1[0]]).replace('רבע מהכסף שנשאר', {3: 'שליש מהכסף שנשאר', 4: 'רבע מהכסף שנשאר', 5: 'חמישית מהכסף שנשאר'}[f1[1]]),
            left, [tot - spent1 - tot // f1[1], rem, tot // 2, left + 10], f'אחרי ההוצאה הראשונה נשארו {rem}. אחר כך הוציאה {spent2}, ונשארו {left}.', sh)
        n = R.choice([10, 20, 30, 40, 50, 100])
        add(3, f'כמה זה 1 + 2 + 3 + ... + {n}?', n * (n + 1) // 2, [n * n // 2, n * (n - 1) // 2, n * (n + 1)], f'מחברים זוגות מהקצוות: 1 + {n} = {n + 1}, 2 + {n - 1} = {n + 1}, וכן הלאה. יש {n // 2} זוגות: {n // 2} × {n + 1} = {n * (n + 1) // 2}.')
        a, b, c = R.choice([(2, 3, 4), (3, 4, 5), (1, 2, 3), (2, 5, 3), (4, 3, 2)])
        mult = R.randint(2, 5)
        # א:ב = a:b, ב:ג = b:c → א:ג
        add(3, f'היחס בין הכסף של אורי לכסף של נועם הוא {a}:{b}, והיחס בין הכסף של נועם לכסף של גיא הוא {b}:{c}. לגיא יש {c * mult * 10} ש"ח. כמה כסף יש לאורי?', a * mult * 10, [b * mult * 10, c * mult * 10 + 10, (a + b) * mult * 10, a * mult * 10 + 10], f'מהיחסים: אורי:נועם:גיא = {a}:{b}:{c}. כל חלק שווה {mult * 10} ש"ח, ולאורי {a} חלקים: {a * mult * 10}.', sh)
    return items


# ============================================================
# צורות ודפוסים
# ============================================================
SYMSETS = [['▲', '■', '●'], ['★', '◆', '●'], ['■', '◆', '▲'], ['●', '○', '■'], ['▲', '▼', '■'], ['◆', '◇', '●'], ['★', '☆', '▲'], ['■', '□', '◆'], ['♥', '♠', '♦'], ['☀', '☾', '★']]
ROTS = [(['↑', '→', '↓', '←'], 'החץ מסתובב רבע סיבוב עם כיוון השעון'), (['↑', '←', '↓', '→'], 'החץ מסתובב רבע סיבוב נגד כיוון השעון'),
        (['◰', '◳', '◲', '◱'], 'הרבע השחור מסתובב עם כיוון השעון'), (['◐', '◓', '◑', '◒'], 'החצי השחור מסתובב עם כיוון השעון'),
        (['◢', '◣', '◤', '◥'], 'המשולש מסתובב רבע סיבוב עם כיוון השעון'), (['↖', '↑', '↗', '→', '↘', '↓', '↙', '←'], 'החץ מסתובב שמינית סיבוב עם כיוון השעון')]


def shp_items():
    items, seen = [], set()

    def add(l, q, a, e, big=False):
        if q in seen or len(set(a)) != 4: return
        seen.add(q)
        d = dict(t='shp', l=l, q=q, a=a, e=e)
        if big: d['big'] = True
        items.append(d)

    # --- קל: מחזורים פשוטים ---
    for syms in SYMSETS:
        for pat in [[0, 1], [0, 0, 1], [0, 1, 2], [0, 1, 1]]:
            seq = [syms[i] for i in pat] * 3
            shown = R.randint(len(pat) + 2, len(seq) - 1)
            ans = seq[shown]
            others = [s for s in syms if s != ans] + [x for x in ['●', '■', '▲', '◆'] if x not in syms]
            add(1, ' '.join(seq[:shown]) + ' ?', [ans] + others[:3], f'הדפוס {" ".join(syms[i] for i in pat)} חוזר שוב ושוב, ולכן עכשיו בא {ans}.', True)
    # --- בינוני ---
    for arr, desc in ROTS:
        for start in range(len(arr)):
            for step in ([1, 2] if len(arr) == 8 else [1]):
                seq = [arr[(start + step * i) % len(arr)] for i in range(5)]
                ans = arr[(start + step * 5) % len(arr)]
                others = [x for x in arr if x != ans][:3]
                d2 = desc if step == 1 else desc.replace('שמינית', 'רבע')
                add(2, ' '.join(seq) + ' ?', [ans] + others, f'{d2} בכל צעד. אחרי {seq[-1]} בא {ans}.', True)
    # שורות עם חוק מספרי גלוי (סכום/מכפלה)
    for _ in range(40):
        rule = R.choice(['sum', 'prod'])
        rows = []
        for i in range(3):
            a, b = R.randint(2, 9), R.randint(2, 9)
            rows.append((a, b, a + b if rule == 'sum' else a * b))
        a, b, c = rows[2]
        miss = R.choice([1, 2])
        ans = b if miss == 1 else c
        txt = '\n'.join(f'{x}, {y} ← {z}' for x, y, z in rows[:2])
        last = f'{a}, ? ← {c}' if miss == 1 else f'{a}, {b} ← ?'
        name = 'סכום' if rule == 'sum' else 'מכפלה'
        cands = [b + 1, b - 1, c - a, c + a, a * b if rule == 'sum' else a + b, c + 1, c - 1]
        good = [str(x) for x in dict.fromkeys(cands) if x != ans and x > 0][:3]
        if len(good) < 3: continue
        add(2, f'בכל שורה, המספר השלישי מתקבל משני הראשונים.\n{txt}\n{last}', [str(ans)] + good,
            f'המספר השלישי הוא {name} של שני הראשונים. ' + (f'{a} {"+" if rule == "sum" else "×"} {b} = {c}.'))
    # גפרורים
    for shape, per, base in [('ריבועים', 3, 1), ('משולשים', 2, 1)]:
        for n in range(4, 13):
            ans = per * n + base
            first = per + base
            q = f'{"ריבוע" if shape == "ריבועים" else "משולש"} אחד בנוי מ-{first} גפרורים. {shape} צמודים בשורה חולקים צלע. כמה גפרורים צריך ל-{n} {shape} בשורה?'
            add(2, q, [str(ans), str(first * n), str(ans + per), str(ans - 1)], f'כל {"ריבוע" if shape == "ריבועים" else "משולש"} נוסף צריך עוד {per} גפרורים: {first} + {n - 1} × {per} = {ans}.')
    # גופים
    solids = [('מנסרה משולשת', 6, 9, 5), ('פירמידה עם בסיס ריבועי', 5, 8, 5), ('תיבה', 8, 12, 6), ('פירמידה משולשת', 4, 6, 4), ('מנסרה מחומשת', 10, 15, 7)]
    for nm, v, e_, f in solids:
        add(2, f'כמה קודקודים (פינות) יש ל{nm}?', [str(v), str(e_), str(f), str(v + 2)], f'ל{nm} יש {v} קודקודים, {e_} מקצועות ו-{f} פאות.')
        add(2, f'כמה מקצועות (קווים ישרים בין הפינות) יש ל{nm}?', [str(e_), str(v), str(f), str(e_ + 3)], f'ל{nm} יש {e_} מקצועות, {v} קודקודים ו-{f} פאות.')
        add(2, f'כמה פאות יש ל{nm}?', [str(f), str(v), str(e_), str(f + 1) if f + 1 not in (v, e_) else str(f + 2)], f'ל{nm} יש {f} פאות, {v} קודקודים ו-{e_} מקצועות.')
    # שעון: לאן יצביע המחוג הקטן
    for h in range(1, 13):
        for k in [3, 5, 7, 9]:
            ans = (h + k - 1) % 12 + 1
            add(2, f'המחוג הקטן של השעון מצביע על {h}. לאן הוא יצביע אחרי {k} שעות?', [str(ans), str((h + k) % 12 or 12) if (h + k) % 12 != ans else str((ans % 12) + 2), str(h + k) if h + k != ans else str(ans + 1), str((h - k - 1) % 12 + 1)], f'{h} + {k} = {h + k}' + (f', ואחרי 12 מתחילים מחדש: {ans}.' if h + k > 12 else '.'))
    # טבלאות כפל בשורות
    for _ in range(30):
        k = R.randint(2, 9); st = R.randint(2, 6)
        rows = [[(st + i) * m for m in (1, k, k * k)] for i in range(3)]
        ans = rows[2][2]
        add(2, f'בטבלה יש 3 שורות, וכולן לפי אותו חוק.\nשורה 1: ‏{rows[0][0]}, {rows[0][1]}, {rows[0][2]}\nשורה 2: ‏{rows[1][0]}, {rows[1][1]}, {rows[1][2]}\nשורה 3: ‏{rows[2][0]}, {rows[2][1]}, ?',
            [str(ans), str(rows[2][1] * 2), str(rows[2][1] + rows[2][0]), str(ans + k)], f'בכל שורה כופלים ב-{k} מכל מספר למספר שאחריו: {rows[2][1]} × {k} = {ans}.')
    # --- קשה ---
    # חוק נסתר: בודקים שרק חוק אחד מתאים לשתי השורות הראשונות
    RULES = {
        'a*b-1': (lambda a, b: a * b - 1, 'מכפלה של שני המספרים פחות 1'),
        'a*b+1': (lambda a, b: a * b + 1, 'מכפלה של שני המספרים ועוד 1'),
        'a*b+a': (lambda a, b: a * b + a, 'מכפלה של שני המספרים ועוד המספר הראשון'),
        'a*a+b': (lambda a, b: a * a + b, 'המספר הראשון בריבוע ועוד השני'),
        '(a+b)*2': (lambda a, b: (a + b) * 2, 'סכום שני המספרים כפול 2'),
        'a*b-a': (lambda a, b: a * b - a, 'מכפלה של שני המספרים פחות המספר הראשון'),
        '(a-b)*2': (lambda a, b: (a - b) * 2, 'ההפרש בין המספרים כפול 2'),
        'a+b+a*b': (lambda a, b: a + b + a * b, 'הסכום ועוד המכפלה של שני המספרים'),
        'a*2+b': (lambda a, b: a * 2 + b, 'המספר הראשון כפול 2, ועוד השני'),
        'a*b': (lambda a, b: a * b, 'מכפלה של שני המספרים'),
        'a+b': (lambda a, b: a + b, 'סכום שני המספרים'),
        'a+b+1': (lambda a, b: a + b + 1, 'סכום שני המספרים ועוד 1'),
        'a*3+b': (lambda a, b: a * 3 + b, 'המספר הראשון כפול 3, ועוד השני'),
        'a*a-b': (lambda a, b: a * a - b, 'המספר הראשון בריבוע פחות השני'),
    }
    hidden = ['a*b-1', 'a*b+1', 'a*b+a', 'a*a+b', '(a+b)*2', 'a*b-a', '(a-b)*2', 'a+b+a*b', 'a*2+b', 'a*3+b', 'a*a-b']
    tries = 0
    while sum(1 for x in items if x['l'] == 3 and x['q'].startswith('בכל שורה, המספר השלישי מתקבל משני הראשונים באותו חוק')) < 34 and tries < 5000:
        tries += 1
        rn = R.choice(hidden); f, desc = RULES[rn]
        rows = [(R.randint(2, 9), R.randint(1, 8)) for _ in range(3)]
        if rn == '(a-b)*2': rows = [(a, b) for a, b in rows if a > b]
        if len(rows) < 3 or len(set(rows)) < 3: continue
        vals = [f(a, b) for a, b in rows]
        if min(vals) <= 0: continue
        fitting = [k for k, (g, _) in RULES.items() if all(g(a, b) == v for (a, b), v in zip(rows[:2], vals[:2]))]
        if fitting != [rn]: continue
        ans = vals[2]
        a, b = rows[2]
        alts = [g(a, b) for k, (g, _) in RULES.items() if k != rn and g(a, b) != ans and g(a, b) > 0]
        alts = list(dict.fromkeys(alts))
        if len(alts) < 3: continue
        R.shuffle(alts)
        add(3, 'בכל שורה, המספר השלישי מתקבל משני הראשונים באותו חוק.\n' + '\n'.join(f'{x}, {y} ← {v}' for (x, y), v in zip(rows[:2], vals[:2])) + f'\n{a}, {b} ← ?',
            [str(ans)] + [str(x) for x in alts[:3]], f'החוק: {desc}. בשורה האחרונה, עם {a} ו-{b}, מקבלים {ans}. כדאי לבדוק כל חוק על שתי השורות הראשונות: חוקים פשוטים יותר מתאימים רק לאחת מהן.')
    # קובייה צבועה
    for n in [3, 4, 5, 6]:
        c0, c1, c2, c3 = (n - 2) ** 3, 6 * (n - 2) ** 2, 12 * (n - 2), 8
        base = f'צובעים קובייה מכל הצדדים, וחותכים אותה ל-{n ** 3} קוביות קטנות ({n}×{n}×{n}). '
        add(3, base + 'לכמה קוביות קטנות אין אף צד צבוע?', [str(c0), str(c1), str(c3), str(n ** 2)], f'הקוביות בלי צבע הן הפנימיות, קובייה של {n - 2}×{n - 2}×{n - 2} = {c0}.')
        add(3, base + 'לכמה קוביות קטנות יש בדיוק צד אחד צבוע?', [str(c1), str(c2), str(c0) if c0 != c1 else str(c1 + 6), str(6 * n * n)], f'בכל אחת מ-6 הפאות יש באמצע {n - 2}×{n - 2} = {(n - 2) ** 2} קוביות עם צד צבוע אחד: 6 × {(n - 2) ** 2} = {c1}.')
        add(3, base + 'לכמה קוביות קטנות יש בדיוק שני צדדים צבועים?', [str(c2), str(c3) if c3 != c2 else '16', str(c1) if c1 != c2 else str(c2 + 12), str(12 * n)], f'אלה הקוביות על המקצועות, בלי הפינות. לכל אחד מ-12 המקצועות יש {n - 2}: 12 × {n - 2} = {c2}.')
    # ריבועים בלוח n×n
    for n in [3, 4, 5]:
        tot = sum(k * k for k in range(1, n + 1))
        add(3, f'כמה ריבועים, מכל הגדלים, יש בלוח של {n}×{n} משבצות?', [str(tot), str(n * n), str(n * n + 1), str(tot + n)], f'סופרים לפי גודל: ' + ', '.join(f'{(n - k + 1) ** 2} ריבועים של {k}×{k}' for k in range(1, n + 1)) + f'. ביחד {tot}.')
    # מלבנים ברצועה
    for n in range(3, 9):
        tot = n * (n + 1) // 2
        add(3, f'רצועה מחולקת ל-{n} משבצות בשורה. כמה מלבנים, מכל האורכים, יש בה (כולל המשבצות הבודדות)?', [str(tot), str(n), str(2 * n), str(tot + 1)], f'יש {n} מלבנים באורך 1, {n - 1} באורך 2, וכן הלאה עד 1 באורך {n}: {" + ".join(str(k) for k in range(n, 0, -1))} = {tot}.')
    # קיפול נייר
    for k in [1, 2, 3, 4]:
        for holes in [1, 2]:
            ans = holes * 2 ** k
            add(3 if k >= 3 else 2, f'מקפלים דף לחצי {k} פעמים ברצף, וחותכים {"חור אחד" if holes == 1 else "שני חורים"} דרך כל השכבות. כמה חורים יהיו כשפותחים את הדף?', [str(ans), str(holes * k * 2) if holes * k * 2 != ans else str(ans + 2), str(holes * (k + 1)), str(ans * 2)], f'כל קיפול מכפיל את מספר השכבות ב-2. אחרי {k} קיפולים יש {2 ** k} שכבות, ובכל שכבה {holes} {"חור" if holes == 1 else "חורים"}: {ans}.')
    # זווית בין מחוגים
    for h in range(1, 12):
        for m in [0, 30]:
            ang = abs(30 * h + m / 2 - 6 * m)
            ang = min(ang, 360 - ang)
            if ang != int(ang): continue
            ang = int(ang)
            simple = abs(30 * h - 6 * m) % 360
            simple = min(simple, 360 - simple)
            cands = [simple, ang + 15, ang - 15 if ang >= 15 else ang + 30, ang + 30, 360 - ang]
            good = [x for x in dict.fromkeys(cands) if x != ang and 0 <= x <= 360][:3]
            add(3 if m == 30 else 2, f'השעה {h}:{m:02d}. מה הזווית הקטנה בין המחוגים?', [f'{ang}°'] + [f'{x}°' for x in good],
                f'בכל שעה המחוג הקטן זז 30°' + (', ובחצי שעה עוד 15°' if m == 30 else '') + f'. המחוג הגדול על {"12" if m == 0 else "6"}. הזווית היא {ang}°.')
    # שתי תכונות משתנות
    for syms_pair in [('●', '○'), ('■', '□'), ('▲', '△'), ('◆', '◇'), ('★', '☆')]:
        for n0 in [1, 2]:
            seq = []
            for i in range(4):
                s = syms_pair[i % 2]
                seq.append(s * (n0 + i))
            ans = syms_pair[4 % 2] * (n0 + 4)
            wrong = [syms_pair[1] * (n0 + 4), syms_pair[0] * (n0 + 3), syms_pair[1] * (n0 + 5)]
            add(3, '  |  '.join(seq) + '  |  ?', [ans] + wrong, f'שני דברים משתנים יחד: בכל צעד נוספת צורה אחת, והצורה מתחלפת בין מלאה לריקה. עכשיו {n0 + 4} צורות מלאות.' if syms_pair[0] in '●■▲◆★' else '', True)
    return items


# ============================================================
# היגיון
# ============================================================
def log_items():
    items, seen = [], set()

    def add(l, q, a, e):
        if q in seen or len(set(a)) != 4: return
        seen.add(q)
        items.append(dict(t='log', l=l, q=q, a=a, e=e))

    # --- קל ---
    for d in range(7):
        for k in [1, 2, 3, 4, 5]:
            ans = DAYS[(d + k) % 7]
            word = {1: 'מחר', 2: 'מחרתיים'}.get(k, f'בעוד {k} ימים')
            others = [DAYS[(d + k + j) % 7] for j in (1, -1, 2)]
            add(1, f'היום יום {DAYS[d]}. איזה יום יהיה {word}?', [ans] + others, f'סופרים {k} ימים קדימה מיום {DAYS[d]}: יום {ans}.')
    for _ in range(12):
        n1, n2, n3 = R.sample(BOYS, 3)
        adj = R.choice([('גבוה', 'הנמוך'), ('מהיר', 'האיטי'), ('מבוגר', 'הצעיר')])
        add(1, f'{n1} {adj[0]} יותר מ{n2}. {n2} {adj[0]} יותר מ{n3}. מי {adj[1]} ביותר?', [n3, n2, n1, 'אי אפשר לדעת'], f'הסדר הוא {n1}, {n2}, {n3}, ולכן {n3} {adj[1]} ביותר.')
    # --- בינוני ---
    for _ in range(25):
        n, a = R.randint(8, 30), None
        a = R.randint(2, n - 1); b = n - a + 1
        add(2, f'בתור עומדים {n} ילדים. {R.choice(BOYS)} עומד במקום ה-{a} מתחילת התור. במקום כמה הוא מסוף התור?', [str(b), str(n - a), str(b + 1), str(a)], f'אחריו עומדים {n - a} ילדים, ולכן הוא במקום ה-{n - a + 1} מהסוף.')
        a, b = R.randint(3, 15), R.randint(3, 15)
        add(2, f'{R.choice(GIRLS)} עומדת בשורה. היא ה-{a} מההתחלה וה-{b} מהסוף. כמה ילדים עומדים בשורה?', [str(a + b - 1), str(a + b), str(a + b + 1), str(a + b - 2)], f'לפניה {a - 1} ילדים ואחריה {b - 1}. יחד איתה: {a - 1} + {b - 1} + 1 = {a + b - 1}.')
    for d in range(7):
        for k in [10, 12, 15, 17, 20]:
            dt = R.randint(1, 8)
            ans = DAYS[(d + k) % 7]
            add(2, f'ה-{dt} בחודש חל ביום {DAYS[d]}. באיזה יום יחול ה-{dt + k} באותו חודש?', [ans, DAYS[(d + k + 1) % 7], DAYS[(d + k - 1) % 7], DAYS[d] if DAYS[d] != ans else DAYS[(d + 3) % 7]], f'בין ה-{dt} ל-{dt + k} יש {k} ימים. {k} = {"שבוע אחד" if k // 7 == 1 else str(k // 7) + " שבועות"} ועוד {k % 7} ימים, ולכן היום הוא {DAYS[d]} ועוד {k % 7}: {ans}.')
    for c1, c2 in [(3, 4), (5, 2), (6, 6), (4, 7), (8, 3), (10, 10)]:
        for need in ['pair', 'black2']:
            if need == 'pair':
                add(2, f'במגירה חשוכה יש {c1} גרביים שחורות ו-{c2} לבנות. כמה גרביים צריך להוציא כדי להיות בטוחים שיש זוג באותו צבע?', ['3', '2', str(c1 + 1), str(c1 + c2)], 'במקרה הגרוע שתי הראשונות בצבעים שונים, והשלישית חייבת להתאים לאחת מהן.')
            else:
                ans = c2 + 2
                add(3, f'במגירה חשוכה יש {c1} גרביים שחורות ו-{c2} לבנות. כמה גרביים צריך להוציא כדי להיות בטוחים שיש בידך שתי גרביים שחורות?', [str(ans), '2', '3', str(c1 + 2) if c1 + 2 != ans else str(ans + 1)], f'במקרה הגרוע מוציאים קודם את כל {c2} הלבנות, ואחריהן צריך עוד 2 שחורות: {ans}.')
    # מילים מומצאות: (רבים, יחיד)
    words = [(('זרבים', 'זרב'), ('גליבים', 'גליב'), ('טופים', 'טוף')), (('פלונקים', 'פלונק'), ('דרמילים', 'דרמיל'), ('קספים', 'קסף')),
             (('בלבורים', 'בלבור'), ('לומפים', 'לומפ'), ('שניבים', 'שניב')), (('גרופים', 'גרוף'), ('פיפלים', 'פיפל'), ('טרקים', 'טרק'))]
    for (A, a1), (B, b1), (C, c1) in words:
        add(2, f'כל ה{A} הם {B}, וכל ה{B} הם {C}. איזה משפט בטוח נכון?', [f'כל ה{A} הם {C}', f'כל ה{C} הם {A}', f'כל ה{B} הם {A}', f'אין {A} בכלל'], f'כל {a1} הוא {b1}, וכל {b1} הוא {c1}, ולכן כל {a1} הוא {c1}. זה נכון גם כשהמילים מומצאות.')
        add(3, f'חלק מה{A} הם {B}. כל ה{B} הם {C}. איזה משפט בטוח נכון?', [f'חלק מה{A} הם {C}', f'כל ה{A} הם {C}', f'כל ה{C} הם {B}', f'אף {a1} אינו {c1}'], f'ה{A} שהם {B} הם גם {C}. לכן לפחות חלק מה{A} הם {C}, אבל לא בהכרח כולם.')
        add(3, f'אף {a1} אינו {b1}. כל ה{C} הם {B}. איזה משפט בטוח נכון?', [f'אף {a1} אינו {c1}', f'כל ה{A} הם {C}', f'חלק מה{C} הם {A}', 'אי אפשר לדעת שום דבר'], f'כל {c1} הוא {b1}, ואף {a1} אינו {b1}. לכן אף {a1} לא יכול להיות {c1}.')
    from math import gcd
    for a, b, c in [(2, 3, 4), (3, 4, 6), (2, 5, 3), (4, 6, 8), (3, 5, 2), (6, 8, 4), (2, 7, 3), (5, 6, 3)]:
        l = a * b // gcd(a, b); l = l * c // gcd(l, c)
        add(2, f'אם מחלקים את הסוכריות בשקית ל-{a}, ל-{b} או ל-{c} ילדים בשווה, לא נשאר אף אחת. מה המספר הקטן ביותר של סוכריות שיכול להיות בשקית?', [str(l), str(a * b * c) if a * b * c != l else str(l * 2), str(a + b + c), str(l + a)], f'צריך מספר שמתחלק ב-{a}, ב-{b} וב-{c}. הקטן ביותר הוא {l}.')
    for v1, v2 in [(1, 5), (2, 5), (1, 10), (2, 10), (5, 10)]:
        for n, tot in [(7, None), (8, None), (10, None), (12, None)]:
            k = R.randint(1, n - 1)
            total = k * v2 + (n - k) * v1
            add(3, f'יש לי {n} מטבעות, רק של {v1} ש"ח ושל {v2} ש"ח, ששווים יחד {total} ש"ח. כמה מטבעות של {v2} ש"ח יש לי?', [str(k), str(n - k) if n - k != k else str(k + 1), str(k + 1) if k + 1 != n - k else str(k + 2), str(total // v2) if total // v2 not in (k, n - k, k + 1) else str(k - 1)], f'אילו כל המטבעות היו של {v1}, הסכום היה {n * v1}. כל מטבע של {v2} מוסיף {v2 - v1}. ({total} − {n * v1}) : {v2 - v1} = {k}.')
    # --- קשה ---
    for n in range(4, 16):
        ans = n * (n - 1) // 2
        add(3, f'בטורניר השתתפו {n} שחקנים, וכל שחקן שיחק פעם אחת נגד כל שחקן אחר. כמה משחקים היו?', [str(ans), str(n * (n - 1)), str(n * n), str(ans + n)], f'כל שחקן שיחק {n - 1} משחקים: {n} × {n - 1} = {n * (n - 1)}. כל משחק נספר כך פעמיים, ולכן {ans}.')
        add(3, f'{n} חברים נפגשו, וכל אחד לחץ יד לכל אחד אחר פעם אחת. כמה לחיצות ידיים היו?', [str(ans), str(n * (n - 1)), str(n - 1), str(ans + 1)], f'כל אחד לחץ {n - 1} ידיים, אבל כל לחיצה נספרת כך פעמיים: {n} × {n - 1} : 2 = {ans}.')
    for _ in range(30):
        tot = R.choice([25, 30, 32, 35, 40]); none = R.randint(2, 8)
        a = R.randint(10, tot - none - 2); b = R.randint(8, tot - none - 2)
        both = a + b - (tot - none)
        if both <= 0 or both >= min(a, b): continue
        sp = R.choice([('כדורגל', 'כדורסל'), ('ציור', 'מוזיקה'), ('חתולים', 'כלבים'), ('שוקולד', 'וניל')])
        add(3, f'בכיתה {tot} תלמידים. {a} אוהבים {sp[0]}, {b} אוהבים {sp[1]}, ו-{none} לא אוהבים אף אחד מהם. כמה אוהבים את שניהם?', [str(both), str(a + b - tot), str(tot - a - b + none + 20) if tot - a - b + none + 20 > 0 else str(both + 5), str(both + 2)], f'{tot} − {none} = {tot - none} אוהבים לפחות אחד מהם. {a} + {b} = {a + b}, כלומר {both} נספרו פעמיים: הם אוהבים את שניהם.')
    for m, t, n2 in [(3, 3, 6), (4, 4, 8), (5, 5, 10), (2, 2, 6), (6, 6, 12), (3, 3, 9), (5, 5, 20)]:
        add(3, f'{m} חתולים תופסים {m} עכברים ב-{t} דקות. כמה חתולים יתפסו {n2} עכברים ב-{n2} דקות?', [str(m), str(n2), str(m * 2) if m * 2 != n2 else str(m + 1), str(n2 // m) if n2 // m != m else str(m * 3)], f'כל חתול תופס עכבר ב-{t} דקות, כלומר {n2 // t} עכברים ב-{n2} דקות. {m} חתולים יתפסו {m * n2 // t} עכברים, בדיוק מה שצריך.' if m * n2 // t == n2 else '')
    for dgt, top in [(1, 30), (2, 30), (7, 100), (5, 100), (3, 50), (9, 100), (1, 50)]:
        cnt = sum(str(i).count(str(dgt)) for i in range(1, top + 1))
        cntnums = sum(1 for i in range(1, top + 1) if str(dgt) in str(i))
        add(3, f'כמה פעמים מופיעה הספרה {dgt} כשכותבים את כל המספרים מ-1 עד {top}?', [str(cnt), str(cntnums) if cntnums != cnt else str(cnt - 1), str(top // 10), str(cnt + 2)], f'סופרים את הספרה {dgt} גם במקום האחדות וגם במקום העשרות. בסך הכול היא מופיעה {cnt} פעמים.')
    for a, b, top in [(3, 5, 30), (2, 3, 30), (4, 6, 60), (3, 5, 60), (2, 5, 50), (3, 7, 42)]:
        from math import gcd as g
        lc = a * b // g(a, b)
        ans = top // a + top // b - top // lc
        add(3, f'כמה מספרים מ-1 עד {top} מתחלקים ב-{a} או ב-{b} (או בשניהם)?', [str(ans), str(top // a + top // b), str(top // lc), str(ans - 1)], f'{top // a} מתחלקים ב-{a}, ו-{top // b} מתחלקים ב-{b}. אבל {top // lc} מתחלקים בשניהם (ב-{lc}) ונספרו פעמיים: {top // a} + {top // b} − {top // lc} = {ans}.')
    for a, b in [(5, 4), (8, 5), (3, 2), (12, 7), (6, 6)]:
        add(3, f'במגירה חשוכה יש {a} גרביים אדומות, {b} כחולות ו-{a} ירוקות. כמה גרביים צריך להוציא כדי להיות בטוחים שיש זוג באותו צבע?', ['4', '3', '2', str(a + b + a)], 'יש 3 צבעים. במקרה הגרוע שלוש הראשונות בשלושה צבעים שונים, והרביעית חייבת להתאים לאחת מהן.')
    for n, k in [(5, 2), (6, 3), (8, 2), (10, 5), (12, 4), (9, 3), (20, 5)]:
        add(3, f'{n} מכונות מכינות {n} צעצועים ב-{k} דקות. כמה זמן ייקח ל-{n * 10} מכונות להכין {n * 10} צעצועים?', [f'{k} דקות', f'{k * 10} דקות', f'{n * 10} דקות', 'דקה אחת' if k != 1 else '2 דקות'], f'כל מכונה מכינה צעצוע אחד ב-{k} דקות. אם יש מכונה לכל צעצוע, כולם מוכנים אחרי {k} דקות.')
    for first, step, days in [(10, 5, 4), (5, 5, 5), (8, 2, 6), (12, 3, 4), (20, 10, 3), (3, 4, 5)]:
        tot = sum(first + step * i for i in range(days))
        add(2, f'ביום הראשון קראה {R.choice(GIRLS)} {first} עמודים, ובכל יום קראה {step} עמודים יותר מהיום הקודם. כמה עמודים קראה ב-{days} ימים?', [str(tot), str(first * days), str(first + step * (days - 1)), str(tot + step)], f'{" + ".join(str(first + step * i) for i in range(days))} = {tot}.')
    return items


def main(existing_js, out):
    code = ("const fs=require('fs');eval(fs.readFileSync(process.argv[1],'utf8').replace(/^const /gm,'var '));"
            "console.log(JSON.stringify(QUESTIONS.map(q=>q.q)))")
    existing = set(json.loads(subprocess.run(['node', '-e', code, existing_js], capture_output=True, text=True, check=True).stdout))
    allq = num_items() + math_items() + shp_items() + log_items()
    allq = [q for q in allq if q['q'] not in existing and q.get('e')]
    # בדיקות תקינות
    for q in allq:
        assert len(q['a']) == 4 and len(set(q['a'])) == 4, q
        assert q['l'] in (1, 2, 3)
    json.dump(allq, open(out, 'w'), ensure_ascii=False)
    from collections import Counter
    print(Counter((q['t'], q['l']) for q in allq))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
