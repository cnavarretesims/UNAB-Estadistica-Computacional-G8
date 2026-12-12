# Actividades 7–9 | Grupo 8 — avance de Sumativa 3

Trabajo técnico asistido por IA; no se atribuye autoría ni aprobación personal. La línea base S1/S2, Formativa 2 y los archivos verificados de las etapas 4–6 se conservan. Se utilizaron los mismos datos, partición 70/30 y cinco folds agrupados congelados. SHA-256 de partición comprobada: `ed13576b91b694119f9634d6f9b9676e4e7babecd6b30da2cdf24cba04cd83de`.

## 7. Comparación de imputación
- Eliminación: 6.705 de 8.631 sesiones train (77,69%); mediana y OLS: 8.631 (100%). Comparación interna OOF agrupada, modelo de referencia S1/S2 constante; el conjunto completo común contiene 6.705 sesiones. No se comparan ingenuamente métricas de cohortes distintas.
- OLS conserva mejor la asociación duración/cantidad de productos (cambio absoluto rho train 0,0095, frente a 0,0635 mediana) y reduce la pérdida de dispersión. El cambio rho de rebote/salida es 0,0442; interpretar con cautela por sensibilidad previa. KS es descriptivo, no test entre muestras independientes. PageValues solo auditoría histórica, no diseño.
- AP OOF: OLS 0,2904, mediana 0,2805; AUC 0,7234 frente a 0,7089. Elección: cobertura completa y AP en train, con tolerancia predefinida de 0,005 a favor de OLS por menor RMSE de reconstrucción previo. La evaluación comparativa final en test (actividad 12) queda pendiente; no se usa el respaldo MCAR como predictor.

## 8. Tres familias logísticas
- S1/S2: duración de productos, rebote y tipo de visitante, asociados con Revenue en S1 y contrastes conservados en S2.
- Stepwise bidireccional por LR de bloques: entrada p<0,05, salida p>0,10. Candidatos: comportamiento de navegación (redundancia documentada en S2), visitante, mes, fin de semana y SpecialDay (contexto temporal). No se incluyen códigos técnicos no priorizados ni PageValues. AIC y BIC: backward independiente, mismo soporte de entrenamiento y verosimilitud binomial.
- Winsorización P1/P99 de conteos y duraciones como escenario conservador (S2 mostró sensibilidad de Tukey); log1p y estandarización. Tasas sin recorte adicional; imputación OLS acotada físicamente. Codificación de categóricas por bloques y referencia explícita; todos los ajustes ocurren dentro de train/fold.
- ROC-AUC OOF: S1/S2 0,7234, Stepwise 0,7458, AIC 0,7478, BIC 0,7422. BIC: AP 0,3228 vs AIC 0,3244 (diferencia 0,0016), por lo que se elige BIC como representante de la tercera familia bajo tolerancia AP 0,005 y parsimonia. Cinco variables originales y 15 coeficientes incluidos intercepto y dummies; Stepwise/AIC ocho y 18 coeficientes. Stepwise y AIC coinciden en la especificación full train, pero las rutas de selección en folds difieren.
- Coeficientes, OR, IC95 clásicos y agrupados, trazas de selección, especificaciones por fold y puntuaciones internas versionadas. Los OR son asociaciones condicionales, no causales; las inferencias tras selección y preprocesamiento son exploratorias, no confirman hipótesis independientes. No se elige todavía el modelo final.

## 9. Diagnóstico crítico
- Todos los ajustes completos convergen y tienen rango completo. VIF máximo: S1/S2 1,92; Stepwise/AIC 5,09 para duración, BIC 2,57. VIF 5 es una alerta exploratoria, no regla absoluta.
- LR cuadrático/cúbico sobre escalas transformadas, Holm dentro de modelo: evidencia de no linealidad en duración en todos los modelos y en rebote del modelo base o salida en modelos ampliados. Diagnóstico de especificación exploratorio, no prueba de cumplimiento. Recomendar comparar términos no lineales/splines exclusivamente en train y documentar su impacto antes de congelar el modelo final.
- Cook, leverage, residuos Pearson y deviance; umbrales 4/n y 2k/n como cribado, no eliminación automática. Sensibilidad al retirar 10 casos más influyentes con transformación fija: febrero pasa de 3 compras/130 a 0/127 en Stepwise/AIC/BIC. La estimación alternativa del coeficiente diverge (cambio >25) y no es interpretable por separación. Mantener registros, considerar agrupación temporal justificada o regularización/sensibilidad en etapas posteriores; vigilar fallos de bootstrap. No afirmar cumplimiento de supuestos ni tratar residuos binarios como normales.

## Continuidad
El notebook `S3/Avance_Etapas7_9.ipynb` complementa al maestro existente (etapas 4–6). Su integración final debe hacerse al cerrar el trabajo, actualizando controles y huellas de manera coordinada. Evaluación del test, métricas finales, bootstrap de coeficientes/OR, impacto de imputación y comunicación final pendientes. La prueba compartida con F2 y la exposición histórica S1/S2 no son validación externa. Revisar personalmente las interpretaciones y confirmar normativa docente, fecha y rúbrica detallada S3.

Reproducción desde la raíz: instalar `S3/requirements_preparacion.txt` y ejecutar `python S3/src/validar_etapas7_9.py`. El control reejecuta los análisis sin sustituir CSV versionados.
