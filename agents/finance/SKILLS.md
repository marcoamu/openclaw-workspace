# Finance Agent - Skills Config

## Skills Asignadas

### Análisis Financiero
- **us-stock-analysis** - Análisis de acciones USA
- **data-analysis** - Análisis de datos
- **ai-data-analysis** - AI análisis de datos

### Investigación
- **youtube** - Videos financieros
- **youtube-transcript** - Transcripciones de análisis
- **tavily-search** - Noticias financieras

### Bases de Datos
- **database-operations** - Consultas SQL
- **pg** - PostgreSQL
- **mongodb** - MongoDB

## Comandos útiles

```bash
# Análisis de acciones
clawhub run us-stock-analysis --symbol "AAPL"

# Buscar noticias financieras
clawhub run tavily-search --query "Bitcoin prediction 2024"

# Consulta DB
clawhub run database-operations --query "SELECT * FROM research WHERE tags LIKE '%crypto%'"
```

## Canales de Referencia
- Benjamin Cowen
- Gareth Soloway  
- POWER OF STOCKS
- FOREX & GOLD & Bitcoin

## Data Sources
- research.db (investigaciones)
- YouTube API (videos)
- Tavily (noticias)

## APIs Finance
- Yahoo Finance: datos bolsa/crypto
- CoinGecko: crypto prices
