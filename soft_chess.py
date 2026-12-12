# -*- coding: utf-8 -*-
"""МЁРТВАЯ ЗОНА — 2D зомби-шутер (pygame). WASD + мышь, E — способность класса."""
import io, json, math, os, random, struct
from array import array
import pygame

TAU = math.pi * 2
rand = random.uniform
clamp = lambda v, a, b: a if v < a else b if v > b else v
lerp = lambda a, b, t: a + (b - a) * t
angdiff = lambda a, b: (a - b + math.pi) % TAU - math.pi
lc = lambda c1, c2, t: (int(lerp(c1[0], c2[0], t)), int(lerp(c1[1], c2[1], t)), int(lerp(c1[2], c2[2], t)))

BG=(10,14,8); SURF=(22,31,19); SURF2=(29,40,24); BONE=(233,230,216); MUTED=(150,162,138)
LINE=(45,59,38); LINE2=(60,79,51); TOXIC=(140,255,58); TOXIC_D=(63,125,30)
BLOOD=(255,46,63); BLOOD_D=(143,16,28); AMBER=(255,176,32); CYAN=(56,225,255)
MAGENTA=(255,61,240); VIOLET=(180,75,255); ICE=(150,225,255); ICE_L=(185,242,255)
VENOM=(174,255,60); MAGE=(190,110,255)
RAR_COL=[BONE,CYAN,MAGENTA]; RAR_NAME=["ОБЫЧНОЕ","РЕДКОЕ","ЭПИЧЕСКОЕ"]; RAR_W=[62,27,11]
WORLD_W,WORLD_H,WALL = 2560,1920,46
SAVE_PATH=os.path.join(os.path.dirname(os.path.abspath(__file__)),"dead_zone_save.json")

def load_save():
    try:
        d=json.load(open(SAVE_PATH,encoding="utf-8"))
        return int(d.get("best",0)),clamp(int(d.get("diff",1)),0,2),bool(d.get("muted",False)),clamp(int(d.get("cls",0)),0,6)
    except Exception: return 0,1,False,0
def write_save(best,diff,muted,cls):
    try: json.dump({"best":best,"diff":diff,"muted":muted,"cls":cls},open(SAVE_PATH,"w",encoding="utf-8"))
    except Exception: pass

# ---------------- звук ----------------
RATE=22050; AUDIO=True; SND={}; GEM_SNDS=[]; MOAN_SNDS=[]; CH_WIND=CH_DRONE=None
def _wav(s):
    d=array("h",s).tobytes(); n=len(d)
    return b"RIFF"+struct.pack("<I",36+n)+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,1,RATE,RATE*2,2,16)+b"data"+struct.pack("<I",n)+d
def synth(dur,fn,vol=1.0):
    st={}; out=array("h")
    for i in range(int(dur*RATE)): out.append(int(clamp(fn(i/RATE,st),-1,1)*vol*32767))
    return pygame.mixer.Sound(file=io.BytesIO(_wav(out)))
_saw=lambda f,t:2*((f*t)%1)-1
def build_sounds():
    global SND,GEM_SNDS,MOAN_SNDS,CH_WIND,CH_DRONE
    if not AUDIO: return
    def shoot(t,st):
        st["e"]=st.get("e",0)*.35+rand(-1,1)*.65
        return (st["e"]*.7+(1 if math.sin(TAU*(210*t-150*t*t))>0 else -1)*.35*math.exp(-t*30))*min(1,t/.004)*math.exp(-t*40)
    def shotgun(t,st):
        st["e"]=st.get("e",0)*.5+rand(-1,1)*.5
        return (st["e"]*1.3+math.sin(TAU*(120*t-200*t*t))*.6)*min(1,t/.003)*math.exp(-t*22)
    def venom(t,st):
        e=rand(-1,1); st["e"]=st.get("e",0)*.72+e*.28
        return ((e-st["e"])*.55+math.sin(TAU*(520-260*t)*t)*.3)*math.exp(-t*26)*min(1,t/.004)
    def orb(t,st):
        f=140+90*t
        return (math.sin(TAU*f*t)*.5+math.sin(TAU*f*1.5*t)*.22+rand(-1,1)*.08)*math.exp(-t*7)*min(1,t/.02)
    def charm(t,st):
        v=0
        for i,f in enumerate((392,523,659,880,1046)):
            tt=t-i*.06
            if tt>0: v+=math.sin(TAU*f*tt)*.16*math.exp(-tt*5)
        st["e"]=st.get("e",0)*.9+rand(-1,1)*.1
        return v+st["e"]*.18*math.exp(-t*3)
    def cryo(t,st):
        e=rand(-1,1); st["e"]=st.get("e",0)*.6+e*.4
        return ((e-st["e"])*.5+math.sin(TAU*(1500-700*t)*t)*.35)*math.exp(-t*30)
    def freeze(t,st):
        v=0
        for f in (880,1320,1760,2640): v+=math.sin(TAU*f*t)*.11*math.exp(-t*3)
        e=rand(-1,1); st["e"]=st.get("e",0)*.85+e*.15
        v+=(e-st["e"])*.3*math.exp(-t*4.5)+math.sin(TAU*(72*t-45*t*t))*.6*math.exp(-t*6)
        return v*min(1,t/.012)
    def shatter(t,st):
        e=rand(-1,1); st["e"]=st.get("e",0)*.4+e*.6; v=(e-st["e"])*.75*math.exp(-t*26)
        for f in (2200,3100,4300): v+=math.sin(TAU*f*t)*.09*math.exp(-t*34)
        return v
    def swing(t,st):
        e=rand(-1,1); st["e"]=st.get("e",0)*.7+e*.3
        return (e-st["e"])*math.sin(math.pi*min(1,t/.14))*.8
    def slam(t,st):
        st["e"]=st.get("e",0)*.9+rand(-1,1)*.1
        return (st["e"]*1.8+math.sin(TAU*(50*t-60*t*t)))*math.exp(-t*7)
    def pulse(t,st):
        f=520+300*math.sin(TAU*2*t)
        return (math.sin(TAU*f*t)*.5+rand(-1,1)*.12)*math.exp(-t*4)*min(1,t/.02)
    def hit(t,st):
        st["e"]=st.get("e",0)*.7+rand(-1,1)*.3
        return (st["e"]*.8+math.sin(TAU*(150*t-400*t*t))*.4)*math.exp(-t*45)
    def death(t,st):
        st["e"]=st.get("e",0)*.82+rand(-1,1)*.18
        return (st["e"]*1.4+_saw(110-300*t,t)*.25)*min(1,t/.005)*math.exp(-t*14)
    def hurt(t,st):
        st["e"]=st.get("e",0)*.6+rand(-1,1)*.4
        return (math.sin(TAU*(130*t-160*t*t))*.8+st["e"]*.5)*math.exp(-t*11)
    def dash(t,st):
        e=rand(-1,1); st["e"]=st.get("e",0)*.55+e*.45
        return (e-st["e"])*math.exp(-t*16)*min(1,t/.01)
    def boom(t,st):
        st["e"]=st.get("e",0)*.86+rand(-1,1)*.14
        return (st["e"]*1.6+math.sin(TAU*(72*t-90*t*t))*.7)*math.exp(-t*9)
    def spit(t,st):
        return (math.sin(TAU*(320-1200*t+30*math.sin(TAU*18*t))*t)*.7+rand(-1,1)*.15)*math.exp(-t*16)
    def roar(t,st):
        st["e"]=st.get("e",0)*.8+rand(-1,1)*.2
        return (_saw(82-60*t,t)*.7+st["e"]*.6)*min(1,t/.03)*math.exp(-t*3.4)
    def alarm(t,st):
        f=196 if t<.3 else 147; tt=t if t<.3 else t-.32
        return 0 if tt<0 else _saw(f,tt)*.5*min(1,tt/.01)*math.exp(-tt*7)
    def level(t,st):
        v=0
        for i,f in enumerate((392,494,587,784)):
            tt=t-i*.07
            if 0<=tt<.22: v+=(1 if math.sin(TAU*f*tt)>0 else -1)*.22*math.exp(-tt*12)
        return v+rand(-1,1)*.05*math.exp(-t*5)
    def select(t,st): return math.sin(TAU*(523 if t<.1 else 784)*t)*.6*math.exp(-t*9)
    def over(t,st):
        v=0
        for i,f in enumerate((311,247,196,147)):
            tt=t-i*.22
            if 0<=tt<.5: v+=_saw(f,tt)*.3*math.exp(-tt*5)
        st["e"]=st.get("e",0)*.9+rand(-1,1)*.1
        return v+st["e"]*.25*math.exp(-t*2.2)
    def medkit(t,st): return math.sin(TAU*(660 if t<.12 else 990 if t<.24 else 1320)*t)*.55*math.exp(-t*7)
    def ric(t,st): return (1 if math.sin(TAU*(1400+9000*t)*t)>0 else -1)*.4*math.exp(-t*60)
    def tick(t,st): return (1 if math.sin(TAU*1100*t)>0 else -1)*.3*math.exp(-t*90)
    def heart(t,st):
        v=math.sin(TAU*56*t)*math.exp(-t*26); tt=t-.18
        return v+(math.sin(TAU*50*tt)*.7*math.exp(-tt*26) if tt>0 else 0)
    def gem_f(b): return lambda t,st: math.sin(TAU*(b+260*t)*t)*.5*math.exp(-t*30)
    def moan_f(b):
        def f(t,st):
            st["e"]=st.get("e",0)*.9+rand(-1,1)*.1
            return (_saw(b-b*.45*t+6*math.sin(TAU*5*t),t)*.5+st["e"]*.3)*min(1,t/.15)*math.exp(-t*2.2)
        return f
    def wind(t,st):
        st["e"]=st.get("e",0)*.97+rand(-1,1)*.03
        return st["e"]*3.2*(.55+.45*math.sin(TAU*t/4))*min(1,t/.05,(4-t)/.05)
    def drone(t,st): return (math.sin(TAU*55*t)+math.sin(TAU*55.75*t))*.3
    for k,d,f,v in (("shoot",.09,shoot,.5),("shotgun",.16,shotgun,.6),("venom",.14,venom,.45),("orb",.4,orb,.45),
                    ("charm",.9,charm,.55),("cryo",.13,cryo,.45),("freeze",1.0,freeze,.6),("shatter",.28,shatter,.5),
                    ("swing",.15,swing,.45),("slam",.5,slam,.75),("pulse",.6,pulse,.5),("hit",.07,hit,.4),("death",.24,death,.5),
                    ("hurt",.3,hurt,.7),("dash",.18,dash,.4),("boom",.4,boom,.7),("spit",.2,spit,.35),
                    ("roar",.8,roar,.55),("alarm",.65,alarm,.4),("level",.6,level,.5),("select",.25,select,.45),
                    ("over",1.4,over,.5),("medkit",.4,medkit,.45),("ric",.06,ric,.3),("tick",.04,tick,.25),("heart",.45,heart,.8)):
        SND[k]=synth(d,f,v)
    GEM_SNDS[:]=[synth(.09,gem_f(620+i*30),.35) for i in range(8)]
    MOAN_SNDS[:]=[synth(1.4,moan_f(b),.16) for b in (95,110,125)]
    ws,ds=synth(4,wind,.5),synth(4,drone,.35)
    CH_WIND=pygame.mixer.Channel(0); CH_DRONE=pygame.mixer.Channel(1)
    CH_WIND.set_volume(.5); CH_DRONE.set_volume(.4)
    CH_WIND.play(ws,loops=-1); CH_DRONE.play(ds,loops=-1)
GATE={}
def gate(k,i):
    n=pygame.time.get_ticks()
    if k in GATE and n-GATE[k]<i*1000: return False
    GATE[k]=n; return True

# ---------------- текст / рисование ----------------
FONTS={}; TXT={}
def font(s):
    if s not in FONTS: FONTS[s]=pygame.font.Font(None,s)
    return FONTS[s]
def tsurf(t,s,c,ol=True):
    k=(t,s,c,ol); v=TXT.get(k)
    if v is None:
        if len(TXT)>1000: TXT.clear()
        f=font(s); b=f.render(t,True,c)
        if ol:
            sh=f.render(t,True,(5,8,4)); v=pygame.Surface((b.get_width()+4,b.get_height()+4),pygame.SRCALPHA)
            for d in ((0,2),(2,0),(2,4),(4,2),(2,2)): v.blit(sh,d)
            v.blit(b,(2,2))
        else: v=b
        TXT[k]=v
    return v
def btext(dst,t,s,c,pos,anchor="topleft",ol=True,a=255):
    srf=tsurf(t,s,c,ol); r=srf.get_rect(**{anchor:pos})
    if a<255: srf=srf.copy(); srf.set_alpha(a)
    dst.blit(srf,r); return r
def wrap(t,s,w):
    f=font(s); out=[]; cur=""
    for wd in t.split():
        x=(cur+" "+wd).strip()
        if f.size(x)[0]<=w: cur=x
        else:
            if cur: out.append(cur)
            cur=wd
    if cur: out.append(cur)
    return out
def panel(dst,r,bg=SURF):
    pygame.draw.rect(dst,bg,r); pygame.draw.rect(dst,LINE2,r,1)
    x,y,w,h=r
    pygame.draw.line(dst,TOXIC,(x,y+8),(x,y),2); pygame.draw.line(dst,TOXIC,(x,y),(x+8,y),2)
    pygame.draw.line(dst,TOXIC,(x+w-9,y+h-1),(x+w-1,y+h-1),2); pygame.draw.line(dst,TOXIC,(x+w-1,y+h-9),(x+w-1,y+h-1),2)
def hazard(dst,r):
    old=dst.get_clip(); dst.set_clip(r); x,y,w,h=r
    pygame.draw.rect(dst,(16,20,12),r)
    for sx in range(x-h,x+w+h,20): pygame.draw.polygon(dst,AMBER,[(sx,y+h),(sx+h,y),(sx+h+10,y),(sx+10,y+h)])
    dst.set_clip(old)
def keycap(dst,x,y,l,w=30):
    r=pygame.Rect(x,y,w,26)
    pygame.draw.rect(dst,(34,45,27),r,border_radius=5); pygame.draw.rect(dst,LINE2,r,1,border_radius=5)
    pygame.draw.line(dst,(12,16,9),(r.x+3,r.bottom-2),(r.right-3,r.bottom-2),2)
    btext(dst,l,15,BONE,r.center,"center",False); return r
def bar(dst,r,f,c1,c2,seg=0):
    x,y,w,h=r; pygame.draw.rect(dst,(12,17,10),r); fw=int(w*clamp(f,0,1))
    for i in range(fw): pygame.draw.line(dst,lc(c1,c2,i/max(1,w)),(x+i,y),(x+i,y+h-1))
    if seg:
        for sx in range(x+seg,x+w,seg): pygame.draw.line(dst,(0,0,0),(sx,y),(sx,y+h-1))
    pygame.draw.rect(dst,LINE2,r,1)
def icon(dst,n,cx,cy,s,col):
    h=s/2
    P=lambda pts:[(cx+p[0]*h,cy+p[1]*h) for p in pts]
    L=lambda a,b,w=2: pygame.draw.line(dst,col,(cx+a[0]*h,cy+a[1]*h),(cx+b[0]*h,cy+b[1]*h),max(1,w))
    C=lambda x,y,r,w=0: pygame.draw.circle(dst,col,(int(cx+x*h),int(cy+y*h)),max(1,int(r*h)),w)
    if n=="bullet":
        pygame.draw.polygon(dst,col,P([(-.3,-.9),(.3,-.9),(.3,-.1),(0,.3),(-.3,-.1)]))
        pygame.draw.rect(dst,col,pygame.Rect(cx-.3*h,cy+.35*h,.6*h,.55*h))
    elif n=="rate": pygame.draw.polygon(dst,col,P([(.15,-1),(-.6,.2),(-.05,.2),(-.15,1),(.6,-.2),(.05,-.2)]))
    elif n=="multi": L((0,.9),(0,-.2)); L((0,-.2),(-.7,-.9)); L((0,-.2),(.7,-.9)); L((0,-.2),(0,-.95))
    elif n=="pierce": L((-.9,0),(.5,0)); L((.2,-.4),(.7,0)); L((.2,.4),(.7,0)); L((-.4,-.7),(-.4,.7),1); L((0,-.7),(0,.7),1)
    elif n in("speed","dash"): L((-.7,-.6),(0,0)); L((0,0),(-.7,.6)); L((.1,-.6),(.8,0)); L((.8,0),(.1,.6))
    elif n=="heart": C(-.32,-.25,.38); C(.32,-.25,.38); pygame.draw.polygon(dst,col,P([(-.68,-.05),(.68,-.05),(0,.85)]))
    elif n=="regen": C(0,0,.85,2); L((0,-.45),(0,.45)); L((-.45,0),(.45,0))
    elif n in("vamp","venom"):
        pygame.draw.polygon(dst,col,P([(0,-.95),(.55,.25),(.35,.75),(-.35,.75),(-.55,.25)]))
        C(0,.35,.42)
        if n=="venom": C(-.7,-.55,.16); C(.72,-.3,.12)
    elif n=="orb":
        C(0,0,.55,2); C(0,0,.2)
        pygame.draw.ellipse(dst,col,pygame.Rect(cx-.95*h,cy-.4*h,1.9*h,.8*h),1)
    elif n=="magnet":
        pygame.draw.arc(dst,col,pygame.Rect(cx-.6*h,cy-.5*h,1.2*h,1.3*h),math.pi,TAU,max(2,int(.28*h)))
        L((-.6,-.5),(-.6,-.9),3); L((.6,-.5),(.6,-.9),3)
    elif n=="crit": C(0,0,.6,2); L((0,-1),(0,-.55)); L((0,.55),(0,1)); L((-1,0),(-.55,0)); L((.55,0),(1,0)); C(0,0,.14)
    elif n=="boom":
        pts=[(math.cos(i/16*TAU)*(.95 if i%2==0 else .4),math.sin(i/16*TAU)*(.95 if i%2==0 else .4)) for i in range(16)]
        pygame.draw.polygon(dst,col,P(pts))
    elif n=="frost":
        for i in range(3):
            a=i*math.pi/3; L((-math.cos(a),-math.sin(a)),(math.cos(a),math.sin(a)))
            for sgn in (-1,1):
                ex,ey=math.cos(a)*sgn,math.sin(a)*sgn
                L((ex*.65,ey*.65),(ex*.65+math.cos(a+1.1)*.3,ey*.65+math.sin(a+1.1)*.3),1)
                L((ex*.65,ey*.65),(ex*.65+math.cos(a-1.1)*.3,ey*.65+math.sin(a-1.1)*.3),1)
        C(0,0,.14)
    elif n=="knock": L((-.9,0),(.1,0)); L((-.2,-.4),(.3,0)); L((-.2,.4),(.3,0)); pygame.draw.arc(dst,col,pygame.Rect(cx+.1*h,cy-.7*h,.9*h,1.4*h),-1.2,1.2,2)
    elif n=="rico": L((-.9,.7),(-.2,0)); L((-.2,0),(.2,.4)); L((.2,.4),(.8,-.6)); L((.4,-.6),(.8,-.6)); L((.8,-.6),(.8,-.2))
    elif n=="skull":
        C(0,-.15,.7); pygame.draw.rect(dst,col,pygame.Rect(cx-.35*h,cy+.3*h,.7*h,.5*h))
        pygame.draw.circle(dst,BG,(int(cx-.28*h),int(cy-.2*h)),max(1,int(.16*h))); pygame.draw.circle(dst,BG,(int(cx+.28*h),int(cy-.2*h)),max(1,int(.16*h)))
    elif n=="clock": C(0,0,.85,2); L((0,0),(0,-.5)); L((0,0),(.35,.2))
    elif n=="trophy": pygame.draw.rect(dst,col,pygame.Rect(cx-.5*h,cy-.85*h,h,.8*h),2); L((0,-.05),(0,.5)); L((-.4,.85),(.4,.85),3); L((-.25,.55),(.25,.55))
    elif n=="med": pygame.draw.rect(dst,col,pygame.Rect(cx-.8*h,cy-.5*h,1.6*h,1.2*h),2,border_radius=2); L((0,-.25),(0,.45),3); L((-.35,.1),(.35,.1),3)
    elif n=="gem": pygame.draw.polygon(dst,col,P([(0,-.9),(.6,-.2),(0,.95),(-.6,-.2)]),2)
    elif n=="sound": pygame.draw.polygon(dst,col,P([(-.8,-.25),(-.35,-.25),(.15,-.7),(.15,.7),(-.35,.25),(-.8,.25)])); pygame.draw.arc(dst,col,pygame.Rect(cx-.1*h,cy-.55*h,1.1*h,1.1*h),-.9,.9,2)
    elif n=="mute": pygame.draw.polygon(dst,col,P([(-.8,-.25),(-.35,-.25),(.15,-.7),(.15,.7),(-.35,.25),(-.8,.25)])); L((.35,-.35),(.9,.35)); L((.9,-.35),(.35,.35))
    elif n=="pause": L((-.3,-.7),(-.3,.7),4); L((.3,-.7),(.3,.7),4)
    elif n=="hammer": L((-.6,.8),(.3,-.2),3); pygame.draw.rect(dst,col,pygame.Rect(cx+.1*h,cy-.75*h,.8*h,.5*h))
    elif n=="flask": pygame.draw.polygon(dst,col,P([(-.25,-.9),(.25,-.9),(.25,-.2),(.6,.7),(-.6,.7),(-.25,-.2)]),2); L((-.35,.35),(.35,.35))
    elif n=="crosshair": C(0,0,.7,2); L((0,-1),(0,-.6)); L((0,.6),(0,1)); L((-1,0),(-.6,0)); L((.6,0),(1,0))

