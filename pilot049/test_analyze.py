import copy,unittest
from analyze import analyze
def fixture(pcm=3.0,asr=2.0):
    hashes=[str(i)*64 for i in range(1,4)]
    def row(work,stage):
        return {"duration_s":5,"ok":True,"work_wall_s":work,"verify_s":.1,"verified_wall_s":work+.1,"rtf":(work+.1)/5,"model_stages":{"asr_s":stage,"mt_s":.2,"tts_s":.2},"transcript":"a","translation":"b"}
    return {"source_sha256":hashes,"pairs":[{"sample":i,"baseline":row(6,4),"pcm":row(pcm,asr)} for i in range(3)]}
class Test(unittest.TestCase):
    def test_speed_without_quality(self):
        d=analyze(fixture());self.assertTrue(d["candidate_meets_speed_target"]);self.assertEqual(d["recommendation"],"review-required");self.assertFalse(d["automatic_promotion"])
    def test_review(self):
        x=fixture();review={"schema":"sefa-quality-review-v1","samples":[dict(sha256=h,reference_transcript=True,meaning=True,numbers_negation_names=True,voice_listening=True,av_sync=True) for h in x["source_sha256"]]}
        self.assertEqual(analyze(x,review)["recommendation"],"candidate-for-controlled-live-test")
        review["samples"][1]["meaning"]=False
        self.assertFalse(analyze(x,review)["explicit_quality_review"])
    def test_bottleneck(self):
        d=analyze(fixture(5.2,4.0));self.assertEqual(d["next_experiment"],"ASR model/thread profile");self.assertEqual(d["recommendation"],"target-measured-bottleneck")
    def test_worst_not_median(self):
        x=fixture();x["pairs"][2]["pcm"].update(work_wall_s=5.2,verified_wall_s=5.3,rtf=1.06)
        self.assertFalse(analyze(x)["candidate_under_realtime"])
    def test_reject_invalid(self):
        for key,value in (("rtf",.1),("ok",False),("work_wall_s",float("nan")),("duration_s",0)):
            x=fixture();x["pairs"][1]["pcm"][key]=value
            with self.assertRaises(ValueError):analyze(x)
        x=fixture();x["pairs"][0]["pcm"]["model_stages"]["asr_s"]=100
        with self.assertRaises(ValueError):analyze(x)
    def test_no_text_leak(self):
        d=analyze(fixture())
        self.assertNotIn("transcript",str(d));self.assertNotIn("translation'",str(d))
    def test_regression(self):
        self.assertEqual(analyze(fixture(6.5,4))["recommendation"],"retain-baseline")
if __name__=="__main__":unittest.main()
