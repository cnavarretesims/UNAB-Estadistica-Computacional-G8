# Auditoría complementaria de continuidad S3 — Grupo 8

Fecha: 12/12/2026. Revisión asistida por IA, no calificación oficial ni contribución personal acreditada.

## Evidencia observada
PR14 abierto, integrable técnicamente, sin revisiones registradas al consultar. Commit inicial 45b87ae34867c3f3c93d4e3da3bfd0a29dfd6bea. CI cierre integrado 48824366210, etapas 7–9 48824366310 y notebook 48824366201: éxito. CI F2 48824366270 y etapas 10–12 48824366193: fallo en comparación de métricas; diferencia absoluta máxima observada 5,13024671e-8, matrices de confusión coincidentes en las filas alcanzadas. No se presume que el resto de las pruebas haya finalizado.

## Corrección
Tolerancia absoluta 1e-6 exclusivamente en AUC y AP para diferencias de ordenación numérica; se conserva comparación estricta para matrices de confusión, Brier, coeficientes, OR, umbrales y bootstrap. Se actualizan huellas de fuentes y documentos modificados; no se modifican datos ni resultados. Nueva CI requerida. No se cambia S1/S2 ni el notebook de Formativa 2.

## Revisión académica
- S3.1: Informe pp. 3–4; notebook integrado §§1–1.4; comparación de tres estrategias y OLS.
- S3.2: Informe pp. 4–7; notebook integrado §§2–3; selección OOF, diagnósticos y desempeño.
- S3.3: Informe p. 8; notebook integrado §4; 10.000 réplicas, 15 parámetros, siete alertas.
- S3.4: Informe p. 9; notebook integrado §5; tres estrategias y soporte común.
- S3.5: Informe pp. 1–10 y Word editable; cierre integrado ejecutado en CI 48824366210.
- S3.6: PPTX de diez láminas y guion de 600 s preparados; exposición real pendiente.

El modelo BIC obtiene AUC 0,753767, AP 0,350743, recall 71,50%, precisión 26,71% y 1.122 falsos positivos en test. La precisión baja impide afirmar eficiencia comercial sin datos de costos. La exactitud de un clasificador siempre negativo es 84,54%; no se debe privilegiar accuracy en un problema desbalanceado. La imputación OLS mejora reconstrucción y cobertura, no demuestra superioridad estadística en AUC. Bootstrap condicional a la especificación y sin validación externa; no se afirma causalidad. Los seis criterios están documentados, cinco cuentan con evidencia técnica/documental (99 puntos asociados); la exposición real representa seis puntos y no se acredita. Descriptores oficiales por nivel y plazo S3 no recuperados.

## Puertas de cierre
Confirmar nueva CI de todos los workflows, revisión real de ambos estudiantes, autorización de dupla si procede, ensayo de diez minutos y entrega Canvas. No fusionar PR14 mientras la verificación esté pendiente.
