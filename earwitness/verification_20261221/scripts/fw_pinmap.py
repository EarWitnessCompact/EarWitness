#!/usr/bin/env python3
"""List every nRF5340 pin the built firmware touches (enabled devicetree nodes:
pinctrl psels and *-gpios properties) and compare with the Earwitness compact board pin map
taken from the copper (gen_pcb.py U1 assignment).

usage: fw_pinmap.py <zephyr_base> <edt.pickle> [<edt.pickle> ...]
"""
import os
import pickle
import sys
from unittest import mock

ZB = sys.argv[1]
sys.path.insert(0, os.path.join(ZB, 'scripts', 'dts', 'python-devicetree', 'src'))
HW = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'hw')
sys.modules['pcbnew'] = mock.MagicMock()
sys.path.insert(0, HW)
import gen_pcb  # noqa: E402

# Earwitness compact: pin name -> net, from the U1 pad map in gen_pcb.py
earwitness = {}
for pad, net in gen_pcb.PARTS['U1']['pins'].items():
    name = gen_pcb.MDBT53_GPIO.get(int(pad))
    if name:
        earwitness[name] = net

NRF_FUN = {0: 'UART_TX', 1: 'UART_RX', 2: 'UART_RTS', 3: 'UART_CTS', 4: 'SPIM_SCK', 5: 'SPIM_MOSI',
           6: 'SPIM_MISO', 7: 'SPIS_SCK', 8: 'SPIS_SDO', 9: 'SPIS_SDI', 10: 'SPIS_CSN',
           11: 'TWIM_SCL', 12: 'TWIM_SDA', 13: 'I2S_SCK_M', 14: 'I2S_SCK_S', 15: 'I2S_LRCK_M',
           16: 'I2S_LRCK_S', 17: 'I2S_SDIN', 18: 'I2S_SDOUT', 19: 'I2S_MCK', 20: 'PDM_CLK',
           21: 'PDM_DIN'}  # zephyr/include/zephyr/dt-bindings/pinctrl/nrf-pinctrl.h


def pname(n):
    return f'P{n // 32}.{n % 32:02d}'


def scan(path):
    edt = pickle.load(open(path, 'rb'))
    uses = {}
    for node in edt.nodes:
        if node.status != 'okay':
            continue
        # skip nodes whose parent chain is disabled
        p, ok = node.parent, True
        while p is not None:
            if p.status != 'okay':
                ok = False
            p = p.parent
        if not ok:
            continue
        for pc in node.pinctrls:
            for st in pc.conf_nodes:
                for sub in st.children.values():
                    ps = sub.props.get('psels')
                    if not ps:
                        continue
                    for v in ps.val:
                        fun = (v >> 24) & 0xFF
                        pin = v & 0x3F
                        low = 'low-power-enable' in sub.props and sub.props['low-power-enable'].val
                        uses.setdefault(pname(pin), []).append(
                            f'{node.path} [{pc.name}] {NRF_FUN.get(fun, fun)}' + (' lowpower' if low else ''))
        for name, prop in node.props.items():
            if name.endswith('gpios') and prop.type in ('phandle-array',):
                for e in prop.val:
                    if e is None or e.controller is None:
                        continue
                    ctl = e.controller
                    if 'gpio' not in ctl.name:
                        continue
                    port = int(ctl.unit_addr == 0x50842800 or ctl.unit_addr == 0x842800 or ctl.labels and 'gpio1' in ctl.labels)
                    pin = e.data.get('pin')
                    flags = e.data.get('flags', 0)
                    uses.setdefault(f'P{port}.{pin:02d}', []).append(f'{node.path} {name} flags=0x{flags:x}')
    return uses


for path in sys.argv[2:]:
    uses = scan(path)
    print(f'## {path}')
    allpins = sorted(set(uses) | set(earwitness), key=lambda s: (int(s[1]), int(s.split('.')[1])))
    print('| pin | Earwitness compact net | firmware use |')
    print('|---|---|---|')
    for pn in allpins:
        print(f'| {pn} | {earwitness.get(pn, "(not connected)")} | {"<br>".join(uses.get(pn, ["—"]))} |')
    print()
