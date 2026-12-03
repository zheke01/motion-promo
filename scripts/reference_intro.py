"""The six motion-graphics beats that precede the filmed section."""
from functools import lru_cache
from math import cos, pi, sin
from random import Random

from PIL import Image, ImageDraw

from motion_palette import ACCENT, INK, PAPER, TINT, WARM, WHITE
from reference_look import (
    W, background, blur_bands, bounds, clamp, crop_photo, ease, mix, out, paper,
    rounded, spark, write,
)


def radial(f):
    p = f / 72
    frame = paper(p)
    draw = ImageDraw.Draw(frame)
    speed = (1 - p) ** 2.3
    center_x, center_y = 270, 476
    for i in range(42):
        angle = i * 2*pi / 42 + .4 * speed
        c, s = cos(angle), sin(angle)
        start = (12 + 38*(i % 5)) * (.10 + 1.38*speed)
        end = start + (18 + (91 if i % 4 == 0 else 16)) * (speed + .06)
        shade = "#bac5f1" if i % 5 == 0 else ("#b1b0c9" if i % 3 else "#8188b7")
        draw.line((center_x+c*start, center_y+s*start, center_x+c*end, center_y+s*end),
                  fill=shade, width=1 + (int(6*speed) if i % 5 == 0 else 0))
    r = 5 + 3 * sin(pi*p)
    draw.ellipse((center_x-r, center_y-r, center_x+r, center_y+r), fill=ACCENT)
    if f > 19:
        write(draw, 270, 432, "ИДЕЯ В ДВИЖЕНИИ", 12, INK, anchor="mm")
        draw.arc((254,460,286,492), -90, -90 + 360*ease((f-19)/52), fill="#6d78ae", width=1)
    return blur_bands(frame, (302,657))


def scale(f):
    p = f / 87
    frame = paper(p, "01  /  ОТ ИДЕИ")
    draw = ImageDraw.Draw(frame)
    prog = out((f-4)/57)
    collapse = ease((f-74)/12)
    x = round(mix(77 + 373*prog, 269, collapse))
    y = 507
    begin = round(mix(77, x-3, collapse))
    if f < 79:
        draw.line((77,y,450,y), fill="#b0b5da", width=2)
        for n in range(0,21):
            tick = round(77 + n*373/20)
            draw.line((tick,y+9,tick,y+(18 if n%5==0 else 13)), fill="#8e94bf")
            if n % 5 == 0:
                write(draw,tick,y+28,str(n*5),8,"#575c85",anchor="mm")
        write(draw,77,402,"ПРОЕКТ",14,"#59628e")
    draw.line((begin,y,x,y), fill=ACCENT, width=8)
    draw.ellipse((x-9,y-9,x+9,y+9),fill=ACCENT)
    if 7 <= f < 81:
        position = min(371, max(75, x - 25))
        value = f"{min(100, round(100*prog)):02d}%"
        rounded(draw, (position,422,position+87,463), WARM, 5)
        write(draw, position+43, 441, value, 27, anchor="mm", style="BoldItalic")
    return blur_bands(frame, (306,650))


def odometer(f):
    p = f / 83
    frame = paper(p, "02  /  КОМАНДА")
    draw = ImageDraw.Draw(frame)
    spin = ease((f-4)/27)
    digits = Image.new("RGBA", (213, 125))
    d = ImageDraw.Draw(digits)
    roll = mix(9, 2, spin) if f < 31 else 2
    i = int(roll)
    dy = 70*(roll-i)
    write(d, 24, 59, "0", 103, anchor="mm", style="BoldItalic")
    write(d, 91, 59-dy, str(i), 103, anchor="mm", style="BoldItalic")
    if dy > 1:
        write(d,91,129-dy,str(i+1),103,anchor="mm",style="BoldItalic")
    frame.paste(digits,(108,413),digits)
    draw.line((293,411,293,550),fill="#a6accf")
    label_y=455 + 26*(1-ease((f-26)/14))
    for i,value in enumerate(("РЕЖИССУРА","ЧЕЛОВЕКА","МОНТАЖ")):
        y=label_y + i*27
        if i==1 and f>=39:
            rounded(draw,(310,y-10,457,y+11),TINT,4)
        write(draw,321,y,value,15,INK if i==1 else "#777da1",anchor="lm",style="BoldItalic")
    return blur_bands(frame, (307,650))


