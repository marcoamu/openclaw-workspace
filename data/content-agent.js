// Content Ideas Agent - Encuentra tendencias para tu canal de IA
const sqlite3 = require('sqlite3').verbose();
const https = require('https');
const { execSync } = require('child_process');
const fs = require('fs');

const DB_PATH = './data/research.db';
const HOY = new Date().toISOString().split('T')[0];

const YOUTUBE_API_KEY = process.env.YOUTUBE_API_KEY || 'AIzaSyAO5VLoXf9d5DYo-30MKH2uYCs7Pofq1_4';
const apiTracker = require('./api-tracker');

function canMakeApiCall() {
  return apiTracker.checkAndIncrement();
}

// Topics para contenido de IA Generativa
const CONTENT_TOPICS = [
  { query: 'ChatGPT tips tricks 2024 2025', type: 'tutorial' },
  { query: 'AI tools comparison 2024 2025', type: 'review' },
  { query: 'how to use Claude AI', type: 'tutorial' },
  { query: 'AI productivity tips', type: 'tips' },
  { query: 'midjourney v6 tutorial', type: 'tutorial' },
  { query: 'runway ml gen3 tutorial', type: 'tutorial' },
  { query: 'GPT-4 vs Claude comparison', type: 'comparison' },
  { query: 'AI coding tools 2024', type: 'tools' },
  { query: 'notebooklm ai tutorial', type: 'tutorial' },
  { query: 'elevenlabs voice ai tutorial', type: 'tutorial' },
  { query: 'sora ai video generation', type: 'tutorial' },
  { query: 'AI business ideas 2024', type: 'business' },
  { query: 'make money with AI 2024', type: 'business' },
  { query: 'AI automation workflow', type: 'tutorial' },
  { query: 'best AI podcasts 2024', type: 'discovery' }
];

// Canales para inspiration
const INSPIRATION_CHANNELS = [
  'AI Explained',           // Explicaciones claras
  'TheaImentions',         // Tendencias AI
  'Matt Wolfe',            // AI tools y tendencias
  'IndieHackers',          // Negocios AI
  'David Shapiro AI',      // Análisis profundo
  'Mikkelsen',             // AI tutorials
  'CodeWithRyan',          // Tutoriales prácticos
  'AI Jason',              // AI tips
  'Pyrros',                // AI tutorials
  'All About AI'           // Reviews
];

async function fetchWithTimeout(url, timeout = 15000) {
  return new Promise((resolve, reject) => {
    const req = https.get(url, { 
      headers: { 
        'User-Agent': 'Mozilla/5.0',
        'Accept': 'application/json'
      } 
    }, res => {
      let data = '';
      res.on('data', chunk => data += chunk);
      res.on('end', () => resolve(data));
    });
    req.on('error', reject);
    req.setTimeout(timeout, () => { req.destroy(); reject(new Error('Timeout')); });
  });
}

function getTopicId(topicName) {
  return new Promise((resolve, reject) => {
    const db = new sqlite3.Database(DB_PATH);
    db.get('SELECT id FROM topics WHERE name = ?', [topicName], (err, row) => {
      db.close();
      resolve(row ? row.id : 1);
    });
  });
}

async function searchYouTube(query, maxResults = 8) {
  if (!canMakeApiCall()) {
    console.log("⚠️ Límite API alcanzado");
    return [];
  }
  try {
    const url = `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=${maxResults}&q=${encodeURIComponent(query)}&type=video&key=${YOUTUBE_API_KEY}`;
    const data = await fetchWithTimeout(url);
    const json = JSON.parse(data);
    
    if (json.items) {
      return json.items.map(item => ({
        titulo: item.snippet.title,
        contenido: item.snippet.description,
        videoId: item.id.videoId,
        canal: item.snippet.channelTitle,
        publishedAt: item.snippet.publishedAt,
        url: `https://youtube.com/watch?v=${item.id.videoId}`,
        thumbnail: item.snippet.thumbnails?.medium?.url,
        fuente: 'youtube'
      }));
    }
  } catch (e) {
    console.log('⚠️ Error YouTube:', e.message);
  }
  return [];
}

async function searchChannelByName(name) {
  try {
    const url = `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=1&q=${encodeURIComponent(name)}&type=channel&key=${YOUTUBE_API_KEY}`;
    const data = await fetchWithTimeout(url);
    const json = JSON.parse(data);
    
    if (json.items?.[0]) {
      return json.items[0].id.channelId;
    }
  } catch (e) {
    console.log('⚠️ Error channel search:', e.message);
  }
  return null;
}

async function getChannelVideos(channelId) {
  try {
    const url = `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=5&channelId=${channelId}&order=date&key=${YOUTUBE_API_KEY}`;
    const data = await fetchWithTimeout(url);
    const json = JSON.parse(data);
    
    if (json.items) {
      return json.items.map(item => ({
        titulo: item.snippet.title,
        contenido: item.snippet.description,
        videoId: item.id.videoId,
        canal: item.snippet.channelTitle,
        url: `https://youtube.com/watch?v=${item.id.videoId}`,
        fuente: 'youtube-channel'
      }));
    }
  } catch (e) {
    console.log('⚠️ Error channel videos:', e.message);
  }
  return [];
}

