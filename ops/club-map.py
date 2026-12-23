# metres; x right (towards the yellow house), y up (towards the palms)
S=20; H=44
def r(x,y,w,h,f,s='none',sw=0,rx=0): return f'<rect x="{x*S}" y="{(H-y-h)*S}" width="{w*S}" height="{h*S}" fill="{f}" stroke="{s}" stroke-width="{sw}" rx="{rx}"/>'
def l(a,b,c,d,s='#fff',w=2.5,e=''): return f'<line x1="{a*S}" y1="{(H-b)*S}" x2="{c*S}" y2="{(H-d)*S}" stroke="{s}" stroke-width="{w}" {e}/>'
def t(x,y,s,z=22,f='#fff',a='middle',e=''): return f'<text x="{x*S}" y="{(H-y)*S}" font-size="{z}" fill="{f}" text-anchor="{a}" font-weight="700" {e}>{s}</text>'
def court(x,y,horiz,c,n):
    w,h=(20,10) if horiz else (10,20); o=r(x,y,w,h,c,'#15181c',7)
    if horiz: o+=l(x+3,y,x+3,y+10)+l(x+17,y,x+17,y+10)+l(x+3,y+5,x+17,y+5)+l(x+10,y,x+10,y+10,'#fff',6,'stroke-dasharray="5 3"')
    else: o+=l(x,y+3,x+10,y+3)+l(x,y+17,x+10,y+17)+l(x+5,y+3,x+5,y+17)+l(x,y+10,x+10,y+10,'#fff',6,'stroke-dasharray="5 3"')
    cx,cy=x+w/2,y+h/2
    return o+r(cx-3.4,cy-1.3,6.8,2.6,c)+t(cx,cy-.45,'COURT '+n,28)
B='#1d63c4';R='#a63a32'
o=r(0,0,66,H,'#e9e4d8')+r(4,3,54,37,B)
o+=r(4,37.6,54,2.4,'#2f6b34')+r(55.6,8,2.4,32,'#2f6b34')
o+=r(4,3,54,5,'#b9b09c')+r(16,3,18,13,'#b9b09c')+r(16,14,15,12,'#d9a9a0')
for i in range(15):
    for j in range(12):
        if (i+j)%2: o+=r(16+i,14+j,1,1,'#d8d2c6')
o+=court(5,6,False,R,'1')+court(9,27.2,True,R,'2')+court(34,27.2,True,B,'3')+court(34,14,True,B,'4')
o+=r(35,4.5,11,6.5,'#0f4a9c','#fff',4)+t(40.5,7.3,'OFFICE',24)
o+=t(23.5,19.6,'SEATING',26,'#7a2a22')+t(23,8.6,'PARKING',24,'#5d5646')
for x,y in ((18,16),(18,24),(29,17),(29,22),(23,24.6)): o+=r(x-.9,y-.6,1.8,1.2,'#f0603a','#222',2)
for i in range(18): o+=f'<circle cx="{(5+i*3)*S}" cy="{(H-41.9)*S}" r="24" fill="#4f8a3f"/>'
o+=t(31,41.5,'PALM TREES',24,'#fff','middle','stroke="#2f6b34" stroke-width="7" paint-order="stroke"')
o+=r(0,3,3.4,37,'#c9c9c6')+t(1.7,21,'APARTMENT BUILDING',22,'#444','middle',f'transform="rotate(-90 {1.7*S} {(H-21)*S})"')
o+=r(59.6,16,6,14,'#e8c96a')+t(62.6,23,'YELLOW',20,'#5a4710')+t(62.6,21.6,'HOUSE',20,'#5a4710')
o+=t(33,.9,'My reading of your videos. Courts are true size (10 x 20 m); the gaps between them are estimates.',22,'#333')
open('m.html','w').write(f'<body style="margin:0"><svg xmlns="http://www.w3.org/2000/svg" width="1320" height="880" font-family="Barlow,Arial,sans-serif">{o}</svg>')
