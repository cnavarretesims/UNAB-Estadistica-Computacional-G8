# Refuerzo de criterios S3 — revisión académica Grupo 8

12/12/2026 · asistencia IA declarada. Se conservan la partición, modelos, umbrales, resultados y entregables congelados. No se incorpora ningún algoritmo fuera de rúbrica.

## S3.1 — Imputación (21 puntos)

En entrenamiento OOF con valores ocultos, OLS reduce RMSE de duración de 2.002,00 a 903,20 s (54,89%) y de rebote de 0,049901 a 0,018157 (63,62%). En test oculto: 1.495,03 a 672,20 s y 0,058145 a 0,018229. La comparación se realiza sobre las mismas celdas; eliminación no reconstruye valores. OLS mantiene cobertura completa y reduce distorsión descriptiva de Spearman frente a mediana: ProductRelated/duración 0,00954 vs 0,06352 y rebote/salida 0,04425 vs 0,05280. El KS descriptivo de duración es 0,01144 vs 0,05931. No es prueba de hipótesis KS. La imputación determinista no recupera toda la varianza y los supuestos OLS presentan limitaciones.

## S3.2 — Logit (30 puntos)

| Método | AP OOF | AUC OOF | VIF máx. | Parámetros |
|---|---:|---:|---:|---:|
| S1/S2 | 0,292984 | 0,727971 | 2,83 | 11 |
| Stepwise | 0,310881 | 0,745680 | 14,62 | 21 |
| AIC | 0,309067 | 0,746649 | 14,62 | 21 |
| BIC | 0,308642 | 0,741087 | 3,12 | 15 |

BIC representa el criterio de información por AP OOF dentro de 0,005 respecto de AIC; Stepwise/AIC comparten especificación y presentan VIF alto. BIC mejora frente a S1/S2 en AP OOF (+0,015658) y AUC OOF (+0,013116), sin afirmar superioridad estadística. En test, diferencia descriptiva BIC menos S1/S2: AUC +0,023750, AP +0,033715. A umbral OOF, recall sube de 60,66% a 71,50%, precisión baja de 28,05% a 26,71%. El modelo no maximiza simultáneamente todas las métricas. Umbral 0,5 detecta solo 3 compras de 572. No se ajusta umbral por test.

## S3.3 — Bootstrap (30 puntos)

10.000 réplicas agrupadas de entrenamiento, 15 parámetros, cero fallos registrados, siete alertas exploratorias. Para duración Q25→Q75 OR conjunto 2,696 (IC bootstrap 2,180–3,354); para salida 0,367 (0,294–0,459); visitante nuevo frente a recurrente 1,569 (1,315–1,872). Los tramos no se interpretan como efectos unitarios independientes. Los intervalos son condicionales a especificación y no causalidad.

## S3.4 — Impacto (9 puntos)

Comparar en 2.838 casos completos comunes: AUC eliminación 0,751873; mediana 0,752875; OLS 0,752180. Cobertura operativa: 76,72%, 100%, 100%. En 3.699 casos disponibles, mediana/OLS AUC 0,753703/0,753767; AP 0,343883/0,350743. La diferencia AUC es mínima; elegir OLS por reconstrucción y cobertura, no por superioridad predictiva demostrada. Los umbrales OOF de este experimento de sensibilidad son propios de cada estrategia, distintos del umbral del modelo principal.

## Refuerzo de incertidumbre, sin cambiar modelos

El script [evidencia_pareada_s3.py](../S3/src/evidencia_pareada_s3.py) calcula IC percentil 95% por 2.000 remuestras agrupadas de test para diferencias pareadas de RMSE/MAE (mediana menos OLS) y AUC/AP (BIC menos S1/S2). Es evidencia complementaria del criterio, no reemplaza bootstrap de parámetros de entrenamiento. Las comparaciones son retrospectivas, condicionales y exploratorias porque el test ya fue consultado; no se permite elegir nuevos modelos, no se reclama validación externa. El resultado se publica como artefacto de CI; no se anticipa su signo ni significancia.

## S3.5 y S3.6

Esta nota complementa el informe de diez páginas y la defensa, sin exceder extensión ni modificar resultados. Para la exposición: explicar el contraste entre error de reconstrucción y capacidad predictiva, la selección BIC, el costo de falsos positivos y las siete alertas. Revisar personalmente los archivos y ensayar diez minutos. Los descriptores oficiales por nivel y la exposición real siguen sin acreditarse.
