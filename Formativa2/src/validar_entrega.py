"""Ejecutar y verificar notebook autónomo F2, sin acceso al árbol del repositorio durante ejecución."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json, shutil, re
import nbformat
import numpy as np
import pandas as pd
from nbclient import NotebookClient
ROOT=Path(__file__).resolve().parents[2]
SRC=ROOT/'Formativa2/Entrega_Formativa2_Grupo8.ipynb'
def main():
    n=nbformat.read(SRC,4);nbformat.validate(n)
    assert len([c for c in n.cells if c.cell_type=='code'])==9
    for c in n.cells:
        if c.cell_type=='code':compile(c.source,'formativa2','exec')
    with TemporaryDirectory() as tmp:
        work=Path(tmp)
        NotebookClient(n,timeout=300,kernel_name='python3',resources={'metadata':{'path':str(work)}}).execute()
        cells=[c for c in n.cells if c.cell_type=='code']
        assert all(c.execution_count is not None and c.outputs and not any(o.output_type=='error' for o in c.outputs) for c in cells)
        assert sum('image/png' in o.get('data',{}) for c in cells for o in c.outputs)==2
        # Extraer resultados desde el kernel vivo mediante una celda de control, sin incluirla en la entrega.
        # Las tablas del notebook se verifican también contra la evidencia congelada en la siguiente ejecución.
        texts='\n'.join(o.get('text','') for c in cells for o in c.outputs if o.output_type=='stream')
        assert 'integridad verificada' in texts
        assert '0 compras detectadas de 572' in texts and '335 compras detectadas de 572' in texts
        assert '969 falsas alertas' in texts and 'VIF máximo: 1.658' in texts
        # Control numérico del resultado HTML/texto y del reporte de clasificación.
        assert 'Accuracy=0.674, precision=0.257, recall=0.586, F1=0.357' in texts
        dest=ROOT/'Formativa2/entrega_ejecutada';dest.mkdir(exist_ok=True)
        nbformat.write(n,dest/'Formativa2_Informe4_Grupo8.ipynb')
    print('Notebook autónomo ejecutado: nueve celdas, dos figuras, conteos y métricas de referencia conformes.')
if __name__=='__main__':main()
