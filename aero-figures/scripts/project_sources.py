"""Local evidence pointers for an agent-authored PROJECT.md. Never import or run a repository."""
from pathlib import Path
import argparse, ast, hashlib, json, os, re, shlex
from collections import defaultdict,deque

CODE=set('.py .sh .bash .slurm .sbatch .R .r .jl .m .c .h .cpp .cc .cu .f90 .rs .go .java .ts .js'.split())
CONFIG=set('.yaml .yml .json .toml .ini .cfg'.split())
SKIP=set('.git .venv venv .cache __pycache__ node_modules .tox .pytest_cache vendor dist build target'.split())
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as fp:
        for block in iter(lambda:fp.read(1024*1024),b''):h.update(block)
    return h.hexdigest()

def path(root,name):
    rel=Path(name)
    if not name or rel.is_absolute() or '..' in rel.parts:raise ValueError('Use a repository-relative path')
    p=root
    for s in rel.parts:
        p=p/s
        if p.is_symlink():raise ValueError('Symlink not supported: '+str(name))
    if not p.is_file():raise ValueError('Missing source: '+str(name))
    return p

def inventory(root):
    for base,dirs,files in os.walk(root,followlinks=False):
        dirs[:]=sorted(x for x in dirs if x not in SKIP and not x.startswith('.') and not (Path(base)/x).is_symlink())
        for f in sorted(files):
            p=Path(base)/f
            if f.startswith('.') or p.is_symlink() or not p.is_file():continue
            if p.suffix in CODE|CONFIG or f in ('Makefile','Snakefile'):
                yield p.relative_to(root).as_posix()

def tokens(node):
    try:return ast.unparse(node)[:110]
    except Exception:return '?'

def scan(root,entries=(),terms=(),limit=45):
    root=Path(root).resolve()
    if not root.is_dir():raise ValueError("Missing repository")
    names=list(inventory(root))
    if limit<1:raise ValueError('Choose a positive display limit')
    rows=[];warnings=[];order={}
    for e in entries:
        if e not in names:raise ValueError('Entry absent from discovery: '+e)
    queue=deque(entries or names)
    scheduled=set(queue)
    linked=set()
    suffix=defaultdict(list)
    for n in names:
        parts=n.split('/')
        for i in range(len(parts)):suffix['/'.join(parts[i:])].append(n)
    def add(name,line,kind,what):
        rows.append((name,line,kind,what[:130]))
    def link(f,i,value,kind='reference'):
        value=value[2:] if value.startswith('./') else value
        if not value or value.startswith('/') or '..' in value.split('/'):return
        candidates=suffix.get(value,[])
        if len(candidates)==1:
            d=candidates[0]
            if d==f:return
            if entries and (f,i,d,kind) not in linked:
                add(f,i,kind,d)
                linked.add((f,i,d,kind))
            if d not in scheduled:
                scheduled.add(d)
                queue.append(d)
        elif len(candidates)>1:add(f,i,'ambiguous',value)
    while queue:
        f=queue.popleft()
        order[f]=len(order)
        p=path(root,f)
        if p.stat().st_size>2000000:
            warnings.append(f+' too large for discovery')
            continue
        try:s=p.read_text('utf-8')
        except UnicodeError:warnings.append(f+' non UTF-8');continue
        ext=p.suffix
        if ext in CONFIG:
            kind='run record candidate' if re.search(r'(^|/)(manifest|run|params|metadata)[_.]',f,re.I) else 'config'
            add(f,1,kind,'inspect effective values')
            if ext=='.json' and kind.startswith('run'):
                try:data=json.loads(s)
                except ValueError:warnings.append(f+' invalid JSON');continue
                if isinstance(data,dict):
                    for key in ('command','argv','entry','launcher','config','script'):
                        value=data.get(key)
                        if not value:continue
                        try:args=shlex.split(value) if isinstance(value,str) else value
                        except ValueError:continue
                        if not isinstance(args,list):continue
                        line=next((i for i,t in enumerate(s.splitlines(),1) if '"'+key+'"' in t),1)
                        for arg in args:
                            if isinstance(arg,str):
                                arg=arg.split('=',1)[-1] if arg.startswith('-') else arg
                                if Path(arg).suffix in CODE|CONFIG:link(f,line,arg,key)
            continue
        if ext!='.py':
            for i,line in enumerate(s.splitlines(),1):
                if not line.strip() or line.lstrip().startswith('#'):continue
                if re.search(r'\b(main|srun|mpirun|torchrun|python[0-9.]*|sbatch|Rscript|julia)\b',line):
                    add(f,i,'launch candidate','inspect arguments and working directory')
                for name in re.findall(r'[\w./-]+\.(?:py|sh|ya?ml|json|toml|jl|R)\b',line):link(f,i,name,'launch or config')
            continue
        import warnings as diagnostics
        try:
            with diagnostics.catch_warnings():
                diagnostics.simplefilter('ignore',SyntaxWarning)
                t=ast.parse(s)
        except (SyntaxError,ValueError,RecursionError):
            warnings.append(f+' cannot parse');continue
        for x in ast.walk(t):
            i=getattr(x,'lineno',1)
            if isinstance(x,ast.If):
                test=tokens(x.test)
                if (isinstance(x.test,ast.Compare) and len(x.test.ops)==1 and isinstance(x.test.ops[0],ast.Eq)
                        and {tokens(x.test.left),tokens(x.test.comparators[0])}=={'__name__',"'__main__'"}):
                    add(f,i,'entry','main guard')
                elif any(a.lower() in test.lower() for a in terms):add(f,i,'branch','check condition')
            if isinstance(x,(ast.ClassDef,ast.FunctionDef,ast.AsyncFunctionDef)):
                if re.search('forward|simulate|^main$|^run$|predict|plot|render|train|evaluate|sample|^fit$|__call__|rollout',x.name,re.I) or any(a.lower() in x.name.lower() for a in terms):
                    add(f,i,'definition',x.name+' through L'+str(x.end_lineno))
            if isinstance(x,(ast.Import,ast.ImportFrom)):
                mods=[a.name for a in x.names] if isinstance(x,ast.Import) else [x.module or '']
                if isinstance(x,ast.ImportFrom):mods.extend(((x.module+'.') if x.module else '')+a.name for a in x.names)
                for m in mods:
                    if m and m!='*':link(f,i,m.replace('.','/')+'.py','import')
            if isinstance(x,ast.Call):
                op=tokens(x.func)
                if not re.fullmatch(r'[\w.]+',op):continue
                last=op.split('.')[-1]
                if last in ('savefig','imwrite','save','savetxt','savez','to_csv','write_csv','to_netcdf','dump','write_text','to_parquet'):add(f,i,'producer candidate',op)
                elif last in ('open','read','read_csv','load','loadtxt','load_state_dict','loadmat','open_dataset','read_parquet'):add(f,i,'I/O',op)
                elif last in ('parse_args','parse_known_args','import_module','getattr','eval','instantiate','compose','merge'):add(f,i,'dispatch or override',op)
                elif last=='add_argument' and x.args and isinstance(x.args[0],ast.Constant):
                    flag=str(x.args[0].value)
                    if re.search('model|mode|config|cfg|run|data|input|output|resume|checkpoint',flag):add(f,i,'override',flag)
                elif last in ('fit','predict','train','forward','sample','step','evaluate') or any(a.lower() in op.lower() for a in terms):add(f,i,'call',op)
            if isinstance(x,ast.Constant) and isinstance(x.value,str) and len(x.value)<200 and '\n' not in x.value and Path(x.value).suffix in CONFIG:link(f,i,x.value,'literal')
    picks=rows
    def score(row):
        f,i,k,t=row
        priority=0 if k in ('entry','launch candidate','run record candidate','command','script','launcher') else 1 if any(a.lower() in t.lower() for a in terms) else 2
        return (priority,order.get(f,0) if entries else 0,f,i,k)
    picks.sort(key=score)
    return dict(scope='Static leads only. Imports, literal paths and defaults are not executed transfers. Check dynamic dispatch and real outputs.',
                files=len(names),inspected=len(order),reached=list(order) if entries else [],total=len(picks),omitted=max(0,len(picks)-limit),
                leads=['%s:L%d | %s | %s'%r for r in picks[:limit]],warnings=warnings)

