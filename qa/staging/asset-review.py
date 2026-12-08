import json,pathlib,sys,subprocess,hashlib,zipfile,xml.etree.ElementTree as ET
from PIL import Image
def raster_metadata(p):
    row={}
    with Image.open(p) as im:
        im.verify()
    with Image.open(p) as im:
        exif=im.getexif()
        row.update(format=im.format,size=list(im.size),metadata_keys=sorted(im.info.keys()),exif_tag_ids=sorted(exif.keys()),gps_present=34853 in exif)
    return row

def regression_test():
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)/'sample.png'
        Image.new('RGB',(2,2)).save(p)
        assert raster_metadata(p)['size']==[2,2]
        p=pathlib.Path(d)/'sample.jpg'
        exif=Image.Exif()
        exif[270]='Synthetic QA'
        Image.new('RGB',(2,2)).save(p,exif=exif)
        assert 270 in raster_metadata(p)['exif_tag_ids']
    print('Metadata parser regression: PNG and JPEG PASS')

regression_test()
out=pathlib.Path(sys.argv[1]); archive=pathlib.Path(sys.argv[2])
paths=subprocess.check_output(['git','ls-files','-z']).decode().split('\0')
with zipfile.ZipFile(archive) as z: included=set(z.namelist())
rows=[]
for p in paths:
    if pathlib.Path(p).suffix.lower() not in ('.png','.jpg','.jpeg','.webp','.gif','.svg'): continue
    b=pathlib.Path(p).read_bytes()
    row={'path':p,'sha256':hashlib.sha256(b).hexdigest(),'included':p in included}
    if p.endswith('.svg'):
        root=ET.fromstring(b)
        row['active_elements']=[e.tag.split('}')[-1] for e in root.iter() if e.tag.split('}')[-1] in ('script','foreignObject','image')]
        row['external_or_event_attributes']=[k for e in root.iter() for k,v in e.attrib.items() if k.lower().startswith('on') or (k.split('}')[-1]=='href' and not v.startswith('#'))]
        if row['included'] and (row['active_elements'] or row['external_or_event_attributes']): raise ValueError('Included SVG requires review')
    else:
        row.update(raster_metadata(p))
        if row['included']: raise ValueError('Unexpected raster in package')
    rows.append(row)
(out/'asset-review.json').write_text(json.dumps(rows,indent=2))
print('Parsed asset inventory:',len(rows),'files; included:',sum(r['included'] for r in rows),'manual visual review still required')
