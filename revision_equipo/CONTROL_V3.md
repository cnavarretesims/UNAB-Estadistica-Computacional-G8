# Control de revisión V3 (5 de diciembre de 2026)

**Estado:** propuesta editorial y técnica asistida por IA; pendiente de revisión personal de ambos integrantes. La V2 aprobada en `97ba193` no se sustituye ni se reescribe su historial. La rama parte del PR #9 (control administrativo), que debe revisarse primero. La entrega en Canvas no está acreditada.

| Componente | Observación y cambio |
|---|---|
| Informe | Se mantiene el límite de siete páginas y las seis figuras. Explicaciones más claras de MCAR, IC percentil/BCa, resolución de p, Spearman, MCSE y sensibilidad. Se distinguen 17 predictores y Revenue. La referencia UCI se contrasta con DOI 10.24432/C5F88Q. |
| Notebook | Solo cambia Markdown explicativo y referencias; las siete celdas de código, los conteos y salidas de V2 permanecen idénticos. La propuesta debe revisarse por el equipo. |
| Datos y S1 | No se modifican la fuente, la máscara, los respaldos, los informes ni los resultados de S1. |
| Resultados S2 | Sin cambios de CSV, NPZ, gráficos, protocolo S3, semillas o dependencias. |
| Validación | Se añade verificar_entrega.py: reconstrucción exacta MCAR, contraste independiente de Holm y momentos de Monte Carlo, sensibilidad de mezcla, estructura del notebook y 36 huellas. La ejecución local de validar_S2.py y del nuevo control fue exitosa. |
| Reproducción | Se conserva reejecutar_S2.py; el workflow S2 incorpora el control complementario y publicará la evidencia de V3. |
| Documentación | README principal distingue V2 congelada de V3 propuesta; README S2 incluye comandos multiplataforma y el estado real. |
| Colaboración | Se preservan los PR #6, #7, #8 y #9. El PR #7 es aporte directo de Cristian; esta propuesta no se atribuye a él. No se presupone ninguna aprobación humana nueva. |

La auditoría comprueba cobertura de los seis criterios de la rúbrica (87 puntos máximos), no predice la calificación. El uso de IA se declara y no se certifica la comprensión o participación personal a partir de operaciones automáticas. La aprobación académica final depende de ambos integrantes y de las condiciones del docente.
