"""Camera plates, cutaway cards, post-production insert and end card."""
from functools import lru_cache
from math import pi, sin

from PIL import Image, ImageDraw, ImageEnhance

from motion_palette import ACCENT, DARK, INK, TINT, WARM, WHITE
from reference_intro import duo
from reference_look import (
    H, W, background, bounds, camera,
    crop_photo, ease, inset, mix, out, paper, plate, rounded, spark, write,
)


def studio_plate(key, f, duration):
    p = ease(f / duration)
    direction = -1 if key in ("studio-b","studio-c") else 1
    frame = camera(plate(key), 1.022 + .075*p, .5 + direction*.033*p, .49)
    return frame


def shutter(f):
    incoming = studio_plate("studio-a", f, 120)
    frame = duo(153)
    for n,(top,bottom) in enumerate(((0,285),(285,367),(367,572),(572,685),(685,H))):
        stagger=(2,1,0,1,2)[n]
        p=out((f-stagger)/max(1,10-stagger))
        if p<=0:
            continue
        height=round((bottom-top)*p)
        if n in (0,2,4):
            start,end=top,top+height
        else:
            start,end=bottom-height,bottom
        frame.paste(incoming.crop((0,start,W,end)),(0,start))
        if p<1:
            line=end-1 if n%2==0 else start
            ImageDraw.Draw(frame).line((0,line,W,line),fill="#f9efe6",width=2)
    return frame


def role(draw, x, y, title, detail, w):
    rounded(draw,(x,y,x+w,y+62),"#20233a",7,outline="#616b9c")
    rounded(draw,(x+9,y+9,x+12,y+53),TINT,2)
    write(draw,x+21,y+11,title,15,WHITE)
    write(draw,x+21,y+33,detail,10,"#bac0de",style="Regular")


def studio_wide(f, reprise=False):
    frame = studio_plate("studio-a", f + (104 if reprise else 0), 175 if reprise else 108)
    if reprise:
        draw=ImageDraw.Draw(frame)
        for i,(x, title, detail) in enumerate((
            (27,"ИДЕЯ И ИИ-ВИЗУАЛ","Идея, сценарий, генерация"),
            (275,"МОНТАЖ И ЦВЕТ","DaVinci Resolve"),
        )):
            q=out((f-12-i*9)/19)
            if q>0:
                role(draw,x,744+round(28*(1-q)),title,detail,238)
    return frame


def broll_cards(f):
    frame=background(True).copy()
    draw=ImageDraw.Draw(frame)
    bounds(draw,(47,263,493,727),"#59638f",9)
    width,height=428,178
    for i,(key,label,sub) in enumerate((
        ("hero","ВИЗУАЛ","ОБЩИЙ ПЛАН"),
        ("macro","ДЕТАЛЬ","МАКРО"),
    )):
        start=(7,25)[i]
        local=f-start
        if local<0:
            continue
        p=out(local/16)
        x=round(56+25*(1-p))*(1 if i==0 else -1)+ (0 if i==0 else 112)
        y=round(298+i*204+40*(1-p))
        texture=crop_photo(key,width,height,.54)
        inset(frame,texture,x,y,11)
        draw=ImageDraw.Draw(frame)
        rounded(draw,(x,y,x+width-1,y+height-1),None,11,outline="#7583b3",width=2)
        rounded(draw,(x+8,y+height-29,x+width-8,y+height-7),"#252a44",5)
        if local>11:
            write(draw,x+18,y+height-25,label,11,TINT)
            write(draw,x+width-18,y+height-25,sub,9,WHITE,anchor="ra")
        if local<16 and i==1:
            cover=round((width-14)*(1-p))
            if cover>3:
                rounded(draw,(x+7,y+7,x+7+cover,y+height-7),WARM,7)
    return frame


def side(f, second=False):
    key = "studio-b2" if second else "studio-b"
    return studio_plate(key, f, 190 if second else 90)


