# Matriz maestra de cumplimiento — Grupo 8

Estado: etapas 1–15 preparadas; evidencia de 99 puntos técnicos/documentales y 6 de exposición pendiente. CI corregido por confirmar; sin nota oficial.

| ID | Pts | Criterio y aceptación | Evidencia prevista | Fuente | Estado |
|---|---:|---|---|---|---|
| F2.1 | 21 | **Preparación de datos**: Referencias S1/S2; faltantes y extremos; eliminación o imputación simple justificada; 70/30; escalado ajustado solo en train. | Notebook F2: parte 1; manifiesto de partición | Semana_3_editable, pp. 7–9 | Validación técnica local |
| F2.2 | 30 | **Modelo de regresión logística**: 3–5 variables justificadas; coeficientes, OR, significancia, VIF y diagnóstico básico. | Notebook F2: parte 2; tabla coeficientes | Semana_3_editable, pp. 8–9 | Validación técnica local |
| F2.3 | 30 | **Evaluación de desempeño predictivo**: Matriz de confusión test, accuracy, precision, recall, F1, curva ROC y AUC; interpretación contextual. | Notebook F2: parte 3; métricas y gráficos | Semana_3_editable, pp. 8–9 | Validación técnica local |
| F2.4 | 15 | **Síntesis y reflexión**: Síntesis Markdown de máximo una página; conexión S1/S2, evaluación crítica, mejoras S3. | Notebook F2: parte 4 | Semana_3_editable, pp. 8–9 | Validación técnica local |
| S3.1 | 21 | **Manejo inteligente de datos faltantes**: Referencia MCAR S1; por cada variable faltante 3–5 predictores, regresión múltiple, ajuste en train, supuestos, desempeño y número imputado; comparar tres estrategias y preservación de distribuciones/correlaciones. | Notebook maestro, sección 1; tablas de imputación | Plantilla S3, p. 3 | Informe pp. 3–4; notebook integrado §§1–1.4; comparación de tres estrategias y OLS. |
| S3.2 | 30 | **Clasificación mediante regresión logística**: 70/30; outliers justificados; escalado y categorías; tres modelos (S1/S2, stepwise, AIC/BIC); OR, coeficientes, VIF, linealidad logit, influencia y residuos; matrices train/test, accuracy, precision, recall, F1, ROC/AUC; selección justificada. | Notebook maestro, sección 2; coeficientes y métricas | Plantilla S3, p. 3 | Informe pp. 4–7; notebook integrado §§2–3; selección OOF, diagnósticos y desempeño. |
| S3.3 | 30 | **Estabilidad mediante bootstrap**: Mejor modelo; bootstrap de entrenamiento; IC95% coeficientes y OR; comparación con IC tradicionales e identificación de inestabilidad; registrar fallos de ajuste. | Notebook maestro, sección 3; tabla IC y diagnóstico | Plantilla S3, p. 3 | Informe p. 8; notebook integrado §4; 10.000 réplicas, 15 parámetros, siete alertas. |
| S3.4 | 9 | **Impacto de la imputación**: Reajustar modelo final con eliminación, imputación simple y regresión; tamaño, coeficientes, IC, AUC y accuracy test; comparar también test común y cobertura. | Notebook maestro, sección 4; tabla comparativa | Plantilla S3, p. 4 | Informe p. 9; notebook integrado §5; tres estrategias y soporte común. |
| S3.5 | 9 | **Informe final integrado**: PDF máximo 10 páginas; plantilla; resumen ejecutivo, introducción, metodología, resultados, discusión, conclusiones, APA 7 y trazabilidad S1→S2→S3. | S3/informe/ | Plantilla S3, pp. 2 y 4 | Informe pp. 1–10 y Word editable; cierre integrado ejecutado en CI 48824366210. |
| S3.6 | 6 | **Presentación del proyecto**: 10 minutos, video o en vivo; problema, metodología integrada, resultados y recomendaciones. | S3/presentacion/ | Plantilla S3, p. 4 | PPTX de diez láminas y guion de 600 s preparados; exposición real pendiente. |

## Entregables y fechas
- F2: notebook .ipynb ejecutable, con síntesis Markdown; vence 13/12/2026 23:59, un intento, 0%.
- S3: PDF de máximo 10 páginas, notebook maestro, presentación de 10 minutos (video o en vivo), GitHub completo; 60%. Fecha por confirmar en Canvas.
- F2: se conserva la organización de cuatro partes del notebook docente; sus encabezados suman 100 puntos (20/40/30/10), pero la rúbrica Canvas suma 96 (21/30/30/15).
- No se redistribuyen los documentos docentes en el repositorio público. Se referencia su nombre, página y estructura.
- Hitos: primero preparar y probar; después entrenar; después comparar; finalmente documentar y realizar revisión personal del equipo.
