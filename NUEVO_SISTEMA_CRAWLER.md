# Nuevo Sistema: Crawler Automático con Prioridades

## ✅ Cambios Realizados

### 1. Crawler Automático Mejorado (`scripts/auto_crawler.py`)
- ✅ **Sistema de prioridades integrado** (de SISTEMA_PRIORIDADES.md)
- ✅ **Cola con prioridad**: Explora primero las URLs más importantes
- ✅ **Scoring automático**: Calcula prioridad de cada URL/dataset
- ✅ **Resultados ordenados**: Datasets ordenados por prioridad

### 2. Scraper Integrado Actualizado (`scripts/integrated_scraper.py`)
- ✅ **Usa crawler automático** en lugar de funciones hardcodeadas
- ✅ **Eliminadas dependencias** de `scrape_html_tables` functions
- ✅ **URLs semilla configurables**
- ✅ **Mantiene toda la funcionalidad** de procesamiento y normalización

### 3. Integración con Frontend
- ✅ **Compatible con el HTML actual** (index.html)
- ✅ **Mismo endpoint de API** (/api/scrape/start)
- ✅ **Misma base de datos**
- ✅ **Mismos gráficos y tablas**

## 🚀 Cómo Funciona Ahora

### Flujo Anterior (Hardcodeado):
```
URLs Fijas → Funciones Específicas → Scraping → Datos
```

### Flujo Nuevo (Automático):
```
URLs Semilla → Crawler Explora → Descubre Datos → Scraping Automático → Datos
```

## 📋 Sistema de Prioridades

El crawler usa el mismo sistema de prioridades que tenías:

```python
priority_weights = {
    # FUENTES ONU ARGENTINA
    'argentina.un.org': 95,
    
    # FUENTES NACIONALES
    'argentina.gob.ar': 90,
    'indec.gob.ar': 95,
    'trabajo.gob.ar': 88,
    'srt.gob.ar': 86,
    # ... etc
}
```

**Bonus adicionales:**
- +50 puntos: Archivos .zip, .csv, .xlsx, .xls
- +20 puntos: URLs con 'estadistica', 'microdatos', 'eph', 'genero'
- +10 puntos: URLs con '/estadisticas/', '/datos/', '/indicadores/'
- +5 puntos: URLs con '/empleo/', '/trabajo/', '/genero/'

## 🎯 URLs Semilla Configuradas

En `integrated_scraper.py`:

```python
seed_urls = [
    'https://www.argentina.gob.ar/trabajo/estadisticas',
    'https://www.indec.gob.ar/',
    'https://www.srt.gob.ar/estadisticas/',
]
```

Desde estas URLs, el crawler:
1. Explora automáticamente enlaces relacionados
2. Detecta páginas con datos relevantes
3. Descarga archivos Excel/CSV
4. Extrae tablas HTML
5. Todo ordenado por prioridad

## 🔧 Uso

### Desde el Frontend (Recomendado)

1. **Abrir el dashboard:**
```
http://localhost:5000
```

2. **Hacer clic en "Iniciar Scraping"**

3. **El crawler automático:**
   - Explora las URLs semilla
   - Descubre datos automáticamente
   - Scrapea con prioridades
   - Guarda en la base de datos

### Desde Línea de Comandos

```bash
# Ejecutar el scraper integrado (usa crawler automático)
.venv\Scripts\python.exe scripts/integrated_scraper.py 50

# Probar solo el crawler
.venv\Scripts\python.exe scripts/test_auto_crawler.py

# Probar con una URL específica
.venv\Scripts\python.exe scripts/auto_crawler.py https://www.indec.gob.ar
```

### Desde Python

```python
from scripts.integrated_scraper import IntegratedScraper

# Crear scraper (ahora usa crawler automático)
scraper = IntegratedScraper('data/scraping.db', max_pages=50)

# Ejecutar (explora automáticamente)
result = scraper.run_all_scrapers()

print(f"URLs procesadas: {result['urls_processed']}")
print(f"Registros encontrados: {result['records_found']}")
```

## 📊 Ventajas del Nuevo Sistema

### Antes:
- ❌ URLs hardcodeadas en el código
- ❌ Funciones específicas para cada sitio
- ❌ Difícil de mantener
- ❌ Limitado a sitios conocidos
- ❌ Requiere actualizar código para nuevas fuentes

