from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1600,1000
img=Image.new("RGB",(W,H),(14,22,52)); d=ImageDraw.Draw(img)
SER="/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
B="/usr/share/fonts/opentype/inter/Inter-Bold.otf"; R="/usr/share/fonts/opentype/inter/Inter-Regular.otf"
f=lambda p,s:ImageFont.truetype(p,s)
WH=(250,248,240); GO=(244,196,48); SOFT=(175,180,200)
d.text((80,60),"Birdurak",font=f(SER,90),fill=WH)
d.text((470,88),"tv · görsel kimlik",font=f(B,44),fill=GO)
d.line([(80,185),(W-80,185)],fill=GO,width=3)
sw=[("#0E1634","Gece laciverti","Ana renk",(14,22,52)),("#182652","Gökyüzü","Açık ton",(24,38,82)),
    ("#070C20","Derin gece","Koyu ton",(7,12,32)),("#F4C430","Altın sarısı","Vurgu",(244,196,48)),
    ("#FFE282","Ay ışığı","Parıltı",(255,226,130)),("#FAF8F0","Kırık beyaz","Yazı",(250,248,240))]
x=80
for hx,n,r,c in sw:
    d.rounded_rectangle([x,230,x+220,420],radius=18,fill=c,outline=(60,75,120),width=2)
    d.text((x,435),n,font=f(B,26),fill=WH); d.text((x,470),f"{r} · {hx}",font=f(R,22),fill=SOFT)
    x+=245
d.text((80,550),"Yazı",font=f(B,32),fill=GO)
d.text((80,600),"Birdurak",font=f(SER,64),fill=WH); d.text((80,680),"Logo ve büyük başlık · serif, eğik, kalın",font=f(R,22),fill=SOFT)
d.text((80,740),"Sade ve beyaz metin",font=f(B,44),fill=WH); d.text((80,800),"Metinler · Inter · en fazla 2 satır",font=f(R,22),fill=SOFT)
cols=[("Görsel",["Sinematik, duygusal, minimal","Gece, alacakaranlık, kandil","Yavaş hareket, yumuşak geçiş","Sabit karakter yok, siluet"]),
      ("Ses",["Sakin, derin, yakın anlatım","Cümle aralarında sessizlik","Ney, yaylı, piyano, ambiyans","Müzik sesin 12–18 dB altında"])]
x=700
for t,items in cols:
    d.text((x,550),t,font=f(B,32),fill=GO)
    for i,s in enumerate(items):
        d.ellipse([x,612+i*55,x+10,622+i*55],fill=GO); d.text((x+24,600+i*55),s,font=f(R,24),fill=WH)
    x+=440
d.text((80,910),"Oran: %60 lacivert · %30 sahne · %10 altın — karede tek bir altın odak",font=f(R,24),fill=SOFT)
img.save("/home/user/Sezer/marka/birduraktv-kimlik-karti.png")
