# Auditoría técnica y editorial — Sumativa 2 V4 · Grupo 8
Fecha: 6 de diciembre de 2026. Adaptación y revisión asistidas por IA; aprobación personal de V4 y entrega en Canvas pendientes.

## Alcance y controles ejecutados
- Plantilla oficial UNAB y documento Módulos y evaluación facilitados por el equipo: se conserva portada, ficha de evaluación, índice, seis apartados y bibliografía. PDF renderizado de 7 páginas incluyendo portada e índice, revisado visualmente.
- Se verificaron las 47 huellas de la transferencia V2. S1, los CSV, NPZ, figuras originales, protocolo S3, semillas y dependencias no se modificaron.
- Comparación V2/V3/V4: siete celdas de código completas y sus salidas guardadas son idénticas; seis gráficos y cero salidas de error. Los cambios del notebook son Markdown.
- Python 3.13.5: `verificar_entrega.py` comprobó 38 huellas, estructura DOCX, notebook, reconstrucción MCAR de 2.960 celdas, Holm, momentos de Monte Carlo y sensibilidad. `validar_S2.py` terminó correctamente.
- `reejecutar_S2.py` finalizó con código 0 en copia temporal: comparación de todos los CSV y del protocolo S3 correcta.
- Se conservan los PDF V2 y V3. Las dos figuras compactas del informe V4 sintetizan las distribuciones de permutaciones y correlaciones del notebook sin modificar la evidencia estadística.

## Correspondencia con la rúbrica (87 puntos máximos)
| Criterio | Puntos máximos | Página V4 | Comprobación |
|---|---:|---:|---|
| Bootstrap | 18 | 3 | Cuatro parámetros S1; 20.000 réplicas, percentil/BCa y comparación de intervalos clásicos. |
| Permutación | 15 | 4 | Tres contrastes; 20.000 permutaciones por contraste; distribución nula, resolución p, Holm, interpretación y efectos. |
| Correlaciones | 6 | 4 | Cinco pares Spearman; 10.000 remuestras; IC95%, precisión y sensibilidad. |
| Monte Carlo | 24 | 5 | 100.000 iteraciones por modelo; parámetros S1, composición fija y multinomial, convergencia, MCSE y datos sintéticos. |
| Robustez | 15 | 6 | Coincidencias, winsorización, Tukey, jackknife, valores influyentes y sensibilidad de mezcla. |
| Documentación | 9 | 7 | 12 resultados validados y recomendaciones de S3: corte temporal, PageValues, MCAR y validación. |

Cobertura de los seis criterios, no calificación garantizada. No se comprueba independencia poblacional ni validez externa; los supuestos y la distinción entre asociación y causalidad se hacen explícitos.

## Historial y aprobaciones verificadas
- PR #9 aprobado por Cristian e integrado en 12864b4.
- PR #10 aprobado por Cristian e integrado en e9eb82a.
- PR #11 aprobado por Claudio e integrado en 6744620, preservando el commit c21098d de Cristian.
- Los comentarios de revisión mencionan advertencias. Se revisaron los logs de los jobs 145689415395, 145749791981, 145749791939 y 145938363065: todos concluyeron con éxito. Las advertencias de Node.js 20, punycode y url.parse corresponden al entorno de GitHub Actions. Se mantiene la infraestructura ya probada en esta entrega; no se cambian versiones de acciones sin necesidad.
- No se alteran los registros personales anteriores ni se atribuye el trabajo de IA a otro autor. La V4 es un cambio editorial nuevo y requiere revisión antes de presentarse.

## Entrega
Adjuntar únicamente PDF V4, notebook ejecutado y enlace a GitHub correspondiente a la versión aprobada. El DOCX es una fuente editable. No consta entrega efectiva ni comprobante de Canvas; la autorización de la dupla debe confirmarse si sigue pendiente.
