# Tarea: Arreglar Cron Telegram

## Problema
- Los crons muestran "Message failed" al enviar a Telegram
- El bot no puede enviar al chat 291245843

## Solución propuesta
1. Usar curl directo al API de Telegram en vez del método nativo
2. Crear script helper que use:
   ```
   curl -s -X POST https://api.telegram.org/bot{TOKEN}/sendMessage \
     -d chat_id=291245843 \
     -d text="MENSAJE"
   ```

## Estado
- [ ] Investigar token actual del bot
- [ ] Probar método alternativo
- [ ] Implementar en scripts
- [ ] Testear

## Script de referencia
```bash
#!/bin/bash
TOKEN="7653978502:AAEVOBH3Z1tLlzVxEaFUeTWcFZcUyemVZtI"
CHAT_ID="291245843"

curl -s -X POST "https://api.telegram.org/bot${TOKEN}/sendMessage" \
  -d chat_id=${CHAT_ID} \
  -d text="$1"
```
