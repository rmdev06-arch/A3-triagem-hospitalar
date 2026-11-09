"""Local gate. Reports categories and paths only, never matched values."""
import argparse
import re
import subprocess
from pathlib import Path

RULES = {
    "private-key": re.compile(rb"-----BEGIN (?:[A-Z ]+ )?PRIVATE KEY-----"),
    "provider-token": re.compile(rb"(?:gh[pousr]_|github_pat_|sk_live_|sk-proj-|xox[baprs]-|sb_secret_)[A-Za-z0-9_-]{14,}|(?:AKIA|ASIA)[A-Z0-9]{16}"),
    "jwt": re.compile(rb"eyJ[A-Za-z0-9_-]{9,}\.[A-Za-z0-9_-]{9,}\.[A-Za-z0-9_-]{9,}"),
    "credential-dsn": re.compile(rb"(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^/\s:@]+:[^/\s@]+@"),
}
DENIED = re.compile(r"(?i)(^|/)(\.env(?:\..*)?|secrets\.toml|\.vercel|\.openai|backups?)(/|$)|\.(db|sqlite3?|db-wal|db-shm|log|p12|pem|key)$")
EXAMPLES = {".env.example", ".env.local.example"}

def git(root, *args):
    return subprocess.run(["git","-C",str(root),*args],capture_output=True,check=True).stdout

def findings(name, data):
    result=[]
    if DENIED.search(name) and Path(name).name not in EXAMPLES:
        result.append(("sensitive-file",name))
    result.extend((rule,name) for rule,pattern in RULES.items() if pattern.search(data))
    return result

def scan(root):
    hits=set()
    checked=0
    names=git(root,"ls-files","-z").decode().split("\0")
    for name in filter(None,names):
        file=root/name
        if file.is_file():
            checked+=1
            hits.update(findings(name,file.read_bytes()))
    objects=git(root,"rev-list","--all","--objects").decode().splitlines()
    for row in objects:
        oid,_,name=row.partition(" ")
        if not name: continue
        if git(root,"cat-file","-t",oid).strip()!=b"blob": continue
        checked+=1
        hits.update(findings(name,git(root,"cat-file","blob",oid)))
    for rule,name in sorted(hits):
        print(rule+" | "+name)
    print(str(checked)+" file/object checks; "+str(len(hits))+" findings.")
    return 1 if hits else 0

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("directory",nargs="?",default=".")
    args=parser.parse_args()
    raise SystemExit(scan(Path(args.directory).resolve()))
