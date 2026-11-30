from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
FB='/usr/share/fonts/opentype/inter/';f=lambda n,s:ImageFont.truetype(FB+n,s)
LOGO=Image.open('/home/user/1122/catalog/img/logo_dvorpro.png').convert('RGBA')
def logo(pg,x,y,sz):
    lg=LOGO.resize((sz,sz),Image.LANCZOS);pg.paste(lg,(int(x),int(y)),lg)
C='/home/user/1122/catalog/real/'
PAPER,INK,GREY,WOOD=(246,242,235),(28,30,34),(110,114,120),(184,122,52)
P=[('01','Горный 75','75 м²','Одноэтажный дом с верандой','house75_facade'),('02','Барнхаус 90','≈ 90 м²','Двухэтажный барнхаус','barnhouse_facade'),
   ('03','Семейный 100','100 м²','Одноэтажный дом для семьи','house100_facade'),('04','Хай-тек 150','150 м²','Современный дом с панорамными окнами','house150_facade'),
   ('05','Коттедж 7,5 × 5','75 м²','Двухэтажный коттедж','frame3d_facade')]
def photo(name,w,h):
    im=Image.open(C+name+'_s50.jpg').convert('RGB');iw,ih=im.size;r=max(w/iw,h/ih);im=im.resize((int(iw*r)+1,int(ih*r)+1),Image.LANCZOS)
    x=(im.width-w)//2;y=(im.height-h)//2;im=im.crop((x,y,x+w,y+h));return ImageEnhance.Sharpness(ImageEnhance.Contrast(im).enhance(1.03)).enhance(1.15)
pages=[]
# A4 landscape posters 3508x2480 @300dpi: full house visible
for num,name,area,sub,src in P:
    W,H=3508,2480;pg=Image.new('RGB',(W,H),PAPER);M=150
    pw,ph_=W-2*M,1860;pg.paste(photo(src,pw,ph_),(M,M));d=ImageDraw.Draw(pg)
    y=M+ph_+150
    d.text((M,y-70),f'ПРОЕКТ {num}',font=f('InterDisplay-ExtraBold.otf',48),fill=WOOD,anchor='ls')
    d.text((M,y+80),name,font=f('InterDisplay-Black.otf',140),fill=INK,anchor='ls')
    nw=d.textlength(name,font=f('InterDisplay-Black.otf',140))
    d.text((M+nw+60,y+80),sub+' · SIP-панели',font=f('Inter-Medium.otf',56),fill=GREY,anchor='ls')
    d.text((W-M,y+80),area,font=f('InterDisplay-Black.otf',140),fill=WOOD,anchor='rs')
    d.text((W-M,y-70),'DVORPRO.KG  ·  0502 405 405',font=f('InterDisplay-ExtraBold.otf',48),fill=GREY,anchor='rs')
    logo(pg,W-M-250,M+30,220)
    pg.save(f'A4_{num}_{src.split("_")[0]}.jpg',quality=94,dpi=(300,300));pages.append(pg)
# 15x10 cm photo prints 1772x1181
for num,name,area,sub,src in P:
    W,H=1772,1181;pg=photo(src,W,H);d=ImageDraw.Draw(pg,'RGBA')
    d.rectangle([0,H-130,W,H],fill=(18,20,24,170));d.text((60,H-65),f'«{name}»',font=f('InterDisplay-ExtraBold.otf',56),fill=(255,255,255),anchor='lm')
    d.text((W-60,H-65),area,font=f('InterDisplay-ExtraBold.otf',56),fill=(240,180,90),anchor='rm')
    logo(pg,W-170,30,140)
    pg.save(f'foto15x10_{num}_{src.split("_")[0]}.jpg',quality=94,dpi=(300,300))
# A4 collage
W,H=2480,3508;pg=Image.new('RGB',(W,H),(20,22,26));d=ImageDraw.Draw(pg);M=150
d.text((M,330),'ДОМА ИЗ',font=f('InterDisplay-Black.otf',150),fill=(255,255,255),anchor='ls')
d.text((M,500),'SIP-ПАНЕЛЕЙ',font=f('InterDisplay-Black.otf',150),fill=(240,180,90),anchor='ls')
d.text((M,600),'Тёплые и надёжные дома · Быстро · Есть рассрочка',font=f('Inter-Medium.otf',58),fill=(200,204,210),anchor='ls')
cells=[(P[1],M,700,W-2*M,1100)]+[(P[i],M+(k%2)*((W-2*M)//2+20),1840+(k//2)*680,(W-2*M)//2-20,640) for k,i in enumerate([0,2,3,4])]
for (num,name,area,sub,src),x,y,w,h in cells:
    pg.paste(photo(src,w,h),(x,y));d.rectangle([x,y+h-110,x+w,y+h],fill=(14,16,20));d.text((x+40,y+h-55),f'{name}',font=f('InterDisplay-ExtraBold.otf',52),fill=(255,255,255),anchor='lm');d.text((x+w-40,y+h-55),area,font=f('InterDisplay-ExtraBold.otf',52),fill=(240,180,90),anchor='rm')
d.text((W/2,H-120),'0502 405 405',font=f('InterDisplay-Black.otf',96),fill=(255,255,255),anchor='ms')
logo(pg,W-M-330,150,330)
pg.save('A4_kollazh.jpg',quality=94,dpi=(300,300));pages.insert(0,pg)
pages[0].save('Foto_dlya_ofisa_A4.pdf',save_all=True,append_images=pages[1:],resolution=300)
prev=Image.new('RGB',(3*600,2*425),'white')
for i,p in enumerate(pages):
    t=p.copy();t.thumbnail((590,415));prev.paste(t,((i%3)*600,(i//3)*425))
prev.save('/tmp/claude-0/-home-user-1122/baafca0a-3286-5745-8381-c2f1cff59929/scratchpad/office.jpg');print('ok',len(pages))
