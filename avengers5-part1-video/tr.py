import sys,json,numpy as np,wave
from faster_whisper import WhisperModel
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
for f,lang,out in [("voice16.wav","hi","voice.json"),("ref16.wav","zh","ref.json")]:
    w_=wave.open(f);a=np.frombuffer(w_.readframes(w_.getnframes()),np.int16).astype(np.float32)/32768
    segs,_=m.transcribe(a,language=lang,word_timestamps=True,vad_filter=True)
    R=[{"s":s.start,"e":s.end,"t":s.text,"w":[[w.start,w.end,w.word] for w in s.words]} for s in segs]
    json.dump(R,open(out,"w"),ensure_ascii=False)
    for s in R: print(f"{s['s']:.1f}-{s['e']:.1f} {s['t']}")
    print("=====")
