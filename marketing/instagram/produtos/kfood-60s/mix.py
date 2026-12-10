import subprocess
fc=("[0:a]aresample=48000,highpass=f=80,equalizer=f=3500:t=q:w=1.2:g=2,acompressor=threshold=-20dB:ratio=3:attack=5:release=120:makeup=2,aformat=channel_layouts=stereo,asplit=2[v][sc];"
    "[1:a]aresample=48000,volume=0.45[m];[m][sc]sidechaincompress=threshold=0.02:ratio=8:attack=30:release=300[md];"
    "[md][v]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95,loudnorm=I=-14:TP=-1.2:LRA=9[o]")
subprocess.run(['ffmpeg','-y','-v','error','-i','voz.wav','-i','score.wav','-filter_complex',fc,'-map','[o]','-ar','48000','-t','60','mix.wav'],check=True); print('mix ok')
