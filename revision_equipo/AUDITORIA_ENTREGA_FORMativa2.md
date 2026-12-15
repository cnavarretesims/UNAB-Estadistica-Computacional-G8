# Auditoría Formativa 2 – Informe 4 | Grupo 8
Fecha: 12/12/2026. Fuente: Semana_3_editable (1).docx, pp. 7–9; plantilla oficial f3_s03_template_formativa2.ipynb del ZIP Semana 3. Entrega oficial: 13/12/2026 23:59, un intento, archivo .ipynb, 0%. No es Formativa 3.

## Matriz de nivel excelente (96 puntos)
| Criterio | Puntos | Evidencia en notebook de entrega | Control |
|---|---:|---|---|
| Preparación de datos | 21 | Parte 1, S1/S2, faltantes, extremos IQR, mediana train, grupos 70/30 y escalado | Ejecución y verificación de huellas y partición |
| Modelo logístico | 30 | Parte 2, tres variables, evidencia de S1/S2, Logit, OR, IC, significancia, VIF | Convergencia y concordancia de coeficientes/OR/VIF |
| Desempeño predictivo | 30 | Parte 3, test, umbrales 0,5 y OOF, matrices, reporte, métricas y ROC/AUC contextualizadas | Conteos exactos, comparación de métricas, figuras |
| Síntesis y reflexión | 15 | Parte 4, conexión S1/S2, evaluación crítica, mejoras S3 | Revisión editorial; confirmación humana pendiente |

## Cambios
Se crea versión autónoma de entrega con datos, partición, evidencias y código congelados incorporados, sin dependencia de clonar el repositorio ni descargar archivos. Se requieren las dependencias Python indicadas. Se conserva el notebook histórico y sus manifiestos para S3. Se explicitan extremos IQR recalculados, correlaciones estables e inestables, interpretación individual OR y significancia, reporte de ambos umbrales, métrica prioritaria, escala AUC y acciones S3. La plantilla usa 20/40/30/10, la rúbrica Canvas 21/30/30/15; prevalece Canvas. No se inventa un tercer integrante. Asistencia IA declarada.

## Entrega
El notebook fuente se versiona sin salidas para que CI genere un archivo ejecutado. Descargar el artefacto **formativa2-entrega-ejecutada** de una ejecución exitosa de "Formativa 2 entrega Canvas"; contiene el .ipynb ejecutado. No subir el ZIP ni la versión fuente sin ejecutar. No equivale a nota ni entrega en Canvas. El resultado del bootstrap pareado S3 no se incorpora a F2; es una práctica previa a S3. Revisión personal y envío pendientes.

## Segunda revisión académica — V2
Se corrige formulación del objetivo, unidad de análisis, vínculo hallazgo/decisión, alcance de la mediana, interpretación contextual de extremos, IC de OR, significado de VIF y definición de AP. Se añade ejemplo hipotético de odds vs probabilidad, discusión de errores de clasificación y síntesis más breve en primera persona plural. No se cambian predictores, modelo, datos, partición, umbral ni resultados. Se agregan aserciones numéricas directas para conteos exactos, métricas, coeficientes, OR y VIF; margen absoluto 1e-5 exclusivamente para AUC/AP por variación observada de ordenamiento numérico hasta 5,32e-6 en CI histórica. Brier y otras métricas mantienen tolerancias estrictas. El nuevo artefacto debe verificarse antes de entrega. No equivale a calificación, autorización de IA ni revisión personal.
