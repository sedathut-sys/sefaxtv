import pathlib,tempfile,time,unittest
from benchmark import compare,summarize,TimedASR
class Worker:
    def __init__(self,delay,metrics,text="same"):self.delay=delay;self.metrics=metrics;self.text=text;self.calls=[]
    def run(self,source,out,slot,domain):
        self.calls.append(source);time.sleep(self.delay);self.metrics["asr_s"]=self.delay;out.write_bytes(b"media")
        return {"transcript":self.text,"translation":"aynı","dub_seconds":2,"speed":1}
class Test(unittest.TestCase):
    def test_pair(self):
        with tempfile.TemporaryDirectory() as td:
            root=pathlib.Path(td);inputs=[root/str(i) for i in range(3)];metrics={}
            baseline=Worker(.025,metrics);pcm=Worker(.005,metrics)
            r=compare(baseline,pcm,inputs,[4.8]*3,"general",lambda s,o,d:o.is_file(),metrics,root)
            self.assertEqual(len(baseline.calls),4);self.assertEqual(len(pcm.calls),4)
            self.assertEqual([x["order"] for x in r["pairs"]],[["baseline","pcm"],["pcm","baseline"],["baseline","pcm"]])
            self.assertTrue(r["summary"]["all_media_checks_pass"]);self.assertTrue(r["summary"]["exact_text_match"])
            self.assertFalse(r["summary"]["automatic_promotion"])
            self.assertTrue(all(x["baseline"]["model_stages"]["asr_s"]==.025 and x["pcm"]["model_stages"]["asr_s"]==.005 for x in r["pairs"]))
            r["pairs"][0]["pcm"]["translation"]="different";self.assertFalse(summarize(r["pairs"])["exact_text_match"])
            r["pairs"][0]["pcm"]["ok"]=False;self.assertNotIn("median_rtf_reduction_pct",summarize(r["pairs"]))
    def test_lazy_asr(self):
        class Engine:
            def transcribe(self):
                def gen():time.sleep(.015);yield "segment"
                return gen(),None
        m={};wrapper=TimedASR(Engine(),m);g,_=wrapper.transcribe()
        self.assertNotIn("asr_s",m);self.assertEqual(list(g),["segment"]);self.assertGreaterEqual(m["asr_s"],.01)
if __name__=="__main__":unittest.main()
