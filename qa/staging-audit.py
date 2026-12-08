import subprocess, re, pathlib, sys, json, hashlib, shutil
out=pathlib.Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
def git(*args): return subprocess.check_output(['git',*args])
patterns={
 'private-key':rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----',
 'github-token':rb'(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{40,})',
 'google-key':rb'AIza[A-Za-z0-9_-]{35}',
 'openai-key':rb'sk-[A-Za-z0-9_-]{24,}',
 'aws-key':rb'(?:AKIA|ASIA)[A-Z0-9]{16}',
 'credential-literal':rb'''(?i)(?:password|passwd|api[_-]?key|client[_-]?secret|access[_-]?token)\s*[:=]\s*["'][^"'\r\n]{8,}["']''',
 'private-ip':rb'\b(?:192\.168\.\d{1,3}\.\d{1,3}|10\.\d{1,3}\.\d{1,3}\.\d{1,3}|172\.(?:1[6-9]|2\d|3[01])\.\d{1,3}\.\d{1,3})\b'
}
# Report only object IDs and categories, never matched values.
findings=[]; count=0; skipped=[]
for line in git('rev-list','--objects','--all').splitlines():
    parts=line.split(b' ',1); oid=parts[0].decode()
    if git('cat-file','-t',oid).strip()!=b'blob': continue
    size=int(git('cat-file','-s',oid))
    if size>20*1024*1024: skipped.append({'object':oid,'bytes':size}); continue
    data=git('cat-file','blob',oid); count+=1
    for name,pat in patterns.items():
        if re.search(pat,data): findings.append({'object':oid,'category':name})
paths=git('ls-files','-z').decode().split('\0')
images=[p for p in paths if p.lower().endswith(('.png','.jpg','.jpeg','.webp','.gif','.svg'))]
scripts=[p for p in paths if p.endswith(('.js','.html','.svg')) and not p.startswith('qa/')]
inventory=[]
for p in images:
    b=pathlib.Path(p).read_bytes()
    inventory.append({'path':p,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest(),'metadata_marker':any(x in b for x in (b'Exif',b'GPSLatitude',b'XML:com.adobe.xmp',b'iTXt',b'tEXt'))})
network=[]
for p in scripts:
    b=pathlib.Path(p).read_bytes()
    flags=[k for k,v in {'network-call':rb'\b(?:fetch|XMLHttpRequest|WebSocket|sendBeacon)\s*\(', 'storage':rb'\b(?:localStorage|indexedDB)\b','html-sink':rb'\.innerHTML\s*=','external-script':rb'<script[^>]+src=["\']https?://'}.items() if re.search(v,b,re.I)]
    if flags: network.append({'path':p,'review_flags':flags})
report={'commit':git('rev-parse','HEAD').decode().strip(),'historical_blobs_scanned':count,'skipped_large_blobs':skipped,'findings':findings,'images':inventory,'script_review_flags':network,'status':'REVIEW_REQUIRED','note':'Heuristic scan only; manual image/content and origin review required. No deployment.'}
(out/'audit.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('Scanned',count,'blobs; findings',len(findings),'images',len(images),'manual review required')
if findings or skipped: sys.exit(1)
