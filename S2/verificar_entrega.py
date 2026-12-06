"""Comprobaciones de integridad, continuidad y coherencia para S2 V4.
Control técnico asistido por IA; no certifica autoría ni revisión humana.
"""
from pathlib import Path
import hashlib
import json
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import nbformat
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
S1 = ROOT / 'S1'
S2 = ROOT / 'S2'
OUT = S2 / 'resultados'
D = S1 / 'datos_preparados'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verify_hashes():
    files = {}
    for line in (S2 / 'ENTREGA_SHA256.txt').read_text(encoding='utf-8').splitlines():
        if not line.strip():
            continue
        sha, name = line.split('  ', 1)
        path = (ROOT / name).resolve()
        assert name not in files and path.is_relative_to(S2.resolve()), name
        assert path.is_file() and digest(path) == sha, f'Huella distinta: {name}'
        files[name] = sha
    required = {'S2/Sumativa2_Informe_V2.pdf', 'S2/Sumativa2_Informe_V3.pdf',
                'S2/Sumativa2_Informe_V4_Plantilla_UNAB.pdf',
                'S2/Sumativa2_Informe_V4_Plantilla_UNAB.docx',
                'S2/Sumativa2_Simulacion.ipynb', 'S2/validar_S2.py',
                'S2/reejecutar_S2.py', 'S2/verificar_entrega.py'}
    assert required <= files.keys(), 'Faltan entregables en las huellas'
    manifest = json.loads((OUT / 'manifest_S2.json').read_text(encoding='utf-8'))
    assert all(files[p] == sha for p, sha in manifest['archivos'].items())
    print(f'Integridad de entrega: {len(files)} archivos verificados.')


def verify_mcar(raw, prepared):
    meta = json.loads((D / 'mcar_manifest.json').read_text(encoding='utf-8'))
    assert digest(S1 / 'datos/online_shoppers_intention.csv') == meta['sha256']
    expected = raw.copy()
    backup = []
    rng = np.random.default_rng(meta['seed'])
    for col in meta['columns']:
        idx = rng.choice(len(raw), round(len(raw) * meta['fraction']), replace=False)
        expected.loc[idx, col] = np.nan
        backup.extend({'row_index': int(i), 'variable': col,
                       'original_value': raw.at[i, col]} for i in idx)
    pd.testing.assert_frame_equal(expected, prepared, check_exact=False, rtol=1e-12, atol=1e-12)
    pd.testing.assert_frame_equal(pd.DataFrame(backup), pd.read_csv(D / 'valores_originales_mcar.csv'),
                                  check_exact=False, rtol=1e-12, atol=1e-12)
    assert len(backup) == 2960 and expected[meta['columns']].isna().all(axis=1).sum() == 173
    print('MCAR: índices, valores de respaldo, semilla e intersección reproducidos.')


def holm(values):
    p = np.asarray(values, dtype=float)
    idx = np.argsort(p)
    result = np.empty_like(p)
    result[idx] = np.minimum(1, np.maximum.accumulate(p[idx] * np.arange(len(p), 0, -1)))
    return result


def verify_statistics(raw):
    perm = pd.read_csv(OUT / 'permutacion.csv')
    np.testing.assert_allclose(holm(perm.p_permutacion), perm.p_Holm_perm, rtol=1e-12)
    for _, block in pd.read_csv(OUT / 'robustez_hipotesis.csv').groupby('escenario'):
        np.testing.assert_allclose(holm(block.p), block.p_Holm, rtol=1e-10, atol=0)
    groups = raw.groupby('VisitorType').Revenue.agg(['size', 'sum', 'mean'])
    profile = pd.read_csv(D / 'perfil_VisitorType.csv').set_index('VisitorType').sort_index()
    np.testing.assert_array_equal(groups['size'], profile.n)
    np.testing.assert_array_equal(groups['sum'], profile.compras)
    np.testing.assert_allclose(groups['mean'] * 100, profile.conversion_pct, rtol=1e-12)
    p = groups['mean'].to_numpy()
    n = groups['size'].to_numpy()
    n_total = n.sum()
    mean = n @ p
    overall = mean / n_total
    mc = pd.read_csv(OUT / 'monte_carlo.csv').set_index('modelo')
    sd_fixed = np.sqrt(np.sum(n * p * (1 - p)))
    sd_mixed = np.sqrt(n_total * overall * (1 - overall))
    for model, sd in [('Composición fija', sd_fixed), ('Composición multinomial', sd_mixed)]:
        row = mc.loc[model]
        np.testing.assert_allclose([row.media_teorica, row.SD_teorica], [mean, sd], rtol=1e-10)
        np.testing.assert_allclose(row.MCSE_media, row.SD_compras / np.sqrt(row.B), rtol=1e-10)
    sensitivity = pd.read_csv(OUT / 'sensibilidad_MC.csv')
    delta = groups.loc['New_Visitor', 'mean'] - groups.loc['Returning_Visitor', 'mean']
    np.testing.assert_allclose(sensitivity.conversion_teorica,
                               overall + sensitivity.transferencia_nuevos_pp / 100 * delta, rtol=1e-12)
    print('Holm, composición, momentos de Monte Carlo y sensibilidad: OK.')


def verify_notebook():
    nb = nbformat.read(S2 / 'Sumativa2_Simulacion.ipynb', 4)
    nbformat.validate(nb)
    cells = [c for c in nb.cells if c.cell_type == 'code']
    assert len(cells) == 7 and [c.execution_count for c in cells] == list(range(1, 8))
    outputs = [o for c in cells for o in c.outputs]
    assert all(c.outputs for c in cells) and all(o.output_type != 'error' for o in outputs)
    assert sum('image/png' in o.get('data', {}) for o in outputs) == 6
    print('Notebook: siete celdas ejecutadas, seis figuras y cero salidas de error.')


def verify_template():
    ns = {'w': 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'}
    with ZipFile(S2 / 'Sumativa2_Informe_V4_Plantilla_UNAB.docx') as archive:
        doc = ET.fromstring(archive.read('word/document.xml'))
        assert any(n.startswith('word/media/') for n in archive.namelist())
    paras = [''.join(x.itertext()) for x in doc.findall('.//w:t', ns)]
    text = '\n'.join(paras)
    for label in ('Evaluación Sumativa 2', 'Validación, Simulación y Métodos de Remuestreo',
                  'Información de la evaluación', 'Índice',
                  'Validación de resultados de S1 mediante bootstrap',
                  'Validación de pruebas de hipótesis mediante permutación',
                  'Evaluación de estabilidad de correlaciones',
                  'Simulación Monte Carlo basada en parámetros de S1', 'Análisis de robustez',
                  'Preparación para la Sumativa 3', 'Bibliografía (APA 7)'):
        assert label in text, f'Falta sección: {label}'
    assert '[Desarrollen aquí]' not in text and '«título del proyecto»' not in text
    assert 'asistidas por IA' in text
    # La paginación y correspondencia visual con el PDF se validan localmente al renderizar.
    assert (S2 / 'Sumativa2_Informe_V4_Plantilla_UNAB.pdf').read_bytes().startswith(b'%PDF-')
    print('Plantilla: portada, ficha, índice, seis apartados y bibliografía completos.')


if __name__ == '__main__':
    verify_hashes()
    raw = pd.read_csv(S1 / 'datos/online_shoppers_intention.csv')
    prepared = pd.read_csv(D / 'online_shoppers_mcar.csv')
    verify_mcar(raw, prepared)
    verify_statistics(raw)
    verify_notebook()
    verify_template()
    print('Controles complementarios satisfactorios; no acreditan revisión personal ni envío.')