LINK=re.compile(r'\[([^\[\]\n]+):L([1-9]\d*)(?:-L?([1-9]\d*))?\]')
def snapshot(root,note,assets=()):
    root=Path(root).resolve()
    data=Path(note).read_text(encoding='utf-8')
    matches=LINK.findall(data)
    if not matches:raise ValueError('Use evidence links such as [driver.py:L4-L8]')
    hashes={}
    for name,a,b in matches:
        p=path(root,name)
        if not 1<=int(a)<=int(b or a)<=len(p.read_text('utf-8').splitlines()):
            raise ValueError('Bad line range for '+name)
        hashes[name]=digest(p)
    for name in assets:hashes[name]=digest(path(root,name))
    return dict(project_md=digest(Path(note)),anchors=len(matches),assets=list(assets),sha256=hashes)

def changed(root,note,record):
    delta=[]
    if digest(Path(note))!=record['project_md']:delta.append('PROJECT.md')
    for name,old in record['sha256'].items():
        try:same=digest(path(Path(root).resolve(),name))==old
        except ValueError:same=False
        if not same:delta.append(name)
    return delta

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='action',required=True)
    p=sub.add_parser('scan')
    p.add_argument('root')
    p.add_argument('--entry',action='append',default=[])
    p.add_argument('--find',action='append',default=[])
    p.add_argument('--limit',type=int,default=45)
    for act in ('pin','check'):
        p=sub.add_parser(act)
        p.add_argument('root');p.add_argument('note',type=Path);p.add_argument('record',type=Path)
        if act=='pin':p.add_argument('--asset',action='append',default=[])
    a=cli.parse_args()
    if a.action=='scan':print(json.dumps(scan(a.root,a.entry,a.find,a.limit),ensure_ascii=False,indent=2))
    elif a.action=='pin':
        result=snapshot(a.root,a.note,a.asset)
        with a.record.open('x',encoding='utf-8') as file:json.dump(result,file,ensure_ascii=False,indent=2)
    else:
        diff=changed(a.root,a.note,json.loads(a.record.read_text(encoding='utf-8')))
        print(json.dumps(dict(changed=diff),ensure_ascii=False))
        raise SystemExit(bool(diff))
