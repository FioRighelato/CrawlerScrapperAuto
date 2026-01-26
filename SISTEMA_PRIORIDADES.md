# Sistema de Prioridades del Scraper ODS

## Cómo Funciona

El scraper ahora usa un **sistema de pesos** para procesar primero las URLs más importantes:

### Pesos por Dominio (Peso × 10)

| Dominio | Peso | Descripción |
|---------|------|-------------|
| **indec.gob.ar** | 10 | Fuente oficial principal de estadísticas de Argentina |
| **trabajo.gob.ar** | 9 | Ministerio de Trabajo - Estadísticas laborales |
| **generos.gob.ar** | 9 | Ministerio de Género - ODS 5 |
| **srt.gob.ar** | 8 | Superintendencia de Riesgos del Trabajo |
| **datos.gob.ar** | 8 | Portal de datos abiertos del gobierno |
| **economia.gob.ar** | 7 | Ministerio de Economía |
| **mecon.gob.ar** | 7 | Ministerio de Economía (alternativo) |
| **desarrollosocial.gob.ar** | 7 | Ministerio de Desarrollo Social |
| **argentina.gob.ar** | 6 | Portal general del gobierno |
| **jus.gob.ar** | 6 | Ministerio de Justicia |
| **wikipedia.org** | 3 | Solo como referencia secundaria |
| **scholar.google.com** | 2 | Solo como referencia secundaria |

### Prioridad por Contenido

| Tipo de Contenido | Puntos | Ejemplos |
|-------------------|--------|----------|
| **Archivos de datos** | +50 | .zip, .csv, .xlsx, .xls |
| **Keywords alta prioridad** | +20 | estadística, microdatos, eph, género, brecha-salarial |
| **Páginas de estadísticas** | +10 | /estadisticas/, /datos/, /indicadores/ |
| **Páginas relevantes** | +5 | /empleo/, /trabajo/, /genero/ |

## Cálculo de Prioridad Total

\`\`\`
Prioridad Total = (Peso del Dominio × 10) + Prioridad del Contenido
\`\`\`

### Ejemplos:

1. **Archivo ZIP del INDEC**
   - Dominio: indec.gob.ar (peso 10) = 100 puntos
   - Contenido: .zip = 50 puntos
   - **Total: 150 puntos** ⭐⭐⭐

2. **Página de estadísticas del Ministerio de Trabajo**
   - Dominio: trabajo.gob.ar (peso 9) = 90 puntos
   - Contenido: /estadisticas/ = 10 puntos
   - **Total: 100 puntos** ⭐⭐

3. **Artículo de Wikipedia**
   - Dominio: wikipedia.org (peso 3) = 30 puntos
   - Contenido: keywords relevantes = 5 puntos
   - **Total: 35 puntos** ⭐

## Keywords de Alta Prioridad

El scraper busca específicamente:

### Estadísticas Laborales
- estadística, microdatos, tabulados
- eph, encuesta-permanente, mercado-laboral
- indicadores-laborales, tasas-empleo

### Género (ODS 5)
- género, mujer, mujeres, femenino
- brecha-genero, brecha-salarial
- igualdad-genero, participacion-femenina

### Trabajo Decente (ODS 8)
- trabajo-decente, condiciones-laborales
- empleo-registrado, empleo-formal
- remuneración, salario, ingreso-laboral

## Resultado

El scraper ahora:
1. ✅ Procesa **primero** archivos de datos del INDEC
2. ✅ Luego páginas oficiales del gobierno con estadísticas
3. ✅ Finalmente referencias secundarias (Wikipedia, Scholar)
4. ✅ Se enfoca en **estadísticas laborales específicas sobre género**
5. ✅ Ignora completamente redes sociales y páginas irrelevantes
