"""Sound edit for Wind Through the Muduo. Run with Python, alongside the Blender scripts.
All generated elements have deterministic clocks. 48 kHz stereo, matching 24 fps exactly.
"""
from mixer import *
from wind import gust
R=np.random.default_rng(598576)
def texture(seconds,band):
    x=eq(R.normal(size=F(seconds)),band,'bandpass',2)
    return x/(rms(x)+1e-9)
def rustle(d,band,amp,rate):
    base=texture(d,band)
    mod=texture(d,[.73*rate,rate*1.27])
    mod2=texture(d,[.63*rate,rate*4.3])
    return base*np.clip(.68+.25*mod+.1*mod2,.1,1.4)*amp
def cushion(t,attack,release):
    return (1-np.exp(-t/attack))*np.exp(-t/release)
def foley():
    env=decode(ROOT/'assets'/'Ambience.wav',2)
    # Outdoor atmosphere. Long perspective transitions around the insect and runner cuts.
    bed=stereo()
    bed+=eq(env,93,'high')*db(shape([(0,-9),(5,-9),(6,-13),(10,-13),(12,-9),(15,-8),(17,-13),(21,-13),
         (23,-11),(25,-11),(26.7,-17),(30,-16),(31,-12),(34,-14),(35,-18),(38,-18),
         (39.8,-13),(43,-13),(45,-11),(54,-10),(56.4,-15),(60,-20)]))[:,None]
    # Wind shear in three dimensions, sampled on the same clock as the trees, primary and field flags.
    shots=json.loads((ROOT/'review/shots.json').read_text('utf8'))
    for j,s in enumerate(shots):
        a=(s['first']-1)/24;b=s['last']/24
        x,y,z=s['move'][0]
        if j==6:x,y,z=-468.,382.,3.
        if j==5:x,y,z=-567.,710.,1.
        if j==8:x,y,z=1.,29.45,16.
        level=[-39,-43,-38,-42,-40,-39,-41,-39,-34.6,-40,-37.4,-39][j]
        for i,pan in enumerate([-.68,.68]):
            start=a-.37;length=b-a+.81;v=np.arange(0,length+.05,.03)
            gusts=np.array([gust(t+start-.075,x+i*1.3,y,min(z+4,18)) for t in v])
            wave=np.interp(np.arange(F(length)),v*sr,gusts)
            lows=rustle(length,[105,670],.56,1.34)
            leaves=rustle(length,[860,5140],.57 if j not in (7,11) else .068,8.33)
            put(bed,start,taper((lows+leaves)*wave,.68,.79),level,pan)
    bell=stereo()
    def chime(t0,hz,volume,p,wood=False):
        t=clock(4.8)
        hit=np.zeros_like(t)
        for harmonic,gain,rem in [(1,1,.98),(1.003,.31,.91),(1.512,.205,.618),(1.978,.35,.76),(2.908,.165,.72),(4.07,.205,.357),(6.18,.114,.141),(7.64,.033,.126)]:
            hit+=gain*np.sin(tau*hz*harmonic*t)*cushion(t,.0045,rem)
        click=texture(4.8,[238,2612 if wood else 5500])
        hit+=(.895 if wood else .41)*click*cushion(t,.0003,.009)
        put(bell,t0,taper(hit,.001,.71),volume,p)
    chime(.135,219.68,-27.7,-.148,True)
    chime(39.568,659.26,-27.82,-.23)
    chime(40.051,440.,-29.61,-.241)
    # Rubber soles, sand and cloth. A kick, sole slap and fabric tail per contact.
    detail=stereo()
    def step(t0,p,level,k,run):
        t=clock(.386)
        f=R.uniform(80,95)+23*k
        thump=np.sin(tau*f*(t+.005*(1-np.exp(-t/.018))))*cushion(t,.003,.039)
        early=texture(.386,[92,440])*cushion(t,.0019,.034)
        slap=texture(.386,[420,2150])*cushion(t,.003,.019)
        late=rustle(.386,[911,4140],1.,26)*cushion(t,.012,.043)
        skid=rustle(.386,[1540,4960],1,43)*cushion(t,.008,.022)
        hit=thump*.77+early+.44*np.roll(slap,F(.019))+.229*np.roll(late,F(.037))+.15*np.roll(skid,F(.105 if run else .16))
        put(detail,t0,taper(hit,.0006,.155),level+R.uniform(-1.7,1.4),p)
    for j in range(9):
        step(11.916+.556*j+R.uniform(-.042,.046),.31-.102*j,-33-abs(j-4)*1.42,j%2,False)
    beats=[]
    for k in range(2):
        # Solve each heel strike by distance, including the pacer's changing lead, from runners.position().
        times=np.arange(.212,6.45,.00037)
        ease=np.clip((times-.58)/4.54,0.,1.)
        lead=1.18-1.068*ease**2*(3-2*ease)
        dist=3*times+(lead-.052*np.sin(1.64*times) if k==0 else -.064*np.sin(1.39*times-.43))
        phase=dist/(2.219,2.081)[k]+(.043,.418)[k]
        for i in np.arange(np.ceil(phase[0]*2),np.floor(phase[-1]*2)+1):
            heel=30+np.interp(i/2.,phase,times)
            level=float(np.interp(heel,[30.1,30.63,31.4,34.7,35.1,35.44,36.41],[-45,-26,-25,-23.2,-24,-35,-55]))
            pan=(-.267 if k==0 else .247)+R.uniform(-.036,.046)
            step(heel+.015,pan,level-k,k,True)
            put(detail,heel-.143,taper(rustle(.178,[655,4320],.55,8.7),.082,.096),level-11.,pan)
            beats.append([k,round(heel,5),round(1+heel*24,2)])
    (ROOT/'review'/'steps.json').write_text(json.dumps(sorted(beats,key=lambda v:v[1]),indent=1),'utf8')
    # Fountain, individual bubbles from short chirping resonances and soft, continuous broken spray.
    water=stereo()
    for k in [-1,1]:
        d=6.9
        foam=rustle(d,[380,2405],.87,6.48)
        high=rustle(d,[2110,7933],.65,17.1)
        put(water,20.96,taper(foam+high,1.56,2.03),-41.5,k*.339)
        for j in range(421):
            t=clock(.157);pit=R.uniform(474,3140)
            bubble=np.sin(tau*pit*t*(1+R.uniform(.62,4.6)*t))*cushion(t,.0018,R.uniform(.003,.018))
            start=R.uniform(21.19,27.45)
            put(water,start,bubble,R.uniform(-56,-42.5)-max(0.,abs(start-24.2)-1.67)*14,k*R.uniform(.07,.41))
    for t0 in [26.89,28.01,29.37]:
        put(detail,t0,taper(rustle(.324,[1310,6900],.52,15),.078,.218),-39.4,-.34)
    # Cloth tautens in irregular pulses. Spacing follows the actual simulated wind at pole height.
    t0=39.46
    while t0<44.56:
        w=gust(t0-.07,1.,29.45,16.)
        t=clock(.181)
        snap=cushion(t,.003,.035)*(.62*texture(.181,[130,320])+.39*texture(.181,[850,3150]))
        put(detail,t0,snap,-45.4+15.5*w,R.uniform(-.289,.066))
        t0+=R.uniform(.104,.355)/(.55+w)
    fx=bell+space(bell,2.61,.042,5140)*.399+detail+space(detail,.79,.018,3217)*.16+bed+water
    fx=eq(fx,41,'high')
    return taper(fx,.072,1.32)
