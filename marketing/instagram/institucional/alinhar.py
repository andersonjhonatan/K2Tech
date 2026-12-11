"""Alinha o texto (frases) ao áudio da ElevenLabs: sintetiza as mesmas frases com Piper e faz DTW em MFCC.
uso: python3 alinhar.py N audio.wav  -> tN.json com início/fim de cada frase e o custo do alinhamento"""
import sys, json, re, subprocess, tempfile, numpy as np, soundfile as sf, librosa
N=int(sys.argv[1]); AUD=sys.argv[2]
md=open('roteiros.md').read()
blocks=re.findall(r'```\n(.*?)```',md,re.S)[N-1]
scenes=[b.strip() for b in blocks.split('\n\n') if b.strip()]
PIPER='/home/claude/tts-models/piper/pt_BR-faber-medium.onnx'
SR=16000
def say(t):
    f=tempfile.mktemp(suffix='.wav')
    subprocess.run(['piper','--model',PIPER,'--output_file',f],input=t.replace('WhatsApp','zap').encode(),check=True,capture_output=True)
    s,sr=sf.read(f); s=librosa.resample(s,orig_sr=sr,target_sr=SR); a=np.abs(s); i=np.where(a>a.max()*.02)[0]; return s[i[0]:i[-1]]
items=[]; ref=[]; t=0
for si,sc in enumerate(scenes):
    for sent in re.split(r'(?<=[.?!:])\s+',sc):
        if not sent.strip(): continue
        s=say(sent); items.append({'scene':si,'text':sent,'r0':t,'r1':t+len(s)/SR}); ref.append(s); ref.append(np.zeros(int(.25*SR))); t+=len(s)/SR+.25
ref=np.concatenate(ref)
y,_=librosa.load(AUD,sr=SR)
H=160
def feat(x): m=librosa.feature.mfcc(y=x,sr=SR,n_mfcc=20,hop_length=H); m=m[1:]; return (m-m.mean(1,keepdims=True))/(m.std(1,keepdims=True)+1e-6)
A=feat(ref); B=feat(y)
D,wp=librosa.sequence.dtw(X=A,Y=B,metric='euclidean'); wp=wp[::-1]
cost=D[-1,-1]/len(wp)
def map_t(tr):
    fr=int(tr*SR/H); k=np.searchsorted(wp[:,0],fr); k=min(k,len(wp)-1); return wp[k,1]*H/SR
for it in items: it['start']=round(map_t(it['r0']),2); it['end']=round(map_t(it['r1']),2); del it['r0'],it['r1']
json.dump({'dur':round(len(y)/SR,2),'cost':round(float(cost),3),'items':items},open(f't{N}.json','w'),ensure_ascii=False,indent=1)
print(N,AUD,'cost',round(float(cost),3),'dur',round(len(y)/SR,2))
for it in items: print(it['scene'],it['start'],it['end'],it['text'][:50])
