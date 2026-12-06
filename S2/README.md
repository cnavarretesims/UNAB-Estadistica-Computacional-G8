# Sumativa 2 · Informe 3 — Grupo 8

## Entrega V4 y versiones anteriores

- [Informe V4 en PDF](Sumativa2_Informe_V4_Plantilla_UNAB.pdf): siete páginas en la plantilla oficial UNAB, incluyendo portada, ficha, índice, seis apartados y bibliografía. [Fuente editable DOCX](Sumativa2_Informe_V4_Plantilla_UNAB.docx).
- [Notebook ejecutado](Sumativa2_Simulacion.ipynb): siete celdas de código y seis gráficos; código, semillas y salidas de V2/V3 preservados. Se actualiza únicamente la explicación Markdown para V4.
- [Resultados validados S3](resultados/resultados_validados_S3.csv) y [protocolo S3](resultados/protocolo_S3.json): 12 registros, sin modificación de la evidencia numérica.
- [Huellas de entrega](ENTREGA_SHA256.txt), [validación estadística](validar_S2.py) y [control complementario](verificar_entrega.py).
- V2 y V3 se conservan como antecedentes en sus respectivos commits `97ba193` y `677961d`, y los PDF anteriores siguen disponibles. La V4 requiere revisión de los integrantes antes de la entrega en Canvas.

## Reproducción

Usar Python 3.13.5 desde la raíz del repositorio. Las versiones de las bibliotecas y los scripts de análisis originales se mantienen:

```bash
python -m pip install -r S2/requirements.txt
python S2/verificar_entrega.py
python S2/validar_S2.py
python -m ipykernel install --user --name python3
python S2/reejecutar_S2.py
```

El último script reejecuta en una copia temporal y compara todos los CSV y el protocolo; no reescribe los archivos entregados. En Linux también puede verificarse `sha256sum -c S2/ENTREGA_SHA256.txt`. La paginación del PDF y el formato visual de la plantilla se comprobaron localmente; el control automatizado verifica las secciones del DOCX y las huellas de ambos archivos. Los apuntes y la plantilla docente original no se redistribuyen.

## Continuidad y alcance

S1 permanece congelada en `3fd0185`. Fuente: Sakar y Kastro (2018), UCI Machine Learning Repository, https://doi.org/10.24432/C5F88Q. Se mantienen las 12.330 sesiones, 17 predictores, Revenue, 1.908 compras y la máscara artificial MCAR de 2.960 celdas. No se imputan datos ni se entrena un modelo en S2. PageValues se excluye del modelo principal de S3 por posible fuga de información. Los intervalos y escenarios de simulación no garantizan resultados de otro comercio ni demuestran causalidad.

La preparación, revisión estadística y adaptación editorial se realizaron con asistencia de IA. Los aportes y revisiones de Claudio y Cristian quedan registrados en los PR #6, #7, #9, #10 y #11. La comprobación automatizada no acredita una aprobación personal de V4 ni su entrega en Canvas.
