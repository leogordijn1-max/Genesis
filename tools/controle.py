"""Controleer projectstructuur en optioneel een afzonderlijke reviewmap."""
import json,sys,math,struct
from pathlib import Path
root=Path(__file__).resolve().parents[1]
def check(ok,why):
    if not ok: raise SystemExit('FOUT: '+why)
index=(root/'docs/skills.md').read_text(encoding='utf8')
skills=list(root.glob('.claude/skills/*/SKILL.md'))
check(len(skills)>=11,'Ontbrekende skills')
for p in skills:
    name=p.parent.name
    s=p.read_text(encoding='utf8')
    check(s.startswith('---\nname: '+name+'\n') and 'description: ' in s and 'disable-model-invocation: true\n---' in s,name)
    check('/'+name+'/' in index, 'Geen indexverwijzing voor '+name)
for f in ['CLAUDE.md','README.md','docs/route.md','tools/vormcheck.py']:
    check((root/f).is_file(),f)
print(len(skills),'skills en projectbestanden gevonden')
if len(sys.argv)>1:
    path=Path(sys.argv[1])
    r=json.loads((path/'report.json').read_text(encoding='utf8'))
    check(r['meshes']>0 and max(r['bbox'])>0 and r['issues']==[],'Scène of beeldcontrole')
    for key in ('front','back','side','threequarter'):
        t=r['seconds'][key]
        check(math.isfinite(t) and t>=0,key)
        b=(path/(key+'.png')).read_bytes()
        check(b[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack('>II',b[16:24])==(480,480) and b[-8:-4]==b'IEND',key)
    print('Vier beelden en meetrapport OK')
