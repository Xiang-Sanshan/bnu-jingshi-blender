"""半步 | Half a Step. Original D yu pentatonic concert cue in recorded single notes.
Each tuple specifies an actual time rather than quantising a voice or a cut to a click."""
from mixer import *
R=np.random.default_rng(3014)
table=json.loads((ROOT/'src'/'orchestra.json').read_text(encoding='utf8'))
bank={}
for item in table:bank.setdefault(item['instrument'],{}).setdefault(item['note'],[]).append(item)
@functools.lru_cache(maxsize=96)
def read(name):
    return eq(decode(ROOT/'assets'/'instruments'/name),29,'high')
def tune(inst,note,duration,rr=0,vibrato=0.,bend=0,attack=.03,release=.23,grow=0.,detune=0.):
    options=bank[inst];base=min(options,key=lambda v:abs(v-note))
    row=options[base][rr%len(options[base])]
    x=read(row['name'])
    x=x[max(0,F(row.get('offset') or 0)):]
    # Trim excess silence at the start, retain the friction ahead of the note.
    on=np.flatnonzero(abs(x)>.018*np.max(abs(x)))
    x=x[max(0,on[0]-F(.021)):]
    freq=2**((note-base+(row['cents']+detune)*.01)/12)
    n=F(duration);t=np.arange(n)/sr
    stretch=0.
    if vibrato or bend:
        p=.018*np.sin(13.71*t)*np.exp(-6*t)
        p+=vibrato*np.sin(tau*(4.93*t+.04*np.sin(tau*1.41*t)))*np.minimum(1,t/.42)
        if inst=='guzheng':
            p+=bend*np.interp(t,[0,.137,.319,.413,.728,1.23],[0,0,.32,.92,.99,.52])
        else:
            p-=bend*np.exp(-np.maximum(0,t-.012)*16.8)
        ix=np.cumsum(freq*2**(p/12))
    else:ix=np.arange(n)*freq
    y=np.interp(ix,np.arange(len(x)),x,right=0.).astype('f')
    n=min(n,int(len(x)/freq))
    y=y[:n]
    if n<sr*.07:raise ValueError(inst,n,len(x))
    if inst in ('strings','cello-section','erhu','dizi'):
        # Bring out the middle of the bow. Maintain air at the front and tail.
        y=y*(1+grow*np.sin(np.linspace(0,pi,n)))*np.linspace(.88,1.09,n)
    y=taper(y,min(attack,n/sr*.4),min(release,n/sr*.41))
    return unit(y,.94 if inst!='guzheng' else .964)
