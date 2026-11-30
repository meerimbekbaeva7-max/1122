from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
S=1080;FB='/usr/share/fonts/opentype/inter/';f=lambda n,s:ImageFont.truetype(FB+n,s)
C='/home/user/1122/catalog/'
GOLD,DARK,WA=(240,180,90),(20,22,26),(37,211,102)
P=[('01_gorny75','«Горный 75»','75 м²','10 × 7,5 м · 1 этаж',['Кухня-столовая 20 м² с панорамой','Спальня 16,2 м² · Зал 15,3 м²','Веранда 7,6 × 2,6 м'],'house75_facade',[('house75_plan',.5,.5)],.52),
 ('02_barnhouse90','«Барнхаус 90»','≈ 90 м²','7 × 7,6 м · 2 этажа',['4 спальни · 2 санузла','Кухня-гостиная 24,7 м²','Терраса на всю ширину'],'barnhouse_facade',[('barnhouse_f1',.5,.5),('barnhouse_f2',.5,.5)],.5),
 ('03_semeyny100','«Семейный 100»','100 м²','12,5 × 8 м · 1 этаж',['Зал 20,3 м² · Спальня 16,3 м²','2 детские · Кухня 14,4 м²','Кирпичный фасад'],'house100_facade',[('house100_plan',.5,.5)],.5),
 ('04_hitech150','«Хай-тек 150»','150 м²','15 × 10 м · 1 этаж',['Зал 5 × 8 м · 3 спальни','Гардеробная · 2 санузла','Панорамные окна'],'house150_facade',[('house150_plan',.5,.5)],.5),
 ('05_cottage75','«Коттедж 7,5 × 5»','75 м²','37,5 м² × 2 этажа',['Стальной каркас + SIP','Балкон 3,4 × 1,3 м','Панорамные окна'],'frame3d_facade',[('frame3d_sip',.5,.5)],.5)]
def sq(im,cx=.5,cy=.5,zoom=1.0):
    w,h=im.size;s=int(min(w,h)/zoom);x=int((w-s)*cx);y=int((h-s)*cy);return im.crop((x,y,x+s,y+s)).resize((S,S),Image.LANCZOS)
def phone(d,cx,cy,r):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=WA);d.rounded_rectangle([cx-r*.32,cy-r*.6,cx+r*.32,cy+r*.6],r*.16,outline=(255,255,255),width=max(3,int(r*.14)));d.rectangle([cx-r*.14,cy+r*.34,cx+r*.14,cy+r*.42],fill=(255,255,255))
for key,name,area,dims,lines,photo,plans,cx in P:
    ph=Image.open(C+f'real/{photo}_s50.jpg').convert('RGB')
    a=ImageEnhance.Sharpness(ph.resize((1800,1200),Image.LANCZOS)).enhance(1.1);a.save(f'{key}_1_foto.jpg',quality=92)
    # info card
    card=Image.new('RGB',(S,S),(247,242,234));fitw=ph.resize((S,int(ph.size[1]*S/ph.size[0])),Image.LANCZOS);top=fitw.crop((0,(fitw.height-640)//2,S,(fitw.height-640)//2+640));card.paste(top,(0,0))
    d=ImageDraw.Draw(card,'RGBA');d.rounded_rectangle([34,34,300,98],18,fill=(15,17,22,215));d.text((167,67),'SIP-ДОМ',font=f('InterDisplay-ExtraBold.otf',34),fill=(255,255,255),anchor='mm')
    d.rounded_rectangle([S-330,560,S-34,620],18,fill=GOLD+(255,));d.text((S-182,591),'Есть рассрочка',font=f('InterDisplay-ExtraBold.otf',32),fill=(29,20,8),anchor='mm')
    d.text((56,690),name,font=f('InterDisplay-Black.otf',64),fill=DARK,anchor='lm');d.text((S-56,690),area,font=f('InterDisplay-Black.otf',64),fill=(196,127,46),anchor='rm')
    d.text((56,752),dims,font=f('Inter-SemiBold.otf',32),fill=(90,96,105),anchor='lm')
    for i,l in enumerate(lines):
        y=812+i*50;d.ellipse([56,y-8,72,y+8],fill=(196,127,46));d.text((88,y),l,font=f('Inter-SemiBold.otf',33),fill=(40,44,50),anchor='lm')
    d.rectangle([0,S-80,S,S],fill=DARK);phone(d,S/2-215,S-40,24);d.text((S/2+25,S-38),'0502 405 405',font=f('InterDisplay-ExtraBold.otf',42),fill=(255,255,255),anchor='mm')
    lg=Image.open('/home/user/1122/catalog/img/logo_dvorpro.png').convert('RGBA').resize((150,150),Image.LANCZOS);card.paste(lg,(S-184,30),lg)
    card.save(f'{key}_2_kartochka.jpg',quality=92)
    # plan(s)
    if len(plans)==1:
        pl=sq(Image.open(C+f'img/{plans[0][0]}.jpg').convert('RGB'),.5,.5,1.0)
    else:
        pl=Image.new('RGB',(S,S),(247,242,234))
        for i,(pn,_,_) in enumerate(plans):
            im=Image.open(C+f'img/{pn}.jpg').convert('RGB');w,h=im.size;c=im.crop((int(w*.12),int(h*.1),int(w*.88),int(h*.9))).resize((S,S//2-6),Image.LANCZOS);pl.paste(c,(0,i*(S//2+6)))
    d=ImageDraw.Draw(pl,'RGBA');d.rounded_rectangle([30,30,330,96],18,fill=(15,17,22,215));d.text((180,63),'SIP-КАРКАС' if 'frame3d' in plans[0][0] else 'ПЛАНИРОВКА',font=f('InterDisplay-ExtraBold.otf',32),fill=(255,255,255),anchor='mm')
    if len(plans)==2:
        for i,t in enumerate(['1 этаж','2 этаж']):d.rounded_rectangle([S-190,30+i*(S//2+6),S-30,90+i*(S//2+6)],16,fill=GOLD+(255,));d.text((S-110,60+i*(S//2+6)),t,font=f('InterDisplay-ExtraBold.otf',30),fill=(29,20,8),anchor='mm')
    lg=Image.open('/home/user/1122/catalog/img/logo_dvorpro.png').convert('RGBA').resize((120,120),Image.LANCZOS);pl.paste(lg,(S-150,S-150),lg)
    pl.save(f'{key}_3_planirovka.jpg',quality=92)
print('ok')
