"""Maintain one visible PROJECT.md at a fixed project location. Run from the skill root."""
from pathlib import Path
import argparse,json,os,re,shutil,tempfile,zipfile
from project_sources import snapshot,changed,digest

import hashlib
from urllib.parse import urlparse

def home():
    return Path(os.environ.get('AERO_FIGURES_HOME',str(Path.home()/'.local/share/aero-figures'))).expanduser().resolve()

def slug(value):
    v=value.strip()
    if v.startswith('git@github.com:'):v=v.split(':',1)[1]
    if '://' in v:
        u=urlparse(v)
        if u.hostname!='github.com':raise ValueError('Expected github.com owner/repo')
        v=u.path
    parts=v.strip('/').split('/')
    if len(parts)<2:raise ValueError('Missing owner or repository')
    org,name=parts[0],parts[1].removesuffix('.git')
    if any(not re.fullmatch(r'[\w.-]+',p) or p in ('.','..') for p in [org,name]):
        raise ValueError('Invalid repository name')
    return org.lower()+'/'+name.lower()

def locate(root=None,github=None,readonly=False):
    # Call on the work host. A supplied checkout must first be verified by the caller.
    base=home()/'projects'
    key=slug(github) if github else None
    shelf=base/'github.com'/key if key else None
    path=Path(root).resolve() if root else None
    if path and not path.is_dir():raise ValueError('Use an existing project root on the work host')
    if not path and not key:raise ValueError('Specify a project root or GitHub identity')
    dedicated=path/'.aero-figures' if path else None
    if path and (dedicated.is_symlink() or (dedicated/'PROJECT.md').is_symlink()):
        raise ValueError('A drawing note must have its own location')
    if path and (dedicated/'PROJECT.md').is_file():return dedicated/'PROJECT.md'
    if key:
        pointer=shelf/'.location'
        if pointer.is_file():
            old=Path(pointer.read_text(encoding='utf-8'))
            if (old.is_absolute() and old.name=='PROJECT.md' and old.is_file() and
                not old.is_symlink() and (old.parent.name=='.aero-figures' or old.parent==shelf)):return old
        if (shelf/'PROJECT.md').exists():return shelf/'PROJECT.md'
    if path:
        fallback=shelf if key else base/'local'/hashlib.sha256(os.fsencode(path)).hexdigest()[:24]
        if (fallback/'PROJECT.md').is_file():return fallback/'PROJECT.md'
        if not readonly and os.access(dedicated if dedicated.exists() else path,os.W_OK):
            return dedicated/'PROJECT.md'
        return fallback/'PROJECT.md'
    return shelf/'PROJECT.md'

def register(github,note):
    if Path(note).is_symlink():raise ValueError('Do not register an alias')
    note=Path(note).resolve()
    if note.parent.name!='.aero-figures' and note.parent!=home()/'projects/github.com'/slug(github):
        raise ValueError('Only register dedicated drawing notes')
    if not note.is_file() or note.name!='PROJECT.md':raise ValueError('Register the existing project note')
    path=home()/'projects/github.com'/slug(github)/'.location'
    path.parent.mkdir(parents=True,exist_ok=True)
    found=locate(github=github)
    if found.exists() and found.resolve()!=note:raise ValueError('Resolve competing notes before changing the pointer')
    with tempfile.NamedTemporaryFile(mode='w',dir=path.parent,delete=False,encoding='utf-8') as tmp:
        tmp.write(str(note))
    os.replace(tmp.name,path)
    return note

def paths(repo,store):
    if Path(store).is_symlink():raise ValueError('No symbolic link for the drawing store')
    repo,store=Path(repo).resolve(),Path(store).resolve()
    inside=store==repo/'.aero-figures'
    if not repo.is_dir() or store==repo or (repo in store.parents and not inside):
        raise ValueError("Use ROOT/.aero-figures or a dedicated external drawing store")
    base=home()/'state'/hashlib.sha256(os.fsencode(store)).hexdigest() if inside else store
    note=store/'PROJECT.md';data=base/'.project-sources.json'
    for p in [note,data,base/'.history']:
        if p.is_symlink():raise ValueError('Managed files cannot be symbolic links')
    return repo,base,note,data

