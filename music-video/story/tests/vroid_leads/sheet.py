import sys; from PIL import Image, ImageDraw, ImageFont
o=sys.argv[1]; h=700; K='../../keyframes/'; rows=[]
box={'him':[(480,60,650,310),(40,10,330,370)],'her':[(10,10,10,10)]}
A={'him':Image.open(K+'A1_him.webp').convert('RGB'),'her':Image.open(K+'A3_her.webp').convert('RGB')}
f=ImageFont.load_default(26); L=[]
for w in ('him','her'):
    a=A[w]; W,Hh=a.size; r=[a.crop((int(W*.69),int(Hh*(.13 if w=='him' else .18)),W,int(Hh*.82))),a.crop((int(W*(.05 if w=='him' else .05)),int(Hh*.03),int(W*.28),int(Hh*.98)))]
    r+=[Image.open(f'{o}/{w}_{n}.png').convert('RGB') for n in ('f','q','bf','bq','bb')]; rows.append([i.resize((i.width*h//i.height,h),Image.LANCZOS) for i in r])
wd=max(sum(i.width for i in r) for r in rows); s=Image.new('RGB',(wd,h*2+44),(28,26,30)); d=ImageDraw.Draw(s)
for j,r in enumerate(rows):
    x=0
    for k,i in enumerate(r):
        s.paste(i,(x,44+j*h))
        if j==0 and k in (0,2): d.text((x+10,6),'YOUR DESIGN' if k==0 else 'NEW 3D MODEL (VRoid base)',fill='white',font=f)
        x+=i.width
s.save(f'{o}/sheet.jpg',quality=92)
