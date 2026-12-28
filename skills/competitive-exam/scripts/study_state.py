#!/usr/bin/env python3
"""Portable single-answer MCQ profile, grading and reporting (stdlib only)."""
import argparse
from collections import defaultdict
from datetime import date, timedelta, time
import hashlib
import json
import math
import os
from pathlib import Path
import re
import sys
import tempfile
from zoneinfo import ZoneInfo

DAYS = ("Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun")
ORIGINS = {"verified-pyq", "original-pyq-style", "original-syllabus",
           "original-revision", "official-sample"}
STATUSES = ("correct", "incorrect", "skipped", "void")

def require(ok, message):
    if not ok:
        raise ValueError(message)

def string(v):
    return isinstance(v, str) and bool(v.strip())

def positive(v):
    return type(v) is int and v > 0

def read(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)

def day(s):
    require(isinstance(s, str) and bool(re.fullmatch(r"\d{4}-\d{2}-\d{2}", s)), "Expected YYYY-MM-DD")
    return date.fromisoformat(s)

def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True, ensure_ascii=False,
                                      separators=(",", ":")).encode()).hexdigest()

def validate_profile(p):
    require(isinstance(p, dict) and p.get("version") == 1, "Profile version must be 1")
    for k in ("chat_language", "output_language", "timezone"):
        require(string(p.get(k)), f"Missing {k}")
    ZoneInfo(p["timezone"])
    targets = p.get("targets")
    require(isinstance(targets, list) and 1 <= len(targets) <= 3, "Choose 1–3 target exams")
    ids = set()
    identities = set()
    for t in targets:
        require(isinstance(t, dict), "Invalid target")
        for k in ("id", "country", "authority", "exam", "cycle", "stage"):
            require(string(t.get(k)), f"Missing target {k}")
        require(t["id"] not in ids, "Duplicate target ID")
        ids.add(t["id"])
        identity = tuple(t[k].strip().casefold() for k in ("country", "authority", "exam", "cycle", "stage"))
        require(identity not in identities, "Duplicate examination target")
        identities.add(identity)
        if t.get("exam_date") is not None:
            day(t["exam_date"])
        if "priority" in t:
            require(positive(t["priority"]), "Priority must be a positive integer")
    for k in ("questions_per_set", "sets_per_session", "sessions_per_day"):
        require(positive(p.get(k)), f"{k} must be a positive integer")
    times = p.get("session_times")
    require(isinstance(times, list) and len(times) == p["sessions_per_day"], "One time per session required")
    for t in times:
        require(isinstance(t, str) and bool(re.fullmatch(r"\d{2}:\d{2}", t)), "Use HH:MM")
        time.fromisoformat(t)
    require(len(set(times)) == len(times), "Duplicate session times")
    days = p.get("days")
    require(isinstance(days, list) and bool(days) and all(d in DAYS for d in days)
            and len(set(days)) == len(days), "Invalid study days")
    require(p.get("allocation") in ("rotate", "mixed", "fixed"), "Invalid exam allocation")
    require(type(p.get("reminders")) is bool, "Specify reminders true or false")
    plan=p.get("mock_plan", {"frequency":"on_request"})
    require(isinstance(plan,dict) and plan.get("frequency") in ("daily","weekly","on_request","off"), "Invalid mock frequency")
    if plan["frequency"] in ("daily","weekly"):
        require(positive(plan.get("count")), "Scheduled mock count must be positive")
    elif "count" in plan:
        require(positive(plan["count"]), "Mock count must be positive")
    if "days" in plan:
        md=plan["days"]
        require(isinstance(md,list) and bool(md) and all(d in DAYS for d in md) and len(set(md))==len(md),"Invalid mock days")
    if "times" in plan:
        mt=plan["times"]
        require(isinstance(mt,list) and bool(mt) and all(isinstance(t,str) and re.fullmatch(r"\d{2}:\d{2}",t) for t in mt),"Invalid mock times")
        for t in mt: time.fromisoformat(t)
        require(len(set(mt))==len(mt),"Duplicate mock times")
    if "reminders" in plan: require(type(plan["reminders"]) is bool,"Invalid mock reminder setting")
    return ids

