"""Hi Folks it's Me Ankush AKA TheScikitGuy."""

"""Seasons on the water. Run with Python, or use --export for a silent reel."""
import argparse
import math
import time
import subprocess
import numpy as np
from PIL import ImageFilter, Image, ImageDraw, ImageFont, ImageChops

HANDLE = '@the._.scikitguy'
SECONDS, FPS = 24, 30
# CONTROL CURSOR SPEED -------------------------------------------------------------
# CURSOR_SPEED = 1.0  # 1 = 24 seconds, 0.5 = 48 seconds, 2 = 12 seconds
# CURSOR_SPEED = 0.5  # 1 = 24 seconds, 0.5 = 48 seconds, 2 = 12 seconds
CURSOR_SPEED = 0.3  # 1 = 24 seconds, 0.5 = 48 seconds, 2 = 12 seconds
# -------------------------------------------------------------
W,H = 180,216
Y,X = np.mgrid[:H,:W].astype('f')
rng = np.random.default_rng(721)
sin,cos,pi = math.sin,math.cos,math.pi
TAU=2*pi

def clip(v):
    return np.clip(v,0,1)

def smooth(v):
    u=clip(v)
    return u*u*(3-2*u)

def mix(a,b,w):
    return a+(b-a)*w

def rgb(s):
    return np.array(list(bytes.fromhex(s)),dtype='f')

def picture(a):
    return Image.fromarray(np.clip(a,0,255).astype('uint8'))

