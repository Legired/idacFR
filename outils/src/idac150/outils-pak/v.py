import sys; sys.path.insert(0,'.')
from pak import Pak
p=Pak(r'@JEU@\1.50\App\App\DAC\WindowsNoEditor\GameProject\Content\Paks\GameProject-WindowsNoEditor.pak')
o=open('verif.txt','w',encoding='utf-8')
nds=[x.encode(enc) for x in ['ハンドル、ブレーキ','長押しで'] for enc in ('utf-16le','utf-8')]
for n,e in p.ents.items():
    b=n.rsplit('/',1)[1]
    if e[2]>30*2**20 or b.split('_')[0] in ('T','SM','SK','MI','M'): continue
    d=p.get(n)
    for nb in nds:
        i=d.find(nb)
        if i>=0: o.write(f'{n} {nb[:4].hex()}\n{d[max(0,i-100):i].hex()}\n')
o.close()
