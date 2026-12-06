"""Local, authorized TS input -> 16 kHz mono PCM for ASR; no video decode/re-encode.
Independent experiment; not connected to the Windows local session.
"""
from pathlib import Path
import subprocess
RATE=16000
MAX_SECONDS=6.5
def extract_pcm(source):
    source=Path(source).resolve(strict=True)
    if not source.is_file():raise ValueError("local file required")
    # Bound output to slightly beyond the accepted duration so overlong input is rejected.
    data=subprocess.run(["ffmpeg","-nostdin","-v","error","-protocol_whitelist","file,pipe",
        "-f","mpegts","-i",str(source),"-map","0:a:0","-vn","-sn","-dn",
        "-ac","1","-ar",str(RATE),"-t","6.6","-f","s16le","-acodec","pcm_s16le","pipe:1"],
        stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=10).stdout
    if not data or len(data)%2 or len(data)>int(RATE*MAX_SECONDS*2):raise ValueError("PCM duration or format")
    return data
def asr_array(pcm):
    import numpy as np
    if not pcm or len(pcm)%2 or len(pcm)>int(RATE*MAX_SECONDS*2):raise ValueError("PCM duration or format")
    return np.frombuffer(pcm,dtype="<i2").astype(np.float32)/32768.0
