"""Offline 0.48 report analyzer. No models, no network, no media reads."""
import argparse,json,math,pathlib,re,statistics
STAGES=("asr_s","mt_s","tts_s")
def number(x,field,positive=False):
    if isinstance(x,bool) or not isinstance(x,(int,float)) or not math.isfinite(x) or x<0 or (positive and x==0):
        raise ValueError("invalid "+field)
    return float(x)
def read_json(path):
    if path.stat().st_size>2_000_000:raise ValueError("report too large")
    return json.loads(path.read_text(encoding="utf-8"))
def validate(report):
    hashes=report["source_sha256"]
    pairs=report["pairs"]
    if len(hashes)!=3 or len(set(hashes))!=3 or not all(isinstance(h,str) and re.fullmatch(r"[0-9a-f]{64}",h) for h in hashes) or len(pairs)!=3:
        raise ValueError("three distinct source hashes and pairs required")
    rows={"baseline":[],"pcm":[]}
    for i,pair in enumerate(pairs):
        if pair["sample"]!=i:raise ValueError("sample order")
        for mode in rows:
            x=pair[mode]
            duration=number(x["duration_s"],"duration",True)
            if not 3.8<=duration<=6.4:raise ValueError("duration range")
            if x["ok"] is not True:raise ValueError("media validation failed")
            work=number(x["work_wall_s"],"work",True)
            verify=number(x["verify_s"],"verify")
            total=number(x["verified_wall_s"],"verified wall",True)
            if abs(total-work-verify)>.002:raise ValueError("wall mismatch")
            rtf=total/duration
            if abs(rtf-number(x["rtf"],"rtf",True))>.002:raise ValueError("rtf mismatch")
            stages={k:number(x["model_stages"][k],k) for k in STAGES}
            residual=work-sum(stages.values())
            if residual<-.005:raise ValueError("overlapping stage times")
            stages["other_work_s"]=max(0,residual)
            stages["verify_s"]=verify
            if not all(isinstance(x[k],str) and x[k].strip() for k in ("transcript","translation")):raise ValueError("empty text")
            rows[mode].append({"duration":duration,"rtf":rtf,"total":total,"stages":stages,"transcript":x["transcript"],"translation":x["translation"]})
        if abs(rows["baseline"][-1]["duration"]-rows["pcm"][-1]["duration"])>.001:raise ValueError("paired duration mismatch")
    return hashes,rows
def review_ok(review,hashes):
    if not isinstance(review,dict) or review.get("schema")!="sefa-quality-review-v1":return False
    items=review.get("samples")
    if not isinstance(items,list) or len(items)!=3 or not all(isinstance(x,dict) for x in items):return False
    if {x.get("sha256") for x in items}!=set(hashes):return False
    # Explicit review of each candidate, not generated from exact text equality.
    return all(all(x.get(k) is True for k in ("reference_transcript","meaning","numbers_negation_names","voice_listening","av_sync")) for x in items)
def analyze(report,review=None):
    hashes,rows=validate(report)
    result={"scope":"offline three-sample paired evidence; not live playback or deployment acceptance","baseline_kind":"GitHub 0.32 vs PCM 0.47 (not local Codex baseline)","automatic_promotion":False}
    for mode,data in rows.items():
        rtfs=[x["rtf"] for x in data]
        stage_rtf={k:statistics.median(x["stages"][k]/x["duration"] for x in data) for k in data[0]["stages"]}
        result[mode]={"sample_rtf":rtfs,"median_rtf":statistics.median(rtfs),"worst_rtf":max(rtfs),"under_realtime":sum(x<1 for x in rtfs),"target_0_7":sum(x<=.7 for x in rtfs),"median_stage_rtf":stage_rtf}
    match=all(a["transcript"]==b["transcript"] and a["translation"]==b["translation"] for a,b in zip(rows["baseline"],rows["pcm"]))
    result["exact_text_match"]=match
    result["explicit_quality_review"]=review_ok(review,hashes)
    result["all_samples_faster"]=all(b["rtf"]<a["rtf"] for a,b in zip(rows["baseline"],rows["pcm"]))
    result["candidate_meets_speed_target"]=result["pcm"]["worst_rtf"]<=.7
    result["candidate_under_realtime"]=result["pcm"]["worst_rtf"]<1
    # Select only a robust dominant stage among slower-than-target samples.
    slow=[x for x in rows["pcm"] if x["rtf"]>.7]
    order={"asr_s":"ASR model/thread profile","mt_s":"translation INT8 candidate","tts_s":"TTS runtime profiling","other_work_s":"PCM/fit/mux profiling","verify_s":"media verification profiling"}
    if not slow:
        target="none-speed-target-met"
    else:
        votes=[max(x["stages"],key=x["stages"].get) for x in slow]
        candidate=max(set(votes),key=lambda k:(votes.count(k),k))
        shares=[x["stages"][candidate]/x["total"] for x in slow]
        target=order[candidate] if votes.count(candidate)>len(slow)/2 and statistics.median(shares)>=.4 else "mixed-profile-no-single-change"
    result["next_experiment"]=target
    result["recommendation"]="review-required"
    if not result["all_samples_faster"]:result["recommendation"]="retain-baseline"
    elif result["candidate_under_realtime"] and result["explicit_quality_review"]:result["recommendation"]="candidate-for-controlled-live-test"
    elif not result["candidate_under_realtime"]:result["recommendation"]="target-measured-bottleneck"
    return result
def main():
    p=argparse.ArgumentParser()
    p.add_argument("report",type=pathlib.Path)
    p.add_argument("--review",type=pathlib.Path)
    p.add_argument("--out",type=pathlib.Path,required=True)
    a=p.parse_args()
    if a.out.exists():p.error("new output path required")
    try:result=analyze(read_json(a.report),read_json(a.review) if a.review else None)
    except (ValueError,KeyError,TypeError,AttributeError,OSError) as exc:
        p.error("invalid or incomplete report: "+type(exc).__name__)
    with a.out.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2,allow_nan=False)
    print(json.dumps(result,ensure_ascii=False,allow_nan=False))
if __name__=="__main__":main()
