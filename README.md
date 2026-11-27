# UNAB · MCDI501 Estadística Computacional — Grupo 8 · Sumativa 1

**Inteligencia comercial predictiva: conversión en comercio electrónico.** Fase 2: búsqueda y recopilación de información. Docente: Jean Paul Maidana Gonzalez. Integrantes: Claudio Navarrete Sims y Cristian Pérez Cortés. La solicitud de continuidad como grupo de dos integrantes fue presentada al docente; su aceptación debe confirmarse.

## Objetivo y fuente

Analizar factores de navegación asociados con la compra mediante estadística descriptiva e inferencial, sin atribuir causalidad. Sakar y Kastro (2018), [Online Shoppers Purchasing Intention Dataset](https://doi.org/10.24432/C5F88Q), UCI, CC BY 4.0. 12.330 filas de sesión, 18 variables, 1.908 compras. SHA-256 del CSV: `b3055ee355f59134d851d32641183cb4a8b45def7124d2f50442a042f358e0d9`.

## Estructura y reproducción

| Archivo | Función |
|---|---|
| `Sumativa1_Ecommerce.ipynb` | Análisis principal V10; informe de referencia |
| `Semana1_Ejercicios_Resueltos.ipynb` | Ejercicios de práctica separados de la evaluación |
| `Auditoria_Estadistica_Cristian.ipynb` | Control complementario de MCAR y sensibilidad ante coincidencias |
| `requirements.txt` | Versiones fijadas de dependencias |
| `obtener_datos.py` | Descarga y validación de huella del CSV |
| `validar_notebook.py` | Ejecución automatizada de los dos notebooks base |
| `validar_resultados.py` | Comprobación numérica independiente de resultados |
| `.github/workflows/validar.yml` | CI y publicación de evidencia |

Desde la raíz del repositorio, con Python 3.13.5 en un entorno virtual, ejecutar en este orden:

```bash
python -m pip install -r requirements.txt
python obtener_datos.py
python validar_notebook.py
python validar_resultados.py
jupyter nbconvert --to notebook --execute --ExecutePreprocessor.timeout=180 --output-dir=evidencia Auditoria_Estadistica_Cristian.ipynb
```

Si el origen UCI no está disponible, colocar una copia exacta en `datos/online_shoppers_intention.csv` y conservar la comprobación SHA-256. En Jupyter, seleccionar el kernel del entorno y ejecutar las celdas desde la raíz. El notebook principal conserva código sin salidas incrustadas: la ejecución regenera tablas, figuras y notebooks ejecutados. Consultar `datos_preparados/`, `figuras/` y `evidencia/` o el artefacto `evidencia-estadistica` de GitHub Actions. Las salidas regenerables no sustituyen los archivos fuente versionados.

## Trazabilidad académica

| Requisito de la plantilla MCDI501 | Evidencia reproducible |
|---|---|
| Preparación y calidad | CSV, máscara MCAR (semilla 42), respaldo y manifiesto; 1.480 faltantes artificiales en cada una de dos variables |
| Análisis exploratorio | Descriptiva numérica, frecuencias, perfiles, Spearman y 15 figuras |
| Estimación | Tres medias con IC95% normal (TCL), proporción Wald; Student y Wilson como comprobaciones complementarias |
| Contrastes | Dos Welch y un chi-cuadrado de Pearson; supuestos, tamaños de efecto, ajuste Holm |
| Interpretación | Lecturas estadísticas, implicancias comerciales, limitaciones y próximos pasos S2/S3 |
| Notebook e informe | Registro de versiones, huellas SHA-256, validación numérica y CI; PDF final de máximo ocho páginas sin anexos y bibliografía APA 7 |

El respaldo de valores retirados se usa para comprobar integridad y para la imputación futura, nunca para las estimaciones oficiales de esta fase. La auditoría adicional reproduce las 2.960 celdas retiradas y compara la base oficial con un escenario que excluye 125 filas adicionales idénticas: 12.330 frente a 12.205 filas; se conservan las 1.908 compras y las tres decisiones ajustadas por Holm. Conversión 15,4745% frente a 15,6329% (diferencia descriptiva de 0,1585 puntos porcentuales). No se prueba duplicación real ni equivalencia entre escenarios, y la base oficial no se modifica. Los contrastes son exploratorios; independencia y representatividad tienen limitaciones.

## Evidencia y colaboración (27/11/2026)

- [PR #1](https://github.com/cnavarretesims/UNAB-Estadistica-Computacional-G8/pull/1): base V10, 19 commits en la solicitud; [CI 45933456843](https://github.com/cnavarretesims/UNAB-Estadistica-Computacional-G8/actions/runs/45933456843) exitosa para 907a551, con artefacto 15170265694. Aprobación registrada desde la cuenta de Cristian para el estado revisado.
- [PR #3](https://github.com/cnavarretesims/UNAB-Estadistica-Computacional-G8/pull/3): auditoría complementaria, abierto desde la cuenta de Cristian, con dos commits cuyo autor y committer registrado es Codex; [CI 45938069274](https://github.com/cnavarretesims/UNAB-Estadistica-Computacional-G8/actions/runs/45938069274) exitosa para 5f4cbdd, artefacto 15171796112. Revisión técnica documentada; aprobación académica personal del propietario pendiente.
- Esta rama candidata conserva ambos desarrollos y actualiza la documentación mediante asistencia de IA. No sustituye las aprobaciones humanas ni modifica la autoría existente. Su propia CI debe validarse antes de integración definitiva.

Pendientes: revisión personal, integración y CI final; recuperar la rúbrica íntegra de Canvas para contrastar los descriptores; actualizar el informe en la plantilla oficial; incorporar PDF final al repositorio y habilitar acceso al evaluador; confirmar modalidad y entrega en Canvas. No se certifica nota ni participación humana a partir de operaciones automatizadas.

## Referencias

Sakar, C., & Kastro, Y. (2018). *Online Shoppers Purchasing Intention Dataset* [Conjunto de datos]. UCI Machine Learning Repository. https://doi.org/10.24432/C5F88Q

Maidana, J. P. (2026). *Bases de datos disponibles para el proyecto del curso* [Apunte]. Universidad Andrés Bello.

Universidad Andrés Bello. (2026). *Evaluación Sumativa 1: Análisis exploratorio e inferencial* [Plantilla y ejemplo docente]. 
