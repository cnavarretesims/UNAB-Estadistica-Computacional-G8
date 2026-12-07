# Control de calidad V5 · Sumativa 2 · Grupo 8

Revisión técnica del 07/12/2026, posterior al plazo original de Canvas. Análisis y edición asistidos por IA; no constituye evaluación oficial ni aprobación humana del equipo.

## Cobertura de rúbrica y verificación independiente

| Criterio | Máximo | Evidencia en V5 |
|---|---:|---|
| Bootstrap | 18 | p. 3: cuatro parámetros, 20.000 réplicas por parámetro, clásicos/percentil/BCa, contraste independiente con SciPy, asimetría y limitaciones. |
| Permutación | 15 | p. 4: tres contrastes con 20.000 permutaciones, valor p ajustado Holm, distribuciones nulas, magnitudes e interpretación no causal. |
| Correlaciones | 6 | p. 4: cinco pares, 10.000 réplicas pareadas, IC y sensibilidad; comparar predictores juntos y separados fuera de muestra. |
| Monte Carlo | 24 | p. 5: dos modelos originales y extensión de seis escenarios-modelo con 100.000 réplicas cada uno; bootstrap estratificado, varianza total, dos metas, 12 probabilidades, 24 diagnósticos de convergencia, fidelidad sintética. |
| Robustez | 15 | p. 6: jackknife, coincidencias, winsorización, Tukey y 27 diagnósticos ante tolerancias alternativas. |
| Documentación | 9 | p. 7: 12 resultados validados, recomendaciones accionables, control de fuga, MCAR, métricas y referencias. |

La cobertura es compatible con el descriptor Excelente de cada criterio; 87 puntos son un máximo potencial, no una nota asegurada. El docente podría penalizar limitaciones de profundidad, supuestos o políticas académicas. Las tasas remuestreadas representan incertidumbre de muestreo bajo estabilidad e independencia; no se conoce cobertura externa, dependencia entre sesiones ni estabilidad temporal. Las metas 15 y 16 % y cambios de mezcla ±5 pp se eligieron como escenarios ilustrativos, no como datos de negocio ni intervenciones causales. El criterio de 10 % no es norma estadística; los resultados se contrastan con 5 y 20 %. En el segmento Otros (n=85), la tasa se estima con mayor incertidumbre.

## Resultados añadidos

- Mezcla histórica con tasas fijas (extensión): media 1.908,04, DE 40,33; P(conversión ≥16 %) 5,53 %. Con tasas remuestreadas: media 1.907,98, DE 56,74; rango central 95 % de 1.798 a 2.020 compras; P ≥16 % 12,82 %.
- Riesgo de incumplir 15 % en mezcla histórica: 7,28 % (tasas fijas) y 15,17 % (tasas remuestreadas). Para +5 pp nuevos, P ≥16 % = 52,01 % con tasas remuestreadas.
- La decisión de estabilidad de los cuatro parámetros no cambia con 5, 10 y 20 % relativos. Rebote/salida cambia clasificación al relajar |Δρ| de 0,10 a 0,20: tratar con cautela.
- Se verificaron SHA-256 de la transferencia de 47 archivos originales; S1 permanece intacta, al igual que los CSV, NPZ y figuras originales y protocolo S3. El manifiesto S2 se amplía a los resultados nuevos.
- Notebook ejecutado íntegramente: 8 celdas de código, 8 gráficos, 0 errores; se verificaron por separado las cifras originales y las nuevas con los scripts `validar_S2.py` y `verificar_entrega.py`. PDF de siete páginas, revisado visualmente; plantilla, índice y secciones conservados. Se añadieron Efron y Tibshirani (1993) y NIST (s. f.) en referencias.

## Entrega

Adjuntar el PDF V5, notebook ejecutado y enlace al commit o rama V5. El DOCX es editable, no requerido en Canvas. La V4 y la línea base permanecen accesibles; las revisiones anteriores no equivalen a aprobación de V5. Verificar normativa de IA, autorización de la dupla y disponibilidad de Canvas. No consta presentación ni calificación oficial.
