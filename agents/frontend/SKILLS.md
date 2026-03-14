# Frontend Agent - Skills Config

## Skills Asignadas

### Frameworks & UI
- **react** - React.js
- **nextjs-expert** - Next.js
- **typescript** - TypeScript
- **tailwindcss** - Tailwind CSS

### UI/UX
- **ui-ux-design** - UI/UX Design
- **productivity** - Productividad

### Testing & Automation
- **browserautomation-skill** - Browser testing
- **testing-patterns** - Testing patterns
- **playwright-scraper-skill** - E2E testing

### Deployment
- **deploy** - Deploy
- **docker** - Docker (para containers)

## Comandos útiles

```bash
# Crear componente React
clawhub run react --component "Button" --typescript

# Next.js
clawhub run nextjs-expert --create "app"

# Tailwind
clawhub run tailwindcss --init

# Testing
clawhub run playwright-scraper-skill --test "login"

# Deploy
clawhub run deploy --target "vercel"
```

## Estándares de Código

### Responsive (Mobile First)
```css
/* breakpoints: 375px, 768px, 1024px, 1440px */
```

### Accesibilidad WCAG 2.1
- Contraste 4.5:1 mínimo
- Focus visibles
- ARIA labels
- Keyboard navigation

### Componentes
- Storybook para documentación
- Variants: primary, secondary, ghost, danger
- Tamaños: sm, md, lg
- Estados: default, hover, active, disabled, loading

## Checklist
- [ ] Mobile-first
- [ ] Responsive breakpoints
- [ ] Accesibilidad WCAG
- [ ] TypeScript
- [ ] Tests E2E
- [ ] Performance bundle

## Context7 MCP
- Documentación actualizada para librerías
- Usa: 
