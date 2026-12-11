# Revisión docente y control de cierre — Sumativa 3 · Grupo 8
**Fecha:** 11/12/2026 · **MCDI501** · revisión técnica y editorial asistida por IA.  
**Alcance:** plantilla oficial S3 (criterios puntuados, 105 pts), rúbrica Formativa 2 (96 pts), documentos generados y evidencia versionada de etapas 1–12, commit `2f1fb3f067cbc7a24faf882830b2366e681924fc`. No se dispone de los descriptores detallados por nivel de la rúbrica S3 ni de su plazo confirmado. La cobertura no es una nota oficial ni acredita autoría personal.

## Matriz de trazabilidad
| Criterio | Máximo | Evidencia y resultado del control |
|---|---:|---|
| S3.1 Manejo inteligente de faltantes | 21 | Informe pp. 3–4 y notebook §§1–1.4. 1.480 faltantes por variable; MCAR artificial; OLS con 4 y 3 predictores respectivamente; R², RMSE, MAE, supuestos, límites físicos, comparación de distribución/correlaciones y cobertura. Cubierto; limitaciones OLS explicitadas. |
| S3.2 Regresión logística | 30 | Informe pp. 4–7, notebook §§2–3. 70/30 agrupado, folds train; selección S1/S2, stepwise y AIC/BIC; tablas β/OR; VIF, linealidad, influencia y residuos; matrices train/test y dos umbrales, métricas y ROC. BIC seleccionado antes de observar test. Cubierto; alta redundancia de alternativas reconocida. |
| S3.3 Estabilidad bootstrap | 30 | Informe p. 8, notebook §4. 10.000 réplicas agrupadas válidas, sin fallos; reajuste OLS/Logit; IC95% clásicos y percentiles para β/OR, siete alertas, convergencia y efectos conjuntos. Cubierto; IC condicional a especificación. |
| S3.4 Impacto de imputación | 9 | Informe p. 9, notebook §5. Misma especificación BIC, eliminación/mediana/OLS, soporte común y disponible, tamaño, cobertura, β, IC, AUC y accuracy. Cubierto; sin afirmación de superioridad por diferencias mínimas. |
| S3.5 Informe integrado | 9 | Informe pp. 1–10: plantilla UNAB, resumen, índice, metodología, resultados, discusión, conclusiones y bibliografía. Control de extensión y lectura visual completados. Cubierto. |
| S3.6 Presentación | 6 | PPTX de 10 diapositivas, guion de 600 s con propuesta de 300 s por integrante y notas. Render y control de desbordamiento correctos. Preparada; exposición real, ensayo, duración efectiva y evaluación oral pendientes. |
| Total | 105 | 99 puntos asociados a criterios técnicos/documentales con evidencia; 6 asociados a presentación preparada, no realizada. No se asigna calificación. |

## Revisión crítica del contenido
- **Continuidad:** conversión S1 15,47%, evidencia de contrastes y Spearman S2, decisiones de redundancia y exclusión de PageValues. No se cambian S1, S2 ni Formativa 2. La máscara original, partición y folds se conservan; 8.631 train y 3.699 test, 1.336/572 compras. Los grupos son firmas de predictores, no identidades reales de personas.
- **Imputación:** RMSE de duración en test oculto 672,20 s vs 1.495,03 s y rebote 0,01823 vs 0,05815 (OLS frente a mediana). Se reconocen heterocedasticidad, no normalidad, influencia y recortes; imputación determinista no restituye toda la varianza. No se usa respaldo para ajustar.
- **Modelamiento:** selección BIC por AP OOF y parsimonia con cribado de VIF; cinco variables originales, 15 parámetros con tramos y categorías. Stepwise/AIC conservan VIF alto y su mismo ajuste final; no se presentan como modelos independientes distintos. Los 569 casos Cook > 4/n no son eliminados. No rechazar curvatura residual no demuestra supuestos ni independencia.
- **Desempeño:** AUC 0,753767; AP 0,350743; Brier 0,116406. Umbral OOF 0,174015: TN 2.005, FP 1.122, FN 163, TP 409; recall 71,50%, precision 26,71%, accuracy 65,26%, F1 0,389. Umbral 0,5 detecta solo 3/572. La diferencia con F2 es descriptiva, no una prueba de superioridad. No se afirma que 409 sean ventas adicionales causadas por una acción.
- **Estabilidad:** 10.000×15 coeficientes; siete alertas exploratorias, no fallos de convergencia. OR conjunto de duración P25→P75 2,696, salida 0,367; OR nuevo/recurrente 1,569. IC condicionales a especificación, escalas y nudos; no incorporan incertidumbre de selección completa.
- **Imputación y negocio:** AUC común 0,7519 / 0,7529 / 0,7522, coberturas operativas 76,72% / 100% / 100%. OLS se conserva por reconstrucción, preservación de relaciones y cobertura, no por supuesta ventaja significativa en AUC. Faltan datos de costos y validación temporal; clasificación retrospectiva sobre sesiones completas, no sistema operativo ni causal.

## Controles ejecutados al preparar el cierre
1. Descarga de artefactos de las ejecuciones exitosas de etapas 4–6, 7–9 y 10–12, más evidencia de línea base. 58 archivos con SHA-256 coincidente en los manifiestos locales; archivos de código no incluidos en esos artefactos se comprueban mediante CI de repositorio.
2. Auditoría numérica independiente: OLS por mínimos cuadrados y RMSE oculto; grupos sin cruce; 16 registros de métricas y AUC por integración de ROC; OR=exp(β), AIC/BIC desde log-verosimilitud; percentiles de 10.000×15 réplicas y siete alertas. Resultado: conforme (`AUDITORIA_NUMERICA_S3.json`).
3. Notebook integrado: 29 celdas, 15 de código y nueve salidas gráficas de los notebooks de avance previamente ejecutados; fuentes compiladas y esquema nbformat válido. Se conservan versiones previas; reejecución integrada nueva mediante workflow de cierre, pendiente de confirmación al preparar esta revisión. Los datos finales se visualizan por defecto desde CSV verificados; el modo RECALCULAR permite regenerar sin sobreescribir evidencia.
4. PDF oficial: diez páginas, render revisado, sin páginas sobrantes. PPTX: diez diapositivas renderizadas y control de desbordamiento conforme. Guion: cinco páginas, distribución temporal total 600 s (aprox. 1.493 palabras; requiere ensayo, ritmo real por confirmar).

## Decisiones y pendientes
- Se crea un notebook integrado nuevo y no se sobrescribe el notebook de avance ni sus manifiestos; la Formativa 2 se mantiene separada y se conserva su huella.
- Se entrega PPTX y guion, no se simula una exposición ni se genera video en nombre de los integrantes. El equipo debe ensayar, grabar o presentar en vivo según indicaciones del curso.
- Corresponde confirmar plazo S3 y descriptores oficiales, autorización del grupo de dos si procede, revisión personal y aprobación cruzada genuina, y entrega Canvas. La nota no se puede garantizar. Las pruebas de GitHub no certifican autoría personal, presentación ni calificación.