### Ahora:
- ✅ Descubrimiento automático
- ✅ Sistema de prioridades integrado
- ✅ Fácil de mantener
- ✅ Funciona con cualquier sitio
- ✅ Solo cambiar URLs semilla para nuevas fuentes

## 🎨 Compatibilidad con Frontend

El frontend HTML sigue funcionando exactamente igual:

```javascript
// El botón "Iniciar Scraping" llama a:
fetch('http://localhost:5000/api/scrape/start', {
    method: 'POST',
    body: JSON.stringify({ max_pages: 50 })
})

// Internamente ahora usa el crawler automático
// pero la API es la misma
```

## ⚙️ Configuración

### Cambiar URLs Semilla

En `scripts/integrated_scraper.py`, línea ~580:

```python
seed_urls = [
    'https://www.argentina.gob.ar/trabajo/estadisticas',
    'https://www.indec.gob.ar/',
    'https://www.srt.gob.ar/estadisticas/',
    # Agregar más URLs aquí
]
```

### Ajustar Prioridades

En `scripts/auto_crawler.py`, método `_init_priority_weights()`:

```python
def _init_priority_weights(self):
    return {
        'argentina.un.org': 95,
        'indec.gob.ar': 95,
        # Agregar más dominios aquí
    }
```

### Cambiar Parámetros de Crawling

En `scripts/integrated_scraper.py`:

```python
# Cambiar profundidad y páginas máximas
crawler = AutoCrawler(
    max_depth=2,      # Profundidad de exploración
    max_pages=50      # Máximo de páginas por seed
)
```

## 🧪 Testing

### Test Rápido:
```bash
.venv\Scripts\python.exe scripts/test_auto_crawler.py
```

### Test Completo:
```bash
# Limpiar BD
.venv\Scripts\python.exe scripts/clean_database.py

# Ejecutar scraper con crawler
.venv\Scripts\python.exe scripts/integrated_scraper.py 50

# Verificar datos
.venv\Scripts\python.exe scripts/verify_database.py
```

## 📝 Palabras Clave

El crawler busca automáticamente estas palabras clave:

```python
keywords = [
    'empleo', 'trabajo', 'ocupación',
    'género', 'sexo', 'mujeres', 'varones',
    'salario', 'remuneración', 'brecha',
    'estadística', 'datos', 'ods'
]
```

Puedes agregar más en `scripts/auto_crawler.py`.

## 🔄 Migración Completa

### Archivos Modificados:
1. ✅ `scripts/auto_crawler.py` - Crawler con prioridades
2. ✅ `scripts/integrated_scraper.py` - Usa crawler automático
3. ✅ `scripts/test_auto_crawler.py` - Script de prueba

### Archivos que Ya No Se Usan:
- `scrape_boletin_estadisticas()` - Reemplazado por crawler
- `scrape_empleo_remuneraciones()` - Reemplazado por crawler
- `scrape_accidentabilidad_srt()` - Reemplazado por crawler
- `scrape_oede()` - Reemplazado por crawler

**Nota:** Estos archivos aún existen en `scrape_html_tables.py` pero ya no se llaman. Puedes eliminarlos si quieres.

### Frontend:
- ✅ No requiere cambios
- ✅ Funciona exactamente igual
- ✅ Misma API
- ✅ Mismos gráficos

## 🎉 Resultado Final

Ahora tienes un sistema que:

1. ✅ **Descubre datos automáticamente** - No más URLs hardcodeadas
2. ✅ **Usa sistema de prioridades** - Explora primero lo más importante
3. ✅ **Es fácil de mantener** - Solo cambiar URLs semilla
4. ✅ **Funciona con el frontend** - Sin cambios necesarios
5. ✅ **Es extensible** - Agregar nuevos sitios es trivial

## 🚀 Próximos Pasos

1. **Probar el sistema:**
```bash
.venv\Scripts\python.exe scripts/test_auto_crawler.py
```

2. **Ejecutar scraping completo:**
```bash
.venv\Scripts\python.exe scripts/clean_database.py
.venv\Scripts\python.exe scripts/integrated_scraper.py 50
```

3. **Verificar en el frontend:**
```
http://localhost:5000
```

4. **Personalizar (opcional):**
   - Agregar más URLs semilla
   - Ajustar prioridades
   - Modificar palabras clave

¡Tu sistema ahora usa crawler automático con prioridades! 🎊
