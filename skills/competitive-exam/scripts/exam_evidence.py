#!/usr/bin/env python3
"""Analyze manually researched, authenticated exam-paper topic counts (stdlib only)."""
import argparse
from collections import defaultdict
from datetime import date
import json
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def nonempty(v):
    return isinstance(v, str) and bool(v.strip())


def count(v):
    return type(v) is int and v >= 0


def analyze(pack):
    require(isinstance(pack, dict) and pack.get("version") == 1, "Evidence version must be 1")
    require(nonempty(pack.get("target_id")), "Missing exact target ID")
    require(nonempty(pack.get("syllabus_source")), "Missing current syllabus source")
    as_of = date.fromisoformat(pack["as_of"])
    topics = pack.get("topics")
    require(isinstance(topics, list) and bool(topics), "A current syllabus topic map is required")
    topic_map = {}
    for t in topics:
        require(isinstance(t, dict) and nonempty(t.get("id")) and nonempty(t.get("subject")) and nonempty(t.get("name")),
                "Each topic needs ID, subject and name")
        require(t["id"] not in topic_map, "Duplicate topic ID")
        topic_map[t["id"]] = t
    rows = pack.get("administrations")
    require(isinstance(rows, list), "Administrations must be a list")
    seen_admin, seen_cycle_date, seen_papers = set(), set(), set()
    eligible = []
    for a in rows:
        require(isinstance(a, dict) and all(nonempty(a.get(k)) for k in ("id","cycle","source")),
                "Each administration needs ID, cycle and source")
        require(a["id"] not in seen_admin, "Duplicate administration ID")
        seen_admin.add(a["id"])
        require(a.get("status") in ("held","cancelled","unknown","sample"), "Invalid administration status")
        require(type(a.get("comparable")) is bool, "Declare stage/pattern comparability")
        if a.get("date") is not None:
            d = date.fromisoformat(a["date"])
            require(d <= as_of, "Future administration cannot be counted/history")
        else:
            d = None
        if a["status"] == "held":
            require(d is not None, "Confirmed held administration needs actual date")
            identity=(a["cycle"].strip().casefold(),d)
            require(identity not in seen_cycle_date, "Duplicate cycle/date; nest shifts under one administration")
            seen_cycle_date.add(identity)
        expected = a.get("expected_shifts")
        require(expected is None or (count(expected) and expected>0), "Invalid expected shift count")
        papers=a.get("papers",[])
        require(isinstance(papers,list), "Papers must be a list")
        require(expected is None or len(papers)<=expected, "More papers than expected shifts")
        shifts=set()
        for paper in papers:
            require(isinstance(paper,dict) and nonempty(paper.get("id")) and nonempty(paper.get("shift")), "Paper needs ID and shift")
            require(paper["id"] not in seen_papers and paper["shift"] not in shifts, "Duplicate paper or equivalent shift")
            seen_papers.add(paper["id"]); shifts.add(paper["shift"])
            require(paper.get("status") in ("authenticated","unverified","missing","sample"), "Invalid paper status")
            require(paper.get("key_status") in ("official-final","provisional","missing","unknown"), "Invalid key status")
            if paper["key_status"]=="official-final":
                require(nonempty(paper.get("key_source")), "Official final key requires source")
            if paper["status"]!="authenticated":
                require(not paper.get("topic_counts"), "Do not code unverified/sample/missing paper as authenticated history")
                continue
            require(nonempty(paper.get("source")), "Authenticated paper requires source")
            total=paper.get("total_questions"); unmapped=paper.get("unmapped_questions"); excluded=paper.get("excluded_questions")
            require(count(total) and total>0 and count(unmapped) and count(excluded), "Invalid paper coverage")
            tc=paper.get("topic_counts")
            require(isinstance(tc,dict) and all(k in topic_map and count(v) for k,v in tc.items()),
                    "Unknown topic or invalid count")
            require(sum(tc.values())+unmapped+excluded==total, "Topic counts + unmapped + excluded must equal full paper count")
        if a["status"]=="held" and a["comparable"]:
            eligible.append(a)
    eligible.sort(key=lambda a:(a["date"],a["id"]),reverse=True)
    window=eligible[:10]
    stats=[]; usable=[]; topic_total_questions=defaultdict(int)
    for a in window:
        papers=a.get("papers",[])
        verified=[p for p in papers if p["status"]=="authenticated"]
        full=[p for p in verified if p["unmapped_questions"]==0 and p["total_questions"]>p["excluded_questions"]]
        partial=[p for p in verified if p["unmapped_questions"]>0]
        explicit_missing=sum(p["status"]!="authenticated" for p in papers)
        known_missing=explicit_missing+(a["expected_shifts"]-len(papers) if a.get("expected_shifts") is not None else 0)
        coverage={"id":a["id"],"cycle":a["cycle"],"date":a["date"],"authenticated_papers":len(verified),
                  "fully_coded_papers":len(full),"partially_coded_papers":len(partial),
                  "official_final_keys":sum(p["key_status"]=="official-final" for p in verified),
                  "mapped_questions":sum(sum(p["topic_counts"].values()) for p in verified),
                  "unmapped_questions":sum(p["unmapped_questions"] for p in verified),
                  "excluded_questions":sum(p["excluded_questions"] for p in verified),
                  "known_missing_or_unverified_shifts":known_missing,
                  "expected_shifts":a.get("expected_shifts")}
        stats.append(coverage)
        if full:
            # Equal shift contribution within each administration, then equal administration contribution.
            shares={t:sum(p["topic_counts"].get(t,0)/(p["total_questions"]-p["excluded_questions"]) for p in full)/len(full) for t in topic_map}
            presence={t:any(p["topic_counts"].get(t,0)>0 for p in full) for t in topic_map}
            for p in full:
                for t,n in p["topic_counts"].items(): topic_total_questions[t]+=n
            usable.append((a["id"],shares,presence))
    n=len(usable)
    ranked=[]
    # Linear recency heuristic by observed rank, not a fitted forecast.
    weights=[1-0.05*i for i in range(n)]
    for t,item in topic_map.items():
        share=sum(u[1][t] for u in usable)/n if n else None
        recency=sum(w*u[1][t] for w,u in zip(weights,usable))/sum(weights) if n else None
        ranked.append({"topic_id":t,"subject":item["subject"],"topic":item["name"],
                       "observed_administrations":sum(u[2][t] for u in usable),
                       "coded_administrations":n,"coded_question_count":topic_total_questions[t],
                       "mean_historical_share_pct":round(100*share,2) if share is not None else None,
                       "recency_weighted_share_pct":round(100*recency,2) if recency is not None else None})
    ranked.sort(key=lambda r:(-(r["recency_weighted_share_pct"] or 0),r["subject"],r["topic_id"]))
    # A conservative descriptive evidence label: not a probability or guarantee.
    fully_covered = sum(x["expected_shifts"] is not None and x["fully_coded_papers"] == x["expected_shifts"] for x in stats)
    coverage_label=("substantial coded sample" if n>=5 and n>=0.8*len(window) and fully_covered>=0.8*len(window) else
                    "limited coded sample" if n else "no complete coded sample")
    return {"target_id":pack["target_id"],"as_of":pack["as_of"],"latest_window_size":len(window),
            "target_window_size":10,"confirmed_comparable_administrations_found":len(eligible),
            "administrations":stats,"coded_administrations":n,"all_known_shifts_fully_coded_administrations":fully_covered,
            "authenticated_papers":sum(x["authenticated_papers"] for x in stats),
            "fully_coded_papers":sum(x["fully_coded_papers"] for x in stats),
            "partially_coded_papers":sum(x["partially_coded_papers"] for x in stats),
            "official_final_keys":sum(x["official_final_keys"] for x in stats),
            "mapped_questions_including_partial":sum(x["mapped_questions"] for x in stats),
            "known_missing_or_unverified_shifts":sum(x["known_missing_or_unverified_shifts"] for x in stats),
            "unknown_expected_shift_count_administrations":sum(x["expected_shifts"] is None for x in stats),
            "evidence_label":coverage_label,"topic_ranking":ranked,
            "excluded_admin_ids":[a["id"] for a in rows if a["status"]!="held" or not a["comparable"]],
            "older_comparable_admin_ids":[a["id"] for a in eligible[10:]],
            "method":"Latest up to ten confirmed comparable held administrations. Only fully coded authenticated papers contribute to ranking; excluded items removed from denominator; equal shift weights within each administration; equal administration weights for historical share; recency-weighted share uses 1.00, 0.95, ... by observed administration rank. Partial papers and missing shifts are disclosed, not treated as zero.",
            "warning":"Historical topic shares, not exam-question probabilities. Incomplete archives and coding limit inference. Current syllabus and learner needs take priority."}


