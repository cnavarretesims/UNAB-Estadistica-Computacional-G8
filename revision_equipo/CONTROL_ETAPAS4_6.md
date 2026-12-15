# Control técnico — actividades 4, 5 y 6
10/12/2026 · Grupo 8. Preparación y revisión asistidas por IA; no se acredita autoría ni aprobación personal. Línea base `09d8707ec4462869b66fda06a165de5d23162ad3`, PR #13 S2 integrado; dos Actions posteriores exitosas. PR #14 (preparación) recibió controles exitosos antes de la ampliación.

## 4. Partición
12.330 sesiones; 8.631 train (1.336 compras), 3.699 test (572 compras). Firma de 14 columnas completas excluye Revenue, PageValues y ambas enmascaradas. 12.157 grupos, sin intersección entre particiones ni folds train. Semilla 42; tres de diez folds elegidos por conteos y prevalencia, cinco folds internos. Sin uso de métricas para elegir partición. La exposición de S1/S2 y F2 al dataset limita la interpretación de generalización; no hay identificadores reales de usuario.

## 5. Formativa 2
Tres predictores originales: duración de productos, rebote y tipo de visitante. Mediana, log1p duración, escalado y categorías ajustados solo en train/fold. VIF máximo 1,658. Logit converge; OR duración z 2,26; rebote z 0,30; visitante nuevo vs recurrente 2,03; Other p clásico 0,059. Test: AUC 0,7091; AP 0,2959. Con 0,5: TN 3126, FP 1, FN 572, TP 0, accuracy 84,51%, recall 0. Con umbral 0,1831325 por máximo F1 OOF train: TN 2158, FP 969, FN 237, TP 335; accuracy 67,40%, precision 25,69%, recall 58,57%, F1 0,3571. No se confunde detección de compras con accuracy ni se ajusta umbral por test. Se mantiene la estructura docente de cuatro partes (96 puntos Canvas); el notebook tiene síntesis, código y gráficos; revisión personal y entrega pendientes.

## 6. Imputación mediante OLS
Duración: cuatro predictores; rebote: tres; solo columnas completas y admisibles. Entrenamiento sobre 7.607 y 7.606 observaciones, respectivamente. Se imputan 1.480 celdas por variable, sin alterar las observadas. En valores realmente ocultos train OOF, RMSE duración 903,20 vs mediana 2.002,00 s; rebote 0,01816 vs 0,04990. Test oculto: 672,20 vs 1.495,03 s; 0,01823 vs 0,05815. R² de ajuste 0,7568 y 0,8324; heterocedasticidad/no normalidad, RESET rechaza rebote, Cook máximo duración 27,10. Recortes físicos: 5 de duración y 520 de rebote. Resultados no acreditan supuestos satisfechos ni superioridad en clasificación. El respaldo MCAR se abre después de congelar las predicciones y solo se utiliza para evaluación. La selección definitiva exige comparar las tres estrategias y sus distribuciones, correlaciones y cobertura (actividad 7).

## Revisión académica
- F2.1–F2.4: evidencia completa para revisión, no puntos otorgados. S3.1: OLS ejecutada; comparación integral pendiente; otros criterios S3 pendientes.
- No se promete predicción en vivo con variables agregadas de sesión; PageValues excluida. No se usa Revenue ni respaldo para imputar.
- Comprobación local: dos notebooks con 8 y 5 celdas de código y 2 y 3 salidas gráficas, respectivamente; auditoría independiente de split, métricas, OLS, invariancia al test y reejecución aislada. La CI comprueba además toda la línea base congelada. No se certifica una calificación ni se presenta como aprobación del equipo.
