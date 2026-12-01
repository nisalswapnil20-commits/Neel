from faster_whisper import WhisperModel
import json
m=WhisperModel("large-v3",device="cpu",compute_type="int8")
import numpy as np
segs,info=m.transcribe(np.fromfile("a.raw",dtype=np.float32),language="hi",word_timestamps=True,beam_size=5,condition_on_previous_text=False,vad_filter=True,vad_parameters=dict(min_silence_duration_ms=300))
out=[]
for s in segs:
    print(f"[{s.start:.2f}-{s.end:.2f}] {s.text}")
    out.append({"s":s.start,"e":s.end,"t":s.text,"w":[{"w":w.word,"s":w.start,"e":w.end} for w in s.words]})
json.dump(out,open("tr.json","w"),ensure_ascii=False,indent=1)
