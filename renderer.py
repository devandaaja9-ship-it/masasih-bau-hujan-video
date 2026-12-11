#!/usr/bin/env python3
"""Render a simple original 2D flat-vector rain/geosmin explainer and mux supplied narration."""
import math, os, subprocess
from PIL import Image, ImageDraw
import numpy as np

W, H, FPS = 1080, 1920, 30
DUR = 196
OUTDIR = "output"
os.makedirs(OUTDIR, exist_ok=True)
os.makedirs("tmp", exist_ok=True)

def frame(t):
    im = Image.new("RGB", (W, H), "#F5F0E6")
    d = ImageDraw.Draw(im)
    # sky and distant clouds
    d.rectangle((0, 0, W, 1030), fill="#DCEAF0")
    for x, y, s in [(170,180,1.0),(700,260,1.25),(450,520,.75)]:
        xx = x + int(18*math.sin(t*.7+x))
        d.ellipse((xx-130*s,y-65*s,xx+10*s,y+65*s), fill="#FFFFFF")
        d.ellipse((xx-40*s,y-105*s,xx+100*s,y+70*s), fill="#FFFFFF")
        d.ellipse((xx+40*s,y-60*s,xx+180*s,y+65*s), fill="#FFFFFF")
    # rain streaks
    for i in range(34):
        x = (i*137 + int(t*210)) % W
        y = (i*193 + int(t*560)) % 1000
        d.line((x,y,x-22,y+62), fill="#78AFC2", width=7)
    # soil cutaway
    d.rectangle((0, 1010, W, H), fill="#B77B50")
    d.rectangle((0, 1010, W, 1085), fill="#8D5B3D")
    # soil strata curves
    for j in range(5):
        yy = 1170+j*145
        pts = [(x, yy+int(20*math.sin(x/115+j+t*.4))) for x in range(0,W+1,20)]
        d.line(pts, fill="#C99165", width=8)
    # roots
    for x in [190, 510, 820]:
        d.line((x,1015,x+int(30*math.sin(t+x)),1450), fill="#E8C58B", width=15)
        for k in range(4):
            d.line((x,1180+k*60,x-80,1240+k*60), fill="#E8C58B", width=8)
    # microorganism circles and geosmin particles
    for i in range(22):
        x = (i*173+70) % W
        y = 1170+(i*89)%610
        r = 12+(i%3)*4
        d.ellipse((x-r,y-r,x+r,y+r), fill="#287F83", outline="#F5F0E6", width=3)
        d.ellipse((x-r//2,y-r//2,x+r//2,y+r//2), fill="#8BCDB8")
    for i in range(25):
        x0 = (i*97+120)%W
        phase = (t*95+i*31)%850
        y = 1500-phase
        x = x0+int(24*math.sin(t*1.7+i))
        r = 7+(i%4)*3
        d.ellipse((x-r,y-r,x+r,y+r), fill="#F5CC63")
    # magnified soil droplet visual on alternating segments
    if int(t//28)%2 == 1:
        d.ellipse((690,690,1000,1000), fill="#F5F0E6", outline="#287F83", width=18)
        for i in range(8):
            x=760+(i*31)%170; y=770+(i*47)%170
            d.ellipse((x-12,y-12,x+12,y+12), fill="#287F83")
    # abstract clean rain droplets / fresh atmosphere
    for i in range(6):
        x=100+i*170
        y=950+int(25*math.sin(t*2+i))
        d.ellipse((x-13,y-25,x+13,y+25), fill="#78AFC2")
    return im

silent = "tmp/visual.mp4"
cmd = ["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-an","-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",silent]
p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
try:
    for n in range(DUR*FPS):
        p.stdin.write(np.asarray(frame(n/FPS),dtype=np.uint8).tobytes())
finally:
    p.stdin.close()
if p.wait()!=0: raise SystemExit("Video encoding failed")
with open("tmp/concat.txt","w",encoding="utf-8") as f:
    for i in range(1,8):
        f.write("file '")
        f.write(os.path.abspath(f"audio/voice_segment_{i:02d}.mp3"))
        f.write("'\n")
subprocess.run(["ffmpeg","-y","-f","concat","-safe","0","-i","tmp/concat.txt","-c","copy","tmp/narration.mp3"],check=True)
subprocess.run(["ffmpeg","-y","-i",silent,"-i","tmp/narration.mp3","-map","0:v:0","-map","1:a:0","-c:v","copy","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",f"{OUTDIR}/masasih-bau-hujan-video.mp4"],check=True)
print("Created output/masasih-bau-hujan-video.mp4")
