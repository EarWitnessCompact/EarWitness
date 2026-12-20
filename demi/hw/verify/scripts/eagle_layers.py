import sys, xml.etree.ElementTree as ET, collections
t = ET.parse(sys.argv[1])
names = {l.get('number'): l.get('name') for l in t.iter('layer')}
pk = next(t.iter('package'))
c = collections.defaultdict(list)
for el in pk:
    if el.tag == 'smd': continue
    c[(el.tag, names.get(el.get('layer'), el.get('layer')))].append(el.attrib)
for k, v in c.items():
    xs = []; ys = []
    for a in v:
        for kx in ('x', 'x1', 'x2'):
            if kx in a: xs.append(float(a[kx]))
        for ky in ('y', 'y1', 'y2'):
            if ky in a: ys.append(float(a[ky]))
        for vv in (el for el in pk if el.tag == 'polygon'):
            pass
    print(k, len(v), 'x', (min(xs), max(xs)) if xs else '', 'y', (min(ys), max(ys)) if ys else '')
for poly in pk.iter('polygon'):
    pts = [(float(v.get('x')), float(v.get('y'))) for v in poly.iter('vertex')]
    print('polygon', names.get(poly.get('layer')), pts)
for r in pk.iter('rectangle'):
    print('rect', names.get(r.get('layer')), r.attrib)