def self_test():
    def paper(i,shift,counts,unmapped=0,status="authenticated"):
        x={"id":f"p{i}-{shift}","shift":shift,"status":status,"key_status":"missing"}
        if status=="authenticated":
            x.update(source="fixture paper",total_questions=100,topic_counts=counts,unmapped_questions=unmapped,excluded_questions=0)
        return x
    def admin(i,papers,**kw):
        return {"id":f"a{i}","cycle":str(2014+i),"date":f"{2014+i}-09-01","status":"held",
                "comparable":True,"source":"fixture administration","expected_shifts":len(papers),"papers":papers,**kw}
    rows=[admin(i,[paper(i,"one",{"a":60,"b":40})]) for i in range(1,13)]
    rows[-1]["papers"].append(paper(12,"two",{"a":0,"b":100})); rows[-1]["expected_shifts"]=2
    rows[-2]["papers"]=[paper(11,"one",{"a":15},85)]; rows[-3]["papers"]=[paper(10,"one",{},status="missing")]
    rows[0]["comparable"]=False
    pack={"version":1,"target_id":"synthetic","as_of":"2026-12-28","syllabus_source":"fixture syllabus",
          "topics":[{"id":"a","subject":"S","name":"A"},{"id":"b","subject":"S","name":"B"},{"id":"c","subject":"S","name":"New topic"}],
          "administrations":rows}
    out=analyze(pack)
    assert out["latest_window_size"]==10 and out["confirmed_comparable_administrations_found"]==11
    assert out["coded_administrations"]==8 and out["fully_coded_papers"]==9
    assert out["partially_coded_papers"]==1 and out["known_missing_or_unverified_shifts"]==1
    assert out["all_known_shifts_fully_coded_administrations"]==8
    a=next(x for x in out["topic_ranking"] if x["topic_id"]=="a")
    assert a["mean_historical_share_pct"]==56.25 and a["observed_administrations"]==8
    assert analyze(pack|{"administrations":[]})["topic_ranking"][0]["mean_historical_share_pct"] is None
    for bad in (pack|{"administrations":rows+[rows[-1]]},
                pack|{"administrations":[rows[1]|{"papers":[paper(2,"one",{"a":101})]}]},
                pack|{"administrations":[rows[1]|{"papers":[paper(2,"one",{"other":100})]}]}):
        try: analyze(bad)
        except ValueError: pass
        else: raise AssertionError("Invalid evidence accepted")
    return {"passed":True,"checks":["latest-ten window","equal shift weighting","partial/missing isolation","no-history fallback",
                                      "duplicate administration rejection","question count reconciliation","unknown topic rejection"]}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sp=ap.add_subparsers(dest="command",required=True)
    a=sp.add_parser("analyze");a.add_argument("pack")
    sp.add_parser("self-test")
    args=ap.parse_args()
    if args.command=="self-test": out=self_test()
    else:
        with open(args.pack,encoding="utf-8") as f: out=analyze(json.load(f))
    print(json.dumps(out,ensure_ascii=False,indent=2))

if __name__=="__main__":
    try: main()
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(f"Error: {exc}",file=sys.stderr);sys.exit(1)
