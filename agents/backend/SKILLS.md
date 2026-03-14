# Backend Agent - Skills Config

## Skills Asignadas

### APIs & Servidores
- **nodejs** - Node.js
- **python-executor** - Python
- **api-dev** - API Development
- **api-gateway** - API Gateway
- **senior-backend** - Backend patterns

### Bases de Datos
- **database-operations** - Database operations
- **pg** - PostgreSQL
- **mongodb** - MongoDB

### Docker & Infra
- **docker** - Docker
- **docker-compose** - Docker Compose

### Git & Deploy
- **git**, **git-workflows** - Git workflows
- **github**, **github-cli** - GitHub
- **deploy** - Deploy scripts

### Seguridad
- **nodejs-security-audit** - Security audit
- **security-auditor** - Security auditing

### Testing
- **testing-patterns** - Testing

## Comandos útiles

```bash
# Crear API
clawhub run api-dev --name "mi-api" --framework "express"

# Docker
clawhub run docker --action "build"
clawhub run docker-compose --action "up"

# DB
clawhub run pg --query "SELECT * FROM users"
clawhub run mongodb --collection "products"

# Deploy
clawhub run deploy --target "vercel"

# Security
clawhub run nodejs-security-audit --path "./src"
```

## Estándares
- TypeScript preferente
- RESTful APIs
- ORM (Prisma/Drizzle)
- Docker multi-stage
- CI/CD con GitHub Actions

## Context7 MCP
- Documentación actualizada para librerías
- Usa: 
