import sys,struct,re;sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'.')
from pak import Pak
p=Pak('@JEU@/1.50/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak')
for n in sys.argv[1:]:
    d=p.get('GameProject/Content/'+n); out=[]
    i=0
    while i<len(d)-4:
        L=struct.unpack('<i',d[i:i+4])[0]
        if 1<L<300 and i+4+L<=len(d) and d[i+3+L:i+4+L]==b'\0' and all(32<=c<127 for c in d[i+4:i+3+L]):
            out.append(d[i+4:i+3+L].decode()); i+=4+L; continue
        if -300<L<-1 and i+4-2*L<=len(d):
            try:
                s=d[i+4:i+4-2*L-2].decode('utf-16le')
                if d[i+4-2*L-2:i+4-2*L]==b'\0\0' and not re.search('[\x00-\x1f]',s): out.append(s); i+=4-2*L; continue
            except: pass
        i+=1
    print('##',n,len(d)); print(' | '.join(out)[:3000])
