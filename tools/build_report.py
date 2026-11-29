#!/usr/bin/env python3
"""
בונה את נתוני לוח המעקב של איתן מתוך גיליון התוצאות.

שימוש:
    python3 build_report.py <results.csv> <questions.js> <output-dir>

קלט: הייצוא (CSV) של גיליון התגובות של טופס הגוגל. בכל שורה יש עמודת "נתונים"
שבה רשומה תוצאה של תרגול אחד (JSON שהאפליקציה שולחת).

פלט (בתיקיית הפלט):
    summary.json  - שורה אחת: המספרים הראשיים
    daily.json    - שורה לכל יום שבו היה תרגול
    topics.json   - שורה לכל נושא
    hard.json     - השאלות שבהן הכי הרבה טעויות
    sessions.json - כל התרגולים, מהחדש לישן
    report.txt    - סיכום קצר להתראה היומית
"""
import csv, json, subprocess, sys, os
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Jerusalem")
TOPICS = {"ana": "אנלוגיות", "sen": "השלמת משפטים", "num": "סדרות מספרים",
          "log": "היגיון", "math": "בעיות בחשבון", "shp": "צורות ודפוסים"}
MODES = {"learn": "לימוד", "free": "תרגול חופשי", "timed": "תרגול עם זמן"}
LEVEL_NAMES = {"auto": "מותאם", "1": "קל", "2": "בינוני", "3": "קשה"}
# כל מה שנשלח לפני רגע הניקוי (29/11/2026 22:36 שעון ישראל) נמחק מהלוח: לא נספר לאיתן ולא מוצג כבדיקה
IGNORE_BEFORE = datetime(2026, 11, 29, 20, 36, tzinfo=timezone.utc)


def load_questions(path):
    code = ("const fs=require('fs');" "eval(fs.readFileSync(process.argv[1],'utf8').replace(/^const /gm,'var '));"
            "console.log(JSON.stringify(QUESTIONS.map(q=>q.q)))")
    out = subprocess.run(["node", "-e", code, path], capture_output=True, text=True, check=True).stdout
    return json.loads(out)


def load_sessions(csv_path):
    """מחזיר (תרגולים של איתן, בדיקות). בדיקות שלפני סימן מחיקה לא נכללות."""
    rows, tests = [], []
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        r = csv.reader(f)
        next(r, None)
        for line in r:
            if len(line) < 2:
                continue
            try:
                rec = json.loads(line[1])
            except Exception:
                continue
            if not isinstance(rec, dict) or "qs" not in rec:
                continue
            try:
                when = datetime.fromisoformat(rec["d"].replace("Z", "+00:00")).astimezone(TZ)
            except Exception:
                continue
            rec["_when"] = when
            if when < IGNORE_BEFORE:
                continue
            if rec.get("test"):
                tests.append(rec)
            else:
                rows.append(rec)
    rows.sort(key=lambda x: x["_when"])
    tests.sort(key=lambda x: x["_when"])
    # סימן מחיקה: מציגים רק בדיקות שנעשו אחרי המחיקה האחרונה
    last_clear = max((i for i, t in enumerate(tests) if t.get("clear")), default=-1)
    tests = [t for t in tests[last_clear + 1:] if not t.get("clear")]
    return rows, tests


def pct(ok, n):
    return round(ok * 100 / n) if n else None


