# Sumativa 3 — versión integrada | Grupo 8

**Cierre técnico y académico preparado con asistencia IA; revisión personal y exposición pendientes.** El avance anterior permanece congelado y no se modifican S1/S2 ni Formativa 2. Este índice identifica los entregables definitivos preparados para revisión.

- [Informe PDF UNAB (10 páginas)](informe/Sumativa3_Informe_Final_Plantilla_UNAB.pdf) · [Word editable](informe/Sumativa3_Informe_Final_Plantilla_UNAB.docx).
- [Notebook integrado](Sumativa3_Modelamiento_Integrado.ipynb): 15 celdas de código, nueve gráficos, integración de los tres notebooks de avance. Las salidas conservadas provienen de ejecuciones previas; el workflow de cierre verifica la ejecución integrada.
- [Presentación PPTX (10 diapositivas)](presentacion/Sumativa3_Presentacion_10_minutos.pptx) · [Guion de 10 minutos](presentacion/Sumativa3_Guion_10_minutos.pdf).
- [Auditoría docente](../revision_equipo/CONTROL_CIERRE_S3.md) · [Control numérico](../revision_equipo/AUDITORIA_NUMERICA_S3.json) · [Huellas SHA-256](ENTREGA_FINAL_SHA256.txt).
- [Formativa 2 (entrega separada)](../Formativa2/Formativa2_Modelamiento.ipynb).

## Reproducibilidad
Desde la raíz con Python 3.13.5:
```bash
python -m pip install -r S3/requirements_preparacion.txt pypdf==5.9.0
python -m ipykernel install --user --name python3
python S3/src/validar_cierre_s3.py
python S3/src/validar_etapas10_12.py --reproduce
```
El validador de cierre comprueba huellas, estructura y ejecuta el notebook integrado en copia temporal. El segundo comando recalcula modelos, bootstrap y sensibilidad. Se mantienen controles originales de cada etapa; el notebook permite `RECALCULAR=True` para comprobar tablas y réplicas dentro de Jupyter.

**Hallazgo final:** BIC con cinco variables originales, AUC test 0,7538 y recall 71,50 % al umbral OOF 0,174; 1.122 falsos positivos. Bootstrap agrupado 10.000 réplicas válidas, siete alertas. No se afirma causalidad, validación externa o uso en vivo. Presentación y entrega Canvas no ejecutadas.

## Auditoría de continuidad (12/12/2026)
El PR14, commit inicial `45b87ae34867c3f3c93d4e3da3bfd0a29dfd6bea`, registró tres CI exitosos (incluido cierre integrado) y dos fallos por discrepancias AUC/AP de hasta 5,13×10⁻⁸. Se corrigen los validadores con tolerancia absoluta 10⁻⁶ solo para AUC/AP, sin alterar resultados, conteos, coeficientes, umbrales ni bootstrap. Los manifiestos de archivos modificados se actualizan y se conserva el historial Git. La nueva ejecución debe confirmarse; no se presume éxito ni aprobación cruzada. Ver [auditoría complementaria](../revision_equipo/AUDITORIA_CONTINUIDAD_S3.md).
