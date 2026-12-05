# Sumativa 2 · Informe 3 — Grupo 8 · V2

## Entregables
- `Sumativa2_Informe_V2.pdf`: informe de 7 páginas, con tablas y seis figuras.
- `Sumativa2_Simulacion.ipynb`: notebook ejecutado, 7/7 celdas de código con salidas y seis gráficos. **Descargar y adjuntar directamente en Canvas, además del PDF y enlace GitHub.**
- `resultados/resultados_validados_S3.csv`: 12 registros y diagnóstico de robustez; `resultados/protocolo_S3.json`: decisiones de prevención de fuga y MCAR.
- `validar_S2.py`: auditoría independiente, no certifica calificación ni revisión humana.
- `ENTREGA_SHA256.txt`: huellas de los entregables exactos. Ejecutar `sha256sum -c S2/ENTREGA_SHA256.txt` desde la raíz antes de reejecutar.

## Reproducción
Python 3.13.5. Instalar `python -m pip install -r S2/requirements.txt`. Desde la raíz ejecutar `python S2/validar_S2.py` para verificar los resultados y salidas guardadas. Para reejecutar, trabajar sobre una copia de S1 y S2 y usar `python S2/reejecutar_S2.py`; no reescribir los entregables aprobados. Comparar resultados numéricos, no los bytes de figuras entre plataformas. El script vuelve a ejecutar y valida los resultados en un directorio temporal sin modificar los archivos entregados.

## Continuidad y método
S1 se preserva en su estado original (commit 3fd0185645860e690600182ad33fad99d9feecb2). Los archivos de S1/ son copias de referencia, no sustituyen la entrega anterior. Base original UCI (Sakar & Kastro, 2018), DOI https://doi.org/10.24432/C5F88Q; licencia CC BY 4.0. Base MCAR congelada: 12.330 sesiones; 1.908 compras; 2.960 celdas faltantes; respaldo exclusivamente para auditoría/imputación futura.
Retroalimentación docente incorporada: bootstrap de duración y conversión, permutación de diferencia 784,78 s, PageValues excluida del modelo principal S3. Asimetría y exceso de curtosis visibles en el PDF, tamaños de efecto e IC por Welch. No se incluyen apuntes/tutorías docentes en el repositorio público. Asistencia de IA declarada; las revisiones personales y entrega Canvas deben ser realizadas por los integrantes.
