# Sumativa 2 · Informe 3 — Grupo 8

## Estado y archivos

- La V2 aprobada se conserva en el commit `97ba193353b2cfd712bd8bdd1901f81072fe6d94`. Su PDF original permanece en `Sumativa2_Informe_V2.pdf`.
- `Sumativa2_Informe_V3.pdf`: propuesta editorial de siete páginas, con los mismos resultados y seis figuras. Requiere revisión personal de ambos integrantes antes de utilizarla para entregar.
- `Sumativa2_Simulacion.ipynb`: propuesta V3; explicaciones didácticas revisadas. Las siete celdas de código, semillas y salidas ejecutadas de V2 se preservan.
- `resultados/resultados_validados_S3.csv` y `resultados/protocolo_S3.json`: resultados y decisiones de continuidad de V2, sin cambios.
- `ENTREGA_SHA256.txt`: huellas actualizadas de archivos S2. `verificar_entrega.py`: comprueba estas huellas, la reconstrucción exacta MCAR, ajuste Holm, momentos de Monte Carlo y estado del notebook. Es un control complementario a `validar_S2.py`.

## Reproducción

Usar Python 3.13.5 y ejecutar desde la raíz del repositorio. Instalar las dependencias y comprobar primero los archivos originales, sin reescribirlos:

```bash
python -m pip install -r S2/requirements.txt
python S2/verificar_entrega.py
python S2/validar_S2.py
```

Para volver a ejecutar, usar el script de reproducción, que trabaja en una copia temporal y compara los CSV y el protocolo. No modifica las salidas guardadas:

```bash
python -m ipykernel install --user --name python3
python S2/reejecutar_S2.py
```

En Linux también es posible ejecutar `sha256sum -c S2/ENTREGA_SHA256.txt` desde la raíz. `verificar_entrega.py` es la alternativa multiplataforma para Windows, macOS y Linux. La ejecución no acredita revisión humana, calificación ni entrega.

## Continuidad y método

S1 permanece congelada (commit `3fd0185645860e690600182ad33fad99d9feecb2`). Las copias de S1/ son referencias para reproducir S2, no sustituyen la entrega anterior. Fuente: Sakar y Kastro (2018), UCI Machine Learning Repository, https://doi.org/10.24432/C5F88Q, licencia CC BY 4.0. Hay 12.330 sesiones, 17 predictores y una variable objetivo; 1.908 compras. Se conserva la máscara MCAR artificial de 2.960 celdas. No se imputan valores en S2.

La versión V3 aclara el alcance de los IC bootstrap, la resolución del valor p, la distinción entre MCSE y rango predictivo y la sensibilidad a extremos. El modelo S3 todavía no está entrenado; PageValues se excluye del modelo principal por posible fuga de información. Los apuntes docentes no se redistribuyen en el repositorio público.

La preparación y revisión editorial/técnica de V3 se realizaron con asistencia de IA. Los aportes de los integrantes y sus aprobaciones se registran según el historial real. La revisión de la V3 y el envío oficial en Canvas quedan pendientes.
