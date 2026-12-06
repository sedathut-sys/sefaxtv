"""Explicit offline local-model pilot; never downloads models or edits existing files."""
import os,sys,argparse,json,time
from pathlib import Path
os.environ["HF_HUB_OFFLINE"]="1"
os.environ["TRANSFORMERS_OFFLINE"]="1"
from pipeline import Pipeline,ROOT
from pcm_worker import PcmWorker
def main():
    p=argparse.ArgumentParser()
    p.add_argument("--owned-input",action="store_true",help="confirm permission to process the supplied media")
    p.add_argument("--output",type=Path,required=True,help="new directory")
    p.add_argument("--domain",choices=["general","football"],default="general")
    p.add_argument("source",type=Path,nargs="+")
    a=p.parse_args()
    if not a.owned_input or not 1<=len(a.source)<=6:p.error("explicit permission and 1-6 local TS files required")
    if a.output.exists():p.error("output already exists")
    if any(not x.is_file() for x in a.source):p.error("local files required")
    sys.path.insert(0,str(ROOT/"pilot032"))
    from live_worker import Worker
    t=time.monotonic();original=Worker();load=time.monotonic()-t
    pipeline=Pipeline(a.output,PcmWorker(original.asr,original.mt,original.voice),a.domain)
    try:
        for source in a.source:
            row=pipeline.process(source)
            print("PART",json.dumps({k:v for k,v in row.items() if k!="translation"}),flush=True)
    finally:pipeline.close()
    report={"model_load_s":load,"rows":[{k:v for k,v in row.items() if k!="translation"} for row in pipeline.rows],"scope":"finite local TS; no live or browser capture"}
    with (a.output/"report.json").open("x",encoding="utf-8") as f:json.dump(report,f,indent=2)
if __name__=="__main__":main()
