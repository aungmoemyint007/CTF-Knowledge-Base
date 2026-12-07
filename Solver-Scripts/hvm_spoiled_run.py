import re
import sys
import zipfile

def one(pattern, text):
    matches = re.findall(pattern, text, re.M)
    if len(matches) != 1:
        raise ValueError(f'Expected one match for {pattern}, got {len(matches)}')
    return matches[0]

def solve(path):
    with zipfile.ZipFile(path) as z:
        def read(name):
            with z.open('exhibits/' + name + '.txt') as f:
                data = f.read(1048577)
            if len(data) > 1048576:
                raise ValueError('Exhibit too large')
            return data.decode('utf-8-sig')
        unit = one(r'^unit: +(U-\d+)\b', read('claims_memo'))
        cause = one(r'^(\w+): +CONSISTENT\b', read('maintenance_record'))
        time, dock = one(r'^([0-2]\d:[0-5]\d) unit ' + unit +
                         r' dock (D-\d+) event=reefer_alarm\s*$', read('telematics'))
        if int(time[:2]) > 23:
            raise ValueError('Invalid hour')
        one(r'^dock ' + dock + ' unit ' + unit + r'\b', read('dock_receipt'))
        print(path, unit, time, 'UTC', dock, cause)
        for fmt in z.read('README.txt').decode().splitlines():
            if fmt.strip().startswith('HVM{'):
                print('README:', fmt.strip())
        print('README sample format:', f'HVM{{{cause}_{time.replace(":","")}_{dock}}}')
        print('Prompt format:', f'HVM{{{cause}{dock}}}')

for path in sys.argv[1:]:
    solve(path)
