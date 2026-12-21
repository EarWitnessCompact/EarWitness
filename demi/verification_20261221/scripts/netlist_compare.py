#!/usr/bin/env python3
"""Compare the copper netlist (copper_connectivity.py output) with the intended
netlist in hw/gen_pcb.py (PARTS), loaded with a stub pcbnew module."""
import csv, sys, types, os, collections
from unittest import mock
HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hw')
sys.modules['pcbnew'] = mock.MagicMock()
sys.path.insert(0, HW)
import gen_pcb
intended = {}
for ref, p in gen_pcb.PARTS.items():
    for pad, net in p['pins'].items():
        intended[f'{ref}.{pad}'] = net
copper = {}
for row in csv.DictReader(open(sys.argv[1])):
    for pd in row['pads'].split():
        copper[pd] = row['net']
diff = []
for k, v in intended.items():
    c = copper.get(k)
    if c != v:
        diff.append((k, v, c))
extra = [(k, v) for k, v in copper.items() if k not in intended and v not in (None, 'None', '')]
print('intended pad-net pairs:', len(intended), ' copper pads with a net:', sum(1 for v in copper.values() if v not in (None,'None','')))
print('mismatches:', len(diff))
for d in diff: print('  ', d)
print('pads with a net in copper but absent from gen_pcb:', extra)
nets = collections.Counter(intended.values())
print('nets in gen_pcb:', len(nets))
single = [n for n, c in nets.items() if c == 1]
print('single-pin nets (no connection) in gen_pcb:', single)
