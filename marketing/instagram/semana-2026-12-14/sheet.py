import sys
from PIL import Image
out=sys.argv[1]; fs=sys.argv[2:]
ims=[Image.open(f).convert('RGB') for f in fs]; H=int(__import__('os').environ.get('H','900'))
ims=[i.resize((int(i.width*H/i.height),H)) for i in ims]
cols=min(int(__import__('os').environ.get('COLS','3')),len(ims)); rows=(len(ims)+cols-1)//cols; W=max(i.width for i in ims)
c=Image.new('RGB',(W*cols,H*rows),'#888')
for k,i in enumerate(ims): c.paste(i,((k%cols)*W,(k//cols)*H))
c.save(out,quality=80)
