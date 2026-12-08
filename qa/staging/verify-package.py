import hashlib,json,pathlib,sys,zipfile
archive=pathlib.Path(sys.argv[1]); dest=pathlib.Path(sys.argv[2])
with zipfile.ZipFile(archive) as z:
    assert z.testzip() is None
    names=z.namelist()
    assert len(names)==len(set(names))
    m=json.loads(z.read('manifest.json'))
    assert m['status']=='QUARANTINED_NOT_FOR_DEPLOYMENT'
    assert set(names)=={'manifest.json'}|{x['path'] for x in m['files']}
    assert sum(bool(x.get('synthetic_demo')) for x in m['files'])==3
    for x in m['files']:
        p=pathlib.PurePosixPath(x['path'])
        assert not p.is_absolute() and '..' not in p.parts
        b=z.read(str(p))
        assert len(b)==x['bytes'] and hashlib.sha256(b).hexdigest()==x['sha256']
        target=dest.joinpath(*p.parts)
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(b)
print('Verified and extracted',len(m['files']),'files from actual ZIP')
