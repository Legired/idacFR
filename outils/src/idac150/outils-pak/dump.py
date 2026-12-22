import sys;sys.stdout.reconfigure(encoding='utf-8');sys.path.insert(0,'.')
from pak import Pak
p=Pak('@JEU@/1.50/App/App/DAC/WindowsNoEditor/GameProject/Content/Paks/GameProject-WindowsNoEditor.pak')
n='GameProject/Content/'+sys.argv[1]; w=sys.argv[2].encode('utf-16le'); d=p.get(n)
i=d.find(w)
while i>=0:
    a=d[max(0,i-160):i+len(w)+8]
    print(i, a.hex(' '))
    print(''.join(chr(c) if 32<=c<127 else '.' for c in a))
    i=d.find(w,i+1)
