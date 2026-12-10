"""Narração Piper Faber por cena -> voz.wav + timings.json (cada fala encaixada no slot da cena)"""
import json, subprocess, tempfile, numpy as np, soundfile as sf, sys
PIPER='/home/claude/tts-models/piper/pt_BR-faber-medium.onnx'
SP={'KFOOD':'Quêi fúd','WhatsApp':'zap','TresK':'Três K'}
L=[(0.15,5.0,"Você ainda anota pedido no WhatsApp? Então você perde dinheiro todo dia."),
(5.1,7.9,"Mensagem atrás de mensagem."),
(8.0,15.0,"Quanto é? Pedido perdido, pedido errado, cliente esperando resposta."),
(15.2,19.4,"Com o KFOOD, seu cardápio vira um link só."),
(20.2,30.0,"O cliente vê o cardápio, monta o pedido e escolhe como vai pagar, sem mandar uma mensagem."),
(30.2,34.8,"E pra você, o pedido chega organizado no painel:"),
(35.6,40.4,"o que é, pra quem é, quanto é."),
(41.2,45.0,"Sem bagunça, sem erro."),
(45.2,55.0,"São quinze dias grátis pra testar, sem comissão por pedido. Essencial, quarenta e nove e noventa por mês. Profissional, oitenta e nove e noventa."),
(55.2,59.8,"Comida boa merece pedido sem bagunça. Teste grátis no link da bio.")]
def say(text,ls):
    for a,b in SP.items(): text=text.replace(a,b)
    f=tempfile.mktemp(suffix='.wav')
    subprocess.run(['piper','--model',PIPER,'--length_scale',str(ls),'--sentence_silence','0.18','--output_file',f],input=text.encode(),check=True,capture_output=True)
    s,sr=sf.read(f); a=np.abs(s); i=np.where(a>a.max()*0.02)[0]; return s[max(0,i[0]-150):i[-1]+400],sr
SR=22050; v=np.zeros(int(60*SR)); out=[]
for st,en,tx in L:
    ls=0.97
    while True:
        s,SR=say(tx,ls); d=len(s)/SR
        if d<=en-st or ls<0.72: break
        ls-=0.03
    i=int(st*SR); v[i:i+len(s)]+=s[:len(v)-i]; out.append({'start':st,'end':round(st+d,2),'slot':en,'ls':round(ls,2),'text':tx}); print(st,round(d,2),en-st,round(ls,2))
sf.write('voz.wav',v/np.abs(v).max()*0.9,SR); json.dump(out,open('timings.json','w'),ensure_ascii=False,indent=1)
