"""Render repository-owned SVGs from GitHub contribution data; stdlib only."""
import datetime as dt
import json, os, re, sys
from pathlib import Path
from urllib.request import Request, urlopen
from html.parser import HTMLParser
from html import escape

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / 'assets'
USER = os.getenv('GH_USERNAME', 'Ayushsingh0002')
COLORS = ['#192940','#164C52','#217F79','#32B5A5','#60F5D9']
FG, MUTED, ACCENT = '#F3F8FF','#A9BAD2','#48E3D5'

def request(url, data=None, headers=None):
    return urlopen(Request(url,data=data,headers={'User-Agent':'profile-contribution-art', **(headers or {})}),timeout=30).read()

def graphql():
    token=os.environ.get('GH_TOKEN')
    if not token: raise ValueError('No workflow token')
    query='query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{weeks{contributionDays{date contributionCount contributionLevel}}}}}}'
    obj=json.loads(request('https://api.github.com/graphql',json.dumps({'query':query,'variables':{'login':USER}}).encode(),{'Authorization':'Bearer '+token,'Content-Type':'application/json'}))
    if obj.get('errors'): raise ValueError('GitHub GraphQL returned errors')
    levels={'NONE':0,'FIRST_QUARTILE':1,'SECOND_QUARTILE':2,'THIRD_QUARTILE':3,'FOURTH_QUARTILE':4}
    return [(d['date'],d['contributionCount'],levels[d['contributionLevel']]) for w in obj['data']['user']['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']]

class CalendarParser(HTMLParser):
    def __init__(self): super().__init__(); self.cells={}; self.tips={}; self.tip=None; self.buf=[]
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='td' and 'ContributionCalendar-day' in a.get('class','').split() and a.get('data-date') and a.get('id'):
            self.cells[a['id']]=(a['data-date'],int(a.get('data-level','0')))
        if tag=='tool-tip': self.tip=a.get('for'); self.buf=[]
    def handle_data(self,data):
        if self.tip: self.buf.append(data)
    def handle_endtag(self,tag):
        if tag=='tool-tip' and self.tip:
            val=''.join(self.buf).strip(); m=re.search(r'([\d,]+)\s+contribution',val,re.I)
            if m: self.tips[self.tip]=int(m[1].replace(',',''))
            elif re.search(r'no contributions?',val,re.I): self.tips[self.tip]=0
            self.tip=None

def public_calendar():
    p=CalendarParser(); p.feed(request(f'https://github.com/users/{USER}/contributions').decode())
    return [(date,p.tips[key],level) for key,(date,level) in p.cells.items() if key in p.tips]

def validate(days):
    days=sorted((dt.date.fromisoformat(d),int(n),int(l)) for d,n,l in days)
    if not 300 <= len(days) <= 380 or any(n<0 or not 0<=l<=4 for d,n,l in days): raise ValueError('Incomplete or invalid contribution data')
    if any((b[0]-a[0]).days!=1 for a,b in zip(days,days[1:])): raise ValueError('Calendar dates are not consecutive')
    return days

def fetch():
    for method in (graphql,public_calendar):
        try: return validate(method())
        except Exception as e: print(f'{method.__name__}: {type(e).__name__}',file=sys.stderr)
    raise SystemExit('Unable to fetch a complete calendar. Existing images were not changed.')

