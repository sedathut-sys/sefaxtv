import json,pathlib,subprocess,tempfile,time,types,unittest,wave
from pcm_input import extract_pcm,RATE
from int8_translation import translate_text
class Tokenizer:
    def encode(self,text,**kwargs):
        assert kwargs=={"add_special_tokens":True,"truncation":False}
        return [7,8,9]
    def convert_ids_to_tokens(self,ids):
        assert ids==[7,8,9]
        return ["Hello","world","</s>"]
    def convert_tokens_to_ids(self,tokens):
        assert tokens==["Merhaba","dünya"]
        return [10,11]
    def decode(self,ids,**kwargs):
        assert ids==[10,11] and kwargs=={"skip_special_tokens":True}
        return "Merhaba dünya"
class Model:
    def translate_batch(self,tokens,**kwargs):
        assert tokens==[["Hello","world","</s>"]]
        assert kwargs["beam_size"] in (2,4) and kwargs["max_input_length"]==400
        return [types.SimpleNamespace(hypotheses=[["Merhaba","dünya"]])]
class Tests(unittest.TestCase):
    def test_real_pcm(self):
        with tempfile.TemporaryDirectory() as d:
            root=pathlib.Path(d);mp4=root/"input.mp4";ts=root/"input.ts";wav=root/"reference.wav"
            def ff(*args):subprocess.run(["ffmpeg","-nostdin","-v","error","-y",*map(str,args)],check=True,timeout=15)
            ff("-f","lavfi","-i","testsrc2=size=320x180:rate=25","-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","4.8","-c:v","libx264","-preset","ultrafast","-c:a","aac",mp4)
            ff("-i",mp4,"-c","copy","-f","mpegts",ts)
            t=time.perf_counter();data=extract_pcm(ts);elapsed=time.perf_counter()-t
            ff("-i",ts,"-map","0:a:0","-vn","-ac","1","-ar",RATE,"-c:a","pcm_s16le",wav)
            with wave.open(str(wav),"rb") as w:
                self.assertEqual((w.getframerate(),w.getnchannels(),w.getsampwidth()),(RATE,1,2))
                self.assertEqual(data,w.readframes(w.getnframes()))
            duration=len(data)/(RATE*2)
            self.assertTrue(4.7<=duration<=5.0)
            print("PCM_RESULT",json.dumps({"duration_s":duration,"bytes":len(data),"extract_s":elapsed,"pcm_matches_reference":True,"source_video_reencoded":False}),flush=True)
            with self.assertRaises(FileNotFoundError):extract_pcm(root/"missing.ts")
            long=root/"long.ts";ff("-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-t","8","-c:a","aac","-f","mpegts",long)
            with self.assertRaises(ValueError):extract_pcm(long)
    def test_token_contract(self):
        for beam in (2,4):self.assertEqual(translate_text(Tokenizer(),Model(),"Hello world",beam),"Merhaba dünya")
        for text in ("","x"*2001):
            with self.assertRaises(ValueError):translate_text(Tokenizer(),Model(),text)
        with self.assertRaises(ValueError):translate_text(Tokenizer(),Model(),"Hello",1)
        class TooLong(Tokenizer):
            def encode(self,*a,**k):return [1]*401
        with self.assertRaises(ValueError):translate_text(TooLong(),Model(),"Hello")
        class NoOutput(Model):
            def translate_batch(self,*a,**k):return [types.SimpleNamespace(hypotheses=[])]
        with self.assertRaises(ValueError):translate_text(Tokenizer(),NoOutput(),"Hello")
        print("PASS tokenizer special-token contract (mock), input bounds, empty output rejected",flush=True)
if __name__=="__main__":unittest.main()
