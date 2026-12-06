"""Explicit opt-in, offline benchmark. Reuse the existing Marian model snapshot; no downloads.
Each engine runs in a separate process to avoid simultaneous model memory.
"""
import argparse,hashlib,json,os,pathlib,shutil,statistics,subprocess,sys,time
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
os.environ["OMP_NUM_THREADS"]="2"
os.environ["MKL_NUM_THREADS"]="2"
MODEL_ID="Helsinki-NLP/opus-mt-tc-big-en-tr"
TEXTS=[
 "The government announced a new energy plan.",
 "The goalkeeper saved the shot in the final minute.",
 "The committee did not approve the proposal.",
 "The meeting starts at noon tomorrow.",
 "The team won by two goals to one.",
 "Officials said the road would reopen after the storm."
]
def run_child(args):
    started=time.perf_counter()
    if args.mode=="convert":
        from ctranslate2.converters import TransformersConverter
        if args.ct2_dir.exists():raise FileExistsError("choose a new CT2 output directory")
        TransformersConverter(str(args.model_dir),trust_remote_code=False).convert(str(args.ct2_dir),quantization="int8",force=False)
        print(json.dumps({"conversion_s":time.perf_counter()-started},ensure_ascii=True));return
    if args.mode=="torch":
        import torch
        from transformers import MarianMTModel,MarianTokenizer
        torch.set_num_threads(2);torch.set_num_interop_threads(1)
        tokenizer=MarianTokenizer.from_pretrained(str(args.model_dir),local_files_only=True)
        model=MarianMTModel.from_pretrained(str(args.model_dir),local_files_only=True).eval()
        @torch.inference_mode()
        def translate(text,beam):
            tokens=tokenizer(text,return_tensors="pt",truncation=False)
            if tokens["input_ids"].shape[-1]>400:raise ValueError("input too long")
            output=model.generate(**tokens,max_new_tokens=128,num_beams=beam,do_sample=False)
            return tokenizer.batch_decode(output,skip_special_tokens=True)[0].strip()
    else:
        from int8_translation import Int8Translator
        translate=Int8Translator(args.ct2_dir,args.model_dir).translate
    load=time.perf_counter()-started
    warm_start=time.perf_counter();translate(TEXTS[0],4);warmup=time.perf_counter()-warm_start
    rows=[]
    # Same model + beam4 first; then optional balanced beam2 for the candidate only.
    for beam in ([4] if args.mode=="torch" else [4,2]):
        for text in TEXTS:
            t=time.perf_counter();output=translate(text,beam);seconds=time.perf_counter()-t
            rows.append({"beam":beam,"text":text,"translation":output,"seconds":seconds})
    print(json.dumps({"load_s":load,"warmup_s":warmup,"rows":rows},ensure_ascii=True))
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--model-dir",type=pathlib.Path,required=True,help="existing local HF Marian model snapshot")
    p.add_argument("--ct2-dir",type=pathlib.Path,required=True,help="new conversion directory")
    p.add_argument("--report",type=pathlib.Path,required=True)
    p.add_argument("--mode",choices=["parent","convert","torch","ct2"],default="parent",help=argparse.SUPPRESS)
    args=p.parse_args()
    args.model_dir=args.model_dir.resolve(strict=True);args.ct2_dir=args.ct2_dir.resolve()
    config=json.loads((args.model_dir/"config.json").read_text(encoding="utf-8"))
    if config.get("model_type")!="marian":raise ValueError("Marian model required")
    if args.mode!="parent":run_child(args);return
    # Never delete or overwrite an existing model or report.
    if args.ct2_dir.exists() or args.report.exists():raise FileExistsError("new output and report paths required")
    if args.model_dir in args.ct2_dir.parents or args.ct2_dir in args.model_dir.parents:raise ValueError("use separate model directories")
    args.ct2_dir.parent.mkdir(parents=True,exist_ok=True)
    args.report.parent.mkdir(parents=True,exist_ok=True)
    size=sum(f.stat().st_size for f in args.model_dir.rglob("*") if f.is_file())
    free=shutil.disk_usage(args.ct2_dir.parent).free
    if free<max(512*1024**2,2*size):raise RuntimeError("insufficient free disk for isolated conversion")
    def child(mode):
        cmd=[sys.executable,__file__,"--model-dir",str(args.model_dir),"--ct2-dir",str(args.ct2_dir),"--report",str(args.report),"--mode",mode]
        r=subprocess.run(cmd,capture_output=True,text=True,encoding="utf-8",timeout=600)
        if r.returncode:raise RuntimeError(mode+": "+r.stderr[-3000:])
        return json.loads(r.stdout.strip().splitlines()[-1])
    result={"model_expected":MODEL_ID,"local_model_path":str(args.model_dir),"model_config_sha256":hashlib.sha256((args.model_dir/"config.json").read_bytes()).hexdigest(),"original_model_bytes":size,"offline":True,"quality_accepted":False}
    try:
        result["torch"]=child("torch")
        result["conversion"]=child("convert")
        result["ct2"]=child("ct2")
        result["converted_bytes"]=sum(f.stat().st_size for f in args.ct2_dir.rglob("*") if f.is_file())
        base=result["torch"]["rows"];candidate=result["ct2"]["rows"]
        result["profiles"]=[]
        for beam in (4,2):
            rows=[x for x in candidate if x["beam"]==beam]
            result["profiles"].append({"beam":beam,"median_s":statistics.median(x["seconds"] for x in rows),"baseline_median_s":statistics.median(x["seconds"] for x in base),"exact_match":sum(a["translation"]==b["translation"] for a,b in zip(base,rows)),"samples":len(rows)})
        result["outcome"]="MEASURED_REQUIRES_QUALITY_REVIEW"
    except Exception as e:
        result.update(outcome="UNVERIFIED",error=str(e))
    with args.report.open("x",encoding="utf-8") as f:json.dump(result,f,ensure_ascii=False,indent=2)
    print(json.dumps(result,ensure_ascii=True))
    if result["outcome"]=="UNVERIFIED":raise SystemExit(2)
if __name__=="__main__":main()
