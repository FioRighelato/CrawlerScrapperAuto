## Sistema de Crawler Automático

### ¿Qué es?

Un **crawler automático** que explora sitios web por sí mismo, descubriendo y scrapeando datos sin necesidad de configurar URLs manualmente.

### Cómo Funciona

1. **Empieza desde una URL semilla** (ej: https://www.argentina.gob.ar/trabajo)
2. **Explora automáticamente** todos los enlaces relacionados
3. **Detecta datos relevantes** usando palabras clave (empleo, género, salario, etc.)
4. **Scrapea automáticamente** tablas HTML y archivos Excel/CSV
5. **Procesa y guarda** los datos en la base de datos

### Archivos Creados

#### 1. `scripts/auto_crawler.py`
Crawler que explora sitios web automáticamente.

**Características:**
- Explora enlaces hasta cierta profundidad
- Busca palabras clave relevantes
- Detecta archivos Excel, CSV, PDF
- Encuentra tablas HTML con datos
- Respeta límites del servidor

#### 2. `scripts/smart_scraper.py`
Integra el crawler con el sistema de scraping.

**Características:**
- Usa el crawler para descubrir datos
- Descarga y procesa archivos automáticamente
- Procesa tablas HTML
- Se integra con el sistema actual

### Uso

#### Opción 1: Crawler Simple

```bash
# Explorar desde una URL
python scripts/auto_crawler.py https://www.argentina.gob.ar/trabajo

# Con parámetros personalizados
python scripts/auto_crawler.py https://www.indec.gob.ar 3 50
#                                 URL                    depth pages
```

#### Opción 2: Smart Scraper (Recomendado)

```bash
# Usar URLs predeterminadas
python scripts/smart_scraper.py

# Usar URLs personalizadas
python scripts/smart_scraper.py https://www.ejemplo.com/datos https://www.otro.com/stats
```

#### Opción 3: Desde Python

```python
from scripts.auto_crawler import auto_crawl

# Crawlear un sitio
datasets = auto_crawl(
    'https://www.argentina.gob.ar/trabajo',
    max_depth=3,      # Profundidad de exploración
    max_pages=50      # Máximo de páginas
)

# Ver resultados
for dataset in datasets:
    print(f"Tipo: {dataset['type']}")
    print(f"URL: {dataset['url']}")
```

### Configuración

#### URLs Semilla Predeterminadas

En `scripts/smart_scraper.py`:

```python
DEFAULT_SEED_URLS = [
    'https://www.argentina.gob.ar/trabajo/estadisticas',
    'https://www.indec.gob.ar/',
    'https://www.srt.gob.ar/estadisticas/'
]
```

Puedes modificar esta lista para explorar otros sitios.

#### Palabras Clave

En `scripts/auto_crawler.py`:

```python
self.keywords = [
    'empleo', 'trabajo', 'ocupación',
    'género', 'sexo', 'mujeres', 'varones',
    'salario', 'remuneración', 'brecha',
    'estadística', 'datos', 'ods'
]
```

Agrega o modifica keywords según tus necesidades.

#### Parámetros de Crawling

```python
max_depth = 3      # Profundidad: 0=solo página inicial, 3=hasta 3 niveles
max_pages = 50     # Máximo de páginas a visitar
domain_only = True # Solo explorar el mismo dominio
```

### Integración con el Sistema Actual

Para reemplazar el sistema hardcodeado actual:

1. **Modificar `integrated_scraper.py`:**

```python
# En lugar de:
from scrape_html_tables import (
    scrape_boletin_estadisticas,
    scrape_empleo_remuneraciones,
    ...
)

# Usar:
from smart_scraper import smart_scrape

# En run_all_scrapers():
def run_all_scrapers(self):
    # Usar crawler automático
    all_scraped_data = smart_scrape(
        seed_urls=None,  # Usa URLs predeterminadas
        max_depth=2,
        max_pages=30
    )
    
    # Procesar datos como antes
    self.process_eph_sources(all_scraped_data, conn)
```

### Ventajas del Crawler Automático

✅ **Descubrimiento Automático**: No necesitas saber las URLs exactas
✅ **Adaptable**: Funciona con cualquier sitio web
✅ **Inteligente**: Filtra datos relevantes automáticamente
✅ **Escalable**: Explora múltiples sitios fácilmente
✅ **Mantenible**: No hay URLs hardcodeadas que actualizar

### Limitaciones

⚠️ **Tiempo**: Explorar muchas páginas puede tomar tiempo
⚠️ **Recursos**: Consume más ancho de banda que URLs específicas
⚠️ **Precisión**: Puede encontrar datos irrelevantes (filtrados por keywords)
⚠️ **JavaScript**: No ejecuta JavaScript (páginas dinámicas)

### Optimización

#### Para sitios grandes:
```python
# Exploración superficial pero amplia
auto_crawl(url, max_depth=1, max_pages=100)
```

#### Para exploración profunda:
```python
# Exploración profunda pero limitada
auto_crawl(url, max_depth=5, max_pages=30)
```

#### Para múltiples sitios:
```python
seed_urls = [
    'https://www.argentina.gob.ar/trabajo',
    'https://www.indec.gob.ar',
    'https://www.srt.gob.ar'
]

smart_scrape(seed_urls, max_depth=2, max_pages=20)
```

### Ejemplo Completo

```python
from scripts.smart_scraper import SmartScraper

# Crear scraper
scraper = SmartScraper()

# Definir URLs semilla
seeds = [
    'https://www.argentina.gob.ar/trabajo/estadisticas',
    'https://www.indec.gob.ar/indec/web/Nivel3-Tema-4-31'
]

# Scrapear automáticamente
datasets = scraper.scrape_from_seed(
    seed_urls=seeds,
    max_depth=2,
    max_pages=30
)

# Procesar resultados
print(f"Encontrados {len(datasets)} datasets")

for dataset in datasets:
    print(f"\nFuente: {dataset['source']}")
    print(f"URL: {dataset['source_url']}")
    if 'data' in dataset:
        df = dataset['data']
        print(f"Dimensiones: {df.shape}")
        print(f"Columnas: {list(df.columns)[:5]}...")
```

### Monitoreo

El crawler muestra en tiempo real:
- Páginas visitadas
- Profundidad actual
- Archivos encontrados
- Tablas detectadas
- Errores

Ejemplo de salida:
```
======================================================================
Crawler Automático - Iniciando desde: https://www.argentina.gob.ar/trabajo
======================================================================

[Depth 0] Explorando: https://www.argentina.gob.ar/trabajo
  → Archivo encontrado: Boletín Estadísticas (.xlsx)
  → Tabla encontrada: 50 filas x 8 columnas
  ✓ Encontrados 2 datasets

[Depth 1] Explorando: https://www.argentina.gob.ar/trabajo/estadisticas
  → Archivo encontrado: Empleo por Género (.xlsx)
  ✓ Encontrados 1 datasets

======================================================================
Crawling completado:
  Páginas visitadas: 15
  Datasets encontrados: 8
======================================================================
```

### Próximos Pasos

1. **Probar el crawler:**
```bash
python scripts/auto_crawler.py https://www.argentina.gob.ar/trabajo
```

2. **Integrar con el sistema:**
   - Modificar `integrated_scraper.py` para usar `smart_scraper`
   - Eliminar funciones hardcodeadas de `scrape_html_tables.py`

3. **Personalizar:**
   - Ajustar keywords en `auto_crawler.py`
   - Modificar URLs semilla en `smart_scraper.py`
   - Configurar parámetros de crawling

¡Ahora tu sistema descubre y scrapea datos automáticamente!
