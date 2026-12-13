"""Chinese title design, optional captions and separately timed UTF-8 translations."""
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
EN=['In the winter of 1902,',
    'the Imperial University of Peking opened its teachers’ school\non Jingshan East Street in Beijing.',
    'For a time, our gates stood just outside Hepingmen.',
    'In the 1950s they opened in Beitaipingzhuang.',
    'A map of Beijing is all you need\nto find those gates.',
    'But what of the generations of teachers\nwho walked through them?',
    'Where did they go on to teach?',
    'To find them, we have to unfold,\nlittle by little, a map of China.']
HEAD='''[Script Info]
Title: 风过木铎 | A Lesson Remembered
ScriptType: v4.00+
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709
PlayResX: 3840
PlayResY: 2160

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Speech,Microsoft YaHei,88,&H00EDF8FC,&H00FFFFFF,&H860E0B09,&H50080705,0,0,0,0,100,100,6,0,1,2.4,2,2,128,128,119,1
Style: Main,STKaiti,231,&H00DBF1F8,&H00FFFFFF,&H760D100F,&H64080604,0,0,0,0,100,100,22,0,1,1,2,5,5,5,0,1
Style: Latin,Garamond,50,&H00DDF0FA,&H00FFFFFF,&H820E0C0A,&H70070704,0,0,0,0,100,100,12,0,1,1,1,5,5,5,0,1
Style: Colophon,STSong,53,&H00B9E0ED,&H00FFFFFF,&H89080605,&H73060503,0,0,0,0,100,100,11,0,1,1,1,5,5,5,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''.replace('&H000EF6FF','&H00EDF8FC')
def timing(t,srt=False):
    base=1000 if srt else 100
    whole=round(t*base)
    m,ss=divmod(whole,60*base)
    if srt:return '00:%02d:%02d,%03d'%(m,ss//base,ss%base)
    return '0:%02d:%02d.%02d'%(m,ss//base,ss%base)
def create():
    cues=json.loads((ROOT/'review/spotting.json').read_text('utf8'))
    folder=ROOT/'captions';folder.mkdir(exist_ok=True)
    cn=[];en=[]
    def ev(a,b,style,label):
        return f'Dialogue: 0,{timing(a)},{timing(b)},{style},,0,0,0,,{label}\n'
    def card(a,b,style,x,y,fade,txt,code=''):
        return ev(a,b,style,r'{\pos(%d,%d)\fad(%s)\blur1.22%s}'%(x,y,fade,code)+txt)
    # Display faces are system fonts. Lettering remains editable in the ASS file.
    intro=card(.51,5.29,'Main',822,276,'950,640','风过木铎',r'\1c&HDBF1F8&\bord1.3\shad2.2\fs203')
    intro+=card(.85,5.14,'Latin',818,428,'880,620','A LESSON REMEMBERED',r'\fs54\fsp8\1c&HDBF1F8&\bord1.3\shad2.2')
    ending=card(55.9,59.94,'Main',1935,1019,'770,725','北京师范大学',r'\fs219\fsp29')
    ending+=card(56.22,59.85,'Latin',1928,1201,'780,668','BEIJING NORMAL UNIVERSITY')
    ending+=card(56.93,59.76,'Colophon',1922,1927,'770,575','数字重建  ·  非官方作品',r'\fsp7\fs47')
    assert len(EN)==len(cues)
    intro+=card(5.87,10.87,'Speech',419,192,'535,694','今日  ·  海淀校园',r'\an5\fsp5\fs66\bord3\shad2\3a&H72&')
    words=''
    for i,(a,b,txt) in enumerate(cues):
        aa=max(0.,a-.062)
        bb=min(b+.126,cues[i+1][0]-.105 if i<len(cues)-1 else 59.77)
        for batch,label in [(cn,txt),(en,EN[i])]:
            batch.append(f'{i+1}\n{timing(aa,True)} --> {timing(bb,True)}\n{label}\n')
        words+=ev(aa,bb,'Speech',r'{\fad(95,108)\blur.72\shad3}'+txt.rstrip('，。'))
    for code,batch in [('zh-Hans',cn),('en',en)]:
        (folder/('Wind.'+code+'.srt')).write_text('\n'.join(batch),encoding='utf-8-sig')
    for ver,data in [('Mandarin',intro+words+ending),('Titles',intro+ending)]:
        (folder/(ver+'.ass')).write_text(HEAD+data,'utf-8-sig')
if __name__=='__main__':create()
