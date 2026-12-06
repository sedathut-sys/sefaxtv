"""Experimental same-model INT8 translator adapter, not a replacement for the approved path."""
class Int8Translator:
    def __init__(self,model_dir,tokenizer_dir,threads=2):
        import ctranslate2
        from transformers import MarianTokenizer
        self.tokenizer=MarianTokenizer.from_pretrained(str(tokenizer_dir),local_files_only=True)
        self.model=ctranslate2.Translator(str(model_dir),device="cpu",compute_type="int8",inter_threads=1,intra_threads=threads)
    def translate(self,text,beam=2):
        return translate_text(self.tokenizer,self.model,text,beam)
def translate_text(tokenizer,model,text,beam=2):
    if not isinstance(text,str) or not text.strip() or len(text)>2000:raise ValueError("invalid input")
    if beam not in (2,4):raise ValueError("unsupported beam")
    ids=tokenizer.encode(text,add_special_tokens=True,truncation=False)
    if not ids or len(ids)>400:raise ValueError("input too long")
    tokens=tokenizer.convert_ids_to_tokens(ids)
    results=model.translate_batch([tokens],beam_size=beam,max_input_length=400,max_decoding_length=128,return_scores=False)
    if len(results)!=1 or not results[0].hypotheses:raise ValueError("empty hypothesis")
    hypothesis=results[0].hypotheses[0]
    if len(hypothesis)>=128:raise ValueError("possible truncated translation")
    output=tokenizer.decode(tokenizer.convert_tokens_to_ids(hypothesis),skip_special_tokens=True).strip()
    if not output:raise ValueError("empty translation")
    return output
