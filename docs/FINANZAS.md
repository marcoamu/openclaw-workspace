# 💰 Sistema de Finanzas - OpenClaw

## Visión General

Sistema completo de control de gastos e ingresos con análisis de ahorro.

## Estructura de Datos

### Tablas PostgreSQL

| Tabla | Descripción |
|-------|-------------|
| `transacciones` | Registro de todos los movimientos |
| `categorias_financieras` | Categorías con propiedades |
| `presupuestos` | Presupuestos mensuales por categoría |
| `metas_ahorro` | Metas de ahorro definidas |

## API Endpoints

### Transacciones
- `GET /api/finanzas/transacciones` - Listar transacciones
- `POST /api/finanzas/transacciones` - Crear transacción
- `POST /api/finanzas/import` - Importar CSV

### Reportes
- `GET /api/finanzas/reportes/mes` - Reporte mensual
- `GET /api/finanzas/reportes/anio` - Reporte anual

### Análisis
- `GET /api/finanzas/analisis/propuestas` - Propuestas de ahorro

### Dashboard
- `GET /api/finanzas/dashboard` - Datos para dashboard

### Categorías
- `GET /api/finanzas/categorias` - Listar categorías
- `POST /api/finanzas/categorias` - Crear categoría

### Metas
- `GET /api/finanzas/metas` - Listar metas
- `POST /api/finanzas/metas` - Crear meta
- `PUT /api/finanzas/metas/:id` - Actualizar meta

## Formato CSV

```csv
fecha,descripcion,monto,tipo
2026-03-09,Netflix,15.99,egreso
2026-03-08,Salario,2500,ingreso
```

## UI

Acceso: `http://212.227.107.120:4000/finanzas.html`

Secciones:
- 📊 Dashboard - Vista general con gráficos
- 📝 Transacciones - Gestión manual
- 📈 Reportes - Análisis por período
- 🔍 Análisis - Propuestas de ahorro
- 📥 Importar - Importar CSV bancario
- 🏷️ Categorías - Gestión de categorías
- 🎯 Metas - Metas de ahorro
