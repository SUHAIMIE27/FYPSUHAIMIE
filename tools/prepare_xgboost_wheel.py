"""Correct the official Windows 1.7.6 wheel's inconsistent compatibility tag.

Only WHEEL and its RECORD digest change. All Python/native code and licence
files must remain byte-identical. The downloaded original is never overwritten.
This is a packaging correction, not a change to scientific algorithms/results.
"""
from pathlib import Path
import argparse
import base64
import csv
import hashlib
import io
import json
import zipfile

EXPECTED='127cf1f5e2ec25cd41429394c6719b87af1456ce583e89f0bffd35d02ad18bcb'
FILENAME='xgboost-1.7.6-py3-none-win_amd64.whl'


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-wheel',type=Path,required=True)
    parser.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    source=args.source_wheel.resolve()
    assert source.name==FILENAME, 'Only the inspected official Windows wheel is supported'
    assert hashlib.sha256(source.read_bytes()).hexdigest()==EXPECTED, 'Unexpected upstream wheel: stop for review'
    args.output_dir.mkdir(parents=True,exist_ok=False)
    target=args.output_dir/FILENAME
    with zipfile.ZipFile(source) as original:
        files={n:original.read(n) for n in original.namelist() if not n.endswith('/')}
        wheel=next(n for n in files if n.endswith('.dist-info/WHEEL'))
        record=next(n for n in files if n.endswith('.dist-info/RECORD'))
        text=files[wheel].decode()
        assert 'Tag: cp39-cp39-win_amd64' in text
        files[wheel]=text.replace('Tag: cp39-cp39-win_amd64','Tag: py3-none-win_amd64').encode()
        rows=[]
        for name,data in files.items():
            if name==record:continue
            digest=base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode()
            rows.append([name,'sha256='+digest,str(len(data))])
        rows.append([record,'',''])
        stream=io.StringIO(newline='');csv.writer(stream,lineterminator='\n').writerows(rows)
        files[record]=stream.getvalue().encode()
        with zipfile.ZipFile(target,'w',compression=zipfile.ZIP_DEFLATED) as output:
            for name,data in files.items():output.writestr(name,data)
        changed=[name for name,data in files.items() if original.read(name)!=data]
        assert set(changed)=={wheel,record}
        assert all(original.read(name)==data for name,data in files.items() if name.startswith('xgboost/'))
    proof={'original_sha256':EXPECTED,'corrected_sha256':hashlib.sha256(target.read_bytes()).hexdigest(),
           'changed_files':changed,'all_runtime_and_licence_files_unchanged':True,
           'reason':'Internal cp39 tag contradicted py3-none filename; no CPython extension or runtime binary modified',
           'scientific_code_or_parameters_changed':False}
    (args.output_dir/'PACKAGING_CORRECTION.json').write_text(json.dumps(proof,indent=2))
    print(target)


if __name__=='__main__':main()
