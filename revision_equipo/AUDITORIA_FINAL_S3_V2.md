# Auditoría docente crítica — Sumativa 3 V2
Fecha 13/12/2026. Alcance: plantilla oficial de cuatro páginas y seis criterios puntuados (105), no descriptores por nivel. Asistencia IA declarada; no nota oficial ni aprobación personal.

## Trazabilidad de los criterios
| Criterio | Puntos máximos | Evidencia | Observación crítica |
|---|---:|---|---|
| Faltantes | 21 | Informe pp.3–4; notebook 1; 3 estrategias, OLS 4/3 predictores, RMSE/MAE/R² y diagnóstico | MCAR artificial, heterocedasticidad y recortes; no extrapolar a MAR/MNAR. |
| Logit | 30 | Informe pp.4–7; notebook 2–3; 70/30, S1/S2, Stepwise, AIC/BIC, OR, diagnóstico y ROC | BIC moderado; 1.122 FP; VIF elevado en otras rutas; test explorado previamente. |
| Bootstrap | 30 | Informe p.8; notebook 4; 10.000×15, siete alertas, IC clásicos/percentiles | Condicional a especificación y transformaciones; no cubre toda incertidumbre de selección. |
| Impacto | 9 | Informe p.9; notebook 5; tres ajustes, tamaño, IC, AUC/accuracy y cobertura común | AUC similares no prueban equivalencia; OLS se justifica por reconstrucción. |
| Informe | 9 | 10 páginas, formato UNAB, S1→S2→S3, bibliografía | Revisar lectura final y citas APA; no confundir evidencia retrospectiva con despliegue. |
| Exposición | 6 | 10 láminas, guion 600 s, 300 por integrante, notas y material de estudio | Ensayo y exposición real pendientes; explicar con palabras propias. |

99 puntos asociados a criterios técnicos/documentales cubiertos; los 6 de exposición no se acreditan con un PPT. No asignar puntaje como profesor sin evaluación efectiva.

## Control de contribuciones
Cristian realizó cuatro commits en PR14: d75123d, 1c4aafe, e55f9f6, 58ccaa1, siete archivos. Se comprobaron identidades Git de los siete contra el ZIP preparado. Se conserva el historial; no se reescribe ni se atribuyen aportes de IA a estudiantes. Los nuevos cambios de cierre se agrupan en un commit funcional.

## Correcciones de cierre
El validador anterior solo verificaba V1; se añade validador independiente de V2, huellas de siete archivos, verificación de páginas/láminas/notas y concordancia estadística, ejecución de las 16 celdas y publicación de notebook ejecutado. V1 y S1/S2/F2 conservados. La nueva CI debe terminar con éxito antes de declarar cierre. El informe y PPT originales V2 no se modifican porque ya integran los intervalos y alertas; verificar visualmente la presentación y ensayar. La aprobación cruzada y Canvas son responsabilidad del equipo.

## Ajuste posterior de alcance
Cristian retiró los dos guiones V2 de apoyo en 98869c1 y c741a7e. La comprobación histórica de 600 segundos se conserva como antecedente; el control actual verifica cinco archivos y las diez láminas con notas. El paquete no incluye guiones separados ni material de preparación de defensa. No se certifica duración real ni aprobación personal.
