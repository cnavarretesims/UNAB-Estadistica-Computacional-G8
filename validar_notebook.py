from pathlib import Path
import nbformat
from nbclient import NotebookClient
root=Path(__file__).resolve().parent
evidence=root/'evidencia'
evidence.mkdir(exist_ok=True)
for filename in ['Sumativa1_Ecommerce.ipynb','Semana1_Ejercicios_Resueltos.ipynb']:
    n=nbformat.read(root/filename,as_version=4)
    nbformat.validate(n)
    NotebookClient(n,timeout=180,kernel_name='python3',resources={'metadata':{'path':str(root)}}).execute()
    nbformat.write(n,evidence/filename)
    print(filename, 'ejecutado sin errores.')
