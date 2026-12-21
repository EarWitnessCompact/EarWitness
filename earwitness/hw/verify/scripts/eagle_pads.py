import sys, json, xml.etree.ElementTree as ET
t = ET.parse(sys.argv[1])
for pk in t.iter('package'):
    print('PACKAGE', pk.get('name'))
    smds = [s.attrib for s in pk.iter('smd')]
    print(' smd count', len(smds))
    for s in smds[:3]: print(' ', s)
    for w in pk.iter('wire'):
        if w.get('layer') in ('20','39','40','41','42','43','21','51'): pass
    out = {s['name']: [float(s['x']), float(s['y']), float(s['dx']), float(s['dy']), s.get('rot','')] for s in smds}
    json.dump(out, open(sys.argv[2], 'w'), indent=0)
for ds in t.iter('deviceset'):
    for d in ds.iter('device'):
        print('DEVICE', ds.get('name'), d.get('name'), d.get('package'))
        conn = {c.get('pad'): c.get('pin') for c in d.iter('connect')}
        json.dump(conn, open(sys.argv[3], 'w'), indent=0)
