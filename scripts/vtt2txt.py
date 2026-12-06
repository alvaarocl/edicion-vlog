import sys,re
# dedupe youtube auto-sub rolling lines; output "[mm:ss] text" every ~N seconds
path,step=sys.argv[1],float(sys.argv[2]) if len(sys.argv)>2 else 15
txt=open(path,encoding='utf-8').read()
blocks=re.split(r'\n\n',txt); out=[]; seen=set(); cur_t=None; buf=[]; last=-999
def sec(s):h,m,x=s.split(':');return int(h)*3600+int(m)*60+float(x)
for b in blocks:
    m=re.search(r'(\d\d:\d\d:\d\d\.\d+) -->',b)
    if not m: continue
    t=sec(m.group(1))
    for line in b.split('\n')[1:]:
        if '-->' in line: continue
        l=re.sub(r'<[^>]+>','',line).strip()
        if l and l not in seen and l!='[Música]':
            seen.add(l)
            if t-last>=step:
                if buf: out.append(f"[{int(cur_t//60):02d}:{int(cur_t%60):02d}] "+' '.join(buf))
                buf=[];cur_t=t;last=t
            buf.append(l)
if buf: out.append(f"[{int(cur_t//60):02d}:{int(cur_t%60):02d}] "+' '.join(buf))
print('\n'.join(out))
