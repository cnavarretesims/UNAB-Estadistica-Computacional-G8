"""Obtener exclusivamente la fuente UCI con la huella del proyecto."""
from pathlib import Path
import hashlib
from urllib.request import urlopen, Request
from zipfile import ZipFile
from io import BytesIO

ROOT = Path(__file__).resolve().parent
RAW = ROOT / 'datos' / 'online_shoppers_intention.csv'
EXPECTED = 'b3055ee355f59134d851d32641183cb4a8b45def7124d2f50442a042f358e0d9'
URL = 'https://archive.ics.uci.edu/static/public/468/online+shoppers+purchasing+intention+dataset.zip'
if not RAW.exists():
    with urlopen(Request(URL, headers={'User-Agent': 'UNAB-Statistical-Project/1.0'}), timeout=90) as response:
        data = response.read()
    with ZipFile(BytesIO(data)) as archive:
        candidates = [n for n in archive.namelist() if Path(n).name == RAW.name]
        if len(candidates) != 1:
            raise RuntimeError('El ZIP no contiene exactamente el CSV esperado.')
        csv = archive.read(candidates[0])
    if hashlib.sha256(csv).hexdigest() != EXPECTED:
        raise RuntimeError('La fuente UCI no coincide con el CSV original documentado.')
    RAW.parent.mkdir(parents=True, exist_ok=True)
    RAW.write_bytes(csv)
if hashlib.sha256(RAW.read_bytes()).hexdigest() != EXPECTED:
    raise RuntimeError('CSV local distinto del original documentado.')
print('CSV original verificado:', EXPECTED)
