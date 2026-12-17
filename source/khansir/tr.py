import json,sys
from faster_whisper import WhisperModel
m=WhisperModel(sys.argv[2],device="cpu",compute_type="int8")
segs,info=m.transcribe(__import__("numpy").fromfile(sys.argv[1],dtype="float32"),language="hi",word_timestamps=True,beam_size=5)
out=[]
for s in segs:
    print(f"[{s.start:.2f}-{s.end:.2f}] {s.text}")
    for w in s.words: out.append([w.start,w.end,w.word])
json.dump(out,open(sys.argv[3],"w"),ensure_ascii=False)