def text(x,y,s,size=16,color=FG,weight='normal',anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="Arial,sans-serif" font-size="{size}" fill="{color}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'

def svg(w,h,title,body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img"><title>{escape(title)}</title><defs><linearGradient id="bg" x2="1" y2="1"><stop stop-color="#091425"/><stop offset="1" stop-color="#14213B"/></linearGradient></defs><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="url(#bg)" stroke="#304765"/>{body}</svg>\n'

def bug_shape():
    return '<g><path d="M-5 -4l-6 -5M5 -4l6 -5M-7 0l-6 0M7 0l6 0M-5 5l-6 5M5 5l6 5" stroke="#A5B4FC" stroke-width="1.5" stroke-linecap="round"/><ellipse rx="7.5" ry="9" fill="#FB7185" stroke="#FECACA"/><path d="M0 -7V8" stroke="#481A38" stroke-width="1.5"/><circle cy="-8" r="4" fill="#818CF8"/><circle cx="-3" cy="-2" r="1.5" fill="#481A38"/><circle cx="3" cy="2" r="1.5" fill="#481A38"/><circle cx="-3" cy="5" r="1.2" fill="#481A38"/></g>'

def streak(days):
    run=best=0
    for _,n,_ in days:
        run=run+1 if n else 0; best=max(best,run)
    recent=days[:-1] if days[-1][1]==0 and days[-1][0]>=dt.datetime.now(dt.timezone.utc).date() else days
    current=0
    for _,n,_ in reversed(recent):
        if not n: break
        current+=1
    total=sum(n for _,n,_ in days)
    body=text(20,29,'CONTRIBUTION STREAK',13,ACCENT,'bold')+text(460,29,'PAST YEAR',11,MUTED,anchor='end')
    body+='<circle cx="240" cy="93" r="42" fill="#122D3D" stroke="#48E3D5" stroke-width="3"/><path d="M160 51V136M320 51V136" stroke="#304765"/>'
    for x,value,label in [(80,total,'Total contributions'),(240,current,'Current streak'),(400,best,'Longest streak')]:
        body+=text(x,100,value,30,FG,'bold','middle')+text(x,155,label,13,ACCENT if x==240 else MUTED,anchor='middle')
    body+=text(240,182,f'{days[0][0]} — {days[-1][0]}  •  streaks in days',11,MUTED,anchor='middle')
    return svg(480,196,'GitHub contribution streak',body)

def activity(days):
    ds=days[-30:]; w=1000; left=66; right=965; top=58; bottom=225
    maxn=max(n for _,n,_ in ds); step=max(1,(maxn+3)//4); ceil=step*4
    body=text(28,33,'CONTRIBUTION ACTIVITY',16,ACCENT,'bold')+text(968,33,'LAST 30 DAYS',12,MUTED,anchor='end')
    pts=[]
    for i in range(5):
        y=bottom-(bottom-top)*i/4; body+=f'<path d="M{left} {y}H{right}" stroke="#304765" stroke-dasharray="3 6"/>'+text(left-12,y+4,i*step,12,MUTED,anchor='end')
    for i,(d,n,l) in enumerate(ds):
        x=left+(right-left)*i/(len(ds)-1); y=bottom-(bottom-top)*n/ceil; pts.append((x,y))
        if i%7==0 or i==len(ds)-1: body+=text(x,251,d.strftime('%b %d'),12,MUTED,anchor='middle')
    coords=' '.join(f'{x:.2f},{y:.2f}' for x,y in pts)
    body+=f'<polygon points="{left},{bottom} {coords} {right},{bottom}" fill="#48E3D5" opacity=".13"/><polyline points="{coords}" stroke="#48E3D5" stroke-width="2.5" fill="none" stroke-linejoin="round"/>'
    for (x,y),(d,n,_) in zip(pts,ds): body+=f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="#818CF8"><title>{d}: {n} contributions</title></circle>'
    return svg(w,270,'Daily GitHub contributions over the last 30 days',body)

def arcade(days):
    offset=(days[0][0].weekday()+1)%7; cells={}; last_week=(offset+len(days)-1)//7
    for i,item in enumerate(days): cells[divmod(i+offset,7)]=item
    # Travel up and down each week, consuming filled cells as the bug reaches them.
    order=[(c,r) for c in range(last_week+1) for r in (range(7) if c%2==0 else range(6,-1,-1)) if (c,r) in cells]
    startx=65; starty=95; spacing=17
    pos=lambda c,r:(startx+c*spacing,starty+r*spacing)
    dur=36; denom=len(order)+2
    body=text(27,32,'CONTRIBUTION ARCADE  /  BUG HUNTER',18,ACCENT,'bold')+text(970,32,'LIVE CALENDAR SNAPSHOT',12,MUTED,anchor='end')+text(27,57,f'{sum(n for _,n,_ in days)} contributions  •  {sum(n>0 for _,n,_ in days)} active days  •  {days[0][0]} to {days[-1][0]}',13,MUTED)
    for r,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]: body+=text(52,starty+r*spacing+4,label,10,MUTED,anchor='end')
    month_seen=set()
    for c,r in order:
        date,n,level=cells[c,r]; x,y=pos(c,r); k=(date.year,date.month)
        if k not in month_seen and date.day<=7:
            month_seen.add(k); body+=text(x,79,date.strftime('%b'),10,MUTED,anchor='middle')
        body+=f'<rect x="{x-6.5}" y="{y-6.5}" width="13" height="13" rx="3" fill="{COLORS[0]}"/>'
    for i,(c,r) in enumerate(order):
        d,n,l=cells[c,r]; x,y=pos(c,r)
        if n:
            at=(i+1)/denom; pre=max(0,at-.0001)
            body+=f'<rect x="{x-6.5}" y="{y-6.5}" width="13" height="13" rx="3" fill="{COLORS[max(1,l)]}"><title>{d}: {n} contributions</title><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{pre:.6f};{at:.6f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
    positions=[pos(*key) for key in order]; positions=[positions[0]]+positions+[positions[-1],positions[-1]]
    vals=';'.join(f'{x} {y}' for x,y in positions)
    body+=f'<g transform="translate({positions[0][0]} {positions[0][1]})"><animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/>{bug_shape()}</g>'
    body+=text(28,243,'Bug eats the lit contribution tiles, then the calendar resets.',12,MUTED)
    for i,col in enumerate(COLORS): body+=f'<rect x="{852+i*17}" y="231" width="13" height="13" rx="3" fill="{col}"/>'
    return svg(1000,260,'Animated ladybug consuming contribution calendar cells',body)

def pending():
    for name,w,h,title in [('streak',480,196,'CONTRIBUTION STREAK'),('activity',1000,270,'CONTRIBUTION ACTIVITY'),('contribution-bug',1000,260,'CONTRIBUTION ARCADE / BUG HUNTER')]:
        body=text(24,33,title,16,ACCENT,'bold')+text(w/2,h/2,'Awaiting first GitHub Actions refresh',20,FG,'bold','middle')+text(w/2,h/2+25,'Actions → Refresh contribution graphics → Run workflow',12,MUTED,anchor='middle')
        if name=='contribution-bug':
            body+=f'<g transform="translate(100 {h-40})"><animateTransform attributeName="transform" type="translate" values="100 {h-40};900 {h-40};100 {h-40}" dur="8s" repeatCount="indefinite"/>{bug_shape()}</g>'
        (ASSETS/f'{name}.svg').write_text(svg(w,h,title,body))

if __name__=='__main__':
    if '--placeholder' in sys.argv: pending()
    else:
        days=fetch()
        outputs={'streak':streak(days),'activity':activity(days),'contribution-bug':arcade(days)}
        for name,data in outputs.items(): (ASSETS/f'{name}.svg').write_text(data)
        print(f'Rendered {len(days)} days of GitHub contributions.')
