"""Cross-check the optimized restricted path, including its refusal branch.
python3 test_fast.py /absolute/or/relative/path/to/fast
"""
import itertools
from pathlib import Path
import random
import subprocess
import sys
import tempfile

from sweep import INITIAL, sweep


def terminal_debt(w):
    # Independent right-to-left calculation of minimum starting stack size.
    parity, height, low = 0, 0, 0
    for x in reversed(w):
        parity ^= int(x)
        height += -1 if parity else (2 if x=='1' else 1)
        low = min(low, height)
    return -low


def main(binary):
    rng = random.Random(2968)
    words = [''.join(bits) for n in range(12) for bits in itertools.product('01', repeat=n)]
    words += [''.join(rng.choice('01') for _ in range(rng.randrange(12,513))) for _ in range(1200)]
    words += [x*z+y for z in (17,32,99,511) for x in ('0','1','01','1110') for y in ('0','1','0001','1101')]
    lines = subprocess.run([binary,'step'], input='\n'.join(w or '-' for w in words), text=True,
                           check=True, capture_output=True).stdout.splitlines()
    successes = skips = 0
    for w,line in zip(words,lines,strict=True):
        debt = terminal_debt(w)
        if debt>2:
            assert line==f'FALLBACK {debt}', (w,line,debt)
            skips+=1
        else:
            r = sweep(w)
            assert not r.extra and not r.overflows and r.data is not None, (w,r)
            assert line==f'{r.steps} {r.head} {r.data} {debt}', (w,r,line,debt)
            successes+=1
    # Verify bootstrap, and interrupt/resume at a byte-unaligned length.
    data,extra = INITIAL
    h,t = -4,10
    for k in range(1,513):
        r = sweep(data, extra)
        data,extra=r.data,r.extra
        assert data is not None
        h+=r.head; t+=r.steps
        if k==4:
            assert (t,h,data,extra)==(457,-15,'0101010101010',False)
    # Temporary file in caller-selected writable directory (lab repo scratch).
    with tempfile.TemporaryDirectory(dir=Path(binary).resolve().parent) as d:
        file=Path(d)/'checkpoint'
        for target in ('13','512'):
            subprocess.run([binary,'orbit',target,str(file),'512'],check=True,capture_output=True)
        assert file.read_text()==f'512 {t} {h} {data}\n'
    print(f'fast/reference agreement: {successes} exact normal returns, {skips} exact debt refusals; '
          f'512 blank returns, resumed, steps={t} head={h} data_len={len(data)}')


if __name__ == '__main__':
    main(str(Path(sys.argv[1]).resolve()))
