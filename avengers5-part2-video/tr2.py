import numpy as np,wave
from faster_whisper import WhisperModel
m=WhisperModel("large-v3-turbo",device="cpu",compute_type="int8")
w_=wave.open('voice16.wav');a=np.frombuffer(w_.readframes(w_.getnframes()),np.int16).astype(np.float32)/32768
for s,e in [(6.5,10),(20.5,24.5),(37,51),(62,81),(114,125.6)]:
    segs,_=m.transcribe(a[int(s*16000):int(e*16000)],language="hi",word_timestamps=True,vad_filter=False,condition_on_previous_text=False)
    print("##",s,e)
    for sg in segs:
        print(' '.join(f"{s+w.start:.1f}{w.word}" for w in sg.words))