def validate_marks(m):
    require(isinstance(m, dict) and set(m) == {"correct", "incorrect", "skipped"}, "Invalid marking rule")
    require(all(type(v) in (int, float) and math.isfinite(v) for v in m.values()), "Marks must be finite numbers")
    require(m["correct"] > 0 and m["incorrect"] <= 0 and m["skipped"] <= 0, "Invalid mark signs")

def validate_set(p, s, sub):
    ids = validate_profile(p)
    require(isinstance(s, dict) and string(s.get("id")), "Missing set ID")
    day(s.get("date"))
    require(positive(s.get("session")) and positive(s.get("set_number")), "Invalid session or set number")
    items = s.get("items")
    require(isinstance(items, list) and bool(items), "Set must have items")
    require(s.get("mode", "practice") in ("practice", "mock", "revision"), "Unsupported mode")
    if s.get("mode", "practice") == "practice":
        require(len(items) == p["questions_per_set"], "Question count differs from profile")
        require(s["session"] <= p["sessions_per_day"] and s["set_number"] <= p["sets_per_session"],
                "Session or set number exceeds configured plan")
    require(isinstance(sub, dict) and sub.get("set_id") == s["id"], "Submission set ID mismatch")
    duration=s.get("duration_seconds")
    require(duration is None or positive(duration),"Invalid duration")
    if "elapsed_seconds" in sub:
        require(type(sub["elapsed_seconds"]) is int and sub["elapsed_seconds"]>=0,"Invalid elapsed time")
        require(sub.get("timing_source") in ("host","runner","self_reported"),"Unknown timing source")
    else:
        require("timing_source" not in sub,"Timing source requires elapsed time")
    answers = sub.get("answers")
    require(isinstance(answers, dict), "Answers must be keyed by item ID")
    qids = set()
    for q in items:
        require(isinstance(q, dict), "Invalid question")
        for k in ("id", "target_id", "subject", "topic", "prompt", "explanation", "source"):
            require(string(q.get(k)), f"Missing item {k}")
        require(q["target_id"] in ids, "Question target not in active profile")
        require(q["id"] not in qids, "Duplicate item ID")
        qids.add(q["id"])
        require(q.get("origin") in ORIGINS, "Invalid question origin")
        require(q.get("difficulty") in ("easy", "medium", "hard"), "Invalid difficulty")
        o = q.get("options")
        require(isinstance(o, dict) and len(o) >= 2 and all(string(k) and string(v) for k, v in o.items()), "Invalid options")
        require(len({v.strip().casefold() for v in o.values()}) == len(o), "Duplicate options")
        require(q.get("answer") in o, "Key absent from options")
        require(q["id"] in answers, "Explicit answer or skip needed for every item")
        a = answers[q["id"]]
        require(a is None or a == "-" or (isinstance(a, str) and a in o), "Unknown choice")
        if q.get("marks") is not None:
            validate_marks(q["marks"])
        if q.get("void"):
            require(string(q.get("void_reason")), "Void item requires reason")
    require(set(answers) == qids, "Unknown or missing item ID in submission")

def summary(items):
    counts = {k: 0 for k in STATUSES}
    for a in items:
        require(a.get("status") in counts, "Unrecognized attempt status")
        counts[a["status"]] += 1
    valid = len(items) - counts["void"]
    attempted = counts["correct"] + counts["incorrect"]
    valid_items = [a for a in items if a["status"] != "void"]
    known = bool(valid_items) and all(a.get("marks") is not None for a in valid_items)
    return {"total": len(items), "valid": valid, **counts,
            "accuracy_pct": round(100*counts["correct"]/valid, 2) if valid else None,
            "attempted_accuracy_pct": round(100*counts["correct"]/attempted, 2) if attempted else None,
            "net_marks": round(sum(a["marks"] for a in valid_items), 6) if known else None}

def validate_lesson(lesson, target_ids=None):
    require(isinstance(lesson, dict), "Invalid lesson checkpoint")
    for k in ("id", "target_id", "topic_id", "date"):
        require(string(lesson.get(k)), f"Missing lesson {k}")
    day(lesson["date"])
    require(lesson.get("status") in ("completed", "partial"), "Invalid lesson status")
    if target_ids is not None:
        require(lesson["target_id"] in target_ids, "Lesson target not in active profile")
    for k in ("misconception", "confidence", "next_goal"):
        require(lesson.get(k) is None or string(lesson[k]), f"Invalid lesson {k}")