def main(csv_path, q_path, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    qtext = load_questions(q_path)
    sessions, tests = load_sessions(csv_path)
    now = datetime.now(TZ)
    today = now.date()
    with open(os.path.abspath(__file__), encoding="utf-8") as f:
        own_code = f.read()
    meta_src = [{"label": "build_report.py", "value": own_code, "type": "code", "lang": "python"},
                {"label": "קלט", "value": "גיליון התגובות של הטופס 'המוח של איתן – תוצאות' (ייצוא CSV)"},
                {"label": "נבנה", "value": now.strftime("%Y-%m-%d %H:%M")}]

    # כל שאלה שנענתה, עם התאריך
    answers = []
    for s in sessions:
        for item in s["qs"]:
            qid, topic, ok, sec = (item + [None] * 4)[:4]
            answers.append({"date": s["_when"].date(), "qid": qid, "topic": topic,
                            "ok": 1 if ok else 0, "sec": sec if isinstance(sec, (int, float)) and sec >= 0 else None})

    def window(days_back_start, days_back_end):
        a = today - timedelta(days=days_back_start)
        b = today - timedelta(days=days_back_end)
        return [x for x in answers if a <= x["date"] <= b]

    last7, prev7 = window(6, 0), window(13, 7)
    days7 = sorted({s["_when"].date() for s in sessions if s["_when"].date() >= today - timedelta(days=6)})

    # רצף ימים
    active = {s["_when"].date() for s in sessions}
    streak, d = 0, today if today in active else today - timedelta(days=1)
    while d in active:
        streak += 1
        d -= timedelta(days=1)

    secs = [x["sec"] for x in answers if x["sec"] is not None]
    summary = {
        "sessions_total": len(sessions),
        "questions_total": len(answers),
        "pct_total": pct(sum(x["ok"] for x in answers), len(answers)),
        "questions_7d": len(last7),
        "pct_7d": pct(sum(x["ok"] for x in last7), len(last7)),
        "pct_prev_7d": pct(sum(x["ok"] for x in prev7), len(prev7)),
        "days_active_7d": len(days7),
        "streak_days": streak,
        "avg_sec": round(sum(secs) / len(secs)) if secs else None,
        "last_practice": sessions[-1]["_when"].strftime("%Y-%m-%d %H:%M") if sessions else None,
        "practiced_today": today in active,
    }
    if summary["pct_7d"] is not None and summary["pct_prev_7d"] is not None:
        summary["pct_change"] = summary["pct_7d"] - summary["pct_prev_7d"]
    else:
        summary["pct_change"] = None

    # לפי יום
    daily = {}
    for s in sessions:
        k = s["_when"].date().isoformat()
        d_ = daily.setdefault(k, {"date": k, "sessions": 0, "questions": 0, "correct": 0})
        d_["sessions"] += 1
        d_["questions"] += len(s["qs"])
        d_["correct"] += sum(1 for it in s["qs"] if it[2])
    daily_rows = []
    for k in sorted(daily):
        r = daily[k]
        r["pct"] = pct(r["correct"], r["questions"])
        daily_rows.append(r)

    # לפי נושא
    topic_rows = []
    for t, name in TOPICS.items():
        all_t = [x for x in answers if x["topic"] == t]
        l7 = [x for x in last7 if x["topic"] == t]
        s_ = [x["sec"] for x in all_t if x["sec"] is not None]
        topic_rows.append({
            "topic": name, "questions": len(all_t), "correct": sum(x["ok"] for x in all_t),
            "pct": pct(sum(x["ok"] for x in all_t), len(all_t)),
            "pct_7d": pct(sum(x["ok"] for x in l7), len(l7)),
            "avg_sec": round(sum(s_) / len(s_)) if s_ else None,
        })

    # שאלות קשות
    per_q = {}
    for x in answers:
        if not isinstance(x["qid"], int) or not (0 <= x["qid"] < len(qtext)):
            continue
        p = per_q.setdefault(x["qid"], {"attempts": 0, "wrong": 0, "topic": TOPICS.get(x["topic"], x["topic"])})
        p["attempts"] += 1
        p["wrong"] += 1 - x["ok"]
    hard = sorted(((q, v) for q, v in per_q.items() if v["wrong"] > 0),
                  key=lambda kv: (-kv[1]["wrong"], -kv[1]["wrong"] / kv[1]["attempts"]))[:8]
    hard_rows = [{"question": qtext[q].replace("\n", " · "), "topic": v["topic"],
                  "attempts": v["attempts"], "wrong": v["wrong"]} for q, v in hard]

    # תרגולים
    def sess_row(s):
        return {
            "when": s["_when"].strftime("%Y-%m-%d %H:%M"),
            "mode": MODES.get(s.get("mode"), s.get("mode")),
            "level": LEVEL_NAMES.get(str(s.get("level")), "—"),
            "questions": s.get("n", len(s["qs"])),
            "correct": s.get("right", sum(1 for it in s["qs"] if it[2])),
            "pct": s.get("pct"),
            "avg_sec": s.get("avg"),
        }
    sess_rows = [sess_row(s) for s in reversed(sessions)]
    test_rows = [sess_row(s) for s in reversed(tests)]
    summary["tests_count"] = len(tests)

    def dump(name, rows):
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as f:
            json.dump({"rows": rows, "meta": meta_src}, f, ensure_ascii=False)

    dump("summary.json", [summary])
    dump("daily.json", daily_rows)
    dump("topics.json", topic_rows)
    dump("hard.json", hard_rows)
    dump("sessions.json", sess_rows)
    dump("tests.json", test_rows)

    # סיכום להתראה
    today_s = [s for s in sessions if s["_when"].date() == today]
    if today_s:
        tq = sum(len(s["qs"]) for s in today_s)
        tc = sum(sum(1 for it in s["qs"] if it[2]) for s in today_s)
        tod = [x for x in answers if x["date"] == today]
        by = {}
        for x in tod:
            b = by.setdefault(x["topic"], [0, 0]); b[0] += x["ok"]; b[1] += 1
        weak = min(by.items(), key=lambda kv: kv[1][0] / kv[1][1]) if by else None
        times = "פעם אחת" if len(today_s) == 1 else f"{len(today_s)} פעמים"
        line = f"איתן תרגל היום {times}: {tq} שאלות, {pct(tc, tq)}% נכון."
        if weak and weak[1][0] < weak[1][1]:
            line += f" הכי קשה היום: {TOPICS.get(weak[0], weak[0])} ({weak[1][0]}/{weak[1][1]})."
    else:
        line = "איתן לא תרגל היום."
    line += f" השבוע: {summary['days_active_7d']}/7 ימים"
    if summary["pct_7d"] is not None:
        line += f", {summary['pct_7d']}% נכון"
        if summary["pct_change"] is not None:
            sign = "+" if summary["pct_change"] >= 0 else ""
            line += f" ({sign}{summary['pct_change']} לעומת השבוע הקודם)"
    line += "."
    with open(os.path.join(out_dir, "report.txt"), "w", encoding="utf-8") as f:
        f.write(line + "\n")
    print(line)


if __name__ == "__main__":
    main(*sys.argv[1:4])