@lru_cache
def gallery_tile(n, size):
    width,height=size
    if n in (0, 2, 5, 7, 8):
        key = "hero" if n % 3 == 0 else "macro"
        focus = .42 if n%2 else .58
        tile = crop_photo(key,width,height,focus).copy()
    else:
        colors=("#b9c5fc","#293651","#f6c6b5","#a5a3c0")
        tile=Image.new("RGB",size,colors[n%len(colors)])
        d=ImageDraw.Draw(tile)
        d.ellipse((.2*width,-height/6, .8*width,1.18*height),outline=WHITE,width=2)
        spark(d,width*.57,height*.52,height*.27)
    draw=ImageDraw.Draw(tile)
    if width > 80:
        write(draw,8,8,("КОНЦЕПЦИЯ","СЦЕНАРИЙ","ДЕТАЛЬ","СВЕТ","02","КРУПНО","МОНТАЖ","ФОРМА","ЦВЕТ")[n],
              max(7,width//18),WHITE)
    return tile


def gallery(f):
    p=f/68
    frame=background().copy()
    draw=ImageDraw.Draw(frame)
    zoom=mix(2.8,.90,out(f/34))
    cy=476 - 330*ease((f-31)/36)
    tw,th=round(142*zoom),round(89*zoom)
    for tile in range(9):
        row,col=divmod(tile,3)
        x=round(W/2 +(col-1)*(tw+8)-tw/2)
        y=round(cy+(row-1)*(th+8)-th/2)
        if y+th < 290 or y > 662:
            continue
        if tile==4:
            tex=Image.new("RGB",(tw,th),PAPER)
            td=ImageDraw.Draw(tex)
            write(td,tw*.46,th*.5,"02",max(16,th//2),anchor="rm",style="BoldItalic")
            rounded(td,(tw*.49,th*.39,tw*.94,th*.62),TINT,4)
            write(td,tw*.72,th*.50,"ЧЕЛОВЕКА",max(7,th//11),anchor="mm",style="BoldItalic")
        else:
            tex=gallery_tile(tile,(tw,th))
        frame.paste(tex,(x,y))
    if f>45:
        cover=round(mix(647,324,ease((f-45)/22)))
        frame.paste(background().crop((0,cover,W,650)),(0,cover))
    draw=ImageDraw.Draw(frame)
    bounds(draw,(38,307,502,648),"#999fc7",9)
    return blur_bands(frame, (310,649))


def clock(f):
    p=f/88
    frame=paper(p,"03  /  СБОРКА")
    draw=ImageDraw.Draw(frame)
    x,y=270,475
    r=47*out((f+2)/13)*(1-.88*ease((f-69)/17))
    draw.ellipse((x-r,y-r,x+r,y+r),fill=INK)
    ri=max(2,r*.81)
    turn=360*ease(f/59) - 90
    draw.arc((x-ri,y-ri,x+ri,y+ri),turn-278,turn,fill=WHITE,width=2)
    for n in range(12):
        ang=n*pi/6
        draw.line((x+cos(ang)*r*.61,y+sin(ang)*r*.61,x+cos(ang)*r*.67,y+sin(ang)*r*.67), fill="#a9afd0")
    hand=(turn*pi/180)
    draw.line((x, y, x+cos(hand)*ri*.70, y+sin(hand)*ri*.70),fill=WHITE,width=3)
    draw.ellipse((x-2,y-2,x+2,y+2),fill=ACCENT)
    if f>=58:
        q=(r+2)*out((f-58)/13)
        draw.ellipse((x-q,y-q,x+q,y+q),fill=WARM,outline="#c86b59")
    if 12 <= f < 68:
        write(draw,x,560,"ОТ ИДЕИ К РЕЗУЛЬТАТУ",9,"#5f628a",anchor="mm")
    return blur_bands(frame, (309,649))


def cursor(f):
    p=f/96
    frame=paper(p,"04  /  ОФФЕР")
    draw=ImageDraw.Draw(frame)
    x=mix(272,178,ease((f-13)/64))
    y=mix(448,568,ease((f-15)/63))
    write(draw,270,412,"ДЕЛАЕМ ПОД ВАШУ ЗАДАЧУ",11,"#535782",anchor="mm")
    box=(92,437,448,495)
    if f>10:
        bounds(draw,box,"#8892bd",9)
        draw.rectangle(box,outline="#b5bbdf")
    line_1="ВИДЕО ПОД"
    line_2="КЛЮЧ"
    one=int(len(line_1)*ease((f-13)/24))
    two=int(len(line_2)*ease((f-32)/23))
    write(draw,270,477,line_1[:one],43,anchor="ms",style="BoldItalic")
    write(draw,270,541,line_2[:two],52,anchor="ms",style="BoldItalic")
    path=((x,y),(x+5,y+24),(x+10,y+17),(x+17,y+27),(x+22,y+24),(x+15,y+14),(x+26,y+12))
    if f>=6:
        draw.polygon(path,fill=TINT,outline=ACCENT)
    for n,(ax,ay) in enumerate(((79,536),(470,410),(421,560))):
        flare=clamp((f-19-n*3)/13)*clamp((89-f)/16)
        if flare:
            spark(draw,ax,ay,(12 if n<2 else 6)*flare)
    if f>=88:
        xf=round(mix(-150,W+170,ease((f-88)/7)))
        for width,col in ((74,"#f6dcd3"),(38,"#fabaac"),(15,WARM)):
            draw.polygon(((xf-width,307),(xf+width,323),(xf+width+96,650),(xf-width+96,650)),fill=col)
    return blur_bands(frame, (306,650))


@lru_cache
def particles():
    rand=Random(11)
    return [(rand.random()*2*pi,rand.uniform(35,128),rand.randint(3,11)) for i in range(16)]


def duo(f):
    p=f/154
    frame=paper(p,"05  /  ДВА СПЕЦИАЛИСТА")
    draw=ImageDraw.Draw(frame)
    head=("КОНЦЕПЦИЯ  +  ПОСТПРОДАКШН" if f>=36 else "КОНЦЕПЦИЯ"[:max(0,(f-6)//2)])
    write(draw,270,398,head,12,anchor="mm")
    bounds(draw,(87,425,453,547),"#adb1d4",7)
    if f>=19:
        dy=17*(1-out((f-19)/20))
        write(draw,270,469+dy,"ОДНА",46,anchor="mm",style="BoldItalic")
    if f>=34:
        dip=22*(1-out((f-34)/23))
        write(draw,270,524+dip,"КОМАНДА",50,anchor="mm",style="BoldItalic")
    if f>=62:
        labels=(("Claude",183,62),("DaVinci Resolve",340,79))
        for label,x,start in labels:
            q=out((f-start)/12)
            if q<=0:
                continue
            width=(70 if x<200 else 124)*q
            rounded(draw,(x-width/2,568,x+width/2,592),TINT if x < 200 else WARM,5)
            if q>=.7:
                write(draw,x,580,label,11,anchor="mm")
    if 33<f<105:
        q=clamp((f-33)/65)
        for n,(angle,dist,r) in enumerate(particles()):
            r=r*sin(pi*q)*(.8 if n%2 else 1)
            if r>1:
                spark(draw,270+cos(angle)*dist*q,474+sin(angle)*dist*q,r)
    return blur_bands(frame, (305,648))
