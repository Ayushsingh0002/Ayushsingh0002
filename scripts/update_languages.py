"""Render public repository language byte totals into a local SVG."""
from collections import Counter
import json, os
from urllib.error import HTTPError
from urllib.parse import quote
from update_contributions import ASSETS, USER, request, text, svg, MUTED, ACCENT

PALETTE=['#48E3D5','#818CF8','#FBBF24','#FB7185','#60A5FA','#C084FC','#94A3B8']
LANG_COLORS={'Python':'#60A5FA','Java':'#FBBF24','Jupyter Notebook':'#FB923C','JavaScript':'#FACC15','HTML':'#FB7185','CSS':'#C084FC','C':'#94A3B8','C#':'#A3E635','C++':'#F472B6','TypeScript':'#38BDF8','Shell':'#34D399'}

def api(path):
    headers={'Accept':'application/vnd.github+json','X-GitHub-Api-Version':'2022-11-28'}
    token=os.getenv('GH_TOKEN')
    if token: headers['Authorization']='Bearer '+token
    url='https://api.github.com'+path
    try: return json.loads(request(url,headers=headers))
    except HTTPError as e:
        if not token or e.code not in (401,403,404): raise
        headers.pop('Authorization')
        return json.loads(request(url,headers=headers))

def collect():
    totals=Counter(); count=0; page=1
    while True:
        repos=api(f'/users/{quote(USER,safe="")}/repos?type=owner&per_page=100&page={page}')
        for repo in repos:
            if repo['fork'] or repo.get('private') or repo['name'].lower()==USER.lower(): continue
            values=api('/repos/'+quote(USER,safe='')+'/'+quote(repo['name'],safe='')+'/languages')
            if not isinstance(values,dict) or any(not isinstance(v,int) or v<0 for v in values.values()): raise ValueError('Invalid language response')
            totals.update(values); count+=1
        if len(repos)<100: break
        page+=1
    return totals,count

def render(totals,count):
    total=sum(totals.values()); body=text(27,34,'MOST USED LANGUAGES',20,ACCENT,'bold')+text(27,57,'Public non-fork repositories • measured by code bytes',13,MUTED)
    if not total:
        body+=text(27,105,'No language data available.' if count is not None else 'Language statistics appear after the first successful workflow.',17,MUTED)
        return svg(1000,145,'Most used languages',body)
    entries=totals.most_common(6)
    other=total-sum(v for _,v in entries)
    if other: entries.append(('Other',other))
    x=28
    for i,(name,value) in enumerate(entries):
        w=944*value/total; color=LANG_COLORS.get(name,PALETTE[i])
        body+=f'<rect x="{x:.3f}" y="78" width="{w:.3f}" height="19" fill="{color}"/>'; x+=w
        cx=28+(i%3)*320; cy=135+(i//3)*36
        body+=f'<circle cx="{cx+6}" cy="{cy-5}" r="5" fill="{color}"/>'+text(cx+18,cy,name,14)+text(cx+290,cy,f'{value/total:.1%}',14,MUTED,anchor='end')
    h=170+36*((len(entries)-1)//3)
    body+=text(28,h-15,f'{count} public repositories • profile repository excluded',12,MUTED)
    return svg(1000,h,'Most used languages by repository code bytes',body)

if __name__=='__main__':
    import sys
    totals,count=(Counter(),None) if '--placeholder' in sys.argv else collect()
    (ASSETS/'languages.svg').write_text(render(totals,count),encoding='utf-8')
    print('Rendered most used languages.')
