"""docs-dev/CODEMAP.md names every source file in src/ and every test in tests/. Run from src/."""
import os,re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m=open(os.path.join(R,'docs-dev','CODEMAP.md')).read()
named=set(re.findall(r'`([^`]+)`',m))
# expand ranges written as `t_labs1.py`–`t_labs4.py`
for pre,lo,hi in re.findall(r'`t_([a-z]+)(\d+)\.py`[–-]`t_[a-z]+(\d+)\.py`',m):
    for i in range(int(lo),int(hi)+1): named.add('t_%s%d.py'%(pre,i))
src=[f for f in os.listdir(os.path.join(R,'src')) if f.endswith(('.js','.py')) or f=='hub.html']
tst=[f for f in os.listdir(os.path.join(R,'tests')) if f.startswith('t_') and f.endswith('.py')]
miss=sorted(f for f in src+tst if f not in named)
assert not miss,'missing from docs-dev/CODEMAP.md: '+', '.join(miss)
print('PASS',len(src),'source files,',len(tst),'tests')
