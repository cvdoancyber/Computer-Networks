#!/usr/bin/env python3
"""Lab 1 - physical and logical coding of the message "Чу В.Д." (CP1251).

Computes the bit streams (source, 4B/5B logical coding, scrambling) and the
spectral characteristics of NRZ, RZ, PAM-5, Manchester and MLT-3 for the
first 4 bytes of each stream, using one rule for every code:

  * the waveform is split into constant segments; a segment that lasts k times
    the shortest segment of the code has frequency f0 / k;
  * f_low = f0 / k_max, f_high = 7 * f0 (up to the 7th harmonic),
    S = f_high - f_low;
  * f_avg = average of segment frequencies weighted by segment duration.

Usage:  python3 encoding.py
"""
import itertools

C = 1000.0                       # channel capacity, Mbit/s -> frequencies in MHz
MESSAGE = "Чу В.Д."
FOUR_B_FIVE_B = {                # 4B/5B code table
    '0000': '11110', '0001': '01001', '0010': '10100', '0011': '10101',
    '0100': '01010', '0101': '01011', '0110': '01110', '0111': '01111',
    '1000': '10010', '1001': '10011', '1010': '10110', '1011': '10111',
    '1100': '11010', '1101': '11011', '1110': '11100', '1111': '11101'}


def bits_of(data):
    return ''.join(f'{b:08b}' for b in data)


def group(bits, n=8):
    return ' '.join(bits[i:i + n] for i in range(0, len(bits), n))


def hexs(bits):
    return ' '.join(f'{int(bits[i:i + 8].ljust(8, "0"), 2):02X}' for i in range(0, len(bits), 8))


def logical_4b5b(bits):
    return ''.join(FOUR_B_FIVE_B[bits[i:i + 4]] for i in range(0, len(bits), 4))


def scramble(bits):
    """B_i = A_i xor B_(i-5) xor B_(i-7)."""
    out = []
    for i, a in enumerate(bits):
        b = int(a)
        if i >= 5:
            b ^= out[i - 5]
        if i >= 7:
            b ^= out[i - 7]
        out.append(b)
    return ''.join(map(str, out))


def runs(seq):
    return [len(list(g)) for _, g in itertools.groupby(seq)]


# --- segment lengths (in units of the shortest segment) for each code ------
def seg_nrz(bits):                 # level per bit
    return runs(bits)


def seg_pam5(bits):                # level per dibit (symbol)
    return runs([bits[i:i + 2] for i in range(0, len(bits), 2)])


def seg_manchester(bits):          # two half-bit levels per bit (0: high-low, 1: low-high)
    halves = ''.join('01' if b == '1' else '10' for b in bits)
    return runs(halves)


def seg_mlt3(bits):                # level changes on every '1'
    levels, cur, cycle = [], 0, [0, 1, 0, -1]
    for b in bits:
        if b == '1':
            cur = (cur + 1) % 4
        levels.append(cycle[cur])
    return runs(levels)


def seg_rz(bits):
    """Bipolar RZ: '1' -> +pulse, '0' -> -pulse, each followed by zero.
    A run of equal bits repeats every bit (period T -> f0 = C); a bit that
    differs from both neighbours belongs to an alternating stretch with
    period 2T (f0 / 2). Returned as per-bit 'k' values (1 or 2)."""
    ks = []
    for i, b in enumerate(bits):
        same = (i > 0 and bits[i - 1] == b) or (i + 1 < len(bits) and bits[i + 1] == b)
        ks.append(1 if same else 2)
    return ks


CODES = {   # name: (f0 in MHz, segment function, per-bit weights?)
    'NRZ': (C / 2, seg_nrz),
    'RZ': (C, seg_rz),
    'PAM-5': (C / 4, seg_pam5),
    'Manchester': (C, seg_manchester),
    'MLT-3': (C / 4, seg_mlt3),
}


def spectrum(name, bits):
    f0, fn = CODES[name]
    seg = fn(bits)
    if name == 'RZ':                       # per-bit k values
        f_avg = sum(f0 / k for k in seg) / len(seg)
        k_max = max(seg)
    else:                                  # duration-weighted average
        f_avg = sum(k * (f0 / k) for k in seg) / sum(seg)
        k_max = max(seg)
    f_low, f_high = f0 / k_max, 7 * f0
    return dict(f0=f0, f_low=f_low, f_high=f_high, S=f_high - f_low, f_avg=f_avg,
                k_max=k_max, segments=sorted(seg))


def table(title, bits, codes):
    print(f'\n{title} (first {len(bits)} bits)')
    print(f'  {"code":<11}{"f0":>8}{"f_low":>9}{"f_high":>9}{"S":>9}{"f_avg":>9}   k_max')
    for c in codes:
        r = spectrum(c, bits)
        print(f'  {c:<11}{r["f0"]:8.2f}{r["f_low"]:9.2f}{r["f_high"]:9.0f}{r["S"]:9.2f}{r["f_avg"]:9.2f}   {r["k_max"]}')


def main():
    src = bits_of(MESSAGE.encode('cp1251'))
    log = logical_4b5b(src)
    scr = scramble(src)
    print(f'message    : {MESSAGE}')
    for name, b in (('source', src), ('4B/5B', log), ('scrambled', scr)):
        print(f'{name:<11}: {hexs(b)}  ({len(b)} bits)')
        print(f'{"":<11}  {group(b)}')
    print(f'redundancy : {(len(log) - len(src)) / len(src):.0%}')
    table('Physical coding of the source message', src[:32], CODES)
    table('Logical coding 4B/5B', log[:40], ['MLT-3', 'Manchester'])
    table('Scrambled message', scr[:32], ['MLT-3', 'Manchester'])


if __name__ == '__main__':
    main()