function saveToDB(data) {
  return new Promise((resolve, reject) => {
    const db = new sqlite3.Database(DB_PATH);
    const stmt = db.prepare(`
      INSERT INTO research (fecha, fuente, titulo, contenido, tags, topic_id, source_type, video_id, channel_name)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    const tags = data.tags || 'content,ideas';
    const topicId = data.topicId || 5; // Content ideas topic
    
    stmt.run(HOY, data.fuente, data.titulo, data.contenido, tags, topicId, data.source_type || 'youtube', data.videoId || null, data.canal || null, function(err) {
      if (err) reject(err);
      else resolve(this.lastID);
    });
    stmt.finalize();
    db.close();
  });
}

function generateContentIdeas(videos) {
  const ideas = [];
  const categories = {
    tutorial: [],
    review: [],
    comparison: [],
    tips: [],
    tools: [],
    business: []
  };
  
  videos.forEach(v => {
    const title = v.titulo.toLowerCase();
    
    if (title.includes('tutorial') || title.includes('how to')) {
      categories.tutorial.push(v);
    } else if (title.includes('vs') || title.includes('comparison')) {
      categories.comparison.push(v);
    } else if (title.includes('review') || title.includes('best')) {
      categories.review.push(v);
    } else if (title.includes('tip') || title.includes('trick')) {
      categories.tips.push(v);
    } else if (title.includes('tool')) {
      categories.tools.push(v);
    } else if (title.includes('money') || title.includes('business')) {
      categories.business.push(v);
    }
  });
  
  return categories;
}

async function runContentResearch() {
  console.log('🎬 Iniciando investigación de CONTENIDO para:', HOY);
  console.log('='.repeat(50));
  
  const allVideos = [];
  
  // Buscar por topics
  console.log('\n🔍 === BUSCANDO TEMAS ===\n');
  for (const topic of CONTENT_TOPICS) {
    console.log(`📌 ${topic.query} [${topic.type}]`);
    const results = await searchYouTube(topic.query, 5);
    
    for (const r of results) {
      const id = await saveToDB({
        ...r,
        tags: `content,${topic.type}`,
        topicId: 5,
        source_type: 'content-idea'
      });
      allVideos.push({ ...r, type: topic.type });
      console.log(`   ✅ ${r.titulo?.substring(0, 45)}... (${r.canal})`);
    }
  }
  
  // Canales de inspiración
  console.log('\n\n📺 === CANALES DE INSPIRACIÓN ===\n');
  for (const channelName of INSPIRATION_CHANNELS) {
    console.log(`🔍 Buscando: ${channelName}`);
    const channelId = await searchChannelByName(channelName);
    
    if (channelId) {
      const videos = await getChannelVideos(channelId);
      for (const v of videos.slice(0, 3)) {
        await saveToDB({
          ...v,
          tags: 'content,inspiration',
          topicId: 5,
          source_type: 'inspiration'
        });
        console.log(`   ✅ ${v.titulo?.substring(0, 40)}...`);
      }
    }
  }
  
  // Generar ideas
  console.log('\n\n💡 === IDEAS GENERADAS ===\n');
  const categorized = generateContentIdeas(allVideos);
  
  const summary = {
    tutorials: categorized.tutorial.length,
    comparisons: categorized.comparison.length,
    reviews: categorized.review.length,
    tips: categorized.tips.length,
    tools: categorized.tools.length,
    business: categorized.business.length
  };
  
  console.log(`📊 Resumen:`);
  console.log(`   - Tutorials: ${summary.tutorials}`);
  console.log(`   - Comparisons: ${summary.comparisons}`);
  console.log(`   - Reviews: ${summary.reviews}`);
  console.log(`   - Tips: ${summary.tips}`);
  console.log(`   - Tools: ${summary.tools}`);
  console.log(`   - Business: ${summary.business}`);
  
  // Crear reporte
  const report = `
🎬 **IDEAS PARA TU CANAL - ${HOY}**

📊 *Resumen:* ${allVideos.length} videos encontrados

💡 *Por categoría:*
- 📚 Tutorials: ${summary.tutorials}
- ⚖️ Comparisons: ${summary.comparisons}
- ⭐ Reviews: ${summary.reviews}
- 💡 Tips: ${summary.tips}
- 🛠️ Tools: ${summary.tools}
- 💰 Business: ${summary.business}

🔥 *Videos más recientes:*
${allVideos.slice(0, 5).map((v, i) => `${i+1}. ${v.titulo?.substring(0, 50)}...`).join('\n')}

📺 *Canales a seguir:*
${INSPIRATION_CHANNELS.map(c => `- ${c}`).join('\n')}
`;
  
  // Guardar reporte
  fs.writeFileSync('./data/content-ideas-latest.md', report);
  console.log('\n✅ Reporte guardado en content-ideas-latest.md');
  console.log('\n🎉 Investigación de contenido completada!');
  
  return report;
}

if (require.main === module) {
  runContentResearch().then(() => process.exit(0)).catch(e => { console.error(e); process.exit(1); });
}

module.exports = { runContentResearch };
