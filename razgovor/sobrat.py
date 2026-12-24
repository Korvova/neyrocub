"""Достаёт из записи Claude Code только разговор: слова владельца и ответы. Служебное, вызовы программ и память не берёт.
Запуск: python sobrat.py <запись.jsonl>"""
import sys,json,re,os
SK=re.compile(r'<(system-reminder|task-notification|artifact-view-context|agent-message|artifact-content-authored-by-others|pasted_content_meta|command-[a-z]+|local-command-[a-z]+)\b[^>]*>.*?</\1[^>]*>|<artifact-content-authored-by-others/>',re.S)
out=[];seen=set()
for l in open(sys.argv[1],encoding='utf8'):
    try:d=json.loads(l)
    except:continue
    if d.get('isSidechain') or d.get('isMeta') or d.get('isCompactSummary') or d.get('type') not in('user','assistant'):continue
    c=d.get('message',{}).get('content','')
    p=[c] if isinstance(c,str) else [b.get('text','') for b in c if isinstance(b,dict) and b.get('type')=='text']
    for t in p:
        t=SK.sub('',t).strip()
        if d['type']=='user' and (t.startswith(('This session is being continued','[SYSTEM NOTIFICATION','[Request interrupted','[Image','Another Claude','Caveat:')) or t=='Tool loaded.'):continue
        if d['type']=='assistant': t=re.sub(r'\*\*(.+?)\*\*',r'\1',t)
        if re.search(r'10\.0\.20|AmneziaVPN',t): t='(здесь было про настройку офисной сети, убрано)'
        k=(d['type'],t)
        if not t or k in seen:continue
        seen.add(k);out.append((d.get('timestamp','')[:16].replace('T',' '),'Владелец' if d['type']=='user' else 'Claude',t))
open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'razgovor.md'),'w',encoding='utf8',newline='\n').write('# Наш разговор о нейрокубе\n\nТолько слова владельца и ответы, время по Гринвичу. Собрано `sobrat.py`.\n\n'+'\n\n'.join(f'**{w}, {t}**\n\n{x}' for t,w,x in out)+'\n')
print(len(out),sum(len(x) for *_,x in out))
