"""Encaixa a narração da ElevenLabs (Fernando Will) nos tempos das cenas -> voz.wav + timings.json"""
import json, numpy as np, soundfile as sf, subprocess
subprocess.run(['ffmpeg','-y','-v','error','-i','voz-elevenlabs.mp3','-ac','1','-ar','44100','v_el.wav'],check=True)
s,sr=sf.read('v_el.wav')
T=json.load(open('timings.json'))
# (início no áudio, fim no áudio, onde entra no vídeo)
SEG=[(0.0,5.02,0.05),(5.28,7.14,5.15),(7.42,12.08,7.6),(12.42,15.16,15.2),(15.38,21.54,18.4),
     (21.78,24.82,30.2),(25.08,27.30,33.7),(27.52,29.32,41.2),(29.52,38.42,45.3),(38.6,43.31,55.15)]
out=np.zeros(int(60*sr))
for k,(a,b,at) in enumerate(SEG):
    seg=s[max(0,int((a-.05)*sr)):int((b+.08)*sr)].copy(); f=int(.02*sr); seg[:f]*=np.linspace(0,1,f); seg[-f:]*=np.linspace(1,0,f)
    i=int(at*sr); n=min(len(seg),len(out)-i); out[i:i+n]+=seg[:n]
    T[k]['start']=at; T[k]['end']=round(at+(b-a),2)
sf.write('voz.wav',out,sr); json.dump(T,open('timings.json','w'),ensure_ascii=False,indent=1)
[print(t['start'],t['end'],t['text'][:40]) for t in T]
