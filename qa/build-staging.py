"""Build a quarantined, non-deployable core staging candidate."""
import hashlib, json, pathlib, shutil, sys, zipfile
root=pathlib.Path(__file__).resolve().parents[1]
out=pathlib.Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
stage=out/'site'
stage.mkdir(exist_ok=False)
policy=json.loads((root/'qa/staging-allowlist.json').read_text())
manifest=[]
for name in policy['core_files']:
    src=root/name
    assert src.is_file() and not src.is_symlink() and src.resolve().is_relative_to(root)
    data=src.read_bytes()
    dest=stage/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
    manifest.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
# Explicit holding pages prevent broken navigation without publishing unreviewed modules.
for name in policy['held_routes']:
    dest=stage/name
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text('<!doctype html><html lang="th"><meta charset="utf-8"><meta name="robots" content="noindex"><title>Staging review pending</title><h1>โมดูลนี้รอตรวจสอบก่อนเผยแพร่</h1><p>ชุดทดสอบเท่านั้น ไม่ใช่ระบบงานจริง</p></html>',encoding='utf-8')
    data=dest.read_bytes()
    manifest.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'holding_page':True})
for name,source in policy.get('demo_routes',{}).items():
    src=root/source
    assert src.is_file() and not src.is_symlink() and src.resolve().is_relative_to(root)
    dest=stage/name
    assert not dest.exists() and dest.resolve().is_relative_to(stage)
    dest.parent.mkdir(parents=True,exist_ok=True)
    data=src.read_bytes()
    dest.write_bytes(data)
    manifest.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'synthetic_demo':True})
actual={p.relative_to(stage).as_posix() for p in stage.rglob('*') if p.is_file()}
assert actual=={x['path'] for x in manifest}
(out/'manifest.json').write_text(json.dumps({'status':'QUARANTINED_NOT_FOR_DEPLOYMENT','files':manifest,'release_blockers':policy['release_blockers']},ensure_ascii=False,indent=2))
with zipfile.ZipFile(out/'clean-staging-candidate.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(actual): z.write(stage/p,p)
    z.write(out/'manifest.json','manifest.json')
print('Demo routes:',len(policy.get('demo_routes',{})))
print('Core candidate:',len(policy['core_files']),'files;',len(policy['held_routes']),'holding routes. NOT FOR DEPLOYMENT.')
