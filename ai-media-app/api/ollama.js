/**
 * Ollama AI Client - Local AI for OpenClaw
 */

const http = require('http');

const OLLAMA_HOST = 'localhost:11434';
const DEFAULT_MODEL = 'llama3.2:1b';

async function generate(prompt, model = DEFAULT_MODEL) {
  return new Promise((resolve, reject) => {
    const data = JSON.stringify({
      model,
      prompt,
      stream: false,
      options: {
        temperature: 0.7,
        num_predict: 2048
      }
    });

    const options = {
      hostname: 'localhost',
      port: 11434,
      path: '/api/generate',
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Content-Length': data.length
      }
    };

    const req = http.request(options, (res) => {
      let body = '';
      res.on('data', chunk => body += chunk);
      res.on('end', () => {
        try {
          const json = JSON.parse(body);
          resolve(json.response || 'Sin respuesta');
        } catch (e) {
          reject(e);
        }
      });
    });

    req.on('error', reject);
    req.write(data);
    req.end();
  });
}

async function analyzeTransaction(descripcion, monto, categoria) {
  const prompt = `
Eres un asistente financiero. Analiza esta transacción y proporciona suggestions breves de ahorro.

Transacción:
- Descripción: ${descripcion}
- Monto: €${monto}
- Categoría: ${categoria}

Responde en máximo 2 frases cortas en español.`;
  
  return generate(prompt);
}

async function generateSavingsProposal(gastosData) {
  const prompt = `
Eres un asesor financiero. Analiza estos gastos mensuales y proporciona 3 propuestas concretas para ahorrar dinero.

Gastos por categoría:
${gastosData.map(g => `- ${g.categoria}: €${g.total}`).join('\n')}

Responde con una lista numerada de 3 propuestas concretas. Sé breve y práctico.`;
  
  return generate(prompt);
}

// Test
async function test() {
  try {
    const result = await generate('Responde solo con OK');
    console.log('✅ Ollama working:', result);
  } catch (e) {
    console.log('❌ Error:', e.message);
  }
}

module.exports = { generate, analyzeTransaction, generateSavingsProposal, test };

if (require.main === module) test();