def write():
    silk=stereo();wind=stereo();bows=stereo();drum=stereo()
    def hit(bus,t,k,n,d,l,r,**more):
        a=tune(k,n,d,**more)
        put(bus,t,a,l,r)
    # A five-note question. The last two notes return an octave above during the farewell.
    melody=[
    (.41,38,-27.1),(.492,45,-31),(3.74,57,-27.4),(4.27,60,-28.7),(4.976,62,-25.9,.236),
    (6.85,50,-34),(8.62,45,-31),(10.8,65,-28.6),(11.331,62,-25.4),(12.125,57,-32),
    (13.74,55,-32),(15.805,53,-28.4),(16.226,55,-27.1,.21),(16.72,57,-27),
    (18.922,50,-31),(19.89,62,-26.5),(20.29,67,-27.4),(20.845,65,-25.5,.46),
    (21.56,62,-26.8),(21.737,57,-29.3),(23.21,53,-31.8),(24.52,55,-32.2),(25.842,60,-29.3),
    (26.05,62,-26.9,.27),(27.421,57,-32.4),(29.28,74,-29.5),(29.68,72,-28.2),(30.15,67,-29.2),
    (30.596,50,-26.6),(31.99,57,-31.2),(32.716,62,-28.8),(33.394,65,-27.1,.4),
    (33.98,67,-29.9),(34.82,62,-28),(35.574,50,-28.5),(36.33,55,-31.7),
    (36.96,57,-27.1),(37.763,60,-28.6),(38.411,62,-26.9), (39.02,45,-30.7),
    (43.61,57,-29),(44.061,60,-30.4),(44.491,62,-27.8,.35),
    (46.568,50,-31.1),(47.763,55,-27.9),(48.412,57,-26.6,.19),(49.32,60,-26.6),
    (50.068,62,-28.4),(51.864,65,-29.5),(52.476,67,-28.3),(53.624,69,-26.2,.265),
    (54.155,72,-25.8),(54.971,74,-23.7),(55.16,62,-26.1),(55.26,50,-28.4),
    (57.5,57,-30.7),(58.161,62,-27.2,.102),(58.266,74,-31.1)]
    for i,(t,n,g,*b) in enumerate(melody):
        # Repeated D changes from a clear nail attack to a brushed
        # release with varying left-hand pressure. Times in the score.
        touch,swell,press={
            4.976:(.0046,-.6,.216),11.331:(.0103,-1.74,.078),
            32.716:(.0062,-1.24,.042),33.394:(.0036,.36,.353),
            44.491:(.0121,-1.12,.303),58.161:(.0095,-2.,.146)
        }.get(t,(.0034,0,b[0] if b else 0))
        a=tune('guzheng',n,3,rr=i%2,bend=press,attack=touch,release=.13,
               vibrato=.044 if b else .004,detune=R.normal(0,2.1))
        if touch>.005:
            a=a-(a-eq(a,2720))*np.exp(-clock(len(a)/sr)/.127)*.32
        put(silk,t,a,g+swell,-.33+.15*(n-57)/18)
    for t,seq in [(20.92,[50,53,55,57,60,62,65,67,72,74]),(29.729,[43,45,50,53,55,57,60,62,65,67]),(54.53,[45,50,53,55,57,60,62,65,67,69,72])]:
        for j,n in enumerate(seq):hit(silk,t+.0361*j,'guzheng',n,1.6,-42+j*.76,-.41+j*.036,attack=.002,rr=j,release=.11)
    # Dizi phrases between words. The lowest notes of the bamboo response breathe across the cut.
    for i,(t,n,d,l,p) in enumerate([
            (4.096,74,1.68,-32.9,.64),(5.57,72,1.02,-37.7,.16),
            (10.686,69,1.02,-33.8,.33),(11.57,67,1.1,-36,.16),
            (19.57,69,.638,-34.7,.88),(20.084,72,.51,-33.2,.34),(20.45,74,1.38,-30.7,.22),
            (21.56,77,.52,-34.3,.26),(21.966,74,1.048,-35.8,.57),
            (25.41,72,1.152,-34.2,.42),(26.38,69,1.176,-38,.27),
            (29.132,79,.48,-34,.28),(29.455,77,.56,-32.5,.54),(29.862,74,1.45,-31.6,.44),
            (37.58,72,.54,-34.6,.62),(37.981,74,1.42,-31.6,.41),
            (53.855,77,.52,-32,.35),(54.236,79,.43,-31.1,.173),(54.526,81,1.669,-30.1,.61),
            (57.972,74,1.83,-34,.48)]):
        hit(wind,t,'dizi',n,d,l,.334,attack=.131,release=.249,grow=.44,vibrato=.08,bend=p,detune=R.normal(0,3))
    # Continuity in the bow as exercise gradually turns into memory.
    for t,n,d,g,b in [(7.52,62,2.49,-37,.59),(9.803,65,1.111,-34,.37),(10.694,67,1.64,-31.9,.55),
       (12.04,65,1.84,-35.2,.16),(13.64,62,2.3,-34.6,.64),(15.562,60,1.19,-31.7,.2),
       (16.458,62,1.94,-32.5,.42),(27.631,62,1.66,-37,.33),(29.008,65,1.614,-34,.43),
       (30.35,67,1.833,-33.5,.87),(31.951,69,1.34,-33.4,.57),(33.12,72,1.35,-32,.33),
       (34.26,69,1.499,-32.1,.18),(35.472,67,1.42,-33.8,.29),(36.681,65,1.425,-33,.33),(37.834,62,1.655,-30.9,.47),
       (43.32,62,1.668,-34,.7),(44.712,65,1.382,-36,.45),(45.791,67,2.664,-34,.74),
       (48.12,69,1.006,-31.9,.39),(48.86,72,1.063,-31.6,.32),(49.642,74,2.244,-33.2,.58),
       (51.55,72,1.82,-34.5,.14),(53.051,69,1.457,-32.9,.53),(54.23,67,.972,-32.4,.24),
       (54.947,69,1.48,-34.3,.56),(56.16,62,3.171,-32.8,.43)]:
        hit(wind,t,'erhu',n,d,g,.09,attack=.176,release=.31,grow=.36,vibrato=.095,bend=b)
    # Inner pedal notes and antiphonal bowed fifths. Duration includes a natural overlap.
    chords=[(.275,6.17,[38,45,50],-32.5),(4.95,4.56,[34,41,53,62],-34),
       (8.72,3.73,[36,43,55,60],-33.5),(11.418,4.47,[38,45,57,65],-32.9),
       (15.11,4.61,[31,43,50,60],-32.8),(18.277,4.19,[38,45,53,62],-33.1),
       (21.77,4.61,[34,41,53,57],-35.2),(25.14,3.79,[36,43,55,60],-34.1),
       (28.16,3.84,[38,45,57,65],-31.5),(30.811,3.28,[34,41,53,60,65],-32.1),
       (33.14,3.36,[31,43,55,62,67],-31.9),(35.642,2.95,[36,43,55,60,67],-31.1),
       (37.428,2.32,[38,45,57,65,69],-30.9),(42.04,4.49,[38,45,50],-35.8),
       (45.3,3.84,[34,41,53,60],-33.7),(47.563,3.44,[36,43,55,62,67],-31.7),
       (49.719,3.58,[38,45,57,62,69],-31.3),(52.123,2.76,[34,41,53,60,65],-31.2),
       (53.625,2.77,[36,43,55,60,67,72],-30.6),(54.89,4.991,[26,38,45,50,57,62,69],-29.98)]
    for t,d,notes,gain in chords:
        for i,n in enumerate(notes):
            hit(bows,t+R.uniform(-.062,.062),'strings' if n>=57 else 'cello-section',n,d,
                gain+(-4.2 if n>55 else -.7)-i*.38,.31 if i%2==0 else -.34,
                attack=.647 if d>3 else .484,release=.866,grow=.536,detune=R.normal(0,4.8))
    # A pulse in the run, never a drum loop.
    for i,t in enumerate([11.35,19.93,29.972,30.577,31.94,33.287,34.516,35.687,36.958,37.577,38.171,38.753,48.15,49.54,52.231,53.72,54.91]):
        hit(drum,t,'timpani',38 if i%3 else 45,1.72,-28 if i in (2,6,11,16) else -33.2,-.01,attack=.008,release=.21,detune=R.normal(0,4))
    for i,t in enumerate([30.606,31.204,32.017,33.249,33.82,34.514,35.705,36.354,36.983,37.532,37.749,38.222,38.879]):
        hit(drum,t,'frame-drum',57+(i%3)*2,1.13,-40.3+R.uniform(-1,3),.16,attack=.004,release=.12)
    for t,v in [(0.09,-40),(11.443,-40.3),(30.18,-39.5),(49.476,-39),(54.698,-36.8)]:
        hit(drum,t,'gong',55,5.7,v,0,attack=.16,release=1.3,rr=int(t)%2)
    silk=eq(silk,8250)
    silk-=eq(silk,[2490,5380],'bandpass')*.211
    silk*=db(shape([(0,-.92),(19,-1.08),(20.41,-1.7),(21.1,-3.3),(22.1,-1.53),(52,-1.3),(53.41,-1.41),(54.63,-3.18),(55.61,-1.78),(59,-1.1)]))[:,None]
    wind=eq(wind,6790)
    score=silk+wind+bows+drum+space(.42*silk+.61*wind+.376*bows+.395*drum,2.45,.043,5890)
    score=taper(eq(score,35,'high'),.17,1.82)
    score=protect(score*.092/rms(score),.855)
    save('HalfStep',score)
if __name__=='__main__':write()