def validate_ledger(ledger):
    require(isinstance(ledger, dict) and ledger.get("version") == 1 and isinstance(ledger.get("sets"), list), "Invalid ledger")
    seen = set()
    for s in ledger["sets"]:
        require(isinstance(s, dict) and string(s.get("id")) and s["id"] not in seen, "Invalid/duplicate recorded set ID")
        seen.add(s["id"])
        day(s.get("date"))
        require(isinstance(s.get("attempts"), list) and bool(s["attempts"]), "Invalid attempts")
        qs = set()
        for a in s["attempts"]:
            require(isinstance(a, dict) and all(string(a.get(k)) for k in ("id","target_id","subject","topic")), "Invalid attempt")
            require(a["id"] not in qs and a.get("status") in STATUSES, "Duplicate item or bad status")
            qs.add(a["id"])
            m = a.get("marks")
            require(m is None or (type(m) in (int,float) and math.isfinite(m)), "Invalid earned marks")
    lessons = ledger.get("lessons", [])
    require(isinstance(lessons, list), "Invalid lesson array")
    seen_lessons = set()
    for lesson in lessons:
        validate_lesson(lesson)
        require(lesson["id"] not in seen_lessons, "Duplicate lesson ID")
        seen_lessons.add(lesson["id"])
    return ledger

def grade(p, ledger, s, sub):
    validate_ledger(ledger)
    h = digest({"set": s, "submission": sub})
    for old in ledger["sets"]:
        if old["id"] == s.get("id"):
            require(old.get("submission_hash") == h, "Conflicting submission for an existing set; not changed")
            return old, False
    validate_set(p, s, sub)
    if s.get("mode","practice")=="practice":
        for old in ledger["sets"]:
            require(old.get("mode","practice")!="practice" or
                    (old["date"],old.get("session"),old.get("set_number")) != (s["date"],s["session"],s["set_number"]),
                    "Practice slot already recorded; use the original set ID")
    attempts = []
    for q in s["items"]:
        selected = sub["answers"][q["id"]]
        if selected == "-":
            selected = None
        status = ("void" if q.get("void") else "skipped" if selected is None
                  else "correct" if selected == q["answer"] else "incorrect")
        attempts.append({k: q[k] for k in ("id", "target_id", "subject", "topic", "origin", "difficulty", "source", "explanation")} |
                        {"selected": selected, "correct_option": q["answer"], "status": status,
                         "marks": q["marks"][status] if status != "void" and q.get("marks") is not None else None,
                         "void_reason": q.get("void_reason")})
    rec = {"id": s["id"], "date": s["date"], "session": s["session"], "set_number": s["set_number"],
           "mode": s.get("mode", "practice"), "submission_hash": h,
           "attempts": attempts, "summary": summary(attempts)}
    if s.get("duration_seconds") is not None: rec["duration_seconds"]=s["duration_seconds"]
    if "elapsed_seconds" in sub:
        rec["elapsed_seconds"]=sub["elapsed_seconds"]
        rec["timing_source"]=sub["timing_source"]
    ledger["sets"].append(rec)
    return rec, True

