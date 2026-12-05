import json,sys
S=sys.argv[1]
hw=[w for s in json.load(open(S+'/trA.json')) for w in s['words'] if not (31.4<w['s']<47.4)]+json.load(open(S+'/trA_mid.json'))
hw=sorted([w for w in hw],key=lambda w:w['s'])
def ts(t): return f"{int(t//3600)}:{int(t%3600//60):02d}:{t%60:05.2f}"
KEY={'skrull','skrull!','skrulls','rhodey','tony','iron','man','thanos','shak','qurbani','qaid','dardnaak','wakanda','infinity','stones','vision','civil','war','like','subscribe'}
ev=[]
for line in open(sys.argv[3],encoding='utf8'):
    a,b,txt=line.strip().split('|',2); a=float(a); b=float(b); words=txt.split()
    hs=[w['s'] for w in hw if a-0.25<=w['s']<b]
    if len(hs)<2: hs=[a+(b-a)*i/len(words) for i in range(len(words))]
    times=[hs[min(len(hs)-1,round(i*(len(hs)-1)/max(1,len(words)-1)))] for i in range(len(words))]
    times[0]=a
    for i in range(1,len(times)): times[i]=max(times[i],times[i-1]+0.08)
    chunks=[];cur=[]
    for i,w in enumerate(words):
        cur.append(i)
        if len(cur)>=3 or sum(len(words[j]) for j in cur)>=16 or w.endswith((',','?','!')): chunks.append(cur);cur=[]
    if cur:
        if len(cur)==1 and chunks and len(chunks[-1])<3: chunks[-1]+=cur
        else: chunks.append(cur)
    for ci,ch in enumerate(chunks):
        ce=times[chunks[ci+1][0]] if ci+1<len(chunks) else b+0.12
        for k,i in enumerate(ch):
            s0=times[i] if k else times[ch[0]]; s1=times[ch[k+1]] if k+1<len(ch) else ce
            parts=[]
            for j in ch:
                wd=words[j].upper()
                if j==i: parts.append(r"{\c&H00E5FF&\fscx108\fscy108}"+wd+r"{\r}")
                elif words[j].lower().strip(',?!') in KEY: parts.append(r"{\c&H4C4CFF&}"+wd+r"{\r}")
                else: parts.append(wd)
            pop=r"{\fscx118\fscy118\t(0,100,\fscx100\fscy100)}" if k==0 else ""
            ev.append(f"Dialogue: 2,{ts(s0)},{ts(s1)},Cap,,0,0,0,,{pop}{' '.join(parts)}")
hdr=r"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Noto Sans,78,&H00FFFFFF,&H00FFFFFF,&H00000000,&HA0000000,1,0,0,0,100,100,1,0,1,7,3,2,60,60,470,1
Style: T1,Noto Sans,72,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,5,2,8,50,50,215,1
Style: T2,Noto Sans,64,&H004C4CFF,&H00FFFFFF,&H00000000,&H80000000,1,0,0,0,100,100,1,0,1,5,2,8,50,50,305,1
Style: Tag,Noto Sans,34,&H00FFFFFF,&H00FFFFFF,&H000000E6,&H00000000,1,0,0,0,100,100,3,0,3,10,0,8,0,0,140,1
Style: Btn,Noto Sans,56,&H00FFFFFF,&H00FFFFFF,&H000000FF,&H00000000,1,0,0,0,100,100,1,0,3,22,0,5,0,0,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
out=[hdr,
 f"Dialogue: 1,{ts(0)},{ts(59)},Tag,,0,0,0,,{{\\fad(400,400)}} MARVEL THEORY ",
 f"Dialogue: 1,{ts(0.1)},{ts(59)},T1,,0,0,0,,{{\\fad(400,400)\\fscx90\\fscy90\\t(0,250,\\fscx100\\fscy100)}}RHODEY ASLI THA YA SKRULL?",
 f"Dialogue: 1,{ts(0.4)},{ts(59)},T2,,0,0,0,,{{\\fad(400,400)\\fscx90\\fscy90\\t(0,250,\\fscx100\\fscy100)}}TONY KO SHAK KAB HUA?",
 f"Dialogue: 3,{ts(53.9)},{ts(59)},Btn,,0,0,0,,{{\\an5\\pos(540,1640)\\fad(200,300)\\fscx40\\fscy40\\t(0,220,\\fscx108\\fscy108)\\t(220,380,\\fscx100\\fscy100)}}  LIKE  ",
 f"Dialogue: 3,{ts(54.6)},{ts(59)},Btn,,0,0,0,,{{\\an5\\pos(540,1765)\\fad(200,300)\\fscx40\\fscy40\\t(0,220,\\fscx108\\fscy108)\\t(220,380,\\fscx100\\fscy100)}}  SUBSCRIBE  ",
]+ev
open(sys.argv[2],'w',encoding='utf8').write('\n'.join(out)+'\n'); print(len(ev),'events')
