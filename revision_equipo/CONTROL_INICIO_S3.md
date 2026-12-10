# Auditoría de inicio de Formativa 2 y Sumativa 3
Fecha: 10/12/2026. Revisión técnica asistida por IA; no acredita autoría ni aprobación personal de integrantes.

## Línea base verificada
- `main` inicial: `09d8707ec4462869b66fda06a165de5d23162ad3`; PR #13 integrado. Sin PR abiertos al iniciar.
- GitHub Actions post-merge: [S2](https://github.com/cnavarretesims/UNAB-Estadistica-Computacional-G8/actions/runs/47776318448) y [notebook](https://github.com/cnavarretesims/UNAB-Estadistica-Computacional-G8/actions/runs/47776318648), ambas exitosas.
- Copia local S1: 10 huellas SHA-256 del manifiesto verificadas; 12.330 sesiones y 18 columnas; 1.908 compras (15,4745%). 125 filas idénticas adicionales; no hay identificador de usuario. 1.480 celdas MCAR por variable (12% redondeado); 173 sesiones con ambas variables faltantes, 2.787 con al menos una y 9.543 completas. El respaldo no es predictor.
- Comparación de tres objetos S2 con GitHub: `resultados_validados_S3.csv`, `robustez_parametros.csv`, `protocolo_S3.json`, idénticos. 12 registros validados (4 parámetros, 3 contrastes, 5 correlaciones). No se repiten ni reentrenan S1/S2.
- PDF S2 V5: la copia dentro del ZIP de entrega coincide con objeto Git `9840881730250fc21757800e82a1c2b9068f04b1`; notebook `dc1e46fa66b3052d2c77b2c55d694ce5b418914f`. Una copia PDF local independiente tenía huella distinta: no usarla como referencia exacta; no se conoce causa de la diferencia. No se verifica qué copia llegó a Canvas.

## Evidencia para decisiones S3
| Resultado heredado | Aplicación prevista |
|---|---|
| Revenue 15,47%; IC BCa 14,85–16,12%; variación relativa 1,02% | Prevalencia y referencia; baseline mayoritario accuracy 84,53%, no confundir con capacidad de detectar compras. |
| ProductRelated_Duration, BounceRates y VisitorType: tres decisiones de rechazo mantenidas en S2 | Candidatos exploratorios, no causalidad; magnitud de efectos puede cambiar. |
| Spearman ProductRelated/duración 0,882; Administrative/duración 0,941; Informational/duración 0,951 | Considerar predictores de imputación y redundancia; no son correlaciones con Revenue. |
| BounceRates/ExitRates 0,603, sensible (cambio máximo 0,195) | Candidato de imputación sujeto a verificación en train; controlar VIF. |
| Duración, rebote y número de páginas: sensibilidad máxima 34,27%, 70,83% y 31,72% | Comparar tratamiento de extremos sin eliminar indiscriminadamente; umbral 10% exploratorio. |
| PageValues: riesgo de fuga | Excluir del modelo principal; corte retrospectivo hasta acreditar disponibilidad previa. |

## Observaciones de profesor
- Evitar fuga por preprocesamiento fuera de train, uso del respaldo MCAR, coincidencias entre conjuntos y selección por métricas de test.
- S1/S2 ya exploraron todo el conjunto y F2 exige test: no presentar S3 como prueba externa independiente; fijar protocolo, seleccionar exclusivamente dentro de train y declarar exposición previa.
- Imputación: comparación justa sobre test común además de cobertura. AIC/BIC comparables solo bajo mismas observaciones; stepwise y criterio de información deben distinguirse. La estabilidad de un predictor en S2 no demuestra capacidad predictiva multivariable.
- F2: rúbrica 96, entrega 13/12 23:59; plantilla notebook 100. S3: criterios 105 y ponderación 60%, fecha y descriptores por nivel aún no aportados. No publicar material docente.
- Esta etapa crea plan, estructura y controles; aún no genera split ni modelos ni métricas predictivas. Revisión humana y normativa de IA pendientes; no se atribuyen aportes automatizados a los estudiantes.