def edit_monitor(f):
    frame=background(True).copy()
    draw=ImageDraw.Draw(frame)
    rounded(draw,(47,252,493,704),"#232943",11,outline="#646b97")
    rounded(draw,(47,252,493,294),"#383f64",10)
    write(draw,67,264,"МОНТАЖ И ЦВЕТ",13,WHITE)
    write(draw,474,267,"DaVinci Resolve",9,"#c5c9e4",anchor="ra")
    inset(frame,crop_photo("hero",248,143,.52),66,310,6)
    draw=ImageDraw.Draw(frame)
    for n,(x,c) in enumerate(((354,"#dc987f"),(405,"#a9a6df"),(455,"#809de7"))):
        cy=375
        draw.ellipse((x-18,cy-18,x+18,cy+18),outline=c,width=2)
        dx=7*sin(.09*f+n*2)
        draw.ellipse((x+dx-2,cy-2,x+dx+2,cy+2),fill=c)
        draw.line((x-13,cy,x+13,cy),fill="#59648a")
    p=out(f/45)
    widths=((104,76,126,74),(163,95,126),(243,143))
    for n,row in enumerate(widths):
        x=67
        y=478+ n*46
        for j,w in enumerate(row):
            shade=("#5268a2","#524d89","#3e5076")[(n+j)%3]
            rounded(draw,(x,y,x+w,y+29),shade,4)
            if n==2:
                for a in range(4,w-3,4):
                    m=2+int(9*abs(sin((a+f)/11)))
                    draw.line((x+a,y+15-m,x+a,y+15+m),fill="#9cb1da")
            elif w>97:
                streaks=(x+12,y+12,x+min(w-8,60),y+12)
                draw.line(streaks,fill="#a7add5",width=1)
            x+=w+6
    play_x=round(mix(75,451,p))
    draw.line((play_x,467,play_x,615),fill=TINT,width=2)
    draw.ellipse((play_x-4,463,play_x+4,471),fill=TINT)
    return frame


def studio_medium(f):
    if f>=70:
        return edit_monitor(f-70)
    return studio_plate("studio-c",f,126)


@lru_cache
def flat_product():
    source=plate("hero")
    return ImageEnhance.Contrast(ImageEnhance.Color(source).enhance(.37)).enhance(.72)


def studio_finish(f):
    if f<28:
        return studio_plate("studio-c",82+f,152)
    f-=28
    frame=plate("hero").copy()
    q=ease((f-12)/55)
    split=round(mix(421,1,q))
    if split>1:
        frame.paste(flat_product().crop((0,0,split,H)),(0,0))
        draw=ImageDraw.Draw(frame)
        draw.line((split,208,split,728),fill=TINT,width=2)
        spark(draw,split,481,8)
        if f<56:
            rounded(draw,(42,746,87,771),"#23263c",5)
            write(draw,64,758,"ДО",11,WHITE,anchor="mm")
            rounded(draw,(454,746,508,771),WARM,5)
            write(draw,481,758,"ПОСЛЕ",11,anchor="mm")
    return frame


def cta(f):
    frame=paper(1,"ВИДЕО  /  ПОД КЛЮЧ")
    draw=ImageDraw.Draw(frame)
    if f<15:
        y=round(mix(H,0,out(f/14)))
        prev=studio_finish(109)
        frame.paste(prev.crop((0,0,W,y)),(0,0))
        return frame
    x=round(mix(270,416,out((f-15)/30)))
    draw.line((123,538,x,538),fill="#7d85b3",width=1)
    draw.ellipse((x-5,533,x+5,543),fill=ACCENT)
    if f>23:
        y=8*(1-out((f-23)/23))
        write(draw,270,438+y,"ОБСУДИМ",47,INK,anchor="mm",style="BoldItalic")
        write(draw,270,503+y,"ВАШ РОЛИК?",49,INK,anchor="mm",style="BoldItalic")
    if f>51:
        q=out((f-51)/20)
        width=220*q
        rounded(draw,(270-width/2,560,270+width/2,607),WARM,7)
        if q>=.75:
            write(draw,270,581,"@ваш_контакт",23,INK,anchor="mm")
    return frame
