"""Encode the reference-cut timeline, its reusable FX stem and a contact sheet."""
import argparse
import json
from subprocess import PIPE, Popen
import wave

import numpy as np
from PIL import Image, ImageDraw

import reference_edit as edit
import reference_intro as intro
from motion_palette import INK, PAPER
from reference_look import FPS, H, ROOT, W, write


OUT = ROOT / "preview"
TIMELINE = ROOT / "timeline-blocking-cut.json"
SPECS = json.loads(TIMELINE.read_text(encoding="utf-8"))
RENDER = {
    "radial": intro.radial,
    "scale": intro.scale,
    "odometer": intro.odometer,
    "gallery": intro.gallery,
    "clock": intro.clock,
    "cursor": intro.cursor,
    "duo": intro.duo,
    "shutter": edit.shutter,
    "studio-wide": edit.studio_wide,
    "broll-cards": edit.broll_cards,
    "studio-wide-b": lambda f: edit.studio_wide(f, reprise=True),
    "studio-side": edit.side,
    "studio-medium": edit.studio_medium,
    "studio-side-b": lambda f: edit.side(f, second=True),
    "studio-finish": edit.studio_finish,
    "cta": edit.cta,
}


def draw_frame(shot, no):
    return RENDER[shot["id"]](no)


def save_board():
    size = (144, 256)
    border, gap = 21, 14
    board = Image.new("RGB",(2*border+4*size[0]+3*gap,4*(size[1]+36)+69),PAPER)
    draw=ImageDraw.Draw(board)
    write(draw,border,21,"Видео под ключ",28)
    write(draw,board.width-border,31,"60 FPS",12,anchor="ra")
    for i,shot in enumerate(SPECS["shots"]):
        x=border+(i%4)*(size[0]+gap)
        y=72+(i//4)*(size[1]+36)
        sample=min(shot["out"]-shot["in"]-1,max(0,(shot["out"]-shot["in"])//2))
        if shot["id"]=="gallery":
            sample=34
        frame=draw_frame(shot,sample).resize(size,Image.Resampling.LANCZOS)
        board.paste(frame,(x,y))
        write(draw,x,y+size[1]+5,f"{shot['in']/FPS:05.2f} · {shot['id']}",10,INK)
    board.save(OUT / "blocking-cut-contact.png",optimize=True)


def score(path):
    rate=48000
    total=rate*30
    rng=np.random.default_rng(206)
    stereo=np.zeros((total,2),np.float32)

    def add(time, signal, pan=0):
        start=round(time*rate)
        length=min(len(signal),total-start)
        if length>0:
            stereo[start:start+length] += signal[:length,None]*np.array([1-pan,1+pan])

    def clock(seconds):
        return np.arange(round(seconds*rate))/rate

    for n in range(60):
        time=n*.5
        t=clock(.38)
        kick=.095*np.sin(2*np.pi*(53*t + 5.1*(1-np.exp(-17*t))))*np.exp(-11*t)
        add(time,kick)
        if n%2:
            s=clock(.09)
            noise=rng.normal(0,1,len(s))
            high=np.diff(noise,prepend=noise[0])
            add(time+.25,.020*high*np.exp(-39*s),-.2 if n%4==1 else .2)
        if n%4 !=3:
            s=clock(.29)
            note=(110,130.81,146.83,98)[(n//4)%4]
            pluck=(.038*np.sin(2*np.pi*note*s)+.014*np.sin(2*np.pi*note*2*s))*np.exp(-12*s)
            add(time+.117,pluck, .12)

    for n,time in enumerate((1.19,2.64,4.03,5.14,6.61,8.20,10.77,12.79,14.98,17.39,21.01,24.16,26.00)):
        t=clock(.31)
        sweep=(np.sin(2*np.pi*(116*t + 1490*t*t))+ .27*rng.normal(0,1,len(t)))
        envelope=np.sin(np.pi*clamp_array(t/.31))**2*np.exp(-3*t)
        add(time,.047*sweep*envelope, .19 if n%2 else -.19)
    t=clock(30)
    gain=np.minimum(1,t/.30)*np.minimum(1,(30-t)/.85)
    out=(np.clip(stereo*gain[:,None],-.97,.97)*32767).astype("<i2")
    with wave.open(str(path),"wb") as wav:
        wav.setnchannels(2)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(out.tobytes())


def clamp_array(values):
    return np.clip(values,0,1)


def encode():
    target=OUT/"motion-promo-blocking-cut.mp4"
    audio=ROOT/"fragments"/"reference-cut-fx.wav"
    temp=OUT/".blocking-cut.tmp.mp4"
    score(audio)
    command=[
        "ffmpeg","-hide_banner","-loglevel","error","-y","-f","rawvideo",
        "-pixel_format","rgb24","-video_size",f"{W}x{H}","-framerate",str(FPS),
        "-i","pipe:0","-i",str(audio),"-vf","scale=1080:1920:flags=lanczos",
        "-map","0:v:0","-map","1:a:0","-c:v","libx264","-threads","8",
        "-preset","veryfast","-crf","17","-pix_fmt","yuv420p","-c:a","aac","-b:a","160k",
        "-movflags","+faststart",str(temp),
    ]
    try:
        with Popen(command,stdin=PIPE) as encoder:
            assert encoder.stdin is not None
            try:
                for shot in SPECS["shots"]:
                    for index in range(shot["out"]-shot["in"]):
                        encoder.stdin.write(draw_frame(shot,index).tobytes())
                    print(f"Rendered {shot['id']}",flush=True)
            finally:
                encoder.stdin.close()
            if encoder.wait():
                raise RuntimeError("FFmpeg failed to encode the reference cut")
        temp.replace(target)
    except BaseException:
        temp.unlink(missing_ok=True)
        raise


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--board-only",action="store_true")
    args=parser.parse_args()
    OUT.mkdir(exist_ok=True)
    save_board()
    if not args.board_only:
        encode()


if __name__=="__main__":
    main()
