# Control de entrega y revisión de Sumativa 2 – V3

****Estudiante:** Cristian Pérez Cortés
**Grupo:** 8
**Asignatura:** Estadística Computacional
**Versión revisada:** V3
**Commit de referencia:** 677961d**

## 1. Objetivo

Documentar la revisión de la propuesta V3, considerando la consistencia de los resultados estadísticos, la trazabilidad de los entregables y las validaciones automáticas del repositorio.

## 2. Revisión de Pull Requests

### PR #9 – Control administrativo

- Se identificó README.md como único archivo modificado.
- Se verificaron los cambios visibles de documentación y navegación.
- Se observó una validación cancelada durante la configuración inicial.
- Se registró un comentario de revisión en GitHub.

### PR #10 – Propuesta V3

- Se identificaron ocho archivos modificados.
- Se revisó el informe PDF de siete páginas y las salidas guardadas del notebook con asistencia de IA.
- GitHub informó cuatro validaciones automáticas exitosas.
- No se identificaron conflictos con la rama main.
- Se registró un comentario de revisión en GitHub.

## 3. Control de resultados estadísticos

| Indicador | Resultado de referencia |
|---|---:|
| Sesiones analizadas | 12.330 |
| Compras | 1.908 |
| Tasa de conversión | 15,47 % |
| Réplicas Bootstrap | 20.000 |
| Permutaciones por contraste | 20.000 |
| Iteraciones Monte Carlo por modelo | 100.000 |

La comparación documental asistida no identificó discrepancias en estos indicadores entre el informe y el notebook.

## 4. Observaciones estadísticas para discusión

- La significancia estadística no implica necesariamente causalidad.
- La corrección de Holm permite controlar el error asociado a múltiples contrastes.
- El aumento de las iteraciones Monte Carlo reduce el error de estimación de la media simulada.
- Los análisis de sensibilidad permiten identificar resultados afectados por valores extremos.
- La exclusión preventiva de PageValues del modelo principal de S3 busca evitar una posible fuga de información.

## 5. Reflexión personal

A partir de la revisión de los resultados de la Sumativa 2, se establecen las siguientes reflexiones:

**Simulación Monte Carlo:** A medida que aumenta la cantidad de iteraciones, disminuye el error estándar de la estimación, permitiendo obtener resultados de mayor precisión.

**Correlación y causalidad:** El hecho de que un cliente permanezca más tiempo en una página web no implica necesariamente que realice una compra. Por lo tanto, una asociación estadística entre variables no permite establecer por sí sola una relación de causalidad.

**Fuga de información:** La incorporación de variables que contienen información posterior al evento que se desea predecir puede generar interpretaciones erróneas sobre la precisión del modelo. Por ello, considero importante excluir estas variables para obtener predicciones más confiables y representativas de una situación real.

## 6. Controles pendientes

- Revisar las advertencias de las validaciones automáticas.
- Determinar si corresponde aprobar formalmente los PR #9 y #10.
- Completar la revisión personal de los resultados.

## 7. Alcance y declaración de asistencia de IA

Se utilizó ChatGPT como herramienta de apoyo para la navegación en GitHub, la revisión documental, la interpretación de resultados y la elaboración de este borrador.

No se realizó una ejecución independiente de los cálculos estadísticos durante esta revisión.

Este registro no modifica los datos, el código ni los resultados originales de la Sumativa 2.
