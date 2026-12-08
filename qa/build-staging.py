"""Build a quarantined, non-deployable core staging candidate."""
import hashlib, json, pathlib, shutil, sys, zipfile
root=pathlib.Path(__file__).resolve().parents[1]
out=pathlib.Path(sys.argv[1]).resolve()
out.mkdir(parents=True,exist_ok=True)
stage=out/'site'
stage.mkdir(exist_ok=False)
policy=json.loads((root/'qa/staging-allowlist.json').read_text())
manifest=[]
def safe_destination(name):
    if not isinstance(name, str) or not name or '\\' in name:
        raise ValueError('Invalid staging path')
    rel = pathlib.PurePosixPath(name)
    if rel.is_absolute() or any(part in ('..', '.') for part in name.split('/')) or ':' in name:
        raise ValueError('Unsafe staging path: '+name)
    dest = stage / rel
    if not dest.resolve().is_relative_to(stage.resolve()) or dest.exists():
        raise ValueError('Unsafe or duplicate staging destination: '+name)
    for parent in (dest, *dest.parents):
        if parent == stage:
            break
        if parent.is_symlink():
            raise ValueError('Symlink staging destination: '+name)
    return dest

# Public Learning copies only: originals and certified baselines stay unchanged.
public_modules = {
    'festival/index.html', 'food-video/index.html',
    'cinematic-intro/index.html', 'cinematic-outro/index.html',
    'learning/ui-components/index.html', 'smart-finance/index.html',
    'smart-3d-visual/index.html', 'smart-infographic/index.html',
}
notice = '<aside role="note" style="padding:12px;margin:12px;border:1px solid #b49a58;border-radius:8px">เพื่อการเรียนรู้เท่านั้น ใช้ข้อมูลสาธารณะหรือข้อมูลสมมติและภาพที่ได้รับอนุญาต ห้ามใส่ข้อมูลส่วนบุคคล ข้อมูลราชการที่ไม่เปิดเผย หรือข้อมูลการเงินจริง ตรวจสอบก่อนคัดลอกไปยัง AI ภายนอก</aside>'
import re
for name in policy['core_files']:
    src=root/name
    assert src.is_file() and not src.is_symlink() and src.resolve().is_relative_to(root)
    data=src.read_bytes()
    if name in public_modules:
        html=data.decode('utf-8')
        html,n=re.subn(r'(<body\b[^>]*>)',lambda m:m.group(1)+notice,html,count=1,flags=re.I)
        # Two legacy HTML documents use an implicit body after their style block.
        if n == 0 and name in {'festival/index.html', 'smart-infographic/index.html'}:
            html,n=re.subn(r'(</style>\s*)(?=<main\b)',lambda m:m.group(1)+notice,html,count=1,flags=re.I)
        if n != 1: raise ValueError('Missing safe notice insertion point: '+name)
        data=html.encode('utf-8')
    dest=safe_destination(name)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_bytes(data)
    manifest.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)})
# Explicit holding pages prevent broken navigation without publishing unreviewed modules.
for name in policy['held_routes']:
    dest=safe_destination(name)
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text('<!doctype html><html lang="th"><meta charset="utf-8"><meta name="robots" content="noindex"><title>Staging review pending</title><h1>โมดูลนี้รอตรวจสอบก่อนเผยแพร่</h1><p>ชุดทดสอบเท่านั้น ไม่ใช่ระบบงานจริง</p></html>',encoding='utf-8')
    data=dest.read_bytes()
    manifest.append({'path':name,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'holding_page':True})
for name,source in policy.get('demo_routes',{}).items():
    src=root/source
    assert src.is_file() and not src.is_symlink() and src.resolve().is_relative_to(root)
    dest=safe_destination(name)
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