def read(repo,store,scope):
    root,base,note,data=paths(repo,store)
    if not scope.strip():raise ValueError('Specify a non-secret scope')
    if not note.exists() and not data.exists():
        versions=sorted(p for p in base.glob('v*/PROJECT.md') if re.fullmatch(r'v[0-9]{6}',p.parent.name))
        if versions:return dict(status='revisit',note=str(versions[-1]),changed=['legacy location'])
        return dict(status='new',note=str(note))
    if not note.is_file() or not data.is_file():
        return dict(status='revisit',note=str(note),changed=['missing note or unpinned evidence'])
    r=json.loads(data.read_text(encoding='utf-8'))
    delta=changed(root,note,r)
    if r['scope']!=scope:delta.append('scope')
    return dict(status='revisit' if delta else 'reuse',changed=delta,note=str(note))

def save(repo,store,scope,note,assets=()):
    root,base,current,info=paths(repo,store)
    if not scope.strip():raise ValueError('Name the verified revision, entry and configuration or their unknown status')
    owner=root/'PROJECT.md'
    if owner.is_file() and not owner.is_symlink() and (owner.samefile(note) or (current.exists() and owner.samefile(current))
                           or digest(owner)==digest(Path(note))):
        raise ValueError('Source documentation is reference only. Write a separate drawing account.')
    base.mkdir(exist_ok=True,parents=True)
    if current.exists() and not info.exists() and digest(current)!=digest(Path(note)):
        raise ValueError('Read and preserve the existing account. Adopt its current bytes before saving edits.')
    with tempfile.TemporaryDirectory(dir=base) as tmp:
        staged=Path(tmp)/'PROJECT.md'
        shutil.copyfile(note,staged)
        meta=dict(snapshot(root,staged,assets),scope=scope)
        record=Path(tmp)/'record'
        record.write_text(json.dumps(meta,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        if current.is_file() and info.is_file() and digest(current)==meta['project_md'] and json.loads(info.read_text(encoding='utf-8'))==meta:
            return read(root,current.parent,scope)
        if current.exists() or info.exists():
            archive=base/'.history';archive.mkdir(exist_ok=True)
            with zipfile.ZipFile(Path(tmp)/'backup.zip','x',compression=zipfile.ZIP_DEFLATED) as z:
                for p in [current,info]:
                    if p.is_file():z.write(p,p.name)
            archivefile=archive/(digest(Path(tmp)/'backup.zip')+'.zip')
            if not archivefile.exists():os.replace(Path(tmp)/'backup.zip',archivefile)
        # An interrupted write leaves mismatched hashes, so status cannot claim reuse.
        if not current.is_file() or digest(current)!=meta['project_md']:
            current.parent.mkdir(parents=True,exist_ok=True)
            with tempfile.NamedTemporaryFile(dir=current.parent,delete=False) as w:
                w.write(staged.read_bytes())
            if current.is_file():shutil.copymode(current,w.name)
            os.replace(w.name,current)
        os.replace(record,info)
    return read(root,current.parent,scope)
if __name__=='__main__':
    import sys
    if sys.argv[1:2]==['locate']:
        p=argparse.ArgumentParser()
        p.add_argument('--root');p.add_argument('--github');p.add_argument('--read-only',action='store_true')
        a=p.parse_args(sys.argv[2:])
        print(locate(a.root,a.github,a.read_only))
        raise SystemExit
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('action',choices=['status','save'])
    cli.add_argument('repo');cli.add_argument('store');cli.add_argument('--scope',required=True)
    cli.add_argument('--note');cli.add_argument('--asset',action='append',default=[])
    cli.add_argument('--github')
    a=cli.parse_args()
    if not a.scope.strip():cli.error('Specify a scope')
    if a.action=='save' and not a.note:cli.error('Pass --note to save')
    if a.action=='save' and a.github:
        candidate=Path(a.store).resolve()
        if candidate.name!='.aero-figures' and candidate!=home()/'projects/github.com'/slug(a.github):
            cli.error('Use a dedicated drawing location for registration')
        prior=locate(github=a.github)
        if prior.is_file() and prior.resolve()!=(Path(a.store)/'PROJECT.md').resolve():
            cli.error('This project has a registered note. Reuse it or reconcile the two paths first.')
    answer=save(a.repo,a.store,a.scope,a.note,a.asset) if a.action=='save' else read(a.repo,a.store,a.scope)
    if a.action=='save' and a.github:register(a.github,answer['note'])
    print(json.dumps(answer,ensure_ascii=False))
    raise SystemExit(0 if answer['status']=='reuse' else 1)
