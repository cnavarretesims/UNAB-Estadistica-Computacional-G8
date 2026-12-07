# Sumativa 2 · Informe 3 — Grupo 8

## Entrega V5 — revisión del 07/12/2026

- [Informe V5 en PDF](Sumativa2_Informe_V5_Plantilla_UNAB.pdf): siete páginas en plantilla oficial UNAB. [Word editable](Sumativa2_Informe_V5_Plantilla_UNAB.docx).
- [Notebook ejecutado](Sumativa2_Simulacion.ipynb): ocho celdas de código, ocho gráficos. Conserva todos los análisis de V4 y añade incertidumbre de tasas mediante bootstrap estratificado, metas hipotéticas y sensibilidad de tolerancias de robustez.
- [Escenarios con incertidumbre](resultados/monte_carlo_incertidumbre_V5.csv), [metas](resultados/metas_comerciales_V5.csv), [convergencia](resultados/convergencia_V5.csv), [umbrales](resultados/umbrales_robustez_V5.csv). Las seis distribuciones están en `resultados/distribuciones_MC_V5.npz`.
- [Resultados validados S3](resultados/resultados_validados_S3.csv) y [protocolo S3](resultados/protocolo_S3.json): los 12 registros originales y el protocolo se conservan sin cambios. Complementar con las recomendaciones V5 de la página 7 y del notebook (comparación de predictores redundantes y estabilidad dentro de entrenamiento).
- [Huellas](ENTREGA_SHA256.txt), [validación estadística](validar_S2.py), [verificación de entrega](verificar_entrega.py), [auditoría V5](../revision_equipo/CONTROL_V5.md).
- V2/V3/V4 se conservan. [V4 PDF](Sumativa2_Informe_V4_Plantilla_UNAB.pdf), [V4 notebook congelado](https://github.com/cnavarretesims/UNAB-Estadistica-Computacional-G8/blob/2c6acca79f018f8b7d57b67a9bc9aa6caed4497c/S2/Sumativa2_Simulacion.ipynb), [V4 controles históricos](../revision_equipo/CONTROL_V4.md).

## Reproducción

Python 3.13.5 desde la raíz:

```bash
python -m pip install -r S2/requirements.txt
python S2/verificar_entrega.py
python S2/validar_S2.py
python -m ipykernel install --user --name python3
python S2/reejecutar_S2.py
```

La reejecución usa una copia temporal y compara CSV y protocolo. `sha256sum -c S2/ENTREGA_SHA256.txt` comprueba archivos exactos en Linux. `pypdf` se añade solo para verificar extensión y contenido del PDF. Las versiones de dependencias estadísticas permanecen fijadas. Las semillas originales se conservan; complemento V5: `SeedSequence([20261201,5,1])`.

## Continuidad y límites

S1 congelada en `3fd0185`. Fuente: Sakar y Kastro (2018), UCI Machine Learning Repository, https://doi.org/10.24432/C5F88Q. 12.330 sesiones, 17 predictores, Revenue, 1.908 compras; máscara MCAR de 2.960 celdas. No se imputan datos ni se entrena modelo en S2. PageValues se excluye del modelo principal de S3 por posible fuga de información. Las metas de 15 % y 16 % son ilustrativas; la variación de mezcla no demuestra efecto causal. Los rangos son condicionales al modelo, no garantizan cobertura externa. El umbral de robustez de 10 % es exploratorio, no normativo.

Preparación, análisis adicional y revisión editorial asistidos por IA. Las contribuciones y revisiones previas (PR #6, #7, #9, #10 y #11) se conservan; no se atribuyen a los integrantes estos nuevos cálculos automatizados ni se presume aprobación personal de V5. Pendientes revisión del equipo, autorización de la dupla si aún no consta, y entrega efectiva en Canvas (plazo original 06/12/2026 23:59).