def finish():
    if '--keep-foley' in sys.argv:effects=decode(OUT/'Foley.wav',2)
    else:
        effects=foley()
        save('Foley',effects)
    voice=decode(OUT/'Narration.wav',2);score=decode(OUT/'HalfStep.wav',2)
    cues=json.loads((ROOT/'review'/'spotting.json').read_text('utf8'))
    duck=np.zeros(N,'f')
    # One long dip for a whole thought, without pumping at a subtitle change.
    passages=[]
    for a,b,txt in cues:
        if passages and a-passages[-1][1]<1.40:passages[-1][1]=b
        else:passages.append([a,b])
    for a,b in passages:
        amt=float(np.interp(a,[0,12,24,39,50],[5.44,5.18,5.65,5.28,5.54]))
        duck=np.maximum(duck,shape([(a-.55,0),(a-.05,amt),(b-.14,amt),(b+.97,0)]))
    under=score*db(shape([(0,-5.9),(4,-4.2),(8,-4.33),(18,-4.71),(22,-3.9),(26,-3.21),
         (30,-4.35),(36,-4.7),(38,-4.0),(39.63,-6.1),(41.21,-3.74),(48,-4.21),
         (53,-5.15),(54.8,-5.56),(58,-5.13),(59.8,-3.95)])-duck)[:,None]
    # The alternate M&E remains at a consistent audition level through all the voice gaps.
    clean=score*db(-.51)+effects*db(3.41)
    save('MusicFX',protect(taper(clean,.051,.77),.812))
    cloth=db(shape([(39.2,0.),(39.97,-1.65),(40.48,-2.54),(42.9,-2.38),(43.71,0.)]))
    master=voice+under+effects*cloth[:,None]
    save('Master',protect(taper(master*db(3.46),.058,.713),.826))
if __name__=='__main__':finish()
