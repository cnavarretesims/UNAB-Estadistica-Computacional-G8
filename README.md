# UNAB · Estadística Computacional — Grupo 8 · Sumativa 1

**Inteligencia comercial predictiva: conversión en comercio electrónico.** Trabajo de avance de Fase 2. Integrantes identificados: Claudio Navarrete Sims y Cristian Pérez (solicitud de continuidad presentada al docente).

## Objetivo y fuente
Analizar los factores de navegación asociados con la compra, sin interpretar asociaciones como causas. Sakar y Kastro (2018), [Online Shoppers Purchasing Intention Dataset](https://doi.org/10.24432/C5F88Q), UCI, CC BY 4.0. 12.330 sesiones, 18 variables. Huella SHA-256 del CSV: b3055ee355f59134d851d32641183cb4a8b45def7124d2f50442a042f358e0d9.

## Reproducir
1. Usar Python 3.13.5 y un entorno virtual.
2. Ejecutar `python -m pip install -r requirements.txt`.
3. Ejecutar `python obtener_datos.py` o colocar el CSV original en `datos/online_shoppers_intention.csv`.
4. Desde la raíz ejecutar `python validar_notebook.py` o ejecutar todas las celdas en Jupyter.
5. Consultar las tablas y gráficos de `datos_preparados/` y `figuras/`. El notebook contiene el código V9 sin salidas incrustadas; la ejecución las regenera.
6. El procedimiento crea los faltantes MCAR (12%, semilla 42) una sola vez o reutiliza y valida los archivos existentes. No utilizar el respaldo MCAR para estimaciones.

## Trazabilidad de la rúbrica
| Criterio | Evidencia reproducible |
|---|---|
| Preparación de datos | CSV fuente, máscara MCAR, respaldo y manifiesto |
| Descriptiva | Tablas descriptivas, frecuencias, perfiles, correlaciones y gráficos |
| Estimación | Tres intervalos de medias por aproximación normal (TCL) y un intervalo de proporción (Wald); Student/Wilson como complementos |
| Hipótesis | Tres contrastes, supuestos, corrección Holm y tamaños de efecto |
| Interpretación | Secciones de interpretación del notebook; decisiones bajo incertidumbre |
| Documentación | Registro de versiones y huellas SHA-256 |

## Colaboración
Los aportes deben ser reales, con mensajes de commit descriptivos, ramas de trabajo y pull requests revisados por el otro integrante. No se consideran las ramas vacías como aportes. El flujo automático de ejecución debe aprobarse antes del merge. El informe PDF definitivo se entregará también en Canvas y podrá incorporarse al repositorio mediante carga del archivo. No se han acreditado aún revisiones cruzadas, ejecución remota ni aprobación docente del grupo. Dar acceso al docente si el repositorio se mantiene privado.

## Actualización V9 · plantilla oficial y ejemplo docente
El informe adopta los siete apartados de la plantilla MCDI501 y el máximo de ocho páginas. El código conserva la base MCAR y los contrastes previos; incorpora `intervalos_docente.csv` y la figura de control de Revenue/faltantes (15 figuras en total). Los métodos Normal/Wald son la referencia del informe; Wilson y los diagnósticos adicionales son complementarios. El PDF V9 y los ejercicios de práctica se entregan como archivos separados; el PDF no está aún cargado en GitHub. La validación remota de V8 fue exitosa (run 45704309220); la nueva ejecución de V9 debe verificarse antes del merge.
