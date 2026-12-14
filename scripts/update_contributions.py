"""Render a repository-owned bug arcade SVG from GitHub contribution data; stdlib only."""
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

def arcade(days, demo=False):
    offset=(days[0][0].weekday()+1)%7; cells={}; last_week=(offset+len(days)-1)//7
    for i,item in enumerate(days): cells[divmod(i+offset,7)]=item
    # Alternate five-column vertical and horizontal sweeps. Every move is
    # between adjacent grid squares, including turns and empty edge squares.
    order=[]
    top=True
    for block,start in enumerate(range(0,last_week+1,5)):
        cols=list(range(start,min(start+5,last_week+1)))
        rows=list(range(7)) if top else list(range(6,-1,-1))
        if block%2==0:
            order.extend((c,r) for j,c in enumerate(cols) for r in (rows if j%2==0 else rows[::-1]))
        else:
            order.extend((c,r) for j,r in enumerate(rows) for c in (cols if j%2==0 else cols[::-1]))
        top=order[-1][1]==0
    assert len(set(order))==len(order)
    assert all(abs(a[0]-b[0])+abs(a[1]-b[1])==1 for a,b in zip(order,order[1:]))
    startx=65; starty=95; spacing=17
    pos=lambda c,r:(startx+c*spacing,starty+r*spacing)
    dur=64; denom=len(order)+2
    body=text(27,32,'BUG ARCADE  /  LEVEL 01',19,ACCENT,'bold')+text(970,32,'DEMO • SAMPLE TILES' if demo else 'AUTO-PLAY • GITHUB CALENDAR',12,MUTED,anchor='end')+text(27,57,'Move up, down, left and right  /  collect every glowing tile',13,MUTED)
    body+='<rect x="57" y="86" width="918" height="121" rx="8" fill="none" stroke="#304765" stroke-dasharray="3 5"/>'
    for r,label in [(1,'Mon'),(3,'Wed'),(5,'Fri')]: body+=text(52,starty+r*spacing+4,label,10,MUTED,anchor='end')
    month_seen=set()
    for c,r in order:
        if (c,r) not in cells: continue
        date,n,level=cells[c,r]; x,y=pos(c,r); k=(date.year,date.month)
        if k not in month_seen and date.day<=7:
            month_seen.add(k); body+=text(x,79,date.strftime('%b'),10,MUTED,anchor='middle')
        body+=f'<rect x="{x-6.5}" y="{y-6.5}" width="13" height="13" rx="3" fill="{COLORS[0]}"/>'
    for i,(c,r) in enumerate(order):
        if (c,r) not in cells: continue
        d,n,l=cells[c,r]; x,y=pos(c,r)
        if n:
            at=(i+1)/denom; pre=max(0,at-.0001)
            body+=f'<rect x="{x-6.5}" y="{y-6.5}" width="13" height="13" rx="3" fill="{COLORS[max(1,l)]}"><title>{d}: {n} contributions</title><animate attributeName="opacity" values="1;1;0;0" keyTimes="0;{pre:.6f};{at:.6f};1" dur="{dur}s" repeatCount="indefinite"/></rect>'
    positions=[pos(*key) for key in order]; positions=[positions[0]]+positions+[positions[-1],positions[-1]]
    vals=';'.join(f'{x} {y}' for x,y in positions)
    import math
    angles=[]
    for a,b in zip(positions,positions[1:]):
        dx,dy=b[0]-a[0],b[1]-a[1]
        angles.append(str(round(math.degrees(math.atan2(dx,-dy)))) if dx or dy else (angles[-1] if angles else '180'))
    if len(angles)>1: angles[0]=angles[1]
    angles.append(angles[-1])
    rotations=';'.join(angles)
    body+=f'<g transform="translate({positions[0][0]} {positions[0][1]})"><animateTransform attributeName="transform" type="translate" values="{vals}" dur="{dur}s" repeatCount="indefinite"/><g transform="rotate({angles[0]})"><animateTransform attributeName="transform" type="rotate" calcMode="discrete" values="{rotations}" dur="{dur}s" repeatCount="indefinite"/>{bug_shape()}</g></g>' 
    body+=text(28,243,'DEMO — real calendar appears after the first successful workflow.' if demo else 'GAME LOOP  /  Eat • Reset • Repeat',12,MUTED)
    body+='<rect x="675" y="233" width="150" height="8" rx="4" fill="#304765"/><rect x="675" y="233" width="0" height="8" rx="4" fill="#48E3D5"><animate attributeName="width" from="0" to="150" dur="64s" repeatCount="indefinite"/></rect>'
    for i,col in enumerate(COLORS): body+=f'<rect x="{852+i*17}" y="231" width="13" height="13" rx="3" fill="{col}"/>'
    return svg(1000,260,'Animated ladybug consuming contribution calendar cells',body)

def pending():
    # A visibly labeled, fictional preview. Never claim these are the user's contributions.
    start=dt.date(2025,1,5)
    days=[]
    for i in range(365):
        level=(i*17+i//7*11)%5 if (i*13+i//7)%9<5 else 0
        days.append((start+dt.timedelta(days=i),level,level))
    (ASSETS/'contribution-bug.svg').write_text(arcade(days,demo=True),encoding='utf-8')

if __name__=='__main__':
    if '--placeholder' in sys.argv: pending()
    else:
        days=fetch()
        (ASSETS/'contribution-bug.svg').write_text(arcade(days),encoding='utf-8')
        print(f'Rendered {len(days)} days of GitHub contributions.')
