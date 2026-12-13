# Preparación de defensa oral — Grupo 8
Material de estudio, no respuestas atribuidas a estudiantes. Practicar y responder con palabras propias. Diez minutos: cinco por integrante.

1. **¿Qué problema resolvemos?** Clasificar retrospectivamente sesiones que terminan en compra (Revenue), no predecir personas ni causar ventas.
2. **¿Cómo se conectan S1 y S2?** S1 identificó asociaciones y faltantes MCAR artificiales; S2 validó decisiones de contraste y detectó redundancia/sensibilidad. S3 usa esos resultados para elegir variables, imputar y validar.
3. **¿Qué significa MCAR?** Ausencia completamente aleatoria. Se introdujeron 1.480 faltantes por variable en duración y rebote; el patrón real de otros datasets no se infiere.
4. **¿Por qué OLS en lugar de mediana?** Menor RMSE de reconstrucción: 1.495,03→672,20 s y 0,058145→0,018229. El bootstrap pareado aporta IC positivos; no prueba mejora AUC frente a mediana.
5. **¿Qué limitaciones tiene OLS?** Heterocedasticidad, no normalidad, recortes físicos y pérdida de varianza residual; imputación determinista no propaga toda la incertidumbre.
6. **¿Cómo se evita fuga?** Partición 70/30 agrupada, ajustes solo en train/fold, PageValues excluida, respaldo oculto solo para evaluación. La exploración previa de toda la base limita independencia externa.
7. **¿Qué son Stepwise, AIC y BIC?** Selección bidireccional por LR y criterios de información que penalizan complejidad. BIC penaliza más por parámetro en esta muestra.
8. **¿Por qué BIC si AIC tiene AP interna algo mayor?** VIF 3,12 vs 14,62, 15 vs 21 parámetros, AP OOF 0,3086 competitiva. La regla de selección se fijó antes de test.
9. **¿Qué significa AUC 0,7538?** Capacidad de ordenar compras por encima de no compras, moderada; no equivale a 75,38% de aciertos.
10. **¿La mejora es significativa?** Frente a S1/S2, ΔAUC 0,02375 [0,01223;0,03511] y ΔAP 0,03371 [0,01396;0,05381]; IC pareados exploratorios, condicionados a modelos congelados y test previamente consultado.
11. **¿Por qué no usar accuracy?** Mayoritaria 84,54% sin detectar compras. Umbral 0,174 OOF: TP409, FN163, FP1122, TN2005; recall 71,50%, precisión 26,71%.
12. **¿Qué diferencia recall de precision?** Recall 409/572 (compras detectadas); precision 409/1531 (alertas correctas). No son ventas adicionales.
13. **¿Para qué bootstrap 10.000?** Cuantificar variabilidad de parámetros mediante remuestras agrupadas train y reajuste de OLS de duración y Logit; IC percentil comparados con clásicos, condicionales a especificación.
14. **¿Qué son siete alertas?** Duración z y tramo3, salida z y tres tramos, T3. Seis cambios de signo >10%; salida z IC 1,65 veces más ancho. No son fallos de convergencia.
15. **¿Qué significa OR 2,696?** Odds condicionales de compra al comparar P25→P75 de duración; no probabilidad multiplicada ni efecto causal.
16. **¿La imputación modifica el desempeño?** AUC común 0,7519–0,7529; eliminación pierde 23,28% de cobertura, mediana y OLS conservan 100%. No se demuestra equivalencia.
17. **¿Se puede desplegar?** Aún no. Definir instante de predicción, variables disponibles antes de compra, nuevas cohortes temporales, calibración y costos de errores; prueba comercial controlada.
18. **¿Cómo reproducir?** Python 3.13.5, dependencias fijadas, notebook V2 y validadores. Diferenciar 10.000 réplicas train de 2.000 pareadas test. Revisar artefacto ejecutado y manifestación de huellas.