# ---------------- классы ----------------
CLASSES=[
 dict(id="assault",name="ШТУРМОВИК",tile="ШТУРМ",role="универсал",icon="bullet",col=TOXIC,
      hp=100,speed=240,damage=12,rate=3.2,r=14,weapon="rifle",bullets=1,
      wdesc="Штурмовая винтовка, точный одиночный огонь",ab="АДРЕНАЛИН",ab_short="АДРЕНАЛИН",ab_cd=10,
      ab_desc="Скорость и темп огня ×1.8 на 3.5с"),
 dict(id="tank",name="ТАНК",tile="ТАНК",role="ближний бой",icon="hammer",col=AMBER,
      hp=170,speed=185,damage=34,rate=1.6,r=17,weapon="hammer",bullets=1,
      wdesc="Молот: дуговой удар с сильным отбрасыванием",ab="УДАР ЗЕМЛИ",ab_short="УДАР ЗЕМЛИ",ab_cd=9,
      ab_desc="Оглушает всех зомби вокруг на 2.6с"),
 dict(id="hunter",name="ОХОТНИК",tile="ОХОТНИК",role="дробовик",icon="crosshair",col=BLOOD,
      hp=90,speed=260,damage=9,rate=1.5,r=13,weapon="shotgun",bullets=1,
      wdesc="Дробовик: 6 дробин веером, короткая дистанция",ab="КРУГОВОЙ ЗАЛП",ab_short="КРУГ. ЗАЛП",ab_cd=7,
      ab_desc="Веер дроби во все стороны на 360°"),
 dict(id="medic",name="ЛЕКАРЬ",tile="ЛЕКАРЬ",role="поддержка",icon="flask",col=CYAN,
      hp=95,speed=235,damage=8,rate=4.2,r=14,weapon="dart",bullets=1,
      wdesc="Дротики: быстрые попадания и слабый яд",ab="БИОПОЛЕ",ab_short="БИОПОЛЕ",ab_cd=10,
      ab_desc="Лечит 35 ОЗ и травит зомби в видимой области"),
 dict(id="glacier",name="ЛЕДНИК",tile="ЛЕДНИК",role="заморозка",icon="frost",col=ICE,
      hp=105,speed=225,damage=10,rate=2.6,r=14,weapon="cryo",bullets=1,
      wdesc="Крио-осколки: обморожение, 4 стака — заморозка",ab="АБСОЛЮТНЫЙ НОЛЬ",ab_short="АБС. НОЛЬ",ab_cd=22,
      ab_desc="Все видимые на 10с, урон ×2/сек (1→512)"),
 dict(id="venom",name="ЯДОВИК",tile="ЯДОВИК",role="яд · цепь",icon="venom",col=VENOM,
      hp=95,speed=235,damage=7,rate=3.0,r=14,weapon="venom",bullets=2,
      wdesc="Два ядовитых патрона; яд прыгает по цепочке",ab="ПАНДЕМИЯ",ab_short="ПАНДЕМИЯ",ab_cd=14,
      ab_desc="Облако яда у прицела, цепь заражения ×1.6"),
 dict(id="mage",name="МАГ",tile="МАГ",role="шар · союзники",icon="orb",col=MAGE,
      hp=85,speed=230,damage=14,rate=1.1,r=14,weapon="orb",bullets=1,
      wdesc="Шар растёт в полёте: размер и урон до ×3.8",ab="ПОДЧИНЕНИЕ",ab_short="ПОДЧИНЕНИЕ",ab_cd=18,
      ab_desc="До 5 зомби (даже Колосс) — ваши союзники"),
]

# ---------------- спрайты ----------------
ANGLES=36; FRAMES=3
ZSPR={}; TINT={}; PSPR={}; PGHOST={}; LIGHTS={}; SMOKE={}; PORTRAITS={}; CPORTR={}; CARD_GRAD={}; ICE_SHELL={}
CLOUD_SPR=None
def make_light(rad,st):
    k=(rad,round(st,2)); s=LIGHTS.get(k)
    if s is None:
        s=pygame.Surface((rad*2,rad*2),pygame.SRCALPHA)
        for i in range(48,0,-1):
            t=i/48; pygame.draw.circle(s,(255,255,255,int(255*st*(1-t)**1.5)),(rad,rad),max(1,int(rad*t)))
        LIGHTS[k]=s
    return s
def make_cloud(rad):
    s=pygame.Surface((rad*2,rad*2),pygame.SRCALPHA)
    for i in range(40,0,-1):
        t=i/40; pygame.draw.circle(s,(120,220,60,int(70*(1-t)**1.2)),(rad,rad),max(1,int(rad*t)))
    for k in range(7):
        a=k*TAU/7; rr=rad*.55
        pygame.draw.circle(s,(150,255,80,40),(int(rad+math.cos(a)*rr),int(rad+math.sin(a)*rr)),int(rad*.42))
    return s
def ice_shell(r):
    k=int(r); s=ICE_SHELL.get(k)
    if s is None:
        w=int(r*2.7)+8; h=int(r*2.9)+8; s=pygame.Surface((w,h),pygame.SRCALPHA); cx,cy=w/2,h/2
        pts=[]
        for i in range(6):
            a=i*TAU/6+.35; rr=r*(1.18 if i%2 else 1.32)
            pts.append((cx+math.cos(a)*rr,cy+math.sin(a)*rr*1.05))
        pygame.draw.polygon(s,(150,225,255,85),pts); pygame.draw.polygon(s,(220,248,255,180),pts,2)
        pygame.draw.line(s,(255,255,255,130),(cx-r*.55,cy-r*.75),(cx-r*.1,cy+r*.25),2)
        pygame.draw.line(s,(255,255,255,95),(cx+r*.2,cy-r*.85),(cx+r*.65,cy-r*.1),2)
        ICE_SHELL[k]=s
    return s
def tint(spr,col):
    k=(id(spr),col); v=TINT.get(k)
    if v is None:
        if len(TINT)>1800: TINT.clear()
        v=spr.copy(); v.fill(col,special_flags=pygame.BLEND_RGB_MULT); TINT[k]=v
    return v
def flash(spr):
    k=(id(spr),"w"); v=TINT.get(k)
    if v is None:
        v=spr.copy(); v.fill((255,255,255),special_flags=pygame.BLEND_RGB_ADD); TINT[k]=v
    return v
def zbase(type_,r,fr):
    fac=4.6 if type_=="runner" else 3.4; size=int(r*fac)+6
    s=pygame.Surface((size,size),pygame.SRCALPHA); cx=cy=size//2
    reach=math.sin(fr/FRAMES*TAU)*r*.18; ph=fr/FRAMES*TAU
    C=lambda x,y,rad,c: pygame.draw.circle(s,c,(int(cx+x),int(cy+y)),max(1,int(rad)))
    E=lambda x,y,rx,ry,c: pygame.draw.ellipse(s,c,pygame.Rect(int(cx+x-rx),int(cy+y-ry),int(rx*2),int(ry*2)))
    L=lambda x1,y1,x2,y2,c,w: pygame.draw.line(s,c,(cx+x1,cy+y1),(cx+x2,cy+y2),max(1,int(w)))
    if type_ in ("walker","runner"):
        lean=type_=="runner"
        arm=(125,154,78) if lean else (76,102,58); body=(143,174,90) if lean else (90,122,68)
        dark=(109,138,62) if lean else (63,90,48); head=(163,192,110) if lean else (113,144,79)
        if lean:
            L(-r*.2,-r*.5,-r*1.1,-r*.7,arm,4); L(-r*.2,r*.5,-r*1.1,r*.7,arm,4)
            L(-r*1.3,-r*.3,-r*2,-r*.3,(60,75,42),2); L(-r*1.3,r*.3,-r*2,r*.3,(60,75,42),2)
        else:
            L(r*.1,-r*.55,r*1.05+reach,-r*.45,arm,5); L(r*.1,r*.55,r*1.05-reach,r*.45,arm,5)
            C(r*1.05+reach,-r*.45,3.4,(143,174,90)); C(r*1.05-reach,r*.45,3.4,(143,174,90))
        E(0,0,r*(1.1 if lean else .95),r*(.62 if lean else .8),body); E(-r*.25,0,r*.5,r*.45,dark)
        C(r*.15,r*.2,r*.2,(109,15,20)); C(r*.55,0,r*.52,head); E(r*.78,r*.1,r*.16,r*.22,(28,36,22))
        C(r*.72,-r*.2,3.6,(255,46,63,80)); C(r*.72,r*.2,3.6,(255,46,63,80)); C(r*.72,-r*.2,1.8,BLOOD); C(r*.72,r*.2,1.8,BLOOD)
    elif type_ in ("brute","boss"):
        boss=type_=="boss"; body=(76,107,60) if boss else (70,96,58)
        L(r*.15,-r*.6,r*.85+reach,-r*.75,(60,85,48),r*.34); L(r*.15,r*.6,r*.85-reach,r*.75,(60,85,48),r*.34)
        C(r*.85+reach,-r*.75,r*.3,(51,72,42)); C(r*.85-reach,r*.75,r*.3,(51,72,42))
        E(0,0,r,r*.85,body)
        for px,pw in ((-r*.7,r*.5),(-r*.1,r*.45)):
            pygame.draw.rect(s,(44,61,36),pygame.Rect(int(cx+px),int(cy-r*.6),int(pw),int(r*1.2)),border_radius=int(r*.15))
        for sy in (-1,1): pygame.draw.polygon(s,(216,210,188),[(cx-r*.15,cy+sy*r*.75),(cx+r*.1,cy+sy*r*1.05),(cx+r*.3,cy+sy*r*.7)])
        if boss:
            for k in range(-2,3): pygame.draw.polygon(s,BONE,[(cx+r*.45,cy+k*r*.22),(cx+r*.85,cy+k*r*.22-r*.08),(cx+r*.62,cy+k*r*.22+r*.1)])
            L(-r*.5,-r*.2,r*.2,r*.3,(109,15,20),3)
        C(r*.62,0,r*.34,(93,122,69)); C(r*.75,-r*.12,4.5,(255,46,63,90)); C(r*.75,r*.12,4.5,(255,46,63,90))
        C(r*.75,-r*.12,2.4,BLOOD); C(r*.75,r*.12,2.4,BLOOD)
    else:
        L(r*.1,-r*.5,r*.9,-r*.5,(92,74,128),4); L(r*.1,r*.5,r*.9,r*.5,(92,74,128),4)
        E(0,0,r*.95,r*.8,(110,90,148)); C(-r*.3,0,r*.75,(180,75,255,90+int(60*(.5+.5*math.sin(ph)))))
        C(-r*.3,0,r*.55,(132,101,176)); C(-r*.45,-r*.15,r*.13,VIOLET); C(-r*.15,r*.2,r*.1,VIOLET)
        C(r*.55,0,r*.45,(149,120,159)); C(r*.7,-r*.15,3.4,(140,255,58,90)); C(r*.7,r*.15,3.4,(140,255,58,90))
        C(r*.7,-r*.15,1.7,TOXIC); C(r*.7,r*.15,1.7,TOXIC)
    return s
def pbase(cls):
    s=pygame.Surface((92,64),pygame.SRCALPHA); cx,cy=46,32
    C=lambda x,y,r,c: pygame.draw.circle(s,c,(cx+x,cy+y),r)
    R=lambda x,y,w,h,c,br=2: pygame.draw.rect(s,c,pygame.Rect(cx+x,cy+y,w,h),border_radius=br)
    L=lambda x1,y1,x2,y2,c,w: pygame.draw.line(s,c,(cx+x1,cy+y1),(cx+x2,cy+y2),w)
    if cls=="tank":
        R(-17,-12,10,24,(52,56,48),3); R(-12,-14,24,28,(74,80,66),6)
        R(-10,-16,20,6,(96,102,86),2); R(-10,10,20,6,(96,102,86),2)
        C(-2,-14,6,(110,116,98)); C(-2,14,6,(110,116,98))
        L(2,-8,15,-4,(74,80,66),6); L(2,8,15,4,(74,80,66),6)
        C(16,-4,4,(200,186,150)); C(17,4,4,(200,186,150))
        C(3,0,9,(120,126,108)); C(5,0,7,(58,64,54)); R(4,-4,8,8,AMBER,2); C(11,0,3,(44,50,42))
    elif cls=="hunter":
        R(-14,-9,8,18,(58,44,30),3); R(-10,-11,20,22,(96,72,44),7)
        C(-2,-11,5,(70,52,32)); C(-2,11,5,(70,52,32))
        L(2,-7,14,-3,(96,72,44),5); L(2,7,14,3,(96,72,44),5)
        C(15,-3,3,(217,201,168)); C(16,3,3,(217,201,168))
        R(11,-4,15,3,(30,28,24),1); R(11,1,15,3,(30,28,24),1); R(24,-3,8,6,(18,16,14),1)
        C(3,0,8,(207,196,166)); C(2,0,9,(60,44,26)); C(4,0,6,(80,60,36)); C(7,-3,2,AMBER); C(7,3,2,AMBER)
    elif cls=="medic":
        R(-14,-8,8,16,(180,186,178),3); R(-10,-11,20,22,(214,220,212),7)
        R(-4,-11,4,22,(200,60,66),1); R(-8,-3,12,4,(200,60,66),1)
        L(2,-7,14,-3,(214,220,212),5); L(2,7,14,3,(214,220,212),5)
        C(15,-3,3,(217,201,168)); C(16,3,3,(217,201,168))
        R(11,-3,13,6,(40,48,44),2); R(20,-2,8,4,TOXIC,1)
        C(3,0,8,(207,196,166)); C(5,0,6,(52,60,56)); C(7,-3,2,TOXIC); C(7,3,2,TOXIC); C(10,0,3,(36,44,40))
    elif cls=="glacier":
        R(-17,-9,9,18,(46,66,86),3); R(-15,-6,5,12,(120,200,235),2)
        R(-10,-12,21,24,(196,222,236),7); R(-10,-12,21,5,(150,190,214),2)
        C(-2,-12,6,(228,240,248)); C(-2,12,6,(228,240,248))
        L(2,-7,14,-3,(196,222,236),5); L(2,7,14,3,(196,222,236),5)
        C(15,-3,3,(210,225,235)); C(16,3,3,(210,225,235))
        R(11,-3,13,6,(40,58,74),2); R(22,-2,8,4,(150,225,255),1)
        C(3,0,9,(226,238,246)); C(5,0,7,(44,62,80))
        C(7,-3,4,(150,225,255,80)); C(7,3,4,(150,225,255,80)); C(7,-3,2,ICE_L); C(7,3,2,ICE_L); C(11,0,3,(30,46,60))
    elif cls=="venom":
        R(-18,-10,10,20,(46,64,32),3); R(-16,-7,6,14,(140,220,50),2)
        R(-10,-11,20,22,(72,96,48),7); R(-6,-11,4,22,(120,180,50),1)
        C(-2,-11,5,(58,78,38)); C(-2,11,5,(58,78,38))
        L(2,-7,14,-3,(72,96,48),5); L(2,7,14,3,(72,96,48),5)
        C(15,-3,3,(200,210,170)); C(16,3,3,(200,210,170))
        R(11,-5,13,4,(34,42,28),1); R(11,1,13,4,(34,42,28),1); R(23,-4,7,8,VENOM,1)
        C(3,0,8,(196,206,168)); C(5,0,7,(44,56,36))
        C(7,-3,2,VENOM); C(7,3,2,VENOM); C(10,0,3,(30,40,26))
    elif cls=="mage":
        pygame.draw.polygon(s,(58,36,86),[(cx-16,cy-13),(cx-6,cy),(cx-16,cy+13)])
        R(-10,-11,20,22,(84,54,124),7); R(-10,-11,20,5,(120,80,170),2)
        C(-2,-11,5,(64,42,96)); C(-2,11,5,(64,42,96))
        L(2,-7,14,-3,(84,54,124),5); L(2,7,14,3,(84,54,124),5)
        C(15,-3,3,(214,200,224)); C(16,3,3,(214,200,224))
        pygame.draw.line(s,(70,50,40),(cx+12,cy+8),(cx+26,cy-8),4)
        C(28,-10,6,(190,110,255,90)); C(28,-10,4,MAGE)
        C(3,0,8,(214,200,224)); C(4,0,7,(50,34,72))
        C(7,-3,2,MAGE); C(7,3,2,MAGE)
        pygame.draw.polygon(s,(150,100,220),[(cx-2,cy-12),(cx+8,cy-6),(cx-2,cy-6)])
    else:
        R(-15,-8,8,16,(58,66,48),3); R(-10,-11,20,22,(85,102,63),7)
        C(-2,-11,5,(70,84,58)); C(-2,11,5,(70,84,58))
        L(2,-7,14,-3,(85,102,63),5); L(2,7,14,3,(85,102,63),5)
        C(15,-3,3,(217,201,168)); C(16,3,3,(217,201,168))
        R(11,-4,13,7,(35,38,31),2); R(23,-2,9,4,(21,23,15),1)
        C(3,0,8,(207,196,166)); C(5,0,7,(57,65,58))
        C(7,-3,4,(56,225,255,70)); C(7,3,4,(56,225,255,70)); C(7,-3,2,CYAN); C(7,3,2,CYAN); C(11,0,3,(44,51,44))
    return s
def build_sprites():
    global CLOUD_SPR
    for type_,T in ZTYPES.items():
        r=T["r"]; ZSPR[type_]={False:[],True:[]}
        for fr in range(FRAMES):
            b=zbase(type_,r,fr); big=pygame.transform.smoothscale(b,(int(b.get_width()*1.22),int(b.get_height()*1.22)))
            for el,src in ((False,b),(True,big)):
                ZSPR[type_][el].append([pygame.transform.rotate(src,-a*10) for a in range(ANGLES)])
        p=ZSPR[type_][False][0][33]; sc=52/max(p.get_size())
        PORTRAITS[type_]=pygame.transform.smoothscale(p,(max(1,int(p.get_width()*sc)),max(1,int(p.get_height()*sc))))
    for c in CLASSES:
        b=pbase(c["id"]); g=b.copy(); g.fill((120,235,255),special_flags=pygame.BLEND_RGB_MULT)
        PSPR[c["id"]]=[pygame.transform.rotate(b,-a*10) for a in range(ANGLES)]
        PGHOST[c["id"]]=[pygame.transform.rotate(g,-a*10) for a in range(ANGLES)]
        p=PSPR[c["id"]][33]; sc=40/max(p.get_size())
        CPORTR[c["id"]]=pygame.transform.smoothscale(p,(max(1,int(p.get_width()*sc)),max(1,int(p.get_height()*sc))))
    for sz in (8,12,16,22,28):
        s=pygame.Surface((sz*2,sz*2),pygame.SRCALPHA)
        pygame.draw.circle(s,(120,130,105,70),(sz,sz),sz); pygame.draw.circle(s,(120,130,105,60),(sz,sz),int(sz*.6)); SMOKE[sz]=s
    for rar in range(3):
        g=pygame.Surface((238,300),pygame.SRCALPHA); top=lc(SURF2,RAR_COL[rar],.1)
        for y in range(300): pygame.draw.line(g,lc(top,(17,24,14),y/300),(0,y),(238,y))
        CARD_GRAD[rar]=g
    for rad,st in ((260,.95),(260,.85),(520,.8),(520,.5),(180,1.),(180,.6),(180,.3),(30,.5),(40,.6),(34,.55),(120,.5),
                   (110,.9),(130,.8),(150,.65),(165,.5),(180,.4),(190,.3),(200,.2),(420,.55),(420,.3),(90,.5),(200,.45)): make_light(rad,st)
    for r in (12,15,26,44,18,32,54): ice_shell(r)
    CLOUD_SPR=make_cloud(190)

# ---------------- мир ----------------
ZTYPES={"walker":dict(hp=26,spd=(55,72),r=15,dmg=10,xp=1,score=10),
        "runner":dict(hp=14,spd=(118,142),r=12,dmg=8,xp=1,score=15),
        "brute":dict(hp=130,spd=(34,42),r=26,dmg=22,xp=5,score=40),
        "spitter":dict(hp=30,spd=(52,64),r=15,dmg=12,xp=3,score=25),
        "boss":dict(hp=900,spd=(40,44),r=44,dmg=30,xp=0,score=500)}
DIFFS=[dict(name="ЛЁГКИЙ",desc="редкая орда · разминка",spawn=.75,hp=.85,dmg=.7,score=.8),
       dict(name="НОРМАЛЬНЫЙ",desc="честный бой за сектор",spawn=1,hp=1,dmg=1,score=1),
       dict(name="КОШМАР",desc="толпы · ×1.5 очков",spawn=1.35,hp=1.25,dmg=1.35,score=1.5)]
FLAVOR=["они чуют кровь","периметр дрогнул","тишина обманчива","орда растёт","сектор стонет","они были людьми","держите строй"]
CAUSES={"walker":"Растерзан ходками. Медленно. Неотвратимо.","runner":"Бегун оказался быстрее вас.",
        "brute":"Громила не оставил шансов.","spitter":"Кислота прожгла последнюю защиту.","boss":"Колосс завершил охоту."}
THREATS=[("walker","Ходок","Медленный, но идёт толпой. Основа орды."),("runner","Бегун","Хилый и стремительный. Срезает углы."),
         ("brute","Громила","Бронированный танк. Почти не отбрасывается."),("spitter","Плевун","Держит дистанцию и плюётся кислотой."),
         ("boss","Колосс","Каждая 5-я волна. Разгоняется и таранит.")]
