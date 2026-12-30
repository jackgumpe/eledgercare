"""Read-only eLedgerCare inventory. No fetch or write operations. Run from the clean product root."""
import collections
import json
import hashlib
import os
from pathlib import Path
import subprocess as sp
import sys
from datetime import datetime,timezone

repo=Path("/home/eledgercare/dev/eledgercare")
assert Path.cwd()==repo
def git(*cmd,cwd=repo):
    return sp.check_output(["git","--no-optional-locks","-c","gc.auto=0",*cmd],text=True,cwd=cwd).strip()

def size(path):
    return int(sp.check_output(["du","-s","-B1","--",str(path)],text=True).split()[0])

assert git("remote","get-url","origin")=="https://github.com/jackgumpe/eledgercare.git"
pin=git("rev-parse","HEAD")
assert git("branch","--show-current")=="coordination/bootstrap"
assert not git("status","--porcelain","-uall")
now=datetime.now(timezone.utc).isoformat(timespec='seconds')
local={}
track={}
remote=dict()
for line in git("ls-remote","--heads","origin").splitlines():
    oid,ref=line.split()
    remote[ref.removeprefix("refs/heads/")]=oid
for line in git("for-each-ref","--format=%(refname) %(objectname)","refs/heads/","refs/remotes/origin/").splitlines():
    ref,oid=line.split()
    if ref.startswith("refs/heads/"):
        local[ref[11:]]=oid
    elif ref!="refs/remotes/origin/HEAD":
        track[ref.removeprefix("refs/remotes/origin/")]=oid

assert local["coordination/bootstrap"]==remote["coordination/bootstrap"]==pin
merged=set(git("rev-list",pin).splitlines())
tips={}
for oid in set(local.values())|set(remote.values())|set(track.values()):
    if oid in merged:
        tips[oid]=dict(merge_base=oid,unique=0)
    else:
        p=sp.run(["git","--no-optional-locks","cat-file","-e",oid+"^{commit}"])
        tips[oid]=dict(merge_base=git("merge-base","--all",oid,pin),unique=int(git("rev-list","--count",pin+".."+oid))) if not p.returncode else None
assert git("rev-parse","HEAD")==pin
work=[]
for row in git("worktree","list","--porcelain").split("\n\n"):
    data={line.partition(" ")[0]:line.partition(" ")[2] for line in row.splitlines()}
    path=Path(data["worktree"])
    root=path==repo
    assert root or path.parent==repo.parent/"eledgercare-worktrees" or (path.parent.parent==Path("/dev/shm") and path.parent.name.startswith("eld-wp"))
    name=data.get("branch","").removeprefix("refs/heads/")
    oid=data.get("HEAD")
    x=dict(name=path.name,branch=name,head=oid,ram=str(path).startswith("/dev/shm/"),locked="locked" in data,
           prunable="prunable" in data,merged=oid in merged,published=remote.get(name)==oid,present=path.exists(),root=root)
    if x["present"] and not root:
        assert path.resolve()==path and (path/".git").is_file() and Path(git("rev-parse","--path-format=absolute","--git-common-dir",cwd=path))==repo/".git"
        changed=git("status","--porcelain=v1","--untracked-files=all","--ignored=matching",cwd=path).splitlines()
        x.update(dirty=len([k for k in changed if not k.startswith(("??","!!"))]),
                 untracked=sum(k.startswith("??") for k in changed),ignored=sum(k.startswith("!!") for k in changed),
                 bytes=size(path))
    work.append(x)
data=git("rev-list","--objects","--all")
rows=sp.check_output(["git","--no-optional-locks","cat-file","--batch-check=%(objecttype) %(objectsize) %(objectname) %(rest)"],input=data+"\n",text=True).splitlines()
big=sorted([(int(n),name,oid) for line in rows if line.startswith('blob ') for _,n,oid,name in [line.split(" ",3)]], reverse=True)[:10]
evidence={}
for path in sorted(Path("docs/coordination").glob("WP-*/SHA256SUMS")):
    count=0
    failed=[]
    for line in path.read_text().splitlines():
        key,_,name=line.partition("  ")
        if not name:continue
        where=(Path("research/workspace-lla")/name) if path.parent.name=="WP-0099" else Path(name)
        assert where.resolve().is_relative_to(repo)
        if not where.is_file() or hashlib.sha256(where.read_bytes()).hexdigest()!=key:
            failed.append(name)
        count+=1
    evidence[str(path.parent.name)]=dict(entries=count,failed=failed)
assert git("rev-parse","HEAD")==pin
report=dict(snapshot=pin,utc=now,local=local,remote=remote,tracking=track,tips=tips,worktrees=work,
            manifests=evidence,big=big,object_store_bytes=size(".git/objects"),
            object_metadata_bytes=size(".git/worktrees"),tags=git("tag","--list").splitlines(),
            reports=len(git("ls-files","docs/agent-reports/*/WP-*/*.md").splitlines()),
            report_deletions_or_modifications=git("log","--format=%H","--no-merges","--diff-filter=MD","--","docs/agent-reports/*/WP-*/*.md").splitlines())
print(json.dumps(report,sort_keys=True,indent=2))
