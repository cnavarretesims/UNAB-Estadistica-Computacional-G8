# Sumativa 3 — Modelamiento Predictivo Integrado | Grupo 8
Estado: preparación, sin entrenamiento. Revisión asistida por IA.

La pregunta del proyecto es si las características de navegación permiten clasificar sesiones con compra. Se reutilizan S1 y S2 como evidencia congelada. Consultar [auditoría](../revision_equipo/CONTROL_INICIO_S3.md), [matriz de cumplimiento](plan/MATRIZ_CUMPLIMIENTO.md) y [protocolo](plan/protocolo_modelamiento.json).

Estructura: `Sumativa3_Modelamiento_Maestro.ipynb` (esqueleto); `plan/`; `src/`; `resultados/`; `figuras/`; `informe/`; `presentacion/`. F2 se desarrolla por separado en `Formativa2/`. El notebook maestro enlazará y verificará resultados S1/S2, sin reescribirlos. No es entregable final aún.

## Control de preparación
Desde raíz, Python 3.13.5 (versión utilizada por S2):
```
python -m pip install -r S3/requirements_preparacion.txt
python -m ipykernel install --user --name python3
python S3/src/validar_preparacion.py
```
La CI verifica huellas, invariancia de S1/S2 respecto al commit inicial, matriz, protocolo y ejecución de los esqueletos en memoria. Las dependencias de entrenamiento se fijarán y comprobarán cuando se implemente el modelo. No se publica la plantilla original docente ni se certifica una nota. Próximo paso: preparar y congelar partición estratificada por grupos y transformación de datos.