def report(ledger, as_of):
    validate_ledger(ledger)
    end = day(as_of)
    rows = [s for s in ledger["sets"] if day(s["date"]) <= end]
    def flatten(ss):
        return [a for s in ss for a in s["attempts"]]
    all_items = flatten(rows)
    targets, subjects, topics = defaultdict(list), defaultdict(list), defaultdict(list)
    for s in sorted(rows, key=lambda s:(s["date"], s.get("session",0),s.get("set_number",0))):
        for a in s["attempts"]:
            targets[a["target_id"]].append(a)
            subjects[(a["target_id"], a["subject"])].append(a)
            if a["status"] != "void":
                topics[(a["target_id"],a["subject"],a["topic"])].append((s["date"],a))
    topic_rows = []
    for (tid, subject, topic), evidence in topics.items():
        met = summary([a for _,a in evidence])
        last = evidence[-1][0]
        streak = 0
        for _, a in reversed(evidence):
            if a["status"] != "correct": break
            streak += 1
        interval = 1 if streak == 0 else [1,3,7,14,30][min(streak-1,4)]
        due = day(last)+timedelta(days=interval)
        topic_rows.append({"target_id":tid,"subject":subject,"topic":topic, **met, "last_seen":last,
                           "next_review":due.isoformat(),"due":due<=end,
                           "evidence_dates":len(set(d for d,_ in evidence))})
    week = [s for s in rows if end-timedelta(days=6)<=day(s["date"])<=end]
    prev = [s for s in rows if end-timedelta(days=13)<=day(s["date"])<end-timedelta(days=6)]
    w, pw = summary(flatten(week)), summary(flatten(prev))
    change = None if w["accuracy_pct"] is None or pw["accuracy_pct"] is None else round(w["accuracy_pct"]-pw["accuracy_pct"],2)
    # Net marks across exams/stages are not a valid mock score.
    cumulative = summary(all_items)
    daily = summary(flatten([s for s in rows if s["date"]==as_of]))
    for x in (cumulative, daily, w, pw): x.pop("net_marks",None)
    by_mode = {}
    for mode in ("practice", "mock", "revision"):
        selected = [s for s in rows if s.get("mode", "practice") == mode]
        metrics = summary(flatten(selected))
        metrics.pop("net_marks", None)
        mode_daily=summary(flatten([s for s in selected if s["date"]==as_of]))
        mode_week=summary(flatten([s for s in selected if end-timedelta(days=6)<=day(s["date"])<=end]))
        mode_daily.pop("net_marks",None); mode_week.pop("net_marks",None)
        by_mode[mode] = {"sets_recorded": len(selected), **metrics,"daily":mode_daily,"last_7_days":mode_week}
    lessons = [lesson for lesson in ledger.get("lessons", []) if day(lesson["date"]) <= end]
    studied = sorted({(lesson["target_id"], lesson["topic_id"]) for lesson in lessons if lesson["status"] == "completed"})
    learning = {"checkpoints": len(lessons),
                "completed": sum(lesson["status"] == "completed" for lesson in lessons),
                "partial": sum(lesson["status"] == "partial" for lesson in lessons),
                "studied_topics": [{"target_id": tid, "topic_id": topic} for tid, topic in studied]}
    return {"as_of":as_of,"sets_recorded":len(rows),"by_mode":by_mode,"lesson_progress":learning,"daily":daily,"last_7_days":w,"prior_7_days":pw,
            "weekly_change_percentage_points":change,"cumulative":cumulative,
            "target_totals":[{"target_id":k,**summary(v)} for k,v in sorted(targets.items())],
            "subject_totals":[{"target_id":k[0],"subject":k[1],**summary(v)} for k,v in sorted(subjects.items())],
            "topics":sorted(topic_rows,key=lambda x:(not x["due"],-x["incorrect"],x["accuracy_pct"]))}

def session_report(p, ledger, as_of, session):
    validate_profile(p)
    validate_ledger(ledger)
    day(as_of)
    require(positive(session) and session<=p["sessions_per_day"],"Invalid configured session")
    practice=[s for s in ledger["sets"] if s["date"]==as_of and s.get("session")==session
              and s.get("mode","practice")=="practice"]
    slots={s.get("set_number") for s in practice if type(s.get("set_number")) is int and 1<=s["set_number"]<=p["sets_per_session"]}
    done=all(k in slots for k in range(1,p["sets_per_session"]+1))
    items=[a for s in practice for a in s["attempts"]]
    errors=defaultdict(int)
    for a in items:
        if a["status"] in ("incorrect","skipped"):
            errors[(a["target_id"],a["subject"],a["topic"])]+=1
    met=summary(items)
    met.pop("net_marks",None)
    return {"date":as_of,"session":session,"completed_sets":len(slots),"expected_sets":p["sets_per_session"],
            "complete":done,"next_action":"revise_session" if done else "next_set",
            "next_set":next((k for k in range(1,p["sets_per_session"]+1) if k not in slots),None),
            "score":met,"weak_topics":[{"target_id":k[0],"subject":k[1],"topic":k[2],"errors_or_skips":v}
            for k,v in sorted(errors.items(),key=lambda kv:(-kv[1],kv[0]))]}

def save_atomic(path, obj):
    dest = Path(path)
    require(dest.parent.is_dir(), "Approved storage directory must already exist")
    fd, temp = tempfile.mkstemp(dir=dest.parent, prefix=".study-", suffix=".json")
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:
            json.dump(obj,f,ensure_ascii=False,indent=2)
            f.write("\n")
        os.replace(temp,dest)
    finally:
        if os.path.exists(temp): os.unlink(temp)