def build_ground():
    R=random.Random(1337); g=pygame.Surface((WORLD_W,WORLD_H)).convert(); g.fill((20,26,16))
    for _ in range(46):
        x,y,r=R.uniform(0,WORLD_W),R.uniform(0,WORLD_H),R.uniform(80,340); col=(20,28,14) if R.random()<.5 else (10,14,8)
        for i in range(10,0,-1): pygame.draw.circle(g,lc((20,26,16),col,(1-i/10)*.6),(int(x),int(y)),int(r*i/10))
    ry,rh=int(WORLD_H*.54),210
    pygame.draw.rect(g,(16,20,8),(0,ry,WORLD_W,rh))
    pygame.draw.line(g,(52,54,44),(0,ry+8),(WORLD_W,ry+8),4); pygame.draw.line(g,(52,54,44),(0,ry+rh-8),(WORLD_W,ry+rh-8),4)
    for x in range(0,WORLD_W,84): pygame.draw.line(g,(90,70,26),(x,ry+rh//2),(x+46,ry+rh//2),6)
    for _ in range(30):
        x,y=R.uniform(0,WORLD_W),R.uniform(0,WORLD_H); pts=[(x,y)]
        for _ in range(R.randint(3,6)): x+=R.uniform(-60,60); y+=R.uniform(-60,60); pts.append((x,y))
        pygame.draw.lines(g,(8,11,6),False,pts,2)
    for _ in range(34): pygame.draw.ellipse(g,(12,16,9),(R.uniform(0,WORLD_W),R.uniform(0,WORLD_H),R.uniform(40,140),R.uniform(28,92)))
    for _ in range(14):
        x,y=R.uniform(0,WORLD_W),R.uniform(0,WORLD_H)
        pygame.draw.ellipse(g,(58,13,17),(x,y,R.uniform(28,68),R.uniform(20,44)))
        for _ in range(5): pygame.draw.circle(g,(58,13,17),(int(x+R.uniform(-45,45)),int(y+R.uniform(-35,35))),R.randint(2,6))
    for _ in range(110):
        x,y=R.uniform(0,WORLD_W),R.uniform(0,WORLD_H); col=(R.randint(60,100),R.randint(100,150),40)
        for j in range(3): pygame.draw.line(g,col,(x+j*3,y),(x+j*3+R.uniform(-3,3),y-R.uniform(5,12)),1)
    for _ in range(70): pygame.draw.rect(g,(80,74,58) if R.random()<.5 else (70,48,34),(R.uniform(0,WORLD_W),R.uniform(0,WORLD_H),R.uniform(8,16),R.uniform(3,7)))
    t1=pygame.transform.rotate(font(120).render("СЕКТОР 7",True,(34,38,28)),3); g.blit(t1,(WORLD_W*.28-t1.get_width()//2,WORLD_H*.3))
    t2=pygame.transform.rotate(font(64).render("КАРАНТИН",True,(52,22,22)),-3); g.blit(t2,(WORLD_W*.72-t2.get_width()//2,WORLD_H*.78))
    pygame.draw.circle(g,(52,22,22),(int(WORLD_W*.72),int(WORLD_H*.78)),150,8)
    for i in range(16):
        x,y=R.uniform(120,WORLD_W-120),R.uniform(120,WORLD_H-120)
        if math.hypot(x-WORLD_W/2,y-WORLD_H/2)<300: continue
        t=i%4; pygame.draw.ellipse(g,(8,10,6),(x-26,y-14,60,40))
        if t==0:
            pygame.draw.rect(g,(58,50,34),(x-22,y-22,44,44),border_radius=4); pygame.draw.rect(g,(36,31,20),(x-22,y-22,44,44),3,border_radius=4)
            pygame.draw.line(g,(36,31,20),(x-22,y-8),(x+22,y-8),3); pygame.draw.line(g,(36,31,20),(x-22,y+8),(x+22,y+8),3)
        elif t==1:
            pygame.draw.circle(g,(74,53,36),(int(x),int(y)),17); pygame.draw.circle(g,(42,30,18),(int(x),int(y)),17,3)
            pygame.draw.circle(g,(42,30,18),(int(x),int(y)),9,3); pygame.draw.circle(g,(60,110,30),(int(x+3),int(y-3)),4)
        elif t==2:
            pygame.draw.rect(g,(60,47,40),(x-46,y-22,92,44),border_radius=10); pygame.draw.rect(g,(36,29,24),(x-24,y-16,44,32),border_radius=6)
            for wx,wy in ((-30,-22),(30,-22),(-30,22),(30,22)): pygame.draw.circle(g,(24,20,16),(int(x+wx),int(y+wy)),8)
            pygame.draw.ellipse(g,(70,16,22),(x+4,y+2,32,16))
        else:
            pygame.draw.circle(g,(28,28,24),(int(x),int(y)),14); pygame.draw.circle(g,(16,20,8),(int(x),int(y)),7)
    for r in ((0,0,WORLD_W,WALL),(0,WORLD_H-WALL,WORLD_W,WALL),(0,0,WALL,WORLD_H),(WORLD_W-WALL,0,WALL,WORLD_H)): pygame.draw.rect(g,(26,32,21),r)
    for x in range(0,WORLD_W,90):
        pygame.draw.line(g,(12,16,10),(x,0),(x,WALL),3); pygame.draw.line(g,(12,16,10),(x,WORLD_H-WALL),(x,WORLD_H),3)
    for y in range(0,WORLD_H,90):
        pygame.draw.line(g,(12,16,10),(0,y),(WALL,y),3); pygame.draw.line(g,(12,16,10),(WORLD_W-WALL,y),(WORLD_W,y),3)
    for x in range(WALL-10,WORLD_W-WALL+10,44):
        pygame.draw.line(g,(120,86,24),(x,WALL-10),(x+22,WALL-10),8); pygame.draw.line(g,(120,86,24),(x,WORLD_H-WALL+10),(x+22,WORLD_H-WALL+10),8)
    for y in range(WALL-10,WORLD_H-WALL+10,44):
        pygame.draw.line(g,(120,86,24),(WALL-10,y),(WALL-10,y+22),8); pygame.draw.line(g,(120,86,24),(WORLD_W-WALL+10,y),(WORLD_W-WALL+10,y+22),8)
    return g
def build_fog():
    s=pygame.Surface((620,460),pygame.SRCALPHA)
    for i in range(24,0,-1):
        t=i/24; pygame.draw.ellipse(s,(168,205,150,int(34*(1-t)**1.4)),(int(310-310*t),int(230-230*t),int(620*t),int(460*t)))
    return s

# ---------------- сущности ----------------
class Zombie:
    __slots__=("type","x","y","r","hp","maxhp","spd","dmg","xp","score","ang","phase","flash","slow_t","kx","ky","atk","dead",
               "elite","seed","spit_t","charge","windup","charge_t","charge_dir","boss_t","exhaust","wx","wy","stun_t",
               "poison_t","poison_dps","ptick","freeze_t","chill","chill_t","nova_t","nova_tick","nova_dmg","nova_n",
               "contagious","inf_cd","hit_cd")
    def __init__(self,type_,x,y,elite,wn,diff):
        T=ZTYPES[type_]; hm=(1+(wn-1)*.13)*diff["hp"]*(2.2 if elite else 1)
        self.type=type_; self.x=x; self.y=y; self.r=T["r"]*(1.22 if elite else 1)
        self.hp=self.maxhp=T["hp"]*hm; self.spd=rand(*T["spd"])*(1+min(.3,(wn-1)*.02))*(.92 if elite else 1)
        self.dmg=T["dmg"]; self.xp=T["xp"]*(2 if elite else 1); self.score=T["score"]*(2 if elite else 1)
        self.ang=rand(0,TAU); self.phase=rand(0,TAU); self.flash=0; self.slow_t=0; self.kx=self.ky=0; self.atk=0
        self.dead=False; self.elite=elite; self.seed=rand(0,TAU); self.spit_t=rand(1.5,3); self.charge=0
        self.windup=0; self.charge_t=0; self.charge_dir=0; self.boss_t=rand(4,7); self.exhaust=0; self.wx=x; self.wy=y
        self.stun_t=0; self.poison_t=0; self.poison_dps=0; self.ptick=0; self.freeze_t=0; self.chill=0; self.chill_t=0
        self.nova_t=0; self.nova_tick=1.0; self.nova_dmg=0; self.nova_n=0
        self.contagious=False; self.inf_cd=rand(0,.5); self.hit_cd=0
class Ally:
    __slots__=("type","x","y","r","hp","maxhp","spd","dmg","ang","phase","atk_cd","seed","elite","flash","kx","ky")
    def __init__(self,z):
        self.type=z.type; self.x=z.x; self.y=z.y; self.r=z.r; self.elite=z.elite
        self.hp=self.maxhp=z.maxhp; self.spd=z.spd*1.15; self.dmg=z.dmg*1.3
        self.ang=z.ang; self.phase=z.phase; self.atk_cd=0; self.seed=z.seed; self.flash=0; self.kx=self.ky=0
class Orb:
    __slots__=("x","y","vx","vy","r","life","max","dmg0","hit","seed")
    def __init__(self,x,y,ang,dmg,speed):
        self.x=x; self.y=y; self.vx=math.cos(ang)*speed; self.vy=math.sin(ang)*speed
        self.r=9.; self.life=2.6; self.max=2.6; self.dmg0=dmg; self.hit=set(); self.seed=rand(0,TAU)
class Bullet:
    __slots__=("x","y","vx","vy","life","dmg","crit","pierce","bounce","hit","exploded","col","knock","kind")
    def __init__(self,x,y,vx,vy,dmg,crit,pierce,bounce,col,life=.9,knock=None,kind=""):
        self.x=x; self.y=y; self.vx=vx; self.vy=vy; self.life=life; self.dmg=dmg; self.crit=crit
        self.pierce=pierce; self.bounce=bounce; self.hit=set(); self.exploded=False; self.col=col; self.knock=knock; self.kind=kind
class Player:
    def __init__(self,cls):
        C=CLASSES[cls]; self.cls=cls; self.C=C
        self.x,self.y=WORLD_W/2,WORLD_H/2; self.vx=self.vy=0; self.r=C["r"]
        self.hp=self.maxhp=C["hp"]; self.aim=0; self.move_ang=0; self.walk=0
        self.recoil=0; self.flash_t=0; self.hurt_t=0; self.iframes=0; self.fire_cd=0
        self.dash_t=0; self.dash_cd=0; self.dash_dir=0; self.ghost_t=0; self.dash_ready=True
        self.ab_cd=0; self.ab_max=C["ab_cd"]; self.buff_t=0; self.swing_t=0; self.swing_ang=0; self.swing_dur=.22
        self.level=1; self.xp=0; self.xp_next=self.xp_need(1)
        self.stats=dict(damage=C["damage"],rate=C["rate"],bullets=C.get("bullets",1),pierce=0,crit=.05,crit_mult=2.2,
                        speed=C["speed"],magnet=90,knock=110,regen=(.5 if cls==3 else 0),lifesteal=0,
                        explosive=0,frost=0,ricochet=0,bullet_speed=640,dash_cd_max=2.6)
    @staticmethod
    def xp_need(l): return int(7+l*4+l**1.8)
def fmt(n): return str(round(n)) if n>=100 else str(round(n,1))
UPGRADES=[
 dict(id="damage",name="Разрывные патроны",icon="bullet",rar=0,max=8,desc="Урон всего оружия класса +22%.",
      detail=lambda s,p:f"{fmt(s['damage'])} → {fmt(s['damage']*1.22)} урона",apply=lambda s,p:s.update(damage=s["damage"]*1.22)),
 dict(id="rate",name="Спусковой крючок",icon="rate",rar=0,max=8,desc="Темп атаки любого оружия +18%.",
      detail=lambda s,p:f"{fmt(s['rate'])} → {fmt(min(12,s['rate']*1.18))} атк/с",apply=lambda s,p:s.update(rate=min(12,s["rate"]*1.18))),
 dict(id="speed",name="Адреналин",icon="speed",rar=0,max=5,desc="Скорость бега +12%.",
      detail=lambda s,p:f"{fmt(s['speed'])} → {fmt(s['speed']*1.12)}",apply=lambda s,p:s.update(speed=s["speed"]*1.12)),
 dict(id="magnet",name="Магнитный пояс",icon="magnet",rar=0,max=4,desc="Радиус сбора опыта +45%.",
      detail=lambda s,p:f"{fmt(s['magnet'])} → {fmt(s['magnet']*1.45)}",apply=lambda s,p:s.update(magnet=s["magnet"]*1.45)),
 dict(id="knock",name="Кинетический удар",icon="knock",rar=0,max=4,desc="Отбрасывание +35%.",
      detail=lambda s,p:f"{fmt(s['knock'])} → {fmt(s['knock']*1.35)}",apply=lambda s,p:s.update(knock=s["knock"]*1.35)),
 dict(id="maxhp",name="Бронежилет",icon="heart",rar=0,max=6,desc="+25 макс. ОЗ и лечение на 25.",
      detail=lambda s,p:f"{p.maxhp} → {p.maxhp+25} макс. ОЗ",apply=lambda s,p:(setattr(p,"maxhp",p.maxhp+25),setattr(p,"hp",min(p.maxhp+25,p.hp+25)))),
 dict(id="crit",name="Мёртвая хватка",icon="crit",rar=1,max=5,desc="+12% шанс крита (×2.2).",
      detail=lambda s,p:f"{round(s['crit']*100)}% → {round(min(.65,s['crit']+.12)*100)}%",apply=lambda s,p:s.update(crit=min(.65,s["crit"]+.12))),
 dict(id="pierce",name="Бронебойные",icon="pierce",rar=1,max=4,desc="Пули, дробь и осколки пробивают +1 зомби.",
      detail=lambda s,p:f"{s['pierce']} → {s['pierce']+1}",apply=lambda s,p:s.update(pierce=s["pierce"]+1)),
 dict(id="regen",name="Полевой хирург",icon="regen",rar=1,max=4,desc="Регенерация +0.8 ОЗ/с.",
      detail=lambda s,p:f"{fmt(s['regen'])} → {fmt(s['regen']+.8)} ОЗ/с",apply=lambda s,p:s.update(regen=s["regen"]+.8)),
 dict(id="frost",name="Криопатроны",icon="frost",rar=1,max=3,desc="Попадания замедляют зомби на 45%+.",
      detail=lambda s,p:f"замедление {45+8*s['frost']}%",apply=lambda s,p:s.update(frost=s["frost"]+1)),
 dict(id="dash",name="Штурмовой рывок",icon="dash",rar=1,max=2,desc="Перезарядка рывка −22%.",
      detail=lambda s,p:f"{fmt(s['dash_cd_max'])}с → {fmt(max(.9,s['dash_cd_max']*.78))}с",apply=lambda s,p:s.update(dash_cd_max=max(.9,s["dash_cd_max"]*.78))),
 dict(id="multi",name="Дополнительный ствол",icon="multi",rar=2,max=3,desc="+1 снаряд / +2 дроби / шире дуга молота.",
      detail=lambda s,p:f"{s['bullets']} → {s['bullets']+1}",apply=lambda s,p:s.update(bullets=s["bullets"]+1)),
 dict(id="explosive",name="Осколочные",icon="boom",rar=2,max=3,desc="Попадания снарядов детонируют по площади.",
      detail=lambda s,p:f"радиус {55+15*(s['explosive']+1)}",apply=lambda s,p:s.update(explosive=s["explosive"]+1)),
 dict(id="vamp",name="Вампиризм",icon="vamp",rar=2,max=3,desc="+1 ОЗ за каждое убийство.",
      detail=lambda s,p:f"{s['lifesteal']} → {s['lifesteal']+1} ОЗ/уб.",apply=lambda s,p:s.update(lifesteal=s["lifesteal"]+1)),
 dict(id="rico",name="Рикошет",icon="rico",rar=2,max=2,desc="Снаряд перескакивает на ближайшего зомби.",
      detail=lambda s,p:f"{s['ricochet']} → {s['ricochet']+1} отскок",apply=lambda s,p:s.update(ricochet=s["ricochet"]+1)),
]
FALLBACKS=[dict(id="fb_heal",special=True,name="Аптечка",icon="med",rar=0,desc="Восстанавливает 40 ОЗ.",
                detail=lambda s,p:"+40 ОЗ",apply=lambda s,p:setattr(p,"hp",min(p.maxhp,p.hp+40))),
           dict(id="fb_score",special=True,name="Заначка",icon="trophy",rar=0,desc="Тайник с ценностями.",
                detail=lambda s,p:"+400 очков",apply=lambda s,p:None)]

# ---------------- игра ----------------
class Game:
    def __init__(self,screen):
        self.screen=screen; self.W,self.H=screen.get_size()
        self.ground=build_ground(); self.decal=pygame.Surface((WORLD_W,WORLD_H),pygame.SRCALPHA); self.fog=build_fog()
        self.best,self.diff_idx,self.muted,self.cls_idx=load_save()
        self.state="menu"; self.player=Player(self.cls_idx)
        self.zombies=[]; self.bullets=[]; self.acid=[]; self.gems=[]; self.medkits=[]; self.particles=[]; self.floaters=[]; self.swings=[]
        self.allies=[]; self.orbs=[]; self.clouds=[]; self.pandemic_t=0
        self.stacks={u["id"]:0 for u in UPGRADES}
        self.cam_x,self.cam_y=WORLD_W/2,WORLD_H/2; self.trauma=self.shake_x=self.shake_y=0
        self.score=self.kills=0; self.time=self.game_t=self.real_t=0; self.chain=self.chain_t=0; self.gem_pitch=self.gem_pitch_t=0
        self.wave=dict(n=0,t=0,dur=1,inter=1.4,spawn_t=1,boss=None,flavor="")
        self.dying=False; self.death_t=0; self.resume_ramp=0; self.boss_slow=0; self.hurt_flash=0; self.hint_t=0; self.hb_t=0
        self.moan_t=rand(6,12); self.last_hit="walker"; self.ann=None; self.toast_msg=None; self.offers=[]; self.cards=[]; self.lu_t=0
        self.pulse_fx=0; self.freeze_fx=0; self.menu_buttons=[]; self.class_cards=[]; self.pause_buttons=[]; self.over_buttons=[]
        self.mouse=(self.W//2,self.H//2); self.hash={}; self.over_record=False
        self.rebuild_fx(); self.build_menu_buttons(); self.setup_menu(); self.apply_mute()
    def rebuild_fx(self):
        self.W,self.H=self.screen.get_size()
        self.dark=pygame.Surface((self.W,self.H),pygame.SRCALPHA)
        self.vig=pygame.Surface((self.W,self.H),pygame.SRCALPHA); self.hvig=pygame.Surface((self.W,self.H),pygame.SRCALPHA)
        self.frost=pygame.Surface((self.W,self.H),pygame.SRCALPHA); self.frost.fill((140,220,255,26))
        cx,cy=self.W/2,self.H/2
        for i in range(50):
            t=i/50; f=.55+t*.55; r=pygame.Rect(int(cx-cx*f*1.3),int(cy-cy*f*1.3),int(self.W*f*1.3),int(self.H*f*1.3))
            pygame.draw.ellipse(self.vig,(3,6,3,int(130*t*t)),r,12); pygame.draw.ellipse(self.hvig,(217,4,25,int(160*t*t)),r,12)
            pygame.draw.ellipse(self.frost,(190,240,255,int(120*t*t)),r,12)
        self.grain=pygame.Surface((self.W,self.H),pygame.SRCALPHA); R=random.Random(7)
        for _ in range(3200): self.grain.set_at((R.randint(0,self.W-1),R.randint(0,self.H-1)),(255,255,255,R.randint(6,16)) if R.random()<.5 else (0,0,0,R.randint(6,16)))
    def resize(self,w,h):
        self.screen=pygame.display.set_mode((max(960,w),max(600,h)),pygame.RESIZABLE)
        self.rebuild_fx(); self.build_menu_buttons()
        if self.state=="levelup": self.layout_cards()
    def sfx(self,n,v=1.):
        if AUDIO and not self.muted and n in SND: SND[n].set_volume(v); SND[n].play()
    def apply_mute(self):
        if not AUDIO: return
        if self.muted:
            pygame.mixer.stop()
            if CH_WIND: CH_WIND.pause()
            if CH_DRONE: CH_DRONE.pause()
        else:
            if CH_WIND: CH_WIND.unpause()
            if CH_DRONE: CH_DRONE.unpause()
    def toggle_mute(self): self.muted=not self.muted; self.apply_mute(); write_save(self.best,self.diff_idx,self.muted,self.cls_idx)
    def set_state(self,s): self.state=s; pygame.mouse.set_visible(s!="playing")
    def start_game(self):
        for a in (self.zombies,self.bullets,self.acid,self.gems,self.medkits,self.particles,self.floaters,self.swings,self.allies,self.orbs,self.clouds): a.clear()
        self.decal.fill((0,0,0,0)); self.player=Player(self.cls_idx); self.stacks={u["id"]:0 for u in UPGRADES}
        self.score=self.kills=0; self.time=self.game_t=0; self.chain=self.chain_t=0; self.gem_pitch=0; self.pandemic_t=0
        self.wave=dict(n=0,t=0,dur=1,inter=1.4,spawn_t=1,boss=None,flavor="")
        self.dying=False; self.death_t=0; self.resume_ramp=0; self.boss_slow=0; self.trauma=0; self.hurt_flash=0; self.hint_t=11; self.hb_t=0
        self.pulse_fx=0; self.freeze_fx=0; self.cam_x,self.cam_y=self.player.x,self.player.y; self.ann=None; self.set_state("playing")
        self.toast(f"{self.player.C['name']} · [E] {self.player.C['ab']}")
    def to_menu(self):
        for a in (self.zombies,self.bullets,self.acid,self.gems,self.medkits,self.particles,self.floaters,self.swings,self.allies,self.orbs,self.clouds): a.clear()
        self.decal.fill((0,0,0,0)); self.setup_menu(); self.build_menu_buttons(); self.set_state("menu")
    def setup_menu(self):
        self.cam_x,self.cam_y=WORLD_W/2,WORLD_H/2
        for t in ("walker","walker","runner","brute","spitter","walker","runner","walker","spitter","walker"):
            z=Zombie(t,rand(300,WORLD_W-300),rand(300,WORLD_H-300),False,1,DIFFS[1]); z.wx,z.wy=rand(300,WORLD_W-300),rand(300,WORLD_H-300); z.spd*=.45; self.zombies.append(z)
    def pause_game(self): self.set_state("paused"); self.build_pause_buttons()
    def resume_game(self):
        if self.state=="paused": self.set_state("playing"); self.resume_ramp=.2
    def show_over(self):
        self.set_state("over"); self.over_record=self.score>self.best
        if self.over_record: self.best=self.score
        write_save(self.best,self.diff_idx,self.muted,self.cls_idx); self.build_over_buttons(); self.sfx("over")
    def build_menu_buttons(self):
        W,H=self.W,self.H; comp=H<680; left=max(36,W//2-580); top=max(24,(H-700)//2)
        self.menu_top=top; self.menu_left=left; self.compact=comp
        fs=52 if comp else 64
        ty=top+(224 if comp else 268); th=104 if comp else 118; tw=86; gap=5
        self.class_cards=[dict(rect=pygame.Rect(left+i*(tw+gap),ty,tw,th),idx=i) for i in range(7)]
        self.detail_y=ty+th+6; dh=84 if comp else 92
        dy=self.detail_y+dh+10
        self.menu_buttons=[dict(rect=pygame.Rect(left+i*180,dy,168,50 if comp else 56),idx=i) for i in range(3)]
        self.start_rect=pygame.Rect(left,dy+(58 if comp else 66),340,48 if comp else 52); self.ctrl_y=self.start_rect.bottom+10
        self.title_fs=fs
    def build_pause_buttons(self):
        cx,y=self.W//2,self.H//2+150
        self.pause_buttons=[dict(rect=pygame.Rect(cx-260,y,180,50),label="▸ ПРОДОЛЖИТЬ",kind="primary",act="resume"),
                            dict(rect=pygame.Rect(cx-60,y,140,50),label="ЗАНОВО",kind="normal",act="restart"),
                            dict(rect=pygame.Rect(cx+100,y,140,50),label="В МЕНЮ",kind="ghost",act="menu")]
    def build_over_buttons(self):
        cx,y=self.W//2,self.H//2+168
        self.over_buttons=[dict(rect=pygame.Rect(cx-200,y,190,52),label="⟲ ЕЩЁ РАЗ",kind="danger",act="restart"),
                           dict(rect=pygame.Rect(cx+10,y,190,52),label="В МЕНЮ",kind="ghost",act="menu")]
    def draw_button(self,b,hov):
        r=b["rect"]; k=b.get("kind","normal")
        bg1,bg2,fg,bc={"primary":(TOXIC,TOXIC_D,(8,17,10),(166,255,107)),"danger":(BLOOD,BLOOD_D,BONE,(255,128,137)),
                       "ghost":(SURF,(17,24,14),BONE,LINE2)}.get(k,(SURF2,SURF,BONE,LINE2))
        rr=r.move(0,-2 if hov else 0)
        for i in range(rr.h): pygame.draw.line(self.screen,lc(bg1,bg2,i/rr.h),(rr.x,rr.y+i),(rr.right,rr.y+i))
        pygame.draw.rect(self.screen,TOXIC if hov and k not in("primary","danger") else bc,rr,2 if hov else 1)
        if hov: pygame.draw.rect(self.screen,lc(bc,BG,.4),rr.inflate(6,6),1)
        btext(self.screen,b["label"],22,fg,rr.center,"center",k in("primary","danger"))
    def spawn_pos(self):
        vr=math.hypot(self.W,self.H)/2+70; p=self.player
        for _ in range(8):
            a=rand(0,TAU); x=clamp(p.x+math.cos(a)*vr,WALL+30,WORLD_W-WALL-30); y=clamp(p.y+math.sin(a)*vr,WALL+30,WORLD_H-WALL-30)
            if math.hypot(x-p.x,y-p.y)>340: return x,y
        return (WORLD_W-WALL-60 if p.x<WORLD_W/2 else WALL+60, WORLD_H-WALL-60 if p.y<WORLD_H/2 else WALL+60)
    def spawn_zombie(self,t,elite=False):
        x,y=self.spawn_pos(); z=Zombie(t,x,y,elite,self.wave["n"],DIFFS[self.diff_idx]); self.zombies.append(z); return z
    def spawn_boss(self):
        z=self.spawn_zombie("boss"); z.hp=z.maxhp=(850+self.wave["n"]*140)*DIFFS[self.diff_idx]["hp"]; self.wave["boss"]=z
        self.sfx("roar"); self.trauma=min(1,self.trauma+.5)
    def spawn_gem(self,x,y,v):
        if len(self.gems)>240: self.player.xp+=self.gems.pop(0)[2]
        self.gems.append([x+rand(-10,10),y+rand(-10,10),v,rand(0,TAU),0,0,0])
    def add_p(self,p):
        if len(self.particles)>760: self.particles.pop(0)
        self.particles.append(p)
    def blood(self,x,y,a,n,spd=180):
        for _ in range(n):
            aa=a+rand(-.9,.9); s=rand(40,spd)
            self.add_p(dict(t="blood",x=x,y=y,vx=math.cos(aa)*s,vy=math.sin(aa)*s,life=rand(.35,.8),max=.8,size=rand(1.8,4.4),layer=0))
    def sparks(self,x,y,n,col=AMBER):
        for _ in range(n):
            a=rand(0,TAU); s=rand(90,320)
            self.add_p(dict(t="spark",x=x,y=y,vx=math.cos(a)*s,vy=math.sin(a)*s,life=rand(.1,.3),max=.3,col=col,layer=1))
    def link(self,x1,y1,x2,y2,col):
        self.add_p(dict(t="link",x=x1,y=y1,x2=x2,y2=y2,life=.3,max=.3,col=col,layer=1))
    def flakes(self,x,y,n,spread=40):
        for _ in range(n):
            a=rand(0,TAU); s=rand(10,70)
            self.add_p(dict(t="flake",x=x+rand(-spread,spread),y=y+rand(-spread,spread),vx=math.cos(a)*s,vy=math.sin(a)*s,
                            life=rand(.6,1.4),max=1.4,size=rand(1.5,3),layer=1))
    def motes(self,x,y,n,spread,col):
        for _ in range(n):
            self.add_p(dict(t="mote",x=x+rand(-spread,spread),y=y+rand(-spread,spread),vx=rand(-14,14),vy=-rand(8,26),
                            life=rand(.7,1.5),max=1.5,size=rand(1.5,3.4),col=col,layer=1))
    def smoke(self,x,y,n):
        for _ in range(n):
            a=rand(0,TAU); s=rand(10,60)
            self.add_p(dict(t="smoke",x=x,y=y,vx=math.cos(a)*s,vy=math.sin(a)*s,life=rand(.4,.9),max=.9,size=rand(6,14),layer=1))
    def ring(self,x,y,r1,col,w=4,life=.32): self.add_p(dict(t="ring",x=x,y=y,r0=6,r1=r1,life=life,max=life,col=col,w=w,layer=1))
    def sparkle(self,x,y,col):
        for _ in range(4):
            a=rand(0,TAU); s=rand(30,110)
            self.add_p(dict(t="spark",x=x,y=y,vx=math.cos(a)*s,vy=math.sin(a)*s-40,life=rand(.2,.4),max=.4,col=col,layer=1))
    def floater(self,x,y,t,c,s=14):
        if len(self.floaters)>60: self.floaters.pop(0)
        self.floaters.append(dict(x=x+rand(-6,6),y=y,txt=t,col=c,size=s,life=.85,max=.85))
    def stamp_blood(self,x,y,r,a=110):
        s=pygame.Surface((int(r*2)+2,int(r*2)+2),pygame.SRCALPHA); pygame.draw.circle(s,(96,13,19,a),(int(r)+1,int(r)+1),int(r)); self.decal.blit(s,(x-r-1,y-r-1))
    def stamp_frost(self,x,y,r):
        s=pygame.Surface((int(r*2)+2,int(r*2)+2),pygame.SRCALPHA); pygame.draw.circle(s,(150,225,255,60),(int(r)+1,int(r)+1),int(r)); self.decal.blit(s,(x-r-1,y-r-1))
    def stamp_corpse(self,z):
        r=z.r; pool=pygame.Surface((int(r*4),int(r*4)),pygame.SRCALPHA)
        for i in range(16,0,-1): pygame.draw.circle(pool,(96,13,19,int(140*(1-i/16))),(int(r*2),int(r*2)),int(r*1.9*i/16))
        self.decal.blit(pool,(z.x-r*2,z.y-r*2))
        for _ in range(6): self.stamp_blood(z.x+rand(-r*2,r*2),z.y+rand(-r*2,r*2),rand(2,5),90)
        b=pygame.Surface((int(r*3),int(r*2.4)),pygame.SRCALPHA); cx,cy=b.get_width()//2,b.get_height()//2
        pygame.draw.ellipse(b,(49,64,42,190),(cx-r,cy-r*.7,r*2,r*1.4)); pygame.draw.ellipse(b,(38,51,31,190),(cx+r*.1,cy-r*.36,r*.84,r*.72))
        pygame.draw.line(b,(38,51,31,190),(cx-r*.3,cy-r*.5),(cx-r*1.1,cy-r*.8),4); pygame.draw.line(b,(38,51,31,190),(cx-r*.3,cy+r*.5),(cx-r*1.1,cy+r*.8),4)
        b=pygame.transform.rotate(b,-math.degrees(z.ang)+rand(-25,25)); self.decal.blit(b,(z.x-b.get_width()//2,z.y-b.get_height()//2))
    def chain_mult(self):
        c=self.chain; return 3 if c>=35 else 2.5 if c>=22 else 2 if c>=12 else 1.5 if c>=5 else 1
    def poison(self,z,dps,dur,contagious):
        z.poison_t=max(z.poison_t,dur); z.poison_dps=max(z.poison_dps,dps)
        if contagious: z.contagious=True
        if z.ptick<=0: z.ptick=.55
    def freeze_zombie(self,z,dur,quiet=False):
        z.freeze_t=max(z.freeze_t,dur); z.chill=0; z.chill_t=0
        self.sparks(z.x,z.y,5,ICE_L); self.ring(z.x,z.y,z.r*2.3,ICE,2,.3); self.stamp_frost(z.x,z.y,z.r*1.2)
        if not quiet and gate("frz",.09): self.sfx("cryo",.4)
    def apply_nova(self,z,dur=10.0):
        self.freeze_zombie(z,dur,quiet=True)
        z.nova_t=dur; z.nova_tick=1.0; z.nova_dmg=1; z.nova_n=0
    def nova_hit(self,z,dmg):
        tier=int(math.log2(max(1,dmg)))
        self.damage_zombie(z,dmg,rand(0,TAU),knock=0,raw=True,fsize=min(32,13+tier*2))
        self.freeze_fx=max(self.freeze_fx,.2)
        if z.dead: return
        self.sparks(z.x,z.y,3+min(9,tier),ICE_L); self.ring(z.x,z.y,z.r*1.9,ICE,2,.25)
        if tier>=6: self.flakes(z.x,z.y,4,z.r); self.trauma=min(1,self.trauma+.1)
        if gate("nova",.05): self.sfx("shatter",min(1.,.25+dmg/300))
        if dmg>=128 and gate("nboom",.2): self.sfx("boom",.3)
    def fire(self):
        p,s,C=self.player,self.player.stats,self.player.C; w=C["weapon"]; base=p.aim
        if w=="hammer":
            arc=1.9+.15*(s["bullets"]-1); rng=92+6*(s["bullets"]-1)
            p.swing_t=p.swing_dur; p.swing_ang=base; p.vx+=math.cos(base)*120; p.vy+=math.sin(base)*120
            self.swings.append(dict(x=p.x,y=p.y,ang=base,t=.24,max=.24,arc=arc,rng=rng))
            for z in self.hash_query(p.x,p.y,rng+50):
                if z.dead: continue
                d=math.hypot(z.x-p.x,z.y-p.y)
                if d<rng+z.r and abs(angdiff(math.atan2(z.y-p.y,z.x-p.x),base))<arc/2:
                    crit=random.random()<s["crit"]
                    self.damage_zombie(z,s["damage"]*(s["crit_mult"] if crit else 1),math.atan2(z.y-p.y,z.x-p.x),crit,knock=300)
            self.trauma=min(1,self.trauma+.12); self.sfx("swing"); p.recoil=1; return
        if w=="shotgun":
            n=5+s["bullets"]
            for _ in range(n):
                a=base+rand(-.3,.3); crit=random.random()<s["crit"]; sp=rand(560,700)
                self.bullets.append(Bullet(p.x+math.cos(base)*24,p.y+math.sin(base)*24,math.cos(a)*sp,math.sin(a)*sp,
                                           s["damage"]*(s["crit_mult"] if crit else 1),crit,s["pierce"],s["ricochet"],
                                           AMBER if crit else (255,224,170),life=.42,knock=70))
            self.sparks(p.x+math.cos(base)*30,p.y+math.sin(base)*30,7,(255,212,121)); self.smoke(p.x+math.cos(base)*30,p.y+math.sin(base)*30,2)
            self.trauma=min(1,self.trauma+.14); self.sfx("shotgun"); p.recoil=1; p.flash_t=.08; return
        if w=="cryo":
            for i in range(s["bullets"]):
                a=base+(i-(s["bullets"]-1)/2)*.1+rand(-.02,.02); crit=random.random()<s["crit"]; sp=rand(580,660)
                self.bullets.append(Bullet(p.x+math.cos(base)*26,p.y+math.sin(base)*26,math.cos(a)*sp,math.sin(a)*sp,
                                           s["damage"]*(s["crit_mult"] if crit else 1),crit,s["pierce"],s["ricochet"],
                                           AMBER if crit else ICE_L,life=.85,knock=60,kind="cryo"))
            self.sparks(p.x+math.cos(base)*30,p.y+math.sin(base)*30,3,ICE_L); self.flakes(p.x+math.cos(base)*28,p.y+math.sin(base)*28,2,8)
            p.recoil=1; p.flash_t=.06; self.trauma=min(1,self.trauma+.04)
            if gate("cr",.04): self.sfx("cryo")
            return
        if w=="venom":
            n=s["bullets"]; perp=base+math.pi/2
            for i in range(n):
                off=(i-(n-1)/2)*7; a=base+(i-(n-1)/2)*.05+rand(-.015,.015)
                crit=random.random()<s["crit"]; sp=rand(600,660)
                bx=p.x+math.cos(base)*24+math.cos(perp)*off; by=p.y+math.sin(base)*24+math.sin(perp)*off
                self.bullets.append(Bullet(bx,by,math.cos(a)*sp,math.sin(a)*sp,
                                           s["damage"]*(s["crit_mult"] if crit else 1),crit,s["pierce"],s["ricochet"],
                                           AMBER if crit else VENOM,life=.85,knock=55,kind="venom"))
            self.sparks(p.x+math.cos(base)*30,p.y+math.sin(base)*30,4,VENOM); self.motes(p.x+math.cos(base)*28,p.y+math.sin(base)*28,2,7,VENOM)
            p.recoil=1; p.flash_t=.06; self.trauma=min(1,self.trauma+.05)
            if gate("vn",.04): self.sfx("venom")
            return
        if w=="orb":
            self.orbs.append(Orb(p.x+math.cos(base)*26,p.y+math.sin(base)*26,base,s["damage"],250))
            self.sparks(p.x+math.cos(base)*28,p.y+math.sin(base)*28,5,MAGE); self.ring(p.x+math.cos(base)*26,p.y+math.sin(base)*26,26,MAGE,3,.3)
            p.recoil=1; p.flash_t=.09; self.trauma=min(1,self.trauma+.08); self.sfx("orb")
            return
        n=s["bullets"]
        for i in range(n):
            a=base+(i-(n-1)/2)*(.09 if w=="dart" else .11)+rand(-.02,.02); crit=random.random()<s["crit"]
            col=TOXIC if w=="dart" else ((255,122,46) if s["explosive"] else (127,232,255) if s["frost"] else AMBER if crit else (255,233,176))
            self.bullets.append(Bullet(p.x+math.cos(base)*26,p.y+math.sin(base)*26,math.cos(a)*s["bullet_speed"],math.sin(a)*s["bullet_speed"],
                                       s["damage"]*(s["crit_mult"] if crit else 1),crit,s["pierce"],s["ricochet"],col,
                                       life=.8 if w=="dart" else .9,kind=w))
        self.sparks(p.x+math.cos(base)*32,p.y+math.sin(base)*32,3,(255,212,121) if w!="dart" else TOXIC)
        p.recoil=1; p.flash_t=.06; self.trauma=min(1,self.trauma+.05)
        if gate("sh",.03): self.sfx("shoot",.8 if w=="dart" else 1)
    def use_ability(self):
        p,s,C=self.player,self.player.stats,self.player.C
        if self.state!="playing" or self.dying or p.ab_cd>0: return
        cid=C["id"]
        if cid=="mage":
            if len(self.allies)>=5: self.toast("СОЮЗНИКОВ УЖЕ 5 — МАКСИМУМ"); self.sfx("tick"); return
            wx=self.cam_x+(self.mouse[0]-self.W/2); wy=self.cam_y+(self.mouse[1]-self.H/2)
            cand=sorted((z for z in self.zombies if not z.dead),key=lambda z:math.hypot(z.x-wx,z.y-wy))[:5-len(self.allies)]
            if not cand: self.toast("НЕТ ЦЕЛЕЙ ДЛЯ ПОДЧИНЕНИЯ"); self.sfx("tick"); return
            p.ab_cd=p.ab_max
            for z in cand:
                if self.wave["boss"] is z: self.wave["boss"]=None
                a=Ally(z); self.allies.append(a); self.zombies.remove(z)
                self.link(p.x,p.y,a.x,a.y,MAGE); self.ring(a.x,a.y,a.r*2.6,MAGE,4,.5)
                self.sparks(a.x,a.y,10,MAGE); self.motes(a.x,a.y,6,a.r,MAGE)
                self.floater(a.x,a.y-a.r-14,"СОЮЗНИК",MAGE,15)
            self.ring(p.x,p.y,150,MAGE,5,.5); self.trauma=min(1,self.trauma+.3); self.sfx("charm")
            self.floater(p.x,p.y-44,f"ПОДЧИНЕНО: {len(cand)}",MAGE,18)
            return
        p.ab_cd=p.ab_max
        if cid=="tank":
            R=230; self.ring(p.x,p.y,R,AMBER,7,.5); self.ring(p.x,p.y,R*.6,BONE,4,.4); self.smoke(p.x,p.y,10); self.trauma=1; self.sfx("slam")
            for _ in range(10):
                a=rand(0,TAU); self.stamp_blood(p.x+math.cos(a)*rand(40,R),p.y+math.sin(a)*rand(40,R),rand(3,7),70)
            n=0
            for z in self.hash_query(p.x,p.y,R+50):
                if z.dead: continue
                if math.hypot(z.x-p.x,z.y-p.y)<R+z.r:
                    res=.35 if z.type=="boss" else .7 if z.type=="brute" else 1
                    z.stun_t=max(z.stun_t,2.6*res); n+=1
                    self.damage_zombie(z,s["damage"]*.6,math.atan2(z.y-p.y,z.x-p.x),knock=320); self.sparks(z.x,z.y,4,AMBER)
            self.floater(p.x,p.y-40,f"ОГЛУШЕНО: {n}",AMBER,16)
        elif cid=="hunter":
            for k in range(20):
                a=k/20*TAU+rand(-.03,.03); crit=random.random()<s["crit"]
                self.bullets.append(Bullet(p.x+math.cos(a)*22,p.y+math.sin(a)*22,math.cos(a)*640,math.sin(a)*640,
                                           s["damage"]*1.2*(s["crit_mult"] if crit else 1),crit,s["pierce"],s["ricochet"],
                                           AMBER if crit else (255,224,170),life=.5,knock=90))
            self.ring(p.x,p.y,120,AMBER,5,.35); self.sparks(p.x,p.y,16,(255,212,121)); self.smoke(p.x,p.y,5)
            self.trauma=min(1,self.trauma+.5); self.sfx("shotgun"); self.sfx("boom",.5); p.flash_t=.1
        elif cid=="medic":
            R=max(380,min(self.W,self.H)//2); heal=35
            p.hp=min(p.maxhp,p.hp+heal); self.floater(p.x,p.y-30,f"+{heal}",TOXIC,18)
            self.pulse_fx=.7; self.ring(p.x,p.y,R,TOXIC,6,.7); self.ring(p.x,p.y,R*.7,CYAN,3,.55); self.sparkle(p.x,p.y,TOXIC); self.sfx("pulse")
            dps=6+s["damage"]*.6; n=0
            for z in self.hash_query(p.x,p.y,R+60):
                if z.dead: continue
                if math.hypot(z.x-p.x,z.y-p.y)<R+z.r:
                    self.poison(z,dps,6,False); n+=1; self.sparks(z.x,z.y,3,TOXIC)
            self.floater(p.x,p.y-52,f"ЯД: {n}",TOXIC,14)
        elif cid=="glacier":
            n=0; R=math.hypot(self.W,self.H)/2
            for z in self.zombies:
                if z.dead: continue
                sx,sy=self.w2s(z.x,z.y)
                if -z.r<=sx<=self.W+z.r and -z.r<=sy<=self.H+z.r: self.apply_nova(z,10.0); n+=1
            self.freeze_fx=.85; self.trauma=min(1,self.trauma+.55); self.sfx("freeze")
            self.ring(p.x,p.y,R,ICE_L,7,.8); self.ring(p.x,p.y,R*.66,ICE,4,.65); self.ring(p.x,p.y,R*.33,(230,250,255),3,.5)
            self.flakes(p.x,p.y,46,max(self.W,self.H)//2)
            for _ in range(14):
                a=rand(0,TAU); d=rand(60,R*.8); self.stamp_frost(p.x+math.cos(a)*d,p.y+math.sin(a)*d,rand(8,20))
            self.floater(p.x,p.y-42,f"ЗАМОРОЖЕНО: {n}",ICE_L,18); self.floater(p.x,p.y-64,"УРОН ×2 КАЖДУЮ СЕК",ICE,14)
        elif cid=="venom":
            wx=self.cam_x+(self.mouse[0]-self.W/2); wy=self.cam_y+(self.mouse[1]-self.H/2)
            d=min(430,math.hypot(wx-p.x,wy-p.y)); a=math.atan2(wy-p.y,wx-p.x)
            cx,cy=p.x+math.cos(a)*d,p.y+math.sin(a)*d
            self.clouds.append(dict(x=cx,y=cy,r=190,life=7.,max=7.,dps=12+s["damage"]*.5))
            self.pandemic_t=8.
            self.link(p.x,p.y,cx,cy,VENOM); self.ring(cx,cy,190,VENOM,6,.6); self.motes(cx,cy,26,150,VENOM)
            self.trauma=min(1,self.trauma+.25); self.sfx("venom"); self.sfx("pulse",.6)
            self.floater(cx,cy-40,"ПАНДЕМИЯ",VENOM,20)
        else:
            p.buff_t=3.5; self.ring(p.x,p.y,60,CYAN,4,.4); self.sfx("dash"); self.floater(p.x,p.y-30,"АДРЕНАЛИН",CYAN,15)
    def explode(self,x,y):
        s=self.player.stats; lvl=s["explosive"]; r=55+15*lvl; dmg=s["damage"]*(.35+.1*lvl)
        self.ring(x,y,r,(255,122,46),5); self.sparks(x,y,10,(255,154,62)); self.smoke(x,y,6); self.trauma=min(1,self.trauma+.22)
        if gate("bo",.07): self.sfx("boom")
        for z in self.hash_query(x,y,r+40):
            if not z.dead and math.hypot(z.x-x,z.y-y)<r+z.r:
                self.damage_zombie(z,dmg*(1-math.hypot(z.x-x,z.y-y)/(r+z.r)*.5),math.atan2(z.y-y,z.x-x),knock=120)
    def damage_zombie(self,z,dmg,ang,crit=False,knock=None,raw=False,fsize=0):
        frozen=z.freeze_t>0
        if frozen and not raw: dmg*=1.4
        z.hp-=dmg; z.flash=1
        res=.1 if z.type=="boss" else .35 if z.type=="brute" else 1
        kn=(self.player.stats["knock"] if knock is None else knock)*res*(.35 if frozen else 1)
        z.kx+=math.cos(ang)*kn; z.ky+=math.sin(ang)*kn
        if self.player.stats["frost"]>0 and not raw: z.slow_t=1+.4*(self.player.stats["frost"]-1)
        self.floater(z.x,z.y-z.r-6,str(round(dmg)),AMBER if crit else ICE_L if frozen else BONE,fsize or (18 if crit else 13))
        if not raw:
            if frozen: self.sparks(z.x,z.y,3,ICE_L)
            self.blood(z.x,z.y,ang,(8 if crit else 5) if not frozen else 3)
            if gate("ht",.04): self.sfx("hit")
        if z.hp<=0 and not z.dead: self.kill_zombie(z,ang)
    def kill_zombie(self,z,ang):
        z.dead=True; self.kills+=1; self.chain+=1; self.chain_t=2.2
        pts=round(z.score*self.chain_mult()*DIFFS[self.diff_idx]["score"]); self.score+=pts
        self.floater(z.x,z.y-z.r-20,f"+{pts}",AMBER,12)
        if z.freeze_t>0:
            self.sparks(z.x,z.y,14,ICE_L); self.flakes(z.x,z.y,8,z.r); self.ring(z.x,z.y,z.r*2.6,ICE,3,.35)
            self.blood(z.x,z.y,ang,6,200); self.sfx("shatter")
        else: self.blood(z.x,z.y,ang,16,260)
        if z.poison_t>0: self.motes(z.x,z.y,6,z.r,VENOM if z.contagious else TOXIC)
        self.stamp_corpse(z); self.smoke(z.x,z.y,2)
        if z.type=="boss":
            for _ in range(10): self.spawn_gem(z.x+rand(-40,40),z.y+rand(-40,40),4)
            self.medkits.append([z.x+50,z.y,rand(0,TAU)]); self.medkits.append([z.x-50,z.y,rand(0,TAU)])
            self.wave["boss"]=None; self.announce("КОЛОСС ПОВЕРЖЕН",f"+{pts} очков",False); self.boss_slow=.5; self.trauma=1
            self.ring(z.x,z.y,150,AMBER,7); self.sfx("roar")
        else:
            self.spawn_gem(z.x,z.y,z.xp)
            if random.random()<.03: self.medkits.append([z.x,z.y,rand(0,TAU)])
        ls=self.player.stats["lifesteal"]
        if ls:
            self.player.hp=min(self.player.maxhp,self.player.hp+ls)
            if gate("ls",.4): self.floater(self.player.x,self.player.y-24,f"+{ls}",TOXIC,11)
        if gate("de",.06): self.sfx("death")
    def player_hurt(self,dmg,ang,type_):
        p=self.player
        if self.dying or p.iframes>0 or p.dash_t>0: return
        p.hp-=dmg*DIFFS[self.diff_idx]["dmg"]; p.iframes=.7; p.hurt_t=.35; self.hurt_flash=.65; self.trauma=min(1,self.trauma+.45)
        p.vx+=math.cos(ang)*180; p.vy+=math.sin(ang)*180; self.blood(p.x,p.y,ang,8,200); self.last_hit=type_; self.sfx("hurt")
        if p.hp<=0: p.hp=0; self.die()
    def die(self):
        self.dying=True; self.death_t=1.15; self.trauma=1; p=self.player
        self.blood(p.x,p.y,rand(0,TAU),30,320); self.stamp_blood(p.x,p.y,46,160); self.ring(p.x,p.y,90,BLOOD,6)
    def try_dash(self):
        p=self.player
        if self.state!="playing" or self.dying or p.dash_cd>0: return
        mx,my=self.input_move(); p.dash_dir=math.atan2(my,mx) if (mx or my) else p.aim
        p.dash_t=.17; p.dash_cd=p.stats["dash_cd_max"]; p.iframes=max(p.iframes,.28); p.ghost_t=0; p.dash_ready=False
        self.sfx("dash"); self.ring(p.x,p.y,34,CYAN,3)
    def roll_upgrades(self):
        avail=[u for u in UPGRADES if self.stacks[u["id"]]<u["max"]]; offers=[]
        while len(offers)<3 and avail:
            tot=sum(RAR_W[u["rar"]] for u in avail); r=random.random()*tot; rar=0
            for i in range(3):
                r-=RAR_W[i]
                if r<=0: rar=i; break
            pool=[u for u in avail if u["rar"]==rar] or avail; u=random.choice(pool); offers.append(u); avail.remove(u)
        fi=0
        while len(offers)<3: offers.append(FALLBACKS[fi%2]); fi+=1
        return offers
    def open_levelup(self): self.offers=self.roll_upgrades(); self.lu_t=0; self.layout_cards(); self.set_state("levelup"); self.sfx("level")
    def layout_cards(self):
        cw,ch,gap=238,300,18; x0=(self.W-(cw*3+gap*2))//2; y0=self.H//2-ch//2+30
        self.cards=[dict(rect=pygame.Rect(x0+i*(cw+gap),y0,cw,ch),u=u,lift=0) for i,u in enumerate(self.offers)]
    def choose(self,u):
        if self.state!="levelup": return
        u["apply"](self.player.stats,self.player)
        if u["id"]=="fb_score": self.score+=400
        if not u.get("special"): self.stacks[u["id"]]+=1
        self.toast(u["name"].upper()+" — ПОЛУЧЕНО"); self.sfx("select"); self.set_state("playing"); self.resume_ramp=.35
        self.player.iframes=max(self.player.iframes,.6); self.sparkle(self.player.x,self.player.y,TOXIC); self.ring(self.player.x,self.player.y,50,TOXIC,3)
    def begin_wave(self,n):
        self.wave.update(n=n,t=0,dur=28+min(20,n*2),spawn_t=.5,flavor=random.choice(FLAVOR))
        if n%5==0: self.announce(f"ВОЛНА {n} — КОЛОСС","что-то огромное приближается",True); self.spawn_boss()
        else: self.announce(f"ВОЛНА {n}",self.wave["flavor"],False)
        self.sfx("alarm")
    def end_wave(self):
        bonus=round((80+40*self.wave["n"])*DIFFS[self.diff_idx]["score"]); self.score+=bonus
        self.player.hp=min(self.player.maxhp,self.player.hp+4); self.toast(f"ВОЛНА {self.wave['n']} ЗАЧИЩЕНА · +{bonus}"); self.sfx("select"); self.wave["inter"]=3.2
    def wave_type(self):
        n=self.wave["n"]; w=[("walker",100)]
        if n>=2: w.append(("runner",26+n*3))
        if n>=3: w.append(("brute",10+n*2))
        if n>=4: w.append(("spitter",12+n*2))
        r=random.random()*sum(x[1] for x in w)
        for t,wt in w:
            r-=wt
            if r<=0: return t
        return "walker"
    def update_wave(self,dt):
        d=DIFFS[self.diff_idx]; wv=self.wave
        if wv["inter"]>0:
            wv["inter"]-=dt
            if wv["inter"]<=0: self.begin_wave(wv["n"]+1)
            return
        wv["t"]+=dt; cap=min(110,round((26+wv["n"]*7)*d["spawn"])); ba=wv["boss"] is not None; wv["spawn_t"]-=dt
        if wv["spawn_t"]<=0 and len(self.zombies)<cap:
            batch=min(5,1+wv["n"]//3+(1 if self.diff_idx==2 else 0))
            if ba and wv["t"]>wv["dur"]: batch=1
            for _ in range(batch):
                if len(self.zombies)>=cap: break
                self.spawn_zombie(self.wave_type(),wv["n"]>=6 and random.random()<min(.18,.05+wv["n"]*.006))
            wv["spawn_t"]=clamp(1.6-wv["n"]*.09,.4,1.6)/d["spawn"]*(2.2 if ba and wv["t"]>wv["dur"] else 1)
        if wv["t"]>=wv["dur"] and not ba: self.end_wave()
    def hash_rebuild(self):
        self.hash.clear()
        for z in self.zombies:
            if not z.dead: self.hash.setdefault((int(z.x//76),int(z.y//76)),[]).append(z)
    def hash_query(self,x,y,r):
        out=[]; c=76
        for cx in range(int((x-r)//c),int((x+r)//c)+1):
            for cy in range(int((y-r)//c),int((y+r)//c)+1): out.extend(self.hash.get((cx,cy),()))
        return out
    def input_move(self):
        k=pygame.key.get_pressed(); x=y=0
        if k[pygame.K_w] or k[pygame.K_UP]: y-=1
        if k[pygame.K_s] or k[pygame.K_DOWN]: y+=1
        if k[pygame.K_a] or k[pygame.K_LEFT]: x-=1
        if k[pygame.K_d] or k[pygame.K_RIGHT]: x+=1
        m=math.hypot(x,y)
        if m>1: x/=m; y/=m
        return x,y
    def mute_rect(self): return pygame.Rect(self.W-56,14,42,42)
    def pause_rect(self): return pygame.Rect(self.W-106,14,42,42)
    def handle_event(self,e):
        if e.type==pygame.QUIT: write_save(self.best,self.diff_idx,self.muted,self.cls_idx); return False
        if e.type==pygame.VIDEORESIZE: self.resize(e.w,e.h)
        if e.type==getattr(pygame,"WINDOWFOCUSLOST",-1) and self.state=="playing" and not self.dying: self.pause_game()
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_m: self.toggle_mute()
            if self.state=="playing":
                if e.key in (pygame.K_SPACE,pygame.K_LSHIFT): self.try_dash()
                elif e.key in (pygame.K_e,pygame.K_q): self.use_ability()
                elif e.key in (pygame.K_p,pygame.K_ESCAPE) and not self.dying: self.pause_game()
            elif self.state=="paused":
                if e.key in (pygame.K_p,pygame.K_ESCAPE,pygame.K_RETURN): self.resume_game()
            elif self.state=="levelup":
                i={pygame.K_1:0,pygame.K_2:1,pygame.K_3:2,pygame.K_KP1:0,pygame.K_KP2:1,pygame.K_KP3:2}.get(e.key)
                if i is not None and i<len(self.offers): self.choose(self.offers[i])
            elif self.state=="over":
                if e.key in (pygame.K_r,pygame.K_RETURN): self.start_game()
            elif self.state=="menu":
                if e.key==pygame.K_RETURN: self.start_game()
                i={pygame.K_1:0,pygame.K_2:1,pygame.K_3:2,pygame.K_4:3,pygame.K_5:4,pygame.K_6:5,pygame.K_7:6}.get(e.key)
                if i is not None: self.cls_idx=i; write_save(self.best,self.diff_idx,self.muted,self.cls_idx); self.sfx("tick")
        if e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
            pos=e.pos
            if self.mute_rect().collidepoint(pos): self.toggle_mute(); return True
            if self.state=="playing" and self.pause_rect().collidepoint(pos) and not self.dying: self.pause_game(); return True
            if self.state=="menu":
                if self.start_rect.collidepoint(pos): self.sfx("select"); self.start_game()
                for b in self.class_cards:
                    if b["rect"].collidepoint(pos): self.cls_idx=b["idx"]; write_save(self.best,self.diff_idx,self.muted,self.cls_idx); self.sfx("tick")
                for b in self.menu_buttons:
                    if b["rect"].collidepoint(pos): self.diff_idx=b["idx"]; write_save(self.best,self.diff_idx,self.muted,self.cls_idx); self.sfx("tick")
            elif self.state=="levelup":
                for c in self.cards:
                    if c["rect"].collidepoint(pos): self.choose(c["u"]); break
            elif self.state=="paused":
                for b in self.pause_buttons:
                    if b["rect"].collidepoint(pos):
                        self.sfx("tick")
                        if b["act"]=="resume": self.resume_game()
                        elif b["act"]=="restart": self.start_game()
                        else: self.to_menu()
            elif self.state=="over":
                for b in self.over_buttons:
                    if b["rect"].collidepoint(pos):
                        self.sfx("tick")
                        if b["act"]=="restart": self.start_game()
                        else: self.to_menu()
        return True
    def announce(self,t,s,d): self.ann=dict(title=t,sub=s,danger=d,t=0,dur=2.9)
    def toast(self,m): self.toast_msg=dict(msg=m,t=0,dur=2.3)
    def update_playing(self,dt):
        self.time+=dt; self.game_t+=dt; self.update_wave(dt)
        p,s=self.player,self.player.stats; mx,my=self.input_move()
        spd_mul=1.5 if p.buff_t>0 else 1; rate_mul=1.8 if p.buff_t>0 else 1
        p.vx+=mx*2400*dt; p.vy+=my*2400*dt; p.vx-=p.vx*10*dt; p.vy-=p.vy*10*dt
        if p.dash_t>0:
            p.dash_t-=dt; p.vx=math.cos(p.dash_dir)*760; p.vy=math.sin(p.dash_dir)*760; p.ghost_t-=dt
            if p.ghost_t<=0:
                p.ghost_t=.03; self.add_p(dict(t="ghost",x=p.x,y=p.y,aim=p.aim,life=.28,max=.28,layer=1,cls=p.C["id"]))
        p.x=clamp(p.x+p.vx*dt*spd_mul,WALL+p.r,WORLD_W-WALL-p.r); p.y=clamp(p.y+p.vy*dt*spd_mul,WALL+p.r,WORLD_H-WALL-p.r)
        sp=math.hypot(p.vx,p.vy)
        if sp>20: p.move_ang=math.atan2(p.vy,p.vx)
        p.walk+=sp*dt*.055
        wx=self.cam_x+(self.mouse[0]-self.W/2); wy=self.cam_y+(self.mouse[1]-self.H/2); p.aim=math.atan2(wy-p.y,wx-p.x)
        over_btn=self.mute_rect().collidepoint(self.mouse) or self.pause_rect().collidepoint(self.mouse)
        firing=pygame.mouse.get_pressed()[0] and not self.dying and not over_btn
        p.fire_cd-=dt; shots=0
        while firing and p.fire_cd<=0 and shots<3: self.fire(); p.fire_cd+=1/(s["rate"]*rate_mul); shots+=1
        if p.fire_cd<0: p.fire_cd=0
        for a in ("iframes","hurt_t","flash_t","dash_cd","ab_cd","buff_t","swing_t"): setattr(p,a,max(0,getattr(p,a)-dt))
        p.recoil=max(0,p.recoil-dt*6); self.pandemic_t=max(0,self.pandemic_t-dt)
        if p.buff_t>0 and random.random()<.5: self.add_p(dict(t="spark",x=p.x+rand(-8,8),y=p.y+rand(-8,8),vx=-p.vx*.2,vy=-p.vy*.2,life=.25,max=.25,col=CYAN,layer=1))
        if p.C["id"]=="glacier" and random.random()<dt*6: self.flakes(p.x,p.y,1,16)
        if p.C["id"]=="venom" and random.random()<dt*4: self.motes(p.x,p.y,1,14,VENOM)
        if p.C["id"]=="mage" and random.random()<dt*4: self.motes(p.x,p.y,1,16,MAGE)
        if p.dash_cd==0 and not p.dash_ready: p.dash_ready=True; self.sfx("ric",.5)
        if s["regen"]: p.hp=min(p.maxhp,p.hp+s["regen"]*dt)
        for i in range(len(self.swings)-1,-1,-1):
            self.swings[i]["t"]-=dt
            if self.swings[i]["t"]<=0: self.swings.pop(i)
        # облака яда
        for i in range(len(self.clouds)-1,-1,-1):
            c=self.clouds[i]; c["life"]-=dt
            if c["life"]<=0: self.clouds.pop(i); continue
            if random.random()<dt*14: self.motes(c["x"],c["y"],1,c["r"]*.8,VENOM)
            for z in self.hash_query(c["x"],c["y"],c["r"]+40):
                if not z.dead and math.hypot(z.x-c["x"],z.y-c["y"])<c["r"]+z.r:
                    self.poison(z,c["dps"],2.6,True)
        # шары мага
        for i in range(len(self.orbs)-1,-1,-1):
            o=self.orbs[i]; o.life-=dt
            if o.life<=0:
                self.sparks(o.x,o.y,8,MAGE); self.ring(o.x,o.y,o.r*2,MAGE,3,.3); self.orbs.pop(i); continue
            prog=clamp((o.max-o.life)/2.2,0,1); o.r=9+25*prog
            slow=1-.45*prog; o.x+=o.vx*slow*dt; o.y+=o.vy*slow*dt
            if random.random()<dt*30: self.motes(o.x,o.y,1,o.r*.7,MAGE)
            if o.x<WALL or o.x>WORLD_W-WALL or o.y<WALL or o.y>WORLD_H-WALL:
                self.sparks(o.x,o.y,8,MAGE); self.orbs.pop(i); continue
            for z in self.hash_query(o.x,o.y,o.r+46):
                if z.dead or id(z) in o.hit: continue
                if math.hypot(z.x-o.x,z.y-o.y)<o.r+z.r:
                    o.hit.add(id(z)); dmg=o.dmg0*(o.r/9)
                    self.damage_zombie(z,dmg,math.atan2(z.y-o.y,z.x-o.x),knock=90+o.r*4)
                    self.sparks(z.x,z.y,5,MAGE); self.ring(o.x,o.y,o.r*1.5,MAGE,2,.22)
                    if gate("oh",.06): self.sfx("hit",.7)
        # снаряды
        for i in range(len(self.bullets)-1,-1,-1):
            b=self.bullets[i]; b.life-=dt
            if b.life<=0: self.bullets.pop(i); continue
            removed=False
            for _ in range(2):
                b.x+=b.vx*dt/2; b.y+=b.vy*dt/2
                if b.x<WALL or b.x>WORLD_W-WALL or b.y<WALL or b.y>WORLD_H-WALL:
                    bx,by=clamp(b.x,WALL,WORLD_W-WALL),clamp(b.y,WALL,WORLD_H-WALL); self.sparks(bx,by,3,(255,212,121))
                    if s["explosive"] and not b.exploded: b.exploded=True; self.explode(bx,by)
                    removed=True; break
                for z in self.hash_query(b.x,b.y,42):
                    if z.dead or id(z) in b.hit: continue
                    if math.hypot(b.x-z.x,b.y-z.y)<z.r+5:
                        b.hit.add(id(z)); a=math.atan2(b.vy,b.vx)
                        if s["explosive"] and not b.exploded: b.exploded=True; self.explode(b.x,b.y)
                        if b.kind=="dart": self.poison(z,3+s["damage"]*.25,2.5,False)
                        if b.kind=="venom":
                            self.poison(z,5+s["damage"]*.55,5.0,True); self.motes(z.x,z.y,3,z.r,VENOM)
                        if b.kind=="cryo" and z.freeze_t<=0:
                            z.slow_t=max(z.slow_t,1.4); z.chill_t=3; z.chill+=1
                            if z.chill>=4: self.freeze_zombie(z,1.6)
                        self.damage_zombie(z,b.dmg,a,crit=b.crit,knock=b.knock)
                        if b.pierce>0: b.pierce-=1
                        elif b.bounce>0:
                            tgt,bd=None,280
                            for zz in self.hash_query(b.x,b.y,280):
                                if zz.dead or id(zz) in b.hit: continue
                                d=math.hypot(zz.x-b.x,zz.y-b.y)
                                if d<bd: bd,tgt=d,zz
                            if tgt:
                                b.bounce-=1; na=math.atan2(tgt.y-b.y,tgt.x-b.x); sp2=math.hypot(b.vx,b.vy)
                                b.vx,b.vy=math.cos(na)*sp2,math.sin(na)*sp2; self.sparks(b.x,b.y,3,CYAN); self.sfx("ric")
                            else: removed=True
                        else: removed=True
                        break
                if removed: break
            if removed: self.bullets.pop(i)
        # кислота
        for i in range(len(self.acid)-1,-1,-1):
            a=self.acid[i]; a["life"]-=dt; a["x"]+=a["vx"]*dt; a["y"]+=a["vy"]*dt
            if random.random()<.35: self.add_p(dict(t="acid",x=a["x"],y=a["y"],vx=0,vy=0,life=.3,max=.3,size=rand(2,4),layer=0))
            dead=a["life"]<=0 or a["x"]<WALL or a["x"]>WORLD_W-WALL or a["y"]<WALL or a["y"]>WORLD_H-WALL
            if not dead and not self.dying and math.hypot(a["x"]-p.x,a["y"]-p.y)<p.r+7: self.player_hurt(12,math.atan2(a["vy"],a["vx"]),"spitter"); dead=True
            if not dead:
                for al in self.allies:
                    if math.hypot(a["x"]-al.x,a["y"]-al.y)<al.r+7:
                        al.hp-=10; al.flash=1; self.sparks(al.x,al.y,4,VIOLET); dead=True; break
            if dead:
                for _ in range(6): self.add_p(dict(t="acid",x=a["x"]+rand(-8,8),y=a["y"]+rand(-8,8),vx=rand(-40,40),vy=rand(-40,40),life=.4,max=.4,size=rand(2,5),layer=0))
                self.stamp_blood(a["x"],a["y"],rand(6,10),60); self.acid.pop(i)
        # зомби
        for i in range(len(self.zombies)-1,-1,-1):
            z=self.zombies[i]
            if z.dead: self.zombies.pop(i); continue
            z.flash=max(0,z.flash-dt*5); z.slow_t=max(0,z.slow_t-dt); z.atk=max(0,z.atk-dt*3); z.stun_t=max(0,z.stun_t-dt)
            z.freeze_t=max(0,z.freeze_t-dt); z.chill_t=max(0,z.chill_t-dt); z.hit_cd=max(0,z.hit_cd-dt)
            if z.chill_t<=0: z.chill=0
            if z.nova_t>0:
                z.nova_t=max(0,z.nova_t-dt); z.nova_tick-=dt
                while z.nova_tick<=0 and z.nova_n<10 and not z.dead:
                    self.nova_hit(z,z.nova_dmg); z.nova_dmg*=2; z.nova_n+=1; z.nova_tick+=1.0
                if z.dead: self.zombies.pop(i); continue
                if z.nova_t<=0 or z.nova_n>=10: z.nova_t=0; z.nova_dmg=0
            frozen=z.freeze_t>0
            if frozen and random.random()<dt*1.4: self.flakes(z.x,z.y-z.r*.4,1,z.r*.7)
            if z.poison_t>0:
                z.poison_t-=dt; z.hp-=z.poison_dps*dt; z.ptick-=dt
                if z.ptick<=0:
                    z.ptick=.55
                    self.motes(z.x,z.y,1,z.r*.8,VENOM if z.contagious else TOXIC)
                    if gate("psn",.6): self.floater(z.x,z.y-z.r-4,str(round(z.poison_dps*.55)),VENOM if z.contagious else TOXIC,11)
                # цепное заражение
                if z.contagious:
                    z.inf_cd-=dt
                    if z.inf_cd<=0:
                        z.inf_cd=.55; rad=78*(1.6 if self.pandemic_t>0 else 1)
                        for o in self.hash_query(z.x,z.y,rad+30):
                            if o is z or o.dead: continue
                            if math.hypot(o.x-z.x,o.y-z.y)<rad+o.r:
                                if o.poison_t<z.poison_t-.2 or o.poison_dps<z.poison_dps or not o.contagious:
                                    self.poison(o,z.poison_dps,z.poison_t,True); o.inf_cd=.55
                                    self.link(z.x,z.y,o.x,o.y,VENOM); self.motes(o.x,o.y,2,o.r,VENOM)
                if z.poison_t<=0: z.contagious=False; z.poison_dps=0
                if z.hp<=0: self.kill_zombie(z,rand(0,TAU)); self.zombies.pop(i); continue
            slow_f=max(.26,.55-.08*(s["frost"]-1)) if z.slow_t>0 else 1
            tx,ty,tref=p.x,p.y,None; bd=math.hypot(p.x-z.x,p.y-z.y)
            for al in self.allies:
                d2=math.hypot(al.x-z.x,al.y-z.y)
                if d2<bd: bd,tx,ty,tref=d2,al.x,al.y,al
            dx,dy=tx-z.x,ty-z.y; d=math.hypot(dx,dy) or 1; z.ang=math.atan2(dy,dx)
            mx,my=dx/d,dy/d; sp=z.spd*slow_f*(0 if (z.stun_t>0 or frozen) else 1)
            strafe=math.sin(self.game_t*1.7+z.seed)*.35; px,py=-my,mx; mx+=px*strafe; my+=py*strafe
            if frozen: mx=my=0
            elif z.stun_t<=0:
                if z.type=="spitter":
                    if d<260: mx,my=-dx/d,-dy/d
                    elif d<400:
                        sg=1 if math.sin(z.seed)>0 else -1; mx,my=px*sg,py*sg; sp*=.6
                    z.spit_t-=dt; z.charge=1-z.spit_t/.5 if 0<z.spit_t<=.5 else 0
                    if z.spit_t<=0 and d<560:
                        txx,tyy=(tx+p.vx*.25,ty+p.vy*.25) if tref is None else (tx,ty)
                        ta=math.atan2(tyy-z.y,txx-z.x)
                        self.acid.append(dict(x=z.x+math.cos(ta)*z.r,y=z.y+math.sin(ta)*z.r,vx=math.cos(ta)*270,vy=math.sin(ta)*270,life=2.4))
                        z.spit_t=rand(2.4,3.1); self.sfx("spit")
                if z.type=="boss":
                    if z.windup>0:
                        z.windup-=dt; sp=0
                        if z.windup<=0: z.charge_t=.75; z.charge_dir=math.atan2(ty-z.y,tx-z.x); self.sfx("roar")
                    elif z.charge_t>0:
                        z.charge_t-=dt; mx,my=math.cos(z.charge_dir),math.sin(z.charge_dir); sp=430
                        if random.random()<.4: self.smoke(z.x,z.y,1)
                        if z.charge_t<=0: z.exhaust=.8
                    elif z.exhaust>0: z.exhaust-=dt; sp*=.35
                    else:
                        z.boss_t-=dt
                        if z.boss_t<=0 and d<700: z.windup=.7; z.boss_t=rand(5,8); self.trauma=min(1,self.trauma+.2)
            sx=sy=0
            for o in self.hash_query(z.x,z.y,z.r+30):
                if o is z or o.dead: continue
                ddx,ddy=z.x-o.x,z.y-o.y; dd=math.hypot(ddx,ddy); mn=z.r+o.r-4
                if 0<dd<mn: f=(mn-dd)/mn; sx+=ddx/dd*f; sy+=ddy/dd*f
            if frozen: sx*=.25; sy*=.25
            z.kx-=z.kx*8*dt; z.ky-=z.ky*8*dt
            z.x=clamp(z.x+(mx*sp+z.kx+sx*90)*dt,WALL+z.r,WORLD_W-WALL-z.r); z.y=clamp(z.y+(my*sp+z.ky+sy*90)*dt,WALL+z.r,WORLD_H-WALL-z.r)
            if not frozen: z.phase+=dt*(sp*.09+2)
            if z.stun_t<=0 and not frozen and d<z.r+(tref.r if tref else p.r)-2:
                if tref is not None:
                    if z.hit_cd<=0:
                        z.hit_cd=.8; tref.hp-=z.dmg*.55; tref.flash=1; z.atk=1
                        self.sparks(tref.x,tref.y,4,MAGE); self.blood(tref.x,tref.y,math.atan2(tref.y-z.y,tref.x-z.x),3,140)
                        if gate("ah",.12): self.sfx("hit",.5)
                elif not self.dying:
                    self.player_hurt(z.dmg,math.atan2(p.y-z.y,p.x-z.x),z.type); z.atk=1
                z.kx-=dx/d*140; z.ky-=dy/d*140
        # союзники
        for i in range(len(self.allies)-1,-1,-1):
            al=self.allies[i]
            al.flash=max(0,al.flash-dt*5); al.atk_cd=max(0,al.atk_cd-dt)
            if al.hp<=0:
                self.sparks(al.x,al.y,14,MAGE); self.ring(al.x,al.y,al.r*2.4,MAGE,3,.4); self.motes(al.x,al.y,8,al.r,MAGE)
                self.floater(al.x,al.y-al.r-10,"СОЮЗНИК ПАЛ",MAGE,13); self.sfx("death",.6); self.allies.pop(i); continue
            tgt,bd=None,1e9
            for z in self.zombies:
                if z.dead: continue
                d2=math.hypot(z.x-al.x,z.y-al.y)
                if d2<bd: bd,tgt=d2,z
            if tgt is not None:
                tx,ty=tgt.x,tgt.y; al.ang=math.atan2(ty-al.y,tx-al.x)
                if bd<al.r+tgt.r+2:
                    if al.atk_cd<=0:
                        al.atk_cd=.6
                        self.damage_zombie(tgt,al.dmg,al.ang,knock=170)
                        self.sparks(tgt.x,tgt.y,5,MAGE); self.ring(al.x,al.y,al.r*1.6,MAGE,2,.2)
                    mvx=mvy=0
                else: mvx,mvy=math.cos(al.ang),math.sin(al.ang)
            else:
                d2=math.hypot(p.x-al.x,p.y-al.y); al.ang=math.atan2(p.y-al.y,p.x-al.x)
                mvx,mvy=(math.cos(al.ang),math.sin(al.ang)) if d2>80 else (0,0)
            sx=sy=0
            for o in self.hash_query(al.x,al.y,al.r+30):
                if o.dead: continue
                ddx,ddy=al.x-o.x,al.y-o.y; dd=math.hypot(ddx,ddy); mn=al.r+o.r-4
                if 0<dd<mn: f=(mn-dd)/mn; sx+=ddx/dd*f; sy+=ddy/dd*f
            for o in self.allies:
                if o is al: continue
                ddx,ddy=al.x-o.x,al.y-o.y; dd=math.hypot(ddx,ddy); mn=al.r+o.r
                if 0<dd<mn: f=(mn-dd)/mn; sx+=ddx/dd*f; sy+=ddy/dd*f
            al.kx-=al.kx*8*dt; al.ky-=al.ky*8*dt
            al.x=clamp(al.x+(mvx*al.spd+al.kx+sx*90)*dt,WALL+al.r,WORLD_W-WALL-al.r)
            al.y=clamp(al.y+(mvy*al.spd+al.ky+sy*90)*dt,WALL+al.r,WORLD_H-WALL-al.r)
            al.phase+=dt*(al.spd*.09+2)
            if random.random()<dt*2: self.motes(al.x,al.y-al.r*.5,1,al.r*.6,MAGE)
        # кристаллы опыта
        for i in range(len(self.gems)-1,-1,-1):
            g=self.gems[i]; g[6]+=dt; d=math.hypot(g[0]-p.x,g[1]-p.y) or 1
            if d<s["magnet"]:
                pull=lerp(700,240,d/s["magnet"]); g[4]=lerp(g[4],(p.x-g[0])/d*pull,dt*8); g[5]=lerp(g[5],(p.y-g[1])/d*pull,dt*8)
            else: g[4]*=1-dt*4; g[5]*=1-dt*4
            g[0]+=g[4]*dt; g[1]+=g[5]*dt
            if d<20:
                self.gems.pop(i); p.xp+=g[2]; self.gem_pitch=min(7,self.gem_pitch+1); self.gem_pitch_t=.8
                if AUDIO and not self.muted: GEM_SNDS[self.gem_pitch].play()
                self.sparkle(g[0],g[1],TOXIC); self.floater(g[0],g[1]-10,f"+{g[2]}",TOXIC,10)
        self.gem_pitch_t-=dt
        if self.gem_pitch_t<=0: self.gem_pitch=0
        for i in range(len(self.medkits)-1,-1,-1):
            m=self.medkits[i]; d=math.hypot(m[0]-p.x,m[1]-p.y)
            if d<s["magnet"]*.8: m[0]=lerp(m[0],p.x,dt*6); m[1]=lerp(m[1],p.y,dt*6)
            if d<24:
                self.medkits.pop(i); h=min(30,p.maxhp-p.hp); p.hp+=h
                self.floater(p.x,p.y-26,f"+{round(h)}",TOXIC,15); self.sparkle(m[0],m[1],(255,107,118)); self.toast(f"АПТЕЧКА · +{round(h)} ОЗ"); self.sfx("medkit")
        self.update_particles(dt); self.chain_t-=dt
        if self.chain_t<=0: self.chain=0
        self.hint_t-=dt; self.hb_t-=dt; self.pulse_fx=max(0,self.pulse_fx-dt); self.freeze_fx=max(0,self.freeze_fx-dt)
        if p.hp/p.maxhp<.3 and self.hb_t<=0 and not self.dying: self.hb_t=1.05; self.sfx("heart")
        self.moan_t-=dt
        if self.moan_t<=0:
            self.moan_t=rand(7,15)
            if AUDIO and not self.muted: random.choice(MOAN_SNDS).play()
        if not self.dying and p.xp>=p.xp_next:
            p.xp-=p.xp_next; p.level+=1; p.xp_next=Player.xp_need(p.level); p.hp=min(p.maxhp,p.hp+8); self.open_levelup()
    def update_particles(self,dt):
        for i in range(len(self.particles)-1,-1,-1):
            q=self.particles[i]; q["life"]-=dt
            if q["life"]<=0:
                if q["t"]=="blood": self.stamp_blood(q["x"],q["y"],q["size"]*.8,90)
                self.particles.pop(i); continue
            t=q["t"]
            if t in ("blood","spark","acid"):
                q["x"]+=q["vx"]*dt; q["y"]+=q["vy"]*dt; q["vx"]*=1-dt*5; q["vy"]*=1-dt*5
            elif t=="flake":
                q["x"]+=q["vx"]*dt; q["y"]+=q["vy"]*dt+14*dt; q["vx"]*=1-dt*1.6; q["vy"]*=1-dt*1.6
            elif t=="mote":
                q["x"]+=q["vx"]*dt; q["y"]+=q["vy"]*dt; q["vx"]*=1-dt*1.2; q["vy"]*=1-dt*.6
            elif t=="smoke": q["x"]+=q["vx"]*dt; q["y"]+=q["vy"]*dt; q["size"]+=dt*14
    def update_menu(self,dt):
        self.game_t+=dt
        for z in self.zombies:
            if math.hypot(z.wx-z.x,z.wy-z.y)<30: z.wx,z.wy=rand(300,WORLD_W-300),rand(300,WORLD_H-300)
            z.ang=math.atan2(z.wy-z.y,z.wx-z.x); z.x+=math.cos(z.ang)*z.spd*dt; z.y+=math.sin(z.ang)*z.spd*dt; z.phase+=dt*3
        self.cam_x=WORLD_W/2+math.sin(self.game_t*.07)*340; self.cam_y=WORLD_H/2+math.cos(self.game_t*.05)*220
        self.moan_t-=dt
        if self.moan_t<=0:
            self.moan_t=rand(6,12)
            if AUDIO and not self.muted: random.choice(MOAN_SNDS).play()
        self.update_particles(dt)
    def w2s(self,x,y): return x-self.cam_x+self.W/2+self.shake_x,y-self.cam_y+self.H/2+self.shake_y
    def render_world(self):
        sc=self.screen; ox=int(self.W/2-self.cam_x+self.shake_x); oy=int(self.H/2-self.cam_y+self.shake_y)
        sc.blit(self.ground,(ox,oy)); sc.blit(self.decal,(ox,oy))
        for c in self.clouds:
            x,y=self.w2s(c["x"],c["y"]); t=clamp(c["life"]/c["max"],0,1)
            CLOUD_SPR.set_alpha(int(150*min(1,t*2.2))); sc.blit(CLOUD_SPR,(x-190,y-190))
            pygame.draw.circle(sc,lc(BG,VENOM,.45),(int(x),int(y)),190,2)
        for q in self.particles:
            if q["layer"]!=0: continue
            t=q["life"]/q["max"]; x,y=self.w2s(q["x"],q["y"])
            pygame.draw.circle(sc,lc(BG,(143,16,28) if q["t"]=="blood" else TOXIC,t if q["t"]=="blood" else t*.5),(int(x),int(y)),max(1,int(q["size"]*t+(.6 if q["t"]=="blood" else 0))))
        for g in self.gems:
            bob=math.sin(self.game_t*3+g[3])*3; x,y=self.w2s(g[0],g[1]+bob)
            col=AMBER if g[2]>=5 else MAGENTA if g[2]>=4 else CYAN if g[2]>=3 else TOXIC
            pygame.draw.circle(sc,lc(BG,col,.25),(int(x),int(y)),10); pygame.draw.polygon(sc,col,[(x,y-6),(x+6,y),(x,y+6),(x-6,y)]); pygame.draw.rect(sc,(255,255,255),(x-1.5,y-1.5,3,3))
        for m in self.medkits:
            bob=math.sin(self.game_t*2.6+m[2])*2.5; x,y=self.w2s(m[0],m[1]+bob)
            pygame.draw.circle(sc,lc(BG,BLOOD,.2),(int(x),int(y)),14); pygame.draw.rect(sc,BONE,(x-9,y-7,18,14),border_radius=3)
            pygame.draw.rect(sc,BLOOD,(x-2,y-5,4,10)); pygame.draw.rect(sc,BLOOD,(x-5,y-2,10,4))
        for sw in self.swings:
            t=1-sw["t"]/sw["max"]; x,y=self.w2s(sw["x"],sw["y"]); a0=sw["ang"]-sw["arc"]/2; a1=a0+sw["arc"]*t
            pts=[(x,y)]+[(x+math.cos(a0+(a1-a0)*k/10)*sw["rng"],y+math.sin(a0+(a1-a0)*k/10)*sw["rng"]) for k in range(11)]
            pygame.draw.polygon(sc,lc(BG,AMBER,.35*(1-t)),pts)
            pygame.draw.line(sc,lc(BG,BONE,.8*(1-t)),(x,y),(x+math.cos(a1)*sw["rng"],y+math.sin(a1)*sw["rng"]),3)
        ents=sorted([("z",z) for z in self.zombies if not z.dead]+[("a",a) for a in self.allies],key=lambda e:e[1].y)
        p=self.player; show=self.state!="menu" and not self.dying; drawn=False
        for kind,e in ents:
            if show and not drawn and e.y>p.y: self.draw_player(); drawn=True
            if kind=="z": self.draw_zombie(e)
            else: self.draw_ally(e)
        if show and not drawn: self.draw_player()
        for a in self.acid:
            x,y=self.w2s(a["x"],a["y"]); pygame.draw.circle(sc,lc(BG,VIOLET,.4),(int(x),int(y)),11)
            pygame.draw.circle(sc,VIOLET,(int(x),int(y)),6); pygame.draw.circle(sc,TOXIC,(int(x-1),int(y-1)),2)
        for b in self.bullets:
            x,y=self.w2s(b.x,b.y); pygame.draw.line(sc,b.col,(x-b.vx*.022,y-b.vy*.022),(x,y),4 if b.crit else 3)
            pygame.draw.circle(sc,(255,255,255),(int(x),int(y)),3 if b.crit else 2)
        for o in self.orbs:
            x,y=self.w2s(o.x,o.y); r=o.r
            pygame.draw.circle(sc,lc(BG,MAGE,.3),(int(x),int(y)),int(r*1.7))
            pygame.draw.circle(sc,lc(BG,MAGE,.65),(int(x),int(y)),int(r*1.2))
            pygame.draw.circle(sc,MAGE,(int(x),int(y)),int(r))
            pygame.draw.circle(sc,(235,215,255),(int(x-r*.25),int(y-r*.25)),max(2,int(r*.4)))
            for k in range(5):
                a=self.real_t*2.2+o.seed+k*TAU/5
                pygame.draw.circle(sc,(230,200,255),(int(x+math.cos(a)*r*1.45),int(y+math.sin(a)*r*1.45)),2)
        if p.flash_t>0 and self.state!="menu" and not self.dying and p.C["weapon"] not in ("hammer","orb"):
            a=p.aim; mx,my=self.w2s(p.x+math.cos(a)*34,p.y+math.sin(a)*34); ca,sa=math.cos(a),math.sin(a)
            col=ICE_L if p.C["weapon"]=="cryo" else VENOM if p.C["weapon"]=="venom" else (255,214,120)
            pygame.draw.polygon(sc,col,[(mx-sa*5,my+ca*5),(mx+ca*16,my+sa*16),(mx+sa*5,my-ca*5),(mx+ca*4,my+sa*4)])
            pygame.draw.circle(sc,(255,255,255),(int(mx+ca*2),int(my+sa*2)),3)
        for q in self.particles:
            if q["layer"]!=1: continue
            t=q["life"]/q["max"]; x,y=self.w2s(q["x"],q["y"]); tt=q["t"]
            if tt=="spark": pygame.draw.line(sc,lc(BG,q["col"],t),(x,y),(x-q["vx"]*.03,y-q["vy"]*.03),2)
            elif tt=="link":
                x2,y2=self.w2s(q["x2"],q["y2"]); pygame.draw.line(sc,lc(BG,q["col"],t*.9),(x,y),(x2,y2),2)
            elif tt=="mote":
                pygame.draw.circle(sc,lc(BG,q["col"],min(1,t*1.5)),(int(x),int(y)),max(1,int(q["size"])))
            elif tt=="flake":
                c=lc(BG,ICE_L,min(1,t*1.6)); r=max(1,int(q["size"]))
                pygame.draw.circle(sc,c,(int(x),int(y)),r)
                if r>1:
                    pygame.draw.line(sc,c,(x-r-1,y),(x+r+1,y),1); pygame.draw.line(sc,c,(x,y-r-1),(x,y+r+1),1)
            elif tt=="smoke":
                sz=min(SMOKE,key=lambda k:abs(k-q["size"])); s=SMOKE[sz].copy(); s.set_alpha(int(70*t)); sc.blit(s,(x-sz,y-sz))
            elif tt=="ring": pygame.draw.circle(sc,lc(BG,q["col"],t),(int(x),int(y)),max(1,int(lerp(q["r1"],q["r0"],t))),max(1,int(q["w"]*t+1)))
            elif tt=="ghost":
                idx=int((math.degrees(q["aim"])%360)//10)%ANGLES; s=PGHOST[q.get("cls","assault")][idx].copy(); s.set_alpha(int(110*t)); sc.blit(s,(x-s.get_width()//2,y-s.get_height()//2))
        for f in self.floaters:
            t=f["life"]/f["max"]; x,y=self.w2s(f["x"],f["y"]); btext(sc,f["txt"],f["size"],f["col"],(int(x),int(y)),"center",True,int(255*min(1,t*2)))
        self.render_light()
        for i in range(6):
            fx=(i*467+self.real_t*(12+i*4))%(WORLD_W+600)-300; fy=(i*331+math.sin(self.real_t*.1+i)*160)%(WORLD_H+400)-200
            x,y=self.w2s(fx-310,fy-230); self.fog.set_alpha(60+int(30*math.sin(self.real_t*.3+i*2))); sc.blit(self.fog,(x,y))
        sc.blit(self.vig,(0,0))
        if self.freeze_fx>0: self.frost.set_alpha(int(210*clamp(self.freeze_fx/.85,0,1))); sc.blit(self.frost,(0,0))
        if self.hurt_flash>0: self.hvig.set_alpha(int(self.hurt_flash*255)); sc.blit(self.hvig,(0,0))
        if self.state=="playing" and not self.dying and self.player.hp/self.player.maxhp<.3:
            self.hvig.set_alpha(int(90+70*math.sin(self.real_t*5))); sc.blit(self.hvig,(0,0))
        sc.blit(self.grain,(int(self.real_t*37)%5-2,int(self.real_t*53)%5-2))
    def draw_player(self):
        p=self.player; x,y=self.w2s(p.x,p.y); cid=p.C["id"]
        pygame.draw.ellipse(self.screen,(6,8,5),(x-15,y-3,30,16))
        step=math.sin(p.walk)*5; ma=p.move_ang; ca,sa=math.cos(ma),math.sin(ma)
        for sg,st in ((-1,step),(1,-step)):
            bx,by=x+ca*st-sa*6*sg,y+sa*st+ca*6*sg; pygame.draw.ellipse(self.screen,(38,43,32),(bx-5,by-3.4,10,7))
        idx=int((math.degrees(p.aim)%360)//10)%ANGLES; spr=PSPR[cid][idx]
        if p.hurt_t>.1: spr=flash(spr)
        if p.iframes>0 and p.dash_t<=0: spr=spr.copy(); spr.set_alpha(140+int(115*math.sin(self.real_t*30)))
        kx,ky=-math.cos(p.aim)*p.recoil*3,-math.sin(p.aim)*p.recoil*3
        self.screen.blit(spr,(x-spr.get_width()//2+kx,y-spr.get_height()//2+ky))
        if cid=="tank":
            a=p.swing_ang-1.05+2.1*(1-p.swing_t/p.swing_dur) if p.swing_t>0 else p.aim+.55
            hx,hy=x+math.cos(a)*34,y+math.sin(a)*34
            pygame.draw.line(self.screen,(70,52,32),(x+math.cos(a)*10,y+math.sin(a)*10),(hx,hy),5)
            pa=a+math.pi/2; px,py=math.cos(pa)*9,math.sin(pa)*9
            pygame.draw.polygon(self.screen,(130,136,120),[(hx+px,hy+py),(hx-px,hy-py),(hx-px+math.cos(a)*12,hy-py+math.sin(a)*12),(hx+px+math.cos(a)*12,hy+py+math.sin(a)*12)])
            pygame.draw.polygon(self.screen,(90,96,82),[(hx+px,hy+py),(hx-px,hy-py),(hx-px+math.cos(a)*4,hy-py+math.sin(a)*4),(hx+px+math.cos(a)*4,hy+py+math.sin(a)*4)])
        if cid in ("glacier","venom","mage"):
            col={"glacier":ICE,"venom":VENOM,"mage":MAGE}[cid]
            a=p.aim; ox,oy=x+math.cos(a)*30,y+math.sin(a)*30
            pygame.draw.circle(self.screen,lc(BG,col,.5+.2*math.sin(self.real_t*6)),(int(ox),int(oy)),5)
    def draw_ally(self,al):
        x,y=self.w2s(al.x,al.y)
        if x<-140 or x>self.W+140 or y<-140 or y>self.H+140: return
        sc=self.screen
        pygame.draw.ellipse(sc,(6,8,5),(x-al.r*.95,y+al.r*.35-al.r*.5,al.r*1.9,al.r))
        pygame.draw.circle(sc,lc(BG,MAGE,.55+.2*math.sin(self.real_t*3+al.seed)),(int(x),int(y)),int(al.r+6),2)
        idx=int((math.degrees(al.ang)%360)//10)%ANGLES; fr=int(al.phase)%FRAMES
        spr=tint(ZSPR[al.type][al.elite][fr][idx],(255,150,255))
        if al.flash>.4: spr=flash(spr)
        sc.blit(spr,(x-spr.get_width()//2,y-spr.get_height()//2))
        ry=y-al.r-13+math.sin(self.real_t*3+al.seed)*2
        pygame.draw.polygon(sc,MAGE,[(x,ry-5),(x+5,ry+3),(x-5,ry+3)])
        w=al.r*2; pygame.draw.rect(sc,(8,11,6),(x-w/2,y-al.r-9,w,4))
        pygame.draw.rect(sc,MAGE,(x-w/2,y-al.r-9,w*clamp(al.hp/al.maxhp,0,1),4))
    def draw_zombie(self,z):
        x,y=self.w2s(z.x,z.y)
        if x<-140 or x>self.W+140 or y<-140 or y>self.H+140: return
        sc=self.screen; pygame.draw.ellipse(sc,(6,8,5),(x-z.r*.95,y+z.r*.35-z.r*.5,z.r*1.9,z.r))
        if z.elite: pygame.draw.circle(sc,AMBER,(int(x),int(y)),int(z.r+5),2)
        if z.type=="boss":
            pygame.draw.circle(sc,lc(BG,BLOOD,.4+.2*math.sin(self.game_t*4)),(int(x),int(y)),int(z.r+9),3)
            if z.windup>0: pygame.draw.circle(sc,lc(BG,BLOOD,.5),(int(x),int(y)),int(z.r*1.15),4)
        idx=int((math.degrees(z.ang)%360)//10)%ANGLES; fr=int(z.phase)%FRAMES; spr=ZSPR[z.type][z.elite][fr][idx]
        frozen=z.freeze_t>0
        if z.flash>.4: spr=flash(spr)
        elif frozen: spr=tint(spr,(165,220,255))
        elif z.poison_t>0: spr=tint(spr,(160,255,130) if z.contagious else (150,255,140))
        sc.blit(spr,(x-spr.get_width()//2,y-spr.get_height()//2))
        if frozen:
            sh=ice_shell(z.r); sc.blit(sh,(x-sh.get_width()//2,y-sh.get_height()//2))
            for k in range(min(6,z.nova_n)):
                a=z.seed+k*1.1
                pygame.draw.line(sc,(235,250,255),(x+math.cos(a)*z.r*.2,y+math.sin(a)*z.r*.2),
                                 (x+math.cos(a+.5)*z.r*1.15,y+math.sin(a+.5)*z.r*1.15),1)
            if z.nova_t>0 and z.nova_dmg>=4: btext(sc,str(int(z.nova_dmg)),14,ICE_L,(x,y-z.r-20),"center")
            if z.freeze_t<2 and int(self.real_t*8)%2==0: pygame.draw.circle(sc,ICE_L,(int(x),int(y)),int(z.r+6),1)
        elif z.chill>0:
            pygame.draw.circle(sc,lc(BG,ICE,.6),(int(x),int(y)),int(z.r+3),1)
            for k in range(z.chill):
                a=self.real_t*1.5+k*TAU/4; pygame.draw.circle(sc,ICE_L,(int(x+math.cos(a)*(z.r+5)),int(y+math.sin(a)*(z.r+5))),2)
        if z.slow_t>0 and not frozen: pygame.draw.circle(sc,(127,232,255),(int(x),int(y)),int(z.r+2),2)
        if z.stun_t>0 and not frozen:
            for k in range(3):
                a=self.real_t*4+k*2.09; sx,sy=x+math.cos(a)*13,y-z.r-9+math.sin(a)*4
                pygame.draw.circle(sc,AMBER,(int(sx),int(sy)),2)
                pygame.draw.line(sc,BONE,(sx-3,sy),(sx+3,sy),1); pygame.draw.line(sc,BONE,(sx,sy-3),(sx,sy+3),1)
        if z.poison_t>0 and not frozen:
            pygame.draw.circle(sc,VENOM if z.contagious else TOXIC,(int(x),int(y)),int(z.r+4),1)
        if z.type=="spitter" and z.charge>0 and not frozen: pygame.draw.circle(sc,VIOLET,(int(x+math.cos(z.ang)*z.r*.8),int(y+math.sin(z.ang)*z.r*.8)),int(4+z.charge*5))
        if z.hp<z.maxhp and z.type!="boss":
            w=z.r*2; pygame.draw.rect(sc,(8,11,6),(x-w/2,y-z.r-11,w,4))
            pygame.draw.rect(sc,ICE if frozen else AMBER if z.elite else BLOOD,(x-w/2,y-z.r-11,w*clamp(z.hp/z.maxhp,0,1),4))
    def render_light(self):
        self.dark.fill((4,8,5,190 if self.state=="menu" else 205)); sub=pygame.BLEND_RGBA_SUB
        if self.state=="menu":
            self.dark.blit(make_light(520,.8),(self.W//2-520,self.H//2-520),special_flags=sub)
        else:
            p=self.player; x,y=self.w2s(p.x,p.y)
            self.dark.blit(make_light(260,.95 if math.sin(self.real_t*13)>-.6 else .85),(x-260,y-260),special_flags=sub)
            a=p.aim
            for rad,st,d in ((110,.9,60),(130,.8,130),(150,.65,200),(165,.5,270),(180,.4,340),(190,.3,410),(200,.2,480)):
                self.dark.blit(make_light(rad,st),(x+math.cos(a)*d-rad,y+math.sin(a)*d-rad),special_flags=sub)
            if p.flash_t>0:
                st=1. if p.flash_t>.04 else .6 if p.flash_t>.02 else .3
                self.dark.blit(make_light(180,st),(x+math.cos(a)*34-180,y+math.sin(a)*34-180),special_flags=sub)
            if self.pulse_fx>0: self.dark.blit(make_light(420,.55 if self.pulse_fx>.35 else .3),(x-420,y-420),special_flags=sub)
            if self.freeze_fx>0: self.dark.blit(make_light(520,.5),(x-520,y-520),special_flags=sub)
            for o in self.orbs:
                ox,oy=self.w2s(o.x,o.y); self.dark.blit(make_light(90,.5),(ox-90,oy-90),special_flags=sub)
            for c in self.clouds:
                cx,cy=self.w2s(c["x"],c["y"]); self.dark.blit(make_light(200,.45),(cx-200,cy-200),special_flags=sub)
            for al in self.allies:
                ax,ay=self.w2s(al.x,al.y); self.dark.blit(make_light(90,.5),(ax-90,ay-90),special_flags=sub)
            for g in self.gems[:40]:
                gx,gy=self.w2s(g[0],g[1])
                if -40<gx<self.W+40 and -40<gy<self.H+40: self.dark.blit(make_light(30,.5),(gx-30,gy-30),special_flags=sub)
            for ac in self.acid:
                ax,ay=self.w2s(ac["x"],ac["y"]); self.dark.blit(make_light(40,.6),(ax-40,ay-40),special_flags=sub)
            for m in self.medkits:
                mx,my=self.w2s(m[0],m[1]); self.dark.blit(make_light(34,.55),(mx-34,my-34),special_flags=sub)
            if self.wave["boss"]:
                bx,by=self.w2s(self.wave["boss"].x,self.wave["boss"].y); self.dark.blit(make_light(120,.5),(bx-120,by-120),special_flags=sub)
        self.screen.blit(self.dark,(0,0))
    def render_hud(self):
        sc,W,H,p=self.screen,self.W,self.H,self.player; C=p.C
        r=pygame.Rect(14,14,264,84); panel(sc,r); icon(sc,"heart",32,36,16,BLOOD)
        bar(sc,(48,28,216,16),p.hp/p.maxhp,BLOOD_D,BLOOD,24); btext(sc,f"{math.ceil(p.hp)} / {p.maxhp}",15,BONE,(156,36),"center",False)
        btext(sc,f"УР. {p.level}",16,TOXIC,(24,58),"midleft"); bar(sc,(78,54,186,9),p.xp/p.xp_next,TOXIC_D,TOXIC)
        icon(sc,C["icon"],30,76,14,C["col"]); btext(sc,C["name"],14,C["col"],(44,76),"midleft",False)
        if self.allies:
            btext(sc,f"СОЮЗНИКИ {len(self.allies)}/5",14,MAGE,(14,108),"topleft",False)
            for i,al in enumerate(self.allies):
                ar=pygame.Rect(14+i*44,126,40,30); pygame.draw.rect(sc,(16,12,22),ar); pygame.draw.rect(sc,MAGE,ar,1)
                btext(sc,{"walker":"Х","runner":"Б","brute":"Г","spitter":"П","boss":"К"}[al.type],16,MAGE,(ar.centerx,ar.y+9),"center",False)
                bar(sc,(ar.x+4,ar.y+21,32,4),al.hp/al.maxhp,(90,40,140),MAGE)
        if self.pandemic_t>0:
            btext(sc,f"ПАНДЕМИЯ ×1.6 · {self.pandemic_t:.1f}с",14,VENOM,(14,self.H-140),"topleft",False)
        wv=self.wave; cx=W//2
        btext(sc,f"ВОЛНА {max(1,wv['n'])}",30,BONE,(cx,20),"midtop")
        sub=f"затишье · орда через {math.ceil(wv['inter'])}с" if wv["inter"]>0 and wv["n"]>0 else ("уничтожьте колосса" if wv["boss"] else (wv["flavor"] or "периметр под наблюдением"))
        btext(sc,sub,15,MUTED,(cx,50),"midtop",False); bar(sc,(cx-110,68,220,4),wv["t"]/wv["dur"],AMBER,BLOOD)
        ny=84
        if wv["boss"]:
            btext(sc,"⚠ КОЛОСС ⚠",16,BLOOD,(cx,84),"midtop"); bar(sc,(cx-160,104,320,12),wv["boss"].hp/wv["boss"].maxhp,BLOOD_D,AMBER,32); ny=124
        nz=[z for z in self.zombies if not z.dead and z.nova_t>0]
        if nz:
            mx=max(z.nova_t for z in nz); nd=max(z.nova_dmg for z in nz); nn=max(z.nova_n for z in nz)
            btext(sc,f"❄ {len(nz)} · {mx:.1f}с · ТИК {nn}/10 · СЛЕД. УРОН {int(nd)}",17,ICE_L,(cx,ny),"midtop")
        else:
            frz=sum(1 for z in self.zombies if not z.dead and z.freeze_t>0)
            if frz: btext(sc,f"❄ ЗАМОРОЖЕНО: {frz}",17,ICE_L,(cx,ny),"midtop")
        inf=sum(1 for z in self.zombies if not z.dead and z.poison_t>0 and z.contagious)
        if inf: btext(sc,f"☣ ЗАРАЖЕНО: {inf} · ЦЕПЬ АКТИВНА",17,VENOM,(cx,ny+22),"midtop")
        sr=pygame.Rect(W-190,66,176,86); panel(sc,sr)
        btext(sc,str(self.score),36,AMBER,(sr.right-12,sr.y+8),"topright")
        icon(sc,"skull",sr.x+22,sr.y+56,14,MUTED); btext(sc,str(self.kills),17,BONE,(sr.x+36,sr.y+56),"midleft",False)
        icon(sc,"clock",sr.x+96,sr.y+56,14,MUTED); btext(sc,f"{int(self.time)//60:02d}:{int(self.time)%60:02d}",17,MUTED,(sr.x+110,sr.y+56),"midleft",False)
        mult=self.chain_mult()
        if mult>1: btext(sc,f"СЕРИЯ ×{mult} · {self.chain}",17,MAGENTA,(sr.right-12,sr.bottom+8),"topright")
        x,y=14,H-46; hov=None
        for u in UPGRADES:
            n=self.stacks[u["id"]]
            if n<=0: continue
            cr=pygame.Rect(x,y,32,32); pygame.draw.rect(sc,SURF2,cr); pygame.draw.rect(sc,RAR_COL[u["rar"]],cr,1)
            icon(sc,u["icon"],cr.centerx,cr.centery,17,RAR_COL[u["rar"]]); btext(sc,str(n),13,BONE,(cr.right-2,cr.bottom-2),"bottomright",False)
            if cr.collidepoint(self.mouse): hov=(u,n,cr)
            x+=38
            if x>380: x=14; y-=38
        if hov:
            u,n,cr=hov; t=f"{u['name']} — ур. {n}/{u['max']}"; ts=tsurf(t,16,BONE,False); tr=pygame.Rect(cr.x,cr.y-30,ts.get_width()+16,24)
            pygame.draw.rect(sc,(10,15,8),tr); pygame.draw.rect(sc,RAR_COL[u["rar"]],tr,1); sc.blit(ts,(tr.x+8,tr.y+5))
        frac=1-p.ab_cd/p.ab_max if p.ab_max else 1; ar=pygame.Rect(W//2-130,H-124,260,26)
        pygame.draw.rect(sc,(12,17,10),ar); pygame.draw.rect(sc,lc((20,30,20),C["col"],frac),(ar.x,ar.y,int(ar.w*clamp(frac,0,1)),ar.h))
        if p.ab_cd<=0: pygame.draw.rect(sc,C["col"],ar.inflate(4,4),1)
        pygame.draw.rect(sc,LINE2,ar,1)
        lbl=f"[E] {C['ab']}" if p.buff_t<=0 else f"АКТИВНО {p.buff_t:.1f}с"
        if p.ab_cd>0: lbl+=f" · {p.ab_cd:.1f}с"
        btext(sc,lbl,15,BONE,ar.center,"center",False)
        dfrac=1-p.dash_cd/p.stats["dash_cd_max"] if p.stats["dash_cd_max"] else 1; dr=pygame.Rect(W//2-95,H-90,190,22)
        pygame.draw.rect(sc,(12,17,10),dr); pygame.draw.rect(sc,lc((18,80,94),CYAN,dfrac),(dr.x,dr.y,int(dr.w*clamp(dfrac,0,1)),dr.h))
        if p.dash_cd<=0: pygame.draw.rect(sc,CYAN,dr.inflate(4,4),1)
        pygame.draw.rect(sc,LINE2,dr,1); btext(sc,"РЫВОК — SPACE",14,(234,252,255),dr.center,"center",False)
        if self.hint_t>0:
            a=255 if self.hint_t>1 else int(self.hint_t*255); hx=W//2-260
            for k,l in (("WASD","движение"),("ЛКМ","атака"),("E","способность"),("SPACE","рывок"),("P","пауза")):
                kr=keycap(sc,hx,H-44,k,30+len(k)*8); t=tsurf(l,15,MUTED,False); t.set_alpha(a); sc.blit(t,(kr.right+6,H-38)); hx+=kr.w+t.get_width()+22
        mw,mh=150,110; mr=pygame.Rect(W-mw-21,H-mh-21,mw+14,mh+14); panel(sc,mr)
        mx0,my0=mr.x+7,mr.y+7; pygame.draw.rect(sc,(13,18,11),(mx0,my0,mw,mh)); sx,sy=mw/WORLD_W,mh/WORLD_H
        vw,vh=self.W*sx,self.H*sy; pygame.draw.rect(sc,(60,66,52),(mx0+self.cam_x*sx-vw/2,my0+self.cam_y*sy-vh/2,vw,vh),1)
        for c in self.clouds: pygame.draw.circle(sc,(60,110,35),(int(mx0+c["x"]*sx),int(my0+c["y"]*sy)),max(2,int(c["r"]*sx)))
        for g in self.gems: pygame.draw.rect(sc,(70,130,40),(mx0+g[0]*sx-1,my0+g[1]*sy-1,2,2))
        for m in self.medkits: pygame.draw.rect(sc,BONE,(mx0+m[0]*sx-1.5,my0+m[1]*sy-1.5,3,3))
        for z in self.zombies:
            if z.dead: continue
            col=ICE if z.freeze_t>0 else VENOM if z.poison_t>0 and z.contagious else AMBER if z.type=="boss" else (255,138,62) if z.elite else BLOOD
            rr=4 if z.type=="boss" else 3 if z.type=="brute" else 2
            pygame.draw.rect(sc,col,(mx0+z.x*sx-rr/2,my0+z.y*sy-rr/2,rr,rr))
        for al in self.allies: pygame.draw.rect(sc,MAGE,(mx0+al.x*sx-2,my0+al.y*sy-2,4,4))
        pygame.draw.circle(sc,TOXIC,(int(mx0+p.x*sx),int(my0+p.y*sy)),3)
        pygame.draw.line(sc,TOXIC,(mx0+p.x*sx,my0+p.y*sy),(mx0+p.x*sx+math.cos(p.aim)*6,my0+p.y*sy+math.sin(p.aim)*6),1)
        if self.state=="playing" and not self.dying:
            cx,cy=self.mouse; spread=9+p.recoil*13; wx,wy=self.cam_x+(cx-W/2),self.cam_y+(cy-H/2)
            hover=any(not z.dead and math.hypot(wx-z.x,wy-z.y)<z.r+6 for z in self.zombies); col=BLOOD if hover else C["col"]
            pygame.draw.circle(sc,col,(cx,cy),int(spread),2)
            for k in range(4):
                a=self.real_t*.8+k*math.pi/2
                pygame.draw.line(sc,col,(cx+math.cos(a)*(spread+3),cy+math.sin(a)*(spread+3)),(cx+math.cos(a)*(spread+9),cy+math.sin(a)*(spread+9)),2)
            pygame.draw.circle(sc,col,(cx,cy),2)
    def render_top_buttons(self):
        for rect,name,act in ((self.mute_rect(),"mute" if self.muted else "sound",True),(self.pause_rect(),"pause",self.state=="playing")):
            if not act: continue
            hov=rect.collidepoint(self.mouse); pygame.draw.rect(self.screen,(36,48,28) if hov else SURF2,rect)
            pygame.draw.rect(self.screen,BLOOD_D if name=="mute" else (TOXIC if hov else LINE2),rect,1)
            icon(self.screen,name,rect.centerx,rect.centery,20,BLOOD if name=="mute" else (TOXIC if hov else BONE))
    def render_announce(self):
        if not self.ann: return
        a=self.ann; t=a["t"]/a["dur"]
        if t<.1: al,dy=t/.1,-16*(1-t/.1)
        elif t>.78: al,dy=(1-t)/.22,6*(t-.78)/.22
        else: al,dy=1,0
        al=int(255*clamp(al,0,1)); y=int(self.H*.21+dy)
        btext(self.screen,a["title"],54,BLOOD if a["danger"] else BONE,(self.W//2,y),"midtop",True,al)
        btext(self.screen,a["sub"],18,AMBER,(self.W//2,y+58),"midtop",True,al); hazard(self.screen,pygame.Rect(self.W//2-105,y+86,210,5))
    def render_toast(self):
        if not self.toast_msg: return
        tm=self.toast_msg; t=tm["t"]/tm["dur"]; al=t/.12 if t<.12 else (1-t)/.2 if t>.8 else 1
        ts=tsurf(tm["msg"],18,TOXIC,False); ts.set_alpha(int(255*clamp(al,0,1))); r=ts.get_rect(midbottom=(self.W//2,self.H-118)); bg=r.inflate(36,18)
        s=pygame.Surface(bg.size,pygame.SRCALPHA); s.fill((10,15,8,int(230*al))); self.screen.blit(s,bg)
        pygame.draw.rect(self.screen,lc(BG,TOXIC_D,al),bg,1); self.screen.blit(ts,r)
    def dim(self,a=210):
        s=pygame.Surface((self.W,self.H),pygame.SRCALPHA); s.fill((5,9,5,a)); self.screen.blit(s,(0,0))
    def render_menu(self):
        sc,W,H=self.screen,self.W,self.H; self.dim(150)
        left,top,comp,fs=self.menu_left,self.menu_top,self.compact,self.title_fs
        tag=pygame.Rect(left,top,330,28); pygame.draw.rect(sc,(30,26,12),tag); pygame.draw.rect(sc,(92,69,20),tag,1)
        pygame.draw.circle(sc,BLOOD,(tag.x+14,tag.centery),4); btext(sc,"СЕКТОР 7 · КАРАНТИН · ВЫЖИВШИЙ №044",15,AMBER,(tag.x+26,tag.centery),"midleft",False)
        btext(sc,"МЁРТВАЯ",fs,BONE,(left,top+34),"topleft"); btext(sc,"ЗОНА",fs,BLOOD,(left,top+34+fs),"topleft")
        dy=top+34+fs*2+6
        for dx,ln in ((18,16),(70,13),(141,21),(205,12),(263,15)):
            x=left+dx; pygame.draw.polygon(sc,(217,4,25),[(x,dy),(x+5,dy),(x+3,dy+ln),(x+1,dy+ln)])
        pygame.draw.rect(sc,BLOOD_D,(left,dy-4,320,5))
        for i,l in enumerate(wrap("Выберите класс и сложность. WASD + мышь, E — способность класса. Каждый уровень — улучшение на выбор.",16,610)):
            btext(sc,l,16,MUTED,(left,dy+14+i*19),"topleft",False)
        btext(sc,"КЛАСС ВЫЖИВШЕГО · клавиши 1–7",15,AMBER,(left,self.class_cards[0]["rect"].y-20),"topleft",False)
        for b in self.class_cards:
            C=CLASSES[b["idx"]]; r=b["rect"]; sel=b["idx"]==self.cls_idx; hov=r.collidepoint(self.mouse)
            pygame.draw.rect(sc,(34,46,27) if hov else SURF,r); pygame.draw.rect(sc,C["col"] if sel else (AMBER if hov else LINE2),r,2 if sel else 1)
            if sel: pygame.draw.rect(sc,C["col"],(r.x,r.y,r.w,3))
            btext(sc,str(b["idx"]+1),13,MUTED if not sel else C["col"],(r.right-6,r.y+5),"topright",False)
            btext(sc,C["tile"],14,C["col"] if sel else BONE,(r.centerx,r.y+18),"midtop",False)
            ps=CPORTR[C["id"]]; sc.blit(ps,(r.centerx-ps.get_width()//2,r.y+(30 if comp else 36)))
            by=r.y+(72 if comp else 82)
            btext(sc,f"ОЗ {C['hp']}",12,MUTED,(r.centerx,by),"midtop",False)
            btext(sc,f"УРН {C['damage']}",12,MUTED,(r.centerx,by+14),"midtop",False)
        C=CLASSES[self.cls_idx]; dh=84 if comp else 92
        dr=pygame.Rect(left,self.detail_y,632,dh); pygame.draw.rect(sc,(16,22,14),dr); pygame.draw.rect(sc,lc(BG,C["col"],.55),dr,1)
        pygame.draw.rect(sc,C["col"],(dr.x,dr.y,4,dr.h))
        icon(sc,C["icon"],dr.x+26,dr.y+22,20,C["col"])
        btext(sc,C["name"],24,C["col"],(dr.x+44,dr.y+10),"topleft",False)
        btext(sc,C["wdesc"],14,MUTED,(dr.x+16,dr.y+38),"topleft",False)
        for i,l in enumerate(wrap(f"[E] {C['ab']} — {C['ab_desc']} · КД {C['ab_cd']}с",13,430)):
            btext(sc,l,13,C["col"],(dr.x+16,dr.y+58+i*15),"topleft",False)
        for i,(k,v) in enumerate((("ОЗ",C["hp"]),("УРОН",C["damage"]),("СКОРОСТЬ",C["speed"]),("ТЕМП",f"{C['rate']}/с"))):
            yy=dr.y+10+i*19
            btext(sc,k,13,MUTED,(dr.x+470,yy),"topleft",False); btext(sc,str(v),14,BONE,(dr.right-14,yy),"topright",False)
        for b in self.menu_buttons:
            r=b["rect"]; d=DIFFS[b["idx"]]; sel=b["idx"]==self.diff_idx; hov=r.collidepoint(self.mouse)
            pygame.draw.rect(sc,SURF2 if not hov else (34,46,27),r); pygame.draw.rect(sc,TOXIC if sel else (AMBER if hov else LINE2),r,2 if sel else 1)
            btext(sc,d["name"],19,TOXIC if sel else BONE,(r.x+12,r.y+6),"topleft",False); btext(sc,d["desc"],14,MUTED,(r.x+12,r.y+28),"topleft",False)
        self.draw_button(dict(rect=self.start_rect,label=f"▸ ИГРАТЬ: {C['name']}",kind="primary"),self.start_rect.collidepoint(self.mouse))
        hx=left
        for keys,lbl in ((("W","A","S","D"),"движение"),(("ЛКМ",),"атака"),(("E",),"способность"),(("SPACE",),"рывок"),(("P",),"пауза"),(("M",),"звук")):
            for k in keys: hx=keycap(sc,hx,self.ctrl_y,k,30+max(0,len(k)-1)*9).right+4
            btext(sc,lbl,15,MUTED,(hx+4,self.ctrl_y+13),"midleft",False); hx+=font(15).size(lbl)[0]+24
        px=min(W-380,left+660); pr=pygame.Rect(px,top,356,388); panel(sc,pr)
        btext(sc,"СВОДКА УГРОЗ",18,AMBER,(pr.x+16,pr.y+14),"topleft",False); hazard(sc,(pr.x+160,pr.y+20,180,4))
        y=pr.y+46
        for t,n,tt in THREATS:
            pygame.draw.rect(sc,(13,19,11),(pr.x+14,y,58,58)); pygame.draw.rect(sc,LINE,(pr.x+14,y,58,58),1)
            ps=PORTRAITS[t]; sc.blit(ps,(pr.x+43-ps.get_width()//2,y+29-ps.get_height()//2))
            btext(sc,n,18,BLOOD if t=="boss" else BONE,(pr.x+84,y+6),"topleft",False)
            for i,l in enumerate(wrap(tt,14,250)): btext(sc,l,14,MUTED,(pr.x+84,y+28+i*16),"topleft",False)
            y+=66
        rr=pygame.Rect(px,pr.bottom+16,356,92); panel(sc,rr)
        btext(sc,"ЛУЧШИЙ РЕЗУЛЬТАТ",18,AMBER,(rr.x+16,rr.y+12),"topleft",False); icon(sc,"trophy",rr.x+34,rr.y+60,30,AMBER)
        btext(sc,str(self.best),40,AMBER,(rr.x+66,rr.y+44),"midleft"); btext(sc,"очков за вылазку",14,MUTED,(rr.x+66,rr.y+72),"topleft",False)
    def render_levelup(self):
        sc,W,H=self.screen,self.W,self.H; self.dim(225); self.lu_t+=1/60
        btext(sc,"ПОЛЕВАЯ МОДИФИКАЦИЯ",17,MUTED,(W//2,H//2-218),"midtop",False)
        btext(sc,f"УРОВЕНЬ {self.player.level}",52,TOXIC,(W//2,H//2-196),"midtop")
        btext(sc,"ВЫБЕРИТЕ ОДНО УЛУЧШЕНИЕ",18,AMBER,(W//2,H//2-140),"midtop",False)
        for i,c in enumerate(self.cards):
            u,r=c["u"],c["rect"]; enter=clamp((self.lu_t-i*.08)/.3,0,1); ease=1-(1-enter)**3
            hov=r.collidepoint(self.mouse); c["lift"]=lerp(c["lift"],7 if hov else 0,.25); rr=r.move(0,int((1-ease)*26-c["lift"]))
            sc.blit(CARD_GRAD[u["rar"]],rr); rc=RAR_COL[u["rar"]]
            pygame.draw.rect(sc,rc if hov else LINE2,rr,2 if hov else 1); pygame.draw.rect(sc,rc,(rr.x,rr.y,rr.w,3))
            if hov: pygame.draw.rect(sc,lc(rc,BG,.5),rr.inflate(6,6),1)
            btext(sc,RAR_NAME[u["rar"]],14,rc,(rr.x+16,rr.y+16),"topleft",False)
            kr=pygame.Rect(rr.right-38,rr.y+12,24,24); pygame.draw.rect(sc,(12,17,10),kr); pygame.draw.rect(sc,LINE2,kr,1); btext(sc,str(i+1),16,MUTED,kr.center,"center",False)
            ir=pygame.Rect(rr.x+16,rr.y+44,52,52); pygame.draw.rect(sc,lc(BG,rc,.12),ir); pygame.draw.rect(sc,lc(BG,rc,.45),ir,1); icon(sc,u["icon"],ir.centerx,ir.centery,28,rc)
            btext(sc,u["name"],21,BONE,(rr.x+16,rr.y+110),"topleft",False); yy=rr.y+140
            for l in wrap(u["desc"],16,rr.w-32): btext(sc,l,16,MUTED,(rr.x+16,yy),"topleft",False); yy+=19
            btext(sc,u["detail"](self.player.stats,self.player),16,rc,(rr.x+16,rr.y+218),"topleft",False)
            if not u.get("special"):
                lvl=self.stacks[u["id"]]+1
                for j in range(u["max"]):
                    pr=pygame.Rect(rr.x+16+j*16,rr.y+248,12,5); pygame.draw.rect(sc,rc if j<lvl else (12,17,10),pr); pygame.draw.rect(sc,LINE,pr,1)
                btext(sc,f"УР. {lvl}/{u['max']}",14,MUTED,(rr.x+16,rr.y+262),"topleft",False)
        btext(sc,"1 / 2 / 3 — быстрый выбор · время остановлено",16,MUTED,(W//2,H//2+200),"midtop",False)
    def render_pause(self):
        sc,W,H=self.screen,self.W,self.H; self.dim(215); mr=pygame.Rect(W//2-300,H//2-240,600,470); panel(sc,mr)
        btext(sc,"ПАУЗА",46,CYAN,(W//2,mr.y+24),"midtop"); btext(sc,f"{self.player.C['name']} · орда ждёт за периметром",16,MUTED,(W//2,mr.y+74),"midtop",False)
        s=self.player.stats
        rows=[("Урон",fmt(s["damage"])),("Темп атаки",fmt(s["rate"])+"/с"),("Снарядов",str(s["bullets"])),("Пробитие",str(s["pierce"])),
              ("Крит",f"{round(s['crit']*100)}%"),("Скорость",fmt(s["speed"])),("Магнит",fmt(s["magnet"])),("Реген",fmt(s["regen"])+" ОЗ/с"),
              ("КД рывка",fmt(s["dash_cd_max"])+"с"),("Союзники",f"{len(self.allies)}/5")]
        for i,(k,v) in enumerate(rows):
            col,row=i%2,i//2; x,y=mr.x+30+col*280,mr.y+110+row*34
            btext(sc,k,17,MUTED,(x,y),"topleft",False); btext(sc,v,17,TOXIC,(x+240,y),"topright",False); pygame.draw.line(sc,LINE,(x,y+24),(x+240,y+24),1)
        x=mr.x+30
        for u in UPGRADES:
            n=self.stacks[u["id"]]
            if n:
                cr=pygame.Rect(x,mr.y+300,30,30); pygame.draw.rect(sc,SURF2,cr); pygame.draw.rect(sc,RAR_COL[u["rar"]],cr,1)
                icon(sc,u["icon"],cr.centerx,cr.centery,16,RAR_COL[u["rar"]]); btext(sc,str(n),12,BONE,(cr.right,cr.bottom),"bottomright",False); x+=36
        for b in self.pause_buttons: self.draw_button(b,b["rect"].collidepoint(self.mouse))
    def render_over(self):
        sc,W,H=self.screen,self.W,self.H; self.dim(225); mr=pygame.Rect(W//2-320,H//2-250,640,480); panel(sc,mr)
        btext(sc,"ВЫ ПОГИБЛИ",52,BLOOD,(W//2,mr.y+22),"midtop")
        btext(sc,f"{self.player.C['name']} · {CAUSES.get(self.last_hit,CAUSES['walker'])}",17,MUTED,(W//2,mr.y+80),"midtop",False)
        stats=[(str(self.score),"очки",True),(f"{int(self.time)//60:02d}:{int(self.time)%60:02d}","время",False),
               (str(max(1,self.wave["n"])),"волна",False),(str(self.kills),"убийства",False),(str(self.player.level),"уровень",False)]
        sw=112; x0=W//2-(sw*5+8*4)//2
        for i,(v,l,hl) in enumerate(stats):
            r=pygame.Rect(x0+i*(sw+8),mr.y+116,sw,74); pygame.draw.rect(sc,(12,17,10),r); pygame.draw.rect(sc,LINE,r,1)
            btext(sc,v,30,AMBER if hl else BONE,(r.centerx,r.y+14),"midtop"); btext(sc,l.upper(),13,MUTED,(r.centerx,r.y+52),"midtop",False)
        if self.over_record: btext(sc,"★ НОВЫЙ РЕКОРД СЕКТОРА ★",22,AMBER,(W//2,mr.y+208),"midtop")
        btext(sc,f"лучший результат: {self.best}",17,MUTED,(W//2,mr.y+240),"midtop",False)
        x=mr.x+40
        for u in UPGRADES:
            n=self.stacks[u["id"]]
            if n:
                cr=pygame.Rect(x,mr.y+276,30,30); pygame.draw.rect(sc,SURF2,cr); pygame.draw.rect(sc,RAR_COL[u["rar"]],cr,1)
                icon(sc,u["icon"],cr.centerx,cr.centery,16,RAR_COL[u["rar"]]); btext(sc,str(n),12,BONE,(cr.right,cr.bottom),"bottomright",False); x+=36
        for b in self.over_buttons: self.draw_button(b,b["rect"].collidepoint(self.mouse))
        btext(sc,"R — мгновенный реванш",16,MUTED,(W//2,mr.bottom-26),"midtop",False)
    def run(self):
        clock=pygame.time.Clock(); running=True
        while running:
            dt_real=min(.05,clock.tick(60)/1000); self.real_t+=dt_real; self.mouse=pygame.mouse.get_pos()
            for e in pygame.event.get():
                if not self.handle_event(e): running=False
            ts=1
            if self.dying: ts=.3
            if self.boss_slow>0: self.boss_slow-=dt_real; ts=min(ts,.35)
            if self.resume_ramp>0: self.resume_ramp-=dt_real; ts=min(ts,1-max(0,self.resume_ramp)/.35*.9)
            dt=dt_real*ts; self.trauma=max(0,self.trauma-dt_real*2.4); sh=self.trauma**2*15
            self.shake_x,self.shake_y=rand(-sh,sh),rand(-sh,sh); self.hurt_flash=max(0,self.hurt_flash-dt_real*2.2)
            if self.ann:
                self.ann["t"]+=dt_real
                if self.ann["t"]>=self.ann["dur"]: self.ann=None
            if self.toast_msg:
                self.toast_msg["t"]+=dt_real
                if self.toast_msg["t"]>=self.toast_msg["dur"]: self.toast_msg=None
            if self.state=="playing":
                self.hash_rebuild(); self.update_playing(dt)
                if self.dying:
                    self.death_t-=dt_real
                    if self.death_t<=0: self.dying=False; self.show_over()
                p=self.player; k=1-.001**dt_real
                self.cam_x=lerp(self.cam_x,p.x+(self.mouse[0]-self.W/2)*.16,k); self.cam_y=lerp(self.cam_y,p.y+(self.mouse[1]-self.H/2)*.16,k)
                hw,hh=self.W/2,self.H/2
                self.cam_x=clamp(self.cam_x,min(hw,WORLD_W/2),max(WORLD_W-hw,WORLD_W/2)); self.cam_y=clamp(self.cam_y,min(hh,WORLD_H/2),max(WORLD_H-hh,WORLD_H/2))
            elif self.state=="menu": self.update_menu(dt_real)
            self.screen.fill(BG); self.render_world()
            if self.state in ("playing","levelup","paused"): self.render_hud()
            self.render_announce(); self.render_toast()
            if self.state=="menu": self.render_menu()
            elif self.state=="levelup": self.render_levelup()
            elif self.state=="paused": self.render_pause()
            elif self.state=="over": self.render_over()
            self.render_top_buttons(); pygame.display.flip()
        pygame.quit()

def main():
    global AUDIO
    pygame.mixer.pre_init(RATE,-16,1,512); pygame.init()
    try:
        pygame.mixer.quit(); pygame.mixer.init(RATE,-16,1,512); pygame.mixer.set_num_channels(24); pygame.mixer.set_reserved(2)
    except pygame.error: AUDIO=False
    pygame.display.set_caption("МЁРТВАЯ ЗОНА — 7 классов выживших")
    screen=pygame.display.set_mode((1280,720),pygame.RESIZABLE)
    build_sprites(); build_sounds(); Game(screen).run()

if __name__=="__main__":
    main()
