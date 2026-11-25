from pathlib import Path
import nbformat
from nbclient import NotebookClient
root=Path(__file__).resolve().parent
n=nbformat.read(root/'Sumativa1_Ecommerce.ipynb',as_version=4)
nbformat.validate(n)
NotebookClient(n,timeout=180,kernel_name='python3',resources={'metadata':{'path':str(root)}}).execute()
print('Notebook ejecutado sin errores.')
