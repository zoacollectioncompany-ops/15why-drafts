# usage: render.py spec.json out.mp4
import json, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
spec=json.load(open(sys.argv[1])); OUT=sys.argv[2]
W,H,FPS=1080,1920,30; DUR=spec["duration"]; F=int(DUR*FPS)
font=ImageFont.truetype(spec["font"],spec.get("font_size",190))
eras=spec["eras"]  # [{img, year, start}]
for i,e in enumerate(eras): e["end"]=eras[i+1]["start"] if i+1<len(eras) else DUR
def cover(p,crop=(0,0,1,1)):
    src=Image.open(p).convert("RGB")
    # background: cover-scaled, heavy blur, darker
    s=max(W/src.width,H/src.height); bg=src.resize((round(src.width*s),round(src.height*s)),Image.BILINEAR)
    x=(bg.width-W)//2; y=(bg.height-H)//2; bg=bg.crop((x,y,x+W,y+H))
    bg=bg.resize((W//8,H//8)).filter(ImageFilter.GaussianBlur(6)).resize((W,H),Image.BILINEAR)
    bg=Image.fromarray((np.asarray(bg).astype(np.float32)*0.55).astype(np.uint8))
    c=src.crop((int(crop[0]*src.width),int(crop[1]*src.height),int(crop[2]*src.width),int(crop[3]*src.height)))
    s=min(W/c.width,1700/c.height); fg=c.resize((round(c.width*s),round(c.height*s)),Image.LANCZOS)
    m=Image.new("L",fg.size,255); f=50
    a=np.asarray(m).astype(np.float32)
    ramp=lambda n: np.clip(np.arange(n)/f,0,1)
    if fg.width<W: a*=np.minimum(ramp(fg.width),ramp(fg.width)[::-1])[None,:]
    if fg.height<H: a*=np.minimum(ramp(fg.height),ramp(fg.height)[::-1])[:,None]
    bg.paste(fg,((W-fg.width)//2,(H-fg.height)//2),Image.fromarray(a.astype(np.uint8)))
    im=bg
    a=np.asarray(im).astype(np.float32)
    a=(a-128)*1.06+128
    yy,xx=np.mgrid[0:H,0:W]; v=1-0.35*(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)
    a*=np.clip(v,0.55,1)[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
imgs=[cover(e["img"],tuple(e.get("crop",(0,0,1,1)))) for e in eras]
def zoomed(im,z,cx=0.5,cy=0.5):
    if abs(z-1)<1e-3: return im
    w,h=W/z,H/z; x=cx*W-w/2; y=cy*H-h/2
    return im.resize((W,H),Image.BILINEAR,box=(x,y,x+w,y+h))
def zblur(im,z,strength):
    # radial zoom blur: average several progressively zoomed copies
    n=6; acc=np.zeros((H,W,3),np.float32)
    for k in range(n):
        acc+=np.asarray(zoomed(im,z*(1+strength*k/n)),np.float32)
    return Image.fromarray((acc/n).astype(np.uint8))
def text_layer(txt,scale):
    fs=int(spec.get("font_size",190)*scale); f=ImageFont.truetype(spec["font"],fs)
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    bb=d.textbbox((0,0),txt,font=f,stroke_width=int(fs*0.06)); tw,th=bb[2]-bb[0],bb[3]-bb[1]
    x=(W-tw)/2-bb[0]; y=H*spec.get("text_y",0.47)-th/2-bb[1]
    sh=Image.new("RGBA",(W,H),(0,0,0,0)); ImageDraw.Draw(sh).text((x+8,y+12),txt,font=f,fill=(0,0,0,170),stroke_width=int(fs*0.06),stroke_fill=(0,0,0,170))
    sh=sh.filter(ImageFilter.GaussianBlur(10)); L.alpha_composite(sh)
    d.text((x,y),txt,font=f,fill=(255,214,10,255),stroke_width=int(fs*0.06),stroke_fill=(10,10,10,255))
    return L
tcache={}
TITLE=spec.get("title")  # {"lines":[[text,color],...], "until":s, "y":frac, "size":px}
def title_layer(scale):
    L=Image.new("RGBA",(W,H),(0,0,0,0)); d=ImageDraw.Draw(L)
    fs=int(TITLE.get("size",120)*scale); f=ImageFont.truetype(spec["font"],fs); y=H*TITLE.get("y",0.13)
    for txt,col in TITLE["lines"]:
        bb=d.textbbox((0,0),txt,font=f,stroke_width=int(fs*0.07)); tw,th=bb[2]-bb[0],bb[3]-bb[1]
        x=(W-tw)/2-bb[0]
        d.text((x+6,y+10-bb[1]),txt,font=f,fill=(0,0,0,150),stroke_width=int(fs*0.07),stroke_fill=(0,0,0,150))
        d.text((x,y-bb[1]),txt,font=f,fill=tuple(col),stroke_width=int(fs*0.07),stroke_fill=(10,10,10,255))
        y+=th*1.18
    return L
PULSES=spec.get("pulses",[])
TR=0.14  # transition half-length (s)
p=subprocess.Popen(["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
  "-c:v","libx264","-preset","medium","-crf","18","-pix_fmt","yuv420p",OUT+".video.mp4"],stdin=subprocess.PIPE)
for fi in range(F):
    t=fi/FPS
    k=max(i for i,e in enumerate(eras) if e["start"]<=t+1e-9); e=eras[k]; im=imgs[k]
    d=e["end"]-e["start"]; u=(t-e["start"])/d
    z=1.0+0.07*u  # slow push-in
    out_in=e["end"]-t; since=t-e["start"]
    if k+1<len(eras) and out_in<TR:   # punch in + blur on the way out
        s=1-out_in/TR; frame=zblur(im,z*(1+0.35*s*s),0.10*s)
    elif since<TR:             # land from zoomed-in blur
        s=1-since/TR; frame=zblur(im,z*(1+0.25*s*s),0.08*s)
    else:
        pz=1.0
        for pt in PULSES:
            if 0<=t-pt<0.25: pz=1+0.10*(1-(t-pt)/0.25)**2
        frame=zoomed(im,z*pz)
    frame=frame.convert("RGBA")
    if TITLE and t<TITLE["until"]:
        ts=1.0 if t>0.2 else 0.85+0.15*(t/0.2)+0.06*np.sin(np.pi*t/0.2)
        ts=round(ts,2)
        if ("T",ts) not in tcache: tcache[("T",ts)]=title_layer(ts)
        frame.alpha_composite(tcache[("T",ts)])
    # year pop-in
    pop=1.0
    if k>0 and since<0.18: pop=0.82+0.18*(since/0.18)+0.08*np.sin(np.pi*since/0.18)
    key=(e["year"],round(pop,2))
    if key not in tcache: tcache[key]=text_layer(e["year"],pop)
    frame.alpha_composite(tcache[key])
    p.stdin.write(frame.convert("RGB").tobytes())
p.stdin.close(); p.wait()
print("video done")
