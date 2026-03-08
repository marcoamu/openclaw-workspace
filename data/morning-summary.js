// Morning Financial Summary - Análisis y pronóstico bursátil
const sqlite3 = require('sqlite3').verbose();
const path = require('path');

const DB_PATH = path.join(__dirname, '..', 'data', 'research.db');

function getDb() {
  return new sqlite3.Database(DB_PATH);
}

function getFinancialData() {
  return new Promise((resolve, reject) => {
    const db = getDb();
    const sieteDiasAgo = new Date();
   sieteDiasAgo.setDate(sieteDiasAgo.getDate() - 7);
    const fecha = sieteDiasAgo.toISOString().split('T')[0];
    
    db.all(`
      SELECT titulo, contenido, fuente, channel_name, video_id, created_at
      FROM research 
      WHERE fecha >= ? AND tags LIKE '%stock%' OR tags LIKE '%crypto%' OR tags LIKE '%commodity%' OR tags LIKE '%gold%' OR tags LIKE '%bitcoin%'
      ORDER BY created_at DESC
      LIMIT 50
    `, [fecha], (err, rows) => {
      db.close();
      if (err) reject(err);
      else resolve(rows);
    });
  });
}

function analyzeSentiment(text) {
  const bullish = ['bullish', 'buy', 'upgrade', 'target', 'growth', 'skyrocket', ' surge', 'rally', 'up', 'gain', 'profit', 'positive'];
  const bearish = ['bearish', 'sell', 'downgrade', 'drop', 'crash', 'fall', 'decline', 'bear', 'risk', 'warning', 'cut'];
  
  const lower = text.toLowerCase();
  let score = 0;
  
  bullish.forEach(w => { if(lower.includes(w)) score += 1; });
  bearish.forEach(w => { if(lower.includes(w)) score -= 1; });
  
  if (score > 2) return '🟢 Bullish';
  if (score < -2) return '🔴 Bearish';
  return '🟡 Neutral';
}

function generateSummary(data) {
  const ahora = new Date().toLocaleDateString('es-ES', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' });
  
  // Agrupar por tema
  const topics = {
    'Apple/AAPL': [],
    'NASDAQ/Tech': [],
    'Bitcoin/Crypto': [],
    'Gold': [],
    'Oil': [],
    'General': []
  };
  
  data.forEach(item => {
    const title = (item.titulo || '').toLowerCase();
    const content = (item.contenido || '').toLowerCase();
    const text = title + ' ' + content;
    
    if (text.includes('apple') || text.includes('aapl')) {
      topics['Apple/AAPL'].push(item);
    } else if (text.includes('nasdaq') || text.includes('tech') || text.includes('meta') || text.includes('google')) {
      topics['NASDAQ/Tech'].push(item);
    } else if (text.includes('bitcoin') || text.includes('crypto') || text.includes('btc') || text.includes('ethereum')) {
      topics['Bitcoin/Crypto'].push(item);
    } else if (text.includes('gold') || text.includes('oro') || text.includes('xau')) {
      topics['Gold'].push(item);
    } else if (text.includes('oil') || text.includes('petroleo') || text.includes('wti') || text.includes('brent')) {
      topics['Oil'].push(item);
    } else {
      topics['General'].push(item);
    }
  });
  
  let summary = `📊 *RESUMEN FINANCIERO - ${ahora}*\n\n`;
  summary += `📈 *Análisis de últimos 7 días*\n`;
  summary += `💾 Fuentes analizadas: ${data.length}\n\n`;
  
  // Análisis por tema
  for (const [topic, items] of Object.entries(topics)) {
    if (items.length === 0) continue;
    
    const titles = items.slice(0, 3).map(i => `• ${i.titulo?.substring(0, 60)}...`).join('\n');
    const sentiment = analyzeSentiment(items.map(i => i.titulo + ' ' + i.contenido).join(' '));
    
    summary += `*${topic}* ${sentiment}\n${titles}\n\n`;
  }
  
  // Pronóstico general
  const allText = data.map(i => i.titulo + ' ' + i.contenido).join(' ');
  const overall = analyzeSentiment(allText);
  
  summary += `━━━━━━━━━━━━━━━━━━━━\n`;
  summary += `🎯 *PRONÓSTICO GENERAL: ${overall}*\n\n`;
  
  // Picks del día
  const picks = data.slice(0, 5).map((item, i) => {
    const sentiment = analyzeSentiment(item.titulo + ' ' + item.contenido);
    return `${i+1}. ${item.titulo?.substring(0, 50)}... [${sentiment}]`;
  }).join('\n');
  
  summary += `🔥 *Top 5 Videos/Artículos:*\n${picks}\n\n`;
  summary += `_Análisis generado automáticamente basándose en investigación nocturna_`;
  
  return summary;
}

async function runMorningSummary() {
  console.log('🌅 Generando resumen financiero matutino...');
  
  try {
    const data = await getFinancialData();
    console.log(`   Fuentes encontradas: ${data.length}`);
    
    if (data.length === 0) {
      console.log('   ⚠️ Sin datos para analizar');
      return null;
    }
    
    const summary = generateSummary(data);
    console.log('   ✅ Resumen generado');
    
    // Guardar reporte
    const fs = require('fs');
    const reportPath = path.join(__dirname, '..', 'data', 'financial-morning-latest.md');
    fs.writeFileSync(reportPath, summary);
    console.log(`   📄 Guardado en: ${reportPath}`);
    
    return summary;
  } catch (e) {
    console.error('   ❌ Error:', e.message);
    return null;
  }
}

if (require.main === module) {
  runMorningSummary().then(r => {
    if (r) console.log('\n' + r);
    process.exit(0);
  }).catch(e => { console.error(e); process.exit(1); });
}

module.exports = { runMorningSummary, generateSummary };