def self_test():
    p={"version":1,"chat_language":"English","output_language":"Bengali","timezone":"Asia/Kolkata",
       "targets":[{"id":"demo","country":"India","authority":"Demo","exam":"Demo","cycle":"2026","stage":"I"}],
       "questions_per_set":4,"sets_per_session":2,"sessions_per_day":1,"days":list(DAYS),
       "session_times":["07:00"],"allocation":"rotate","reminders":False}
    base={"target_id":"demo","subject":"Math","topic":"Percentage","prompt":"20% of 150?",
          "options":{"A":"25","B":"30","C":"35","D":"40"},"answer":"B","explanation":"0.2 × 150 = 30",
          "origin":"original-syllabus","difficulty":"easy","source":"demo only",
          "marks":{"correct":1,"incorrect":-0.25,"skipped":0}}
    s={"id":"test-set","date":"2026-12-17","session":1,"set_number":1,
       "items":[base|{"id":f"q{i}"} for i in range(1,5)]}
    s["items"][3].update({"void":True,"void_reason":"Test void"})
    sub={"set_id":"test-set","answers":{"q1":"B","q2":"A","q3":None,"q4":"B"}}
    l={"version":1,"sets":[]}
    rec, fresh=grade(p,l,s,sub)
    assert fresh and rec["summary"]["correct"]==1 and rec["summary"]["incorrect"]==1
    assert rec["summary"]["skipped"]==1 and rec["summary"]["void"]==1
    assert rec["summary"]["net_marks"]==0.75 and rec["summary"]["accuracy_pct"]==33.33
    assert grade(p,l,s,sub)[1] is False and len(l["sets"])==1
    try: grade(p,l,s,sub|{"answers":sub["answers"]|{"q1":"C"}})
    except ValueError: pass
    else: raise AssertionError("Conflicting submission accepted")
    r=report(l,"2026-12-18")
    assert r["cumulative"]["correct"]==1 and r["topics"][0]["due"]
    with tempfile.TemporaryDirectory() as d:
        path=Path(d)/"ledger.json"; save_atomic(path,l); assert read(path)==l
    for invalid in (p|{"targets":[]}, p|{"targets":[p["targets"][0]|{"id":f"t{i}","exam":f"Exam {i}"} for i in range(4)]}, p|{"session_times":[]}, p|{"questions_per_set":0}):
        try: validate_profile(invalid)
        except ValueError: pass
        else: raise AssertionError("Invalid profile accepted")
    lesson = {"id":"lesson-1","target_id":"demo","topic_id":"percentage","date":"2026-12-18","status":"completed"}
    l["lessons"]=[lesson]  # inherited from older skill version; never changed by grading
    assert session_report(p,l,"2026-12-17",1)["next_action"]=="next_set"
    mock=s|{"id":"mock-demo","mode":"mock","duration_seconds":5400}
    grade(p,l,mock,sub|{"set_id":"mock-demo","elapsed_seconds":120,"timing_source":"runner"})
    r=report(l,"2026-12-18")
    assert r["by_mode"]["practice"]["sets_recorded"] == 1 and r["by_mode"]["mock"]["sets_recorded"] == 1
    assert r["lesson_progress"]["completed"]==1 and r["cumulative"]["correct"]==2
    assert report({"version":1,"sets":[]},"2026-12-18")["lesson_progress"]["checkpoints"]==0
    rv=s|{"id":"revision-demo","mode":"revision","items":s["items"][:2]}
    grade(p,l,rv,{"set_id":"revision-demo","answers":{"q1":"B","q2":"B"}})
    assert session_report(p,l,"2026-12-17",1)["completed_sets"]==1
    assert report(l,"2026-12-18")["by_mode"]["revision"]["sets_recorded"]==1
    modes=report(l,"2026-12-17")["by_mode"]
    assert modes["practice"]["daily"]["total"]==4 and modes["revision"]["daily"]["total"]==2 and l["lessons"]==[lesson]
    assert l["sets"][1]["elapsed_seconds"]==120 and l["sets"][1]["duration_seconds"]==5400
    second=s|{"id":"second","set_number":2}
    grade(p,l,second,sub|{"set_id":"second"})
    sr=session_report(p,l,"2026-12-17",1)
    assert sr["complete"] and sr["next_action"]=="revise_session" and sr["completed_sets"]==2
    try: grade(p,l,second|{"id":"duplicate"},sub|{"set_id":"duplicate"})
    except ValueError: pass
    else: raise AssertionError("Duplicate practice slot accepted")
    for mp in ({"frequency":"daily","count":0},{"frequency":"weekly"},{"frequency":"bogus"},{"frequency":"weekly","count":1,"times":["29:00"]}):
        try: validate_profile(p|{"mock_plan":mp})
        except ValueError: pass
        else: raise AssertionError("Invalid mock plan accepted")
    validate_profile(p|{"mock_plan":{"frequency":"weekly","count":2,"days":["Sat","Sun"],"times":["09:00"]}})
    try: grade(p,l,mock|{"id":"bad-time"},sub|{"set_id":"bad-time","elapsed_seconds":-1,"timing_source":"runner"})
    except ValueError: pass
    else: raise AssertionError("Invalid elapsed time accepted")
    # Full-size synthetic mock transport and scoring; not an exam content-quality fixture.
    full=s|{"id":"mock-100-fixture","mode":"mock","duration_seconds":5400,
            "items":[base|{"id":f"full{i}","prompt":f"synthetic item {i}",
                           "subject":"English" if i<=30 else "GS" if i<=70 else "Math"}
                     for i in range(1,101)]}
    fullsub={"set_id":full["id"],"answers":{f"full{i}":"B" if i<=80 else "A" if i<=95 else None for i in range(1,101)},
             "elapsed_seconds":3600,"timing_source":"runner"}
    testledger={"version":1,"sets":[]}
    fullrec,fresh=grade(p,testledger,full,fullsub)
    assert fresh and fullrec["summary"]["net_marks"]==76.25 and fullrec["summary"]["correct"]==80
    assert fullrec["summary"]["incorrect"]==15 and fullrec["summary"]["skipped"]==5
    assert not grade(p,testledger,full,fullsub)[1]
    fullmodes=report(testledger,full["date"])["by_mode"]
    assert fullmodes["practice"]["sets_recorded"]==0 and fullmodes["mock"]["sets_recorded"]==1
    return {"passed":True,"checks":["profile limits","grade/skip/void","net score","idempotence",
                                    "conflicts","revision due","atomic storage","invalid profile","legacy lesson preservation","separate mode reports","legacy ledger compatibility","mock schedule validation","session completion CTA","revision excluded from daily count","duplicate practice slot rejection","timing capture and validation","100-item mock transport and scoring"]}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sp=parser.add_subparsers(dest="cmd",required=True)
    a=sp.add_parser("validate-profile"); a.add_argument("profile")
    a=sp.add_parser("grade")
    for key in ("profile","ledger","set","submission"): a.add_argument(key)
    a=sp.add_parser("report"); a.add_argument("ledger"); a.add_argument("--date",required=True)
    a=sp.add_parser("session-report"); a.add_argument("profile"); a.add_argument("ledger"); a.add_argument("--date",required=True); a.add_argument("--session",required=True,type=int)
    sp.add_parser("self-test")
    args=parser.parse_args()
    if args.cmd=="validate-profile":
        p=read(args.profile); validate_profile(p)
        out={"valid":True,"daily_questions":p["questions_per_set"]*p["sets_per_session"]*p["sessions_per_day"]}
    elif args.cmd=="grade":
        l=read(args.ledger) if Path(args.ledger).exists() else {"version":1,"sets":[]}
        rec,fresh=grade(read(args.profile),l,read(args.set),read(args.submission))
        if fresh: save_atomic(args.ledger,l)
        out={"new_record":fresh,"record":rec}
        if len({q["target_id"] for q in rec["attempts"]})>1:
            # Do not use mixed-target net as an exam score.
            out["record"]["summary"].pop("net_marks",None)
    elif args.cmd=="report": out=report(read(args.ledger),args.date)
    elif args.cmd=="session-report": out=session_report(read(args.profile),read(args.ledger),args.date,args.session)
    else: out=self_test()
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=="__main__":
    try: main()
    except (ValueError, TypeError, KeyError, OSError) as exc:
        print(f"Error: {exc}",file=sys.stderr); sys.exit(1)