def noise(scale):
    small=rng.normal(size=(max(2,H//scale),max(2,W//scale))).astype('f')
    return np.array(Image.fromarray(small).resize((W,H),Image.Resampling.BICUBIC))

mist=noise(20)*.32+noise(9)*.15
grain=noise(1)
texture=noise(11)*.43+noise(5)*.33+noise(2)*.16+grain*.14
shore=158+2*np.sin(X/27)+noise(6)*.5+grain*.6
distance=(X-42)**2+(Y-38)**2
sun=np.exp(-distance/660)
beams=np.exp(-((X-.48*Y-22)/6)**2)+.55*np.exp(-((X-.59*Y-24)/3)**2)+.35*np.exp(-((X-.28*Y-20)/9)**2)
canopy=46+11*np.sin(X/19+1)+5*np.cos(X/38)+texture*9
shadow=smooth((1-((X-102+.95*(Y-178))/56)**2-((Y-183)/25)**2+texture*.36)*4)
forest=98+mist*6+texture*2.8
snowline=noise(8)*.15+grain*.06

# The fixed landscape layers use the same terrain across all three seasons.
def landscape(cold,fall):
    def tone(gold,rust,ice):
        return rgb(ice if cold else rust if fall else gold)
    sky=tone('365955','805536','9aaec8')
    haze=tone('658477','987148','e1e9f3')
    ground=tone('97b734','c59638','bdcde0')
    shade=tone('092009','241e08','a2bad6')
    lake=tone('006476','165663','405675')
    a=mix(sky,haze,clip(Y/109)[...,None])+mist[...,None]*25
    for k in range(3):
        top=forest-14+k*7+4*np.sin(X/19+k*2)
        trees=tone('102e24','45281c','253651')+texture[...,None]*10
        a=np.where((Y>top)[...,None],mix(trees,haze,.48-.21*k),a)
    depth=clip((Y-105)/54)[...,None]
    water=mix(lake+45,lake*.56,depth)+mist[...,None]*13
    water+=np.exp(-((Y-108)/2)**2)[...,None]*46
    a=np.where((Y>=105)[...,None],water,a)
    grass=mix(ground,shade,shadow[...,None]*.94)
    grass+=(texture*24+grain*12)[...,None]*(.35 if cold else 1)
    grass+=np.exp(-((Y-shore-2)/4)**2)[...,None]*22
    a=np.where((Y>=shore)[...,None],grass,a)
    glow=(sun*115+beams*8)*(.04 if cold else 1)
    a+=glow[...,None]*np.array([1,.91,.65])
    return a.astype('f')

summer,autumn,winter=[landscape(*v) for v in [(0,0),(0,1),(1,0)]]

# Build bark, roots and fine branching silhouettes once.
tree=Image.new('RGBA',(W,H))
pen=ImageDraw.Draw(tree)
def limb(points,width,color):
    pen.line(points,fill=color,width=width,joint='curve')
    for x,y in points[1:-1]:
        r=width//2
        pen.ellipse((x-r,y-r,x+r,y+r),fill=color)

def twig(x,y,length,angle,level):
    dx=cos(angle)*length
    dy=sin(angle)*length
    end=(x+dx,y+dy)
    limb([(x,y),(x+dx*.48,y+dy*.52-1),end],max(1,level-1),'#302726')
    if level>1:
        for side in [-1,1]:
            twig(*end,length*rng.uniform(.55,.83),angle+side*rng.uniform(.22,.78),level-1)

for x,y in [(153,46),(120,39),(89,42),(51,45),(34,13),(108,5),(170,24)]:
    twig(x,y,21,3.85,4)
limb([(171,83),(158,57),(133,45),(112,41),(86,41),(61,45),(37,56),(17,73)],6,'#302321')
twig(18,73,13,2.45,4)
twig(37,56,14,2.2,4)
twig(56,47,12,2.1,3)
limb([(161,56),(135,42),(112,39),(86,39),(61,43),(37,54)],1,'#946542')
limb([(169,59),(149,23),(103,8),(61,6),(-3,14)],8,'#251f1c')
limb([(170,62),(163,24),(177,-6)],10,'#281e19')
pen.polygon([(161,0),(180,0),(180,175),(169,171),(146,175),(153,162),(157,119),(158,72),(154,38)],fill='#231b19')
for j in range(140):
    x=rng.uniform(159,181)
    y=rng.uniform(0,165)
    n=rng.uniform(4,30)
    shade=rng.choice(['#39261b','#30231c','#4b3222','#181416','#211718'])
    limb([(x,y),(x+sin(y)*1.5,y+n*.5),(x-2,min(y+n,169))],1,shade)
for j in range(8):
    limb([(162+j,145),(158+j,164),(136+j*4,174+int(rng.integers(-3,4)))],3,'#241b16')
limb([(157,78),(156,130),(152,160),(142,171)],1,'#986439')
bark=np.asarray(tree)
tree_mask=bark[:,:,3]>0
bark_rgb=bark[:,:,:3].astype('f')

# Backlit willow crown and its finer pendant leaves.
# Clustered crown, torn edges and shafts of light through openings.
cloud=noise(15)*.55+noise(6)*.32+noise(3)*.14
crown=48+16*np.cos((X-39)/23)+cloud*12+texture*6
crown+=17*np.exp(-((X-20)/38)**2)
crown+=14*np.exp(-((X-131)/29)**2)
rim=clip(1-abs(Y-crown)/18)
holes=np.exp(-((X-22)/21)**2-((Y-30)/15)**2)
lum=clip(.22+cloud*.38+texture*.28+rim*.49+holes*.48+grain*.055)
def palette(stops):
    ramp=np.array([rgb(c) for c in stops])
    return np.stack([np.interp(lum,np.linspace(0,1,len(ramp)),c) for c in ramp.T],axis=2).astype('f')
green=palette(['041508','0e300e','345716','779b1b','c0de38','fffbb0'])
orange=palette(['230e09','591709','982508','e34c0d','ff991d','fff4ae'])
fronds=[]
for i in range(105):
    x=rng.uniform(-6,154)
    base=np.interp(x,[0,17,37,61,86,112,133,154],[82,72,55,44,41,41,45,54])
    length=max(4,round((69-x*.28 if x<70 else 22)*rng.uniform(.32,1.05)))
    fronds.append((x,base,length,rng.uniform(0,TAU),rng.uniform(.36,1)))
fog=np.exp(-((Y-106)/7)**2)
rays=(X-26)/(Y+12)
frostwood=tree_mask & ~np.roll(tree_mask,1,axis=0) & (Y<80)
seeds=rng.uniform(size=(190,5))
depths=rng.uniform(size=(115,4))
flecks=rng.uniform(size=(770,4))
water_y,water_x=np.mgrid[105:160,:W].astype('f')

def season(t):
    fall=smooth((t-4.6)/2.2)*(1-smooth((t-12.2)/2.7))
    ice=smooth((t-10.6)/3.25)*(1-smooth((t-18)/2.85))
    bare=smooth((t-8.65)/3.95)*(1-smooth((t-18.4)/2.48))
    return float(fall),float(ice),float(bare)

def sparkle_strength(u,ice):
    phase,speed=flecks[:,2:].T
    return clip((np.sin(phase*TAU+u*(5+(speed*8).astype(int)))-.65)/.35)*215*(1-.96*ice)

def swing_angle(u):
    return .27*sin(5*u)

def leaf_count(fall,bare,u):
    return round((85*fall+12*(1-bare))*(.80+.13*sin(7*u)+.07*cos(11*u)))

def snow_counts(ice,u):
    ice*=.86+.09*sin(9*u)+.05*cos(13*u)
    return int(190*ice),int(46*ice)

def overlay(image,t,scale):
    u=TAU*t/SECONDS
    fall,ice,bare=season(max(0,t-3))
    name='winter' if ice>=.5 else 'autumn' if fall>=.5 else 'summer'
    count=sum(snow_counts(ice,u)) if name=='winter' else leaf_count(fall,bare,u)
    label='flakes' if name=='winter' else 'leaves'
    sparks=np.count_nonzero(sparkle_strength(u,ice)>=8)
    angle=math.degrees(swing_angle(u))
    if abs(angle)<.05: angle=0.
    stats=f'{name}    sparkles {sparks:3d}    {label} {count:3d}    swing {angle:+5.1f}°'
    d=ImageDraw.Draw(image)
    f=font(scale)
    style=dict(font=f,fill='#fffef2',stroke_width=max(1,round(scale*.36)),stroke_fill='#101c21')
    def write(x,y,s):
        d.text((round(x),round(y)),s,anchor='lt',**style)
    write(4*scale,198*scale,HANDLE)
    write(4*scale,206*scale,stats)
    timer=f't {t:05.2f}s'
    x=image.width-4*scale-d.textlength(timer,font=f)
    write(x,4*scale,timer)
    d.ellipse((round(x-4.5*scale),round(4.45*scale),round(x-2*scale),round(6.95*scale)),
              fill='#efffcd',outline='#142328',width=max(1,scale//4))

def lake(a,u,ice):
    x,y=water_x,water_y
    waves=np.sin(y*2.6+x*.069+u*13+np.sin(x*.17+y*.33-u*4))
    waves+=.52*np.cos(y*1.43-x*.22-u*9)
    # The brightest part travels in and out with the breeze.
    path=55+6*sin(3*u)+3*sin(7*u)
    flicker=.72+.18*sin(5*u)+.1*cos(9*u)
    shine=np.exp(-((x-path-3*waves)/19)**2-((y-133-6*cos(4*u))/14)**2)
    shine*=flicker*(1-.89*ice)
    waves+=.38*np.sin(y*3.2+u*17+x*.55+grain[105:160])
    a[105:160]+=np.exp(-((y-126)/18)**2)[...,None]*rgb('000f1b')*(1-ice)
    a[105:160]+=(waves*7+shine*(100+30*waves))[...,None]*(1-.59*ice)
    # Reflect the far trees, displacing each scanline with the waves.
    ref_x = np.clip(np.rint(x+2*waves),0,W-1).astype(int)
    ref_y = np.clip(104-((y-105)*1.45).astype(int),0,104)
    k = .63*np.exp(-(y-105)/10)
    a[105:160] = mix(a[105:160],a[ref_y,ref_x],k[...,None])
    a[105:160] += (shine**2 * (107+31*waves))[...,None]*(1-.84*ice)
    # Fine scintillation along the sun path.
    glitter=clip(np.sin(4*x+1.6*y+u*20)*np.cos(2*y-x*3+u*11)-.53)
    a[105:160]+=((glitter*shine)*(1-.9*ice))[...,None]*310
    px,py,phase,speed=flecks.T
    xx=(px*179+1.7*np.sin(u*4+phase*TAU)).astype(int)%W
    yy=(111+py*45).astype(int)
    a[yy,xx]+=sparkle_strength(u,ice)[:,None]

def willow(a,u,fall,ice,bare):
    a+=fog[...,None]*rgb('182a29')
    a[tree_mask]=bark_rgb[tree_mask]*.76+ice*10
    a[frostwood]+=ice*97
    breeze=np.sin(Y*.091+u*3+X*.055)+.42*np.sin(X*.11-u*5)
    # Individual clusters thin at different times instead of vanishing at once.
    density=.52+.19*grain+.18*texture+.06*breeze
    mask=(Y<crown+breeze*2.3)&(density>bare*1.48-.4)
    mask &= (bare<.97) & ~((X>154)&(Y>28+texture*12))
    leaf=mix(green,orange,fall)
    leaf*= (1+.095*breeze+.045*np.sin(X*.33+Y*.25-u*6))[...,None]
    drift=np.rint(1.6*breeze).astype(int)
    leaf=leaf[Y.astype(int),np.clip(X.astype(int)+drift,0,W-1)]
    a[mask]=leaf[mask]
    a+=np.exp(-((X-29)/29)**2-((Y-75)/22)**2)[...,None]*mix(rgb('585d04'),rgb('7c3903'),fall)*(1-bare)
    shafts=clip(np.sin(27*rays+sin(u*2)*.49)*.51+.52)*clip(np.cos(12*rays-.8)*.62+.47)
    shafts*=smooth((Y-30)/37)*smooth((160-Y)/40)*(X<154)
    a+=(shafts*(1-.92*ice))[...,None]*rgb('354037')
    im=picture(a)
    d=ImageDraw.Draw(im)
    for x,y,n,phase,bright in fronds:
        if 76<x<126: continue
        count=int(n*(1-.76*bare))
        amp=sin(u*3+x*.07)+.36*sin(u*5+phase)
        for j in range(0,count,2):
            xx=x+(amp+.6*sin(phase-j*.085+u*2))*j*.083
            yy=y+j
            if yy<crown[min(215,int(yy)),max(0,min(179,int(xx)))]-2 and bare<.45: continue
            if bare>.88 and j>n*.09: break
            if bare>.88 or bright<bare*.85:
                d.line((xx,yy,xx,yy+2),fill='#534e48')
                continue
            lit=(.49+.51*bright)*(.83+.17*sin(j*.38+phase+u*3))
            c=(int((193+62*fall)*lit),int((229-95*fall)*lit),int((56-32*fall)*lit))
            d.line((xx,yy,xx,yy+2),fill=tuple(int(v*.65) for v in c))
            if sin(j*2+phase)>.0:
                d.line((xx,yy,xx+(1 if j%4 else -1),yy+1),fill=c)
    return im

def swing(im,u,ice):
    # Perspective projection of a pendulum in the vertical depth plane.
    angle=swing_angle(u)
    scale=im.width/W
    depth=101*sin(angle)
    z=1/(1+depth/425)
    center=106
    seat=42+101*cos(angle)*z
    d=ImageDraw.Draw(im)
    def pt(x,y):
        # A slight change in torso pitch as he leans into the arc.
        lean=max(0,-y-19)*.061*sin(5*u-.7)
        return round((center+x*z)*scale),round((seat+(y+lean)*z)*scale)
    # Cooler fabric and reflected skylight in winter.
    def pigment(c):
        cold={'9f4c25':'3b5364','d17a35':'577589','edaa54':'98b8c4',
              'aa6235':'456074','da9347':'8ca6bc','6c3725':'283341',
              'e59649':'93a5ba','f7b958':'9bb3bf','75391f':'2e495c'}
        if c in cold:
            return tuple(mix(rgb(c),rgb(cold[c]),ice).astype(int).tolist())
        return '#'+c
    def poly(c,*xy):
        d.polygon([pt(*v) for v in xy],fill=pigment(c))
    def line(c,w,*xy):
        d.line([pt(*v) for v in xy],fill=pigment(c),width=max(1,round(w*z*scale)),joint='curve')
    for side in (-1,1):
        anchor=((center+side*15)*scale,41*scale)
        end=pt(side*15,0)
        d.line((anchor,end),fill='#614730',width=round(1.3*scale))
        d.line((anchor,end),fill='#ffe9ac',width=max(1,round(.55*scale)))
        line('bc9459',2,(side*16,0),(side*15,-4),(side*14,0))
    # Bent legs trail the seat. The plank passes across the thighs.
    leg=10-3.9*sin(5*u-.58)
    for s in (-1,1):
        line('15202b',6,(s*4,-3),(s*5,leg))
        line('334351',3,(s*4,2),(s*5,leg-1))
        line('18191b',5,(s*5,leg),(s*6,leg+2))
        line('90765a',1,(s*4,leg+3),(s*8,leg+3))
    line('40291e',4,(-19,1),(19,1))
    line('b97a3d',2,(-19,0),(19,0))
    line('ffe0a1',1,(-19,-1),(19,-1))
    if ice>.5:
        for side in [-1,1]:
            line('e4f1ff',1,(side*9,-1),(side*19,-1))
    # His shoulders stay above the hips. Only the depth changes.
    for s in (-1,1):
        hand=15+(15/z-15)*.25
        arm=[(s*7,-20),(s*11,-13),(s*hand,-24)]
        line('342521',6,*arm)
        line('aa6235',4,*arm)
        line('da9347',1,*arm)
        line('d89c70',3,(s*hand,-23),(s*hand,-26))
    poly('232126',(-8,0),(-9,-20),(-4,-25),(4,-25),(9,-20),(8,0))
    poly('9f4c25',(-7,-3),(-8,-21),(-3,-24),(4,-24),(8,-21),(7,-3))
    poly('d17a35',(-7,-4),(-8,-20),(-4,-23),(3,-22),(4,-14),(2,-6))
    poly('edaa54',(-8,-21),(-4,-24),(1,-22),(-5,-19),(-7,-13))
    line('75391f',1,(-7,-7),(-3,-6),(2,-8))
    line('f7b958',1,(-7,-5),(-3,-4),(3,-5))
    poly('6c3725',(-6,-22),(-4,-25),(4,-25),(6,-22),(2,-18),(-3,-19))
    line('e59649',1,(-5,-23),(-2,-20),(3,-20),(5,-23))
    line('a46743',5,(0,-24),(0,-28))
    line('d18c59',3,(-5,-29),(5,-29))
    poly('16151a',(-5,-29),(-6,-34),(-4,-37),(-2,-37),(-1,-39),(3,-38),(6,-35),(5,-29),(3,-26),(-3,-26))
    poly('382923',(-5,-34),(-2,-37),(2,-37),(4,-34),(2,-31),(-4,-32))
    line('815239',1,(-5,-34),(-3,-36),(0,-37))
    line('583827',1,(-4,-31),(-1,-33),(2,-33))

def weather(im,u,fall,ice,bare):
    d=ImageDraw.Draw(im)
    for x,y,p,k,b in seeds[:snow_counts(ice,u)[0]]:
        xx=(x*W+sin(u*3+p*TAU)*6+sin(u*2)*9)%W
        yy=(y*H+u/TAU*H*(2+int(3*k)))%H
        d.point((xx,yy),fill='#f4faff' if b>.36 else '#b4c9dc')
        if k>.88: d.point((xx,yy+1),fill='#c4d3ea')
    for x,y,p,k in depths[:leaf_count(fall,bare,u)]:
        xx=(x*W+sin(u*4+p*TAU)*7)%W
        yy=38+((y+u/TAU*(2+int(3*k)))%1)*145
        c=('#ffbb44' if p>.5 else '#df6822') if fall>.25 else '#c5d963'
        d.line((xx,yy,xx+cos(9*u+p*TAU)*2,yy+1),fill=c)

def fish(im,t):
    d=ImageDraw.Draw(im,'RGBA')
    for start,x,y,direction in [(1.61,60,143,1),(12.14,51,146,-1)]:
        age=t-start
        duration=.72
        if age<0 or age>duration+1.56:
            continue
        for delay,origin in [(0,x),(duration,x+direction*24)]:
            dt=age-delay
            if 0<dt<1.55:
                for lag in (0,.23):
                    f=(dt-lag)/1.32
                    if 0<f<1:
                        radius=2+f*13
                        ry=radius*.26
                        d.ellipse((origin-radius,y-ry,origin+radius,y+ry),
                                  outline=(194,255,244,int(177*(1-f))))
                for index in range(13):
                    velocity=29+19*sin(index*3.76)
                    height=dt*(velocity-79*dt)
                    if height>0:
                        dx=dt*(index-6)*3.7
                        d.point((origin+dx,y-height),fill=(220,255,255,210))
        if age<duration:
            f=age/duration
            xx=x+direction*f*24
            yy=y-67*f*(1-f)
            theta=math.atan2(67*(2*f-1),24)
            def body(dx,dy):
                return (xx+direction*(dx*cos(theta)-dy*sin(theta)),yy+dx*sin(theta)+dy*cos(theta))
            d.polygon([body(*p) for p in [(5,0),(2,-2),(-1,-2),(-4,0),(-1,2),(3,1)]],fill='#113335')
            tail=1.6*sin(f*TAU*3)
            d.polygon([body(-3,0),body(-7,tail-2),body(-7,tail+2)],fill='#163f42')
            d.line([body(-2,1),body(2,1)],fill='#7bc4b5')
            d.point(body(3,-1),fill='#ffecaa')

# Periodic paths keep the last frame one time step from the first.
blades=rng.uniform(size=(1350,4))
lights=rng.uniform(size=(55,4))
cloudfield=noise(10)+noise(4)*.35
def atmosphere(a,u,ice):
    for i in (1,2):
        offset=u/TAU*W*i
        bank=mix(np.roll(cloudfield,int(offset),axis=1),
                 np.roll(cloudfield,int(offset)+1,axis=1),offset%1)
        mist_band=smooth((bank-.18)*1.5)*np.exp(-((Y-47-i*12)/6)**2)
        a+=mist_band[...,None]*rgb('1d1a13')*(1-.65*ice)
    return a

def meadow_detail(im,u,fall,ice,frost):
    d=ImageDraw.Draw(im)
    colors=np.asarray(im)
    xx=(blades[:,0]*W).astype(int)
    yy=(159+blades[:,1]*56).astype(int)
    bend=np.sin(xx*.11+yy*.09-6*u)+.45*np.cos(xx*.31+9*u)
    lengths=(2+blades[:,2]*4)*(1-frost[yy,xx])
    shades=np.clip(colors[yy,xx].astype(float)*(.68+.56*blades[:,3,None])+6,0,255).astype(int).tolist()
    for x,y,h,b,c in zip(xx,yy,lengths,bend,shades):
        if h<1 or x>140 and y<176 or y<shore[y,x]: continue
        d.line((int(x),int(y),int(x)+round(h*(b+.35)*.46),int(y)-round(h)),fill=tuple(c))
    for j in range(3):
        if 1.98<u<5.81: continue
        x=35-100*float(smooth((u-1.56)/.42)+smooth((6.23-u)/.42)*(u>5.81)-int(u>5.81))+19*sin(u*3+j*2)+6*cos(8*u+j)
        y=167+10*cos(4*u+j*2)+3*sin(12*u+j)
        wing=1+round(2*abs(sin(49*u+j)))
        for s in (-1,1):
            d.polygon([(x,y),(x+s*wing,y-3),(x+s*wing,y),(x+s,y+1)],fill=['#fff4bd','#ff953b','#95edff'][j])
        d.line((x,y-1,x,y+1),fill='#392237')

def twilight(im,t,u):
    night=float(smooth((t-2.6)/2.7)*(1-smooth((t-6.6)/2.6)))
    warm=float(np.exp(-((t-4)/.85)**2)+np.exp(-((t-8)/.9)**2))
    if night+warm<.0001: return im
    a=np.asarray(im).astype('f')
    a=a*(1+warm*np.array([.26,-.12,-.39],dtype='f'))
    a+=warm*np.exp(-((X-84)/41)**2-((Y-88)/21)**2).repeat(2,0).repeat(2,1)[...,None]*rgb('984321')
    a=mix(a,a*np.array([.22,.29,.52],dtype='f')+rgb('060d23'),night)
    if night:
        # The moon sits in the gap between the ropes.
        radius=(X-105)**2+(Y-73)**2
        moon=np.exp(-radius/190)*.51+(radius<=32)*.87
        wake=np.exp(-((X-105)/10)**2-((Y-110)/5)**2)
        moon+=wake*(.34+.23*np.sin(3*Y+.21*X+15*u))
        a+=moon.repeat(2,0).repeat(2,1)[...,None]*rgb('acdfff')*night
        # Glowing insects with separate phases, soft halos and tiny hot cores.
        for x,y,p,v in lights:
            cx=round(2*(6+140*x)+7*sin(4*u+p*TAU))
            cy=round(2*(86+119*y)+5*cos(7*u+v*TAU))
            pulse=night*(.5+.5*sin(12*u+TAU*p))**2
            if cx<6 or cx>=2*W-6 or cy>=2*H-6: continue
            patch=a[cy-6:cy+7,cx-6:cx+7]
            patch+=halo*pulse
            a[cy:cy+2,cx:cx+2]+=rgb('fffa96')*pulse
    return picture(a)
halo=np.exp(-((X[:13,:13]-6)**2+(Y[:13,:13]-6)**2)/10)[...,None]*rgb('778e11')


def scene(t):
    clock=t
    t=max(0,t-3)
    fall,ice,bare=season(t)
    u=TAU*clock/SECONDS
    a=mix(summer,autumn,fall)
    ground_ice=smooth((t-12.6)/2.1)*(1-smooth((t-18.4)/1.9))
    frost=np.where(Y>shore,smooth((ground_ice-.44+snowline*.65+grain*.045)*5+.24),ice)
    a=mix(a,winter,frost[...,None])
    # Moving sunlight through the canopy and scattered autumn leaves.
    sunspots = smooth((texture + .18*np.sin(X*.17+u*3) + .12*np.cos(Y*.38-u*2) - .12)*3)
    meadow = Y >= shore
    # A wind ripple travels through the sunlit grass as the crown thins.
    q=Y[meadow]
    r=X[meadow]
    wind=np.sin(r*.16+q*.08-u*6)+.36*np.cos(r*.38+u*9)
    cover=smooth((.93-((r-101+.85*(q-180))/56)**2-((q-184)/23)**2
                  +texture[meadow]*.35+.10*wind-bare*.92)*6)
    blades=grain[meadow]*9+texture[meadow]*18+wind*4
    field=mix(rgb('9aba32'),rgb('d8a440'),fall)+blades[:,None]
    field+=sunspots[meadow,None]*rgb('1e240b')
    field=mix(field,mix(rgb('102e0c'),rgb('30290e'),fall)+blades[:,None]*.32,cover[:,None])
    field+=((q<shore[meadow]+2)*25)[:,None]
    leaves=(grain[meadow]>1.33)&(q>161)
    field[leaves]=mix(field[leaves],rgb('ee8d28'),fall*.72)
    a[meadow]=mix(field,winter[meadow],frost[meadow,None])
    atmosphere(a,u,ice)
    lake(a,u,ice)
    im=willow(a,u,fall,ice,bare)
    # Soft contact shadow follows the rider along the bank.
    y=168-8*sin(u*5)
    shade=np.exp(-((X-103)/13)**2-((Y-y)/2.9)**2)
    im=picture(np.asarray(im)*(1-.41*shade[...,None]))
    # Fish arc and droplet physics share the same waterline.
    fish(im,clock)
    meadow_detail(im,u,fall,ice,frost)
    weather(im,u,fall,ice,bare)
    return im

# Each artwork pixel fills an exact square of output pixels.
# The optional round grid is applied at display resolution.
from functools import lru_cache

@lru_cache(None)
def dot_grid(scale):
    coord=(np.arange(scale)+.5)/scale-.5
    radius=np.hypot(coord[None,:],coord[:,None])
    tile=(255-99*clip((radius-.365)*5)).astype('uint8')
    return Image.fromarray(np.tile(tile,(H,W))).convert('RGB')

@lru_cache(None)
def font(scale):
    for family in ('consola.ttf','DejaVuSansMono.ttf','Menlo.ttc'):
        try:
            return ImageFont.truetype(family,4*scale)
        except OSError:
            pass
    return ImageFont.load_default(size=4*scale)

def frame(seconds,scale=6,clean=False,dots=True):
    t=seconds%SECONDS
    u=TAU*t/SECONDS
    pixels=scene(t)
    # Only the hottest highlights spill light into neighbouring cells.
    highlights=pixels.point([max(0,(i-145)*2) for i in range(256)]*3)
    glow=highlights.filter(ImageFilter.GaussianBlur(3.2))
    pixels=ImageChops.add(pixels,glow.point([int(i*.25) for i in range(256)]*3))
    pixels=pixels.resize((W*2,H*2),Image.Resampling.NEAREST)
    ice=season(max(0,t-3))[1]
    swing(pixels,TAU*t/SECONDS,ice)
    # A second layer of near snow crosses the rider.
    if ice>0:
        front=ImageDraw.Draw(pixels)
        for x,y,p,k,b in seeds[:snow_counts(ice,u)[1]]:
            xx=x*W*2+12*sin(t*1.3+p*TAU)
            yy=(y*H*2+t*67)%(H*2)
            front.ellipse((xx,yy,xx+2,yy+2),fill='#edf7ff')
    pixels=twilight(pixels,t,TAU*t/SECONDS)
    image=pixels.resize((W*scale,H*scale),Image.Resampling.NEAREST)
    if dots:
        image=ImageChops.multiply(image,dot_grid(scale))
    if not clean:
        overlay(image,t,scale)
    return image

def export(args):
    scale=6
    size=f'{W*scale}x{H*scale}'
    command=['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24',
             '-s',size,'-r',str(FPS),'-i','-','-an','-c:v','libx264',
             '-threads','4','-preset','veryfast','-crf','13','-pix_fmt','yuv420p',
             '-movflags','+faststart',args.export]
    with subprocess.Popen(command,stdin=subprocess.PIPE) as encoder:
        for i in range(SECONDS*FPS):
            encoder.stdin.write(frame(i/FPS,scale,args.clean,args.dots).tobytes())
            if (i+1)%90==0:
                print(f'Rendered {i+1}/{SECONDS*FPS}',flush=True)
    if encoder.returncode:
        raise RuntimeError('FFmpeg could not save the movie.')
    print('Saved',args.export)

def live(args):
    import sys
    if sys.platform=='win32':
        import ctypes
        ctypes.windll.user32.SetProcessDPIAware()
    import tkinter as tk
    from PIL import ImageTk
    win=tk.Tk()
    # win.title('Lakeside')     # ---------------------------------------------------
    win.title('Ankush World')
    win.resizable(False,False)
    limit=min((win.winfo_screenheight()-108)//H,(win.winfo_screenwidth()-40)//W)
    scale=max(1,min(6,limit))
    cursor=None
    if not args.no_cursor:

        # 👀 Hey, you found a hidden feature!
        # Want to see the cursor move along with the animation?
        # Let me know in the Instagram comments! 🚀
        # — TheScikitGuy AKA Ankush (@the._.scikitguy)
        
        # from cursor_sync import Cursor
        # cursor=Cursor(__file__,SECONDS,args.speed)

        # -------------------------------------------------------------------

        # scale=min(scale,3)     # ---------------------------------------------------
        # scale=min(scale,4)
        # x=max(0,win.winfo_screenwidth()-W*scale-65)
        # y=max(0,(win.winfo_screenheight()-H*scale-62)//2)
        # win.geometry(f"{W*scale}x{H*scale}+{x}+{y}")

        # OR

        # WINDOW SIZE CONTROL
        scale = 4
        window_scale = 3.5

        width = int(W * window_scale)
        height = int(H * window_scale)

        x = max(0, win.winfo_screenwidth() - width - 65)
        y = max(0, (win.winfo_screenheight() - height - 62) // 2)

        win.geometry(f"{width}x{height}+{x}+{y}")

        # -------------------------------------------------------------------

        win.attributes('-topmost',True)

        # 👀 Hey, you found a hidden feature!
        # Want to see the cursor move along with the animation?
        # Let me know in the Instagram comments! 🚀
        # — TheScikitGuy AKA Ankush (@the._.scikitguy)

        # def control(event=None):
        #     if event: cursor.key(event.keysym,time.perf_counter())
        #     state='paused' if cursor.paused else f'{cursor.speed:.3g}x'
        # win.title(f'Lakeside  |  Cursor {state}')     # -------------------------------------------------------------------
        # win.title(f'Ankush World  |  Cursor {state}')
        # for key in ('Up','Down','space','r'):
        #     win.bind('<'+key+'>',control)
        # control()

    panel=tk.Label(win,borderwidth=0,highlightthickness=0)
    panel.pack()
    start=time.perf_counter()
    def tick():
        now=time.perf_counter()
        if cursor: cursor.tick(now)
        image=frame(now-start,scale,args.clean,args.dots)

        # -------------------------------------------------------------------
        if not args.no_cursor:
            image = image.resize((width, height), Image.Resampling.LANCZOS)
        # -------------------------------------------------------------------

        panel.photo=ImageTk.PhotoImage(image)
        panel.configure(image=panel.photo)
        elapsed=time.perf_counter()-now
        win.after(max(1,round(1000*(1/30-elapsed))),tick)
    win.bind('<Escape>',lambda e:win.destroy())
    try:
        tick()
        win.mainloop()
    finally:
        if cursor: cursor.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser(description='A standalone lakeside pixel animation')
    parser.add_argument('--export',nargs='?',const='Willow_Seasons_Live.mp4',metavar='FILE')
    parser.add_argument('--clean',action='store_true',help='Hide the handle and live values')
    parser.add_argument('--square',dest='dots',action='store_false',help='Disable circular pixels')
    parser.add_argument('--speed',type=float,default=CURSOR_SPEED,help='Code cursor speed multiplier')
    parser.add_argument('--no-cursor',action='store_true',help='Original preview without sync')
    options=parser.parse_args()
    if not .05 <= options.speed <= 8: parser.error('Use a speed between 0.05 and 8')
    if options.export:
        export(options)
    else:
        live(options)
