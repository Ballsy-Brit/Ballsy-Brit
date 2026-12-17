"""Run from your repo root: creates assets/NAME-light.svg from each dark assets/NAME.svg
by swapping GitHub dark-theme colors for GitHub light-theme colors."""
import re, glob
MAP = {'58A6FF':'0969DA','0D1117':'FFFFFF','161B22':'F6F8FA','21262D':'EAEEF2','30363D':'D0D7DE',
       '3FB950':'1A7F37','F2CC60':'9A6700','F85149':'CF222E','8B949E':'57606A','484F58':'8C959F',
       'E6EDF3':'1F2328','C9D1D9':'24292F'}
pat = re.compile(r'(?i)#(' + '|'.join(MAP) + r')\b')
for f in glob.glob('assets/*.svg'):
    if f.endswith('-light.svg'): continue
    t = open(f, encoding='utf-8').read()
    open(f[:-4] + '-light.svg', 'w', encoding='utf-8').write(pat.sub(lambda m: '#' + MAP[m.group(1).upper()], t))
    print('wrote', f[:-4] + '-light.svg')
