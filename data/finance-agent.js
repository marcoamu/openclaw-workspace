// Financial Research Agent - Bolsa, Crypto, Commodities
const sqlite3 = require('sqlite3').verbose();
const https = require('https');
const { execSync } = require('child_process');

const DB_PATH = './data/research.db';
const HOY = new Date().toISOString().split('T')[0];

const YOUTUBE_API_KEY = process.env.YOUTUBE_API_KEY || 'AIzaSyAO5VLoXf9d5DYo-30MKH2uYCs7Pofq1_4';
const apiTracker = require('./api-tracker');

// Check API limit before making calls
function canMakeApiCall() {
  return apiTracker.checkAndIncrement();
}

// Topics de búsqueda financiera
const TOPICS_FINANCE = [
  { query: 'AAPL Apple stock analysis 2024 2025', topic: 'Bolsa', tags: 'stock,apple,aapl' },
  { query: 'NASDAQ tech stocks analysis 2024 2025', topic: 'Bolsa', tags: 'stock,nasdaq,tech' },
  { query: 'Gold price prediction analysis 2024 2025', topic: 'Commodities', tags: 'commodity,gold,xauusd' },
  { query: 'Crude oil WTI Brent price forecast 2024 2025', topic: 'Commodities', tags: 'commodity,oil,crude' },
  { query: 'Bitcoin BTC analysis prediction 2024 2025', topic: 'Crypto', tags: 'crypto,bitcoin,btc' },
  { query: 'Ethereum ETH analysis 2024 2025', topic: 'Crypto', tags: 'crypto,ethereum,eth' }
];

// Canales financieros
const FINANCE_CHANNELS = [
  { name: 'Benjamin Cowen', channelId: 'UCRvqjQPSeaWn-uEx-w0XOIg', topic: 'Crypto,Bolsa' },
  { name: 'Gareth Soloway', channelId: 'UCwTu6kD2igaLMpxswtcdxlg', topic: 'Bolsa' },
  { name: 'POWER OF STOCKS', channelId: 'UCE5wDMNEZElnuRDk6TDPOYg', topic: 'Bolsa' },
  { name: 'FOREX & GOLD & Bitcoin', channelId: 'UC2X5JecqjMbQBfmvT22x1_Q', topic: 'Crypto,Commodities' }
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

async function searchYouTube(query) {
  if (!canMakeApiCall()) {
    console.log("⚠️ Límite API alcanzado, saltando búsqueda");
    return [];
  }
  console.log(`🎥 Buscando: ${query}`);
  
  try {
    const url = `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=5&q=${encodeURIComponent(query)}&type=video&key=${YOUTUBE_API_KEY}`;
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
        fuente: 'youtube'
      }));
    }
  } catch (e) {
    console.log('⚠️ Error YouTube:', e.message);
  }
  
  return [{
    titulo: `Video: ${query}`,
    contenido: `Búsqueda sobre ${query}`,
    url: `https://youtube.com/results?search_query=${encodeURIComponent(query)}`,
    fuente: 'youtube'
  }];
}

async function getTranscript(videoId) {
  return new Promise((resolve) => {
    try {
      const vttPath = `/tmp/${videoId}.en.vtt`;
      
      // Descargar si no existe
      execSync(`yt-dlp --skip-download --write-auto-sub --sub-lang en --sub-format vtt -o "/tmp/%(id)s" "https://youtube.com/watch?v=${videoId}" 2>/dev/null`, { stdio: 'ignore' });
      
      // Leer si existe
      const fs = require('fs');
      if (fs.existsSync(vttPath)) {
        const content = fs.readFileSync(vttPath, 'utf-8');
        // Limpiar VTT
        const text = content.replace(/^.*$/gm, '').replace(/WEBVTT/, '').trim().substring(0, 5000);
        resolve(text);
        return;
      }
    } catch (e) {
      // Ignore
    }
    resolve(null);
  });
}

function saveToDB(data) {
  return new Promise((resolve, reject) => {
    const db = new sqlite3.Database(DB_PATH);
    const stmt = db.prepare(`
      INSERT INTO research (fecha, fuente, titulo, contenido, tags, topic_id, source_type, video_id, channel_name)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    const tags = data.tags || 'finance';
    const topicId = data.topicId || 1;
    
    stmt.run(HOY, data.fuente, data.titulo, data.contenido, tags, topicId, data.source_type || 'youtube', data.videoId || null, data.canal || null, function(err) {
      if (err) reject(err);
      else resolve(this.lastID);
    });
    stmt.finalize();
    db.close();
  });
}

async function runFinanceResearch() {
  console.log('🚀 Iniciando research FINANCIERO para fecha:', HOY);
  
  // Buscar por topics
  console.log('\n📈 === BÚSQUEDAS FINANCIERAS ===');
  for (const topic of TOPICS_FINANCE) {
    try {
      const topicId = await getTopicId(topic.topic);
      console.log(`\n🔍 [${topic.topic}] ${topic.query}`);
      
      const results = await searchYouTube(topic.query);
      
      for (const r of results) {
        const id = await saveToDB({ ...r, tags: topic.tags, topicId });
        console.log(`   ✅ [${id}] ${r.titulo?.substring(0, 50)}...`);
        
        // Intentar transcript
        if (r.videoId) {
          const transcript = await getTranscript(r.videoId);
          if (transcript) {
            const tid = await saveToDB({
              titulo: `Transcript: ${r.titulo}`,
              contenido: transcript,
              fuente: 'youtube-transcript',
              tags: `transcript,${topic.tags}`,
              topicId,
              source_type: 'youtube-transcript',
              videoId: r.videoId,
              canal: r.canal
            });
            console.log(`   📝 Transcript guardado [${tid}]`);
          }
        }
      }
    } catch (e) {
      console.error(`❌ Error:`, e.message);
    }
  }
  
  // Videos de canales
  console.log('\n📺 === CANALES FINANCIEROS ===');
  for (const channel of FINANCE_CHANNELS) {
    console.log(`\n🔍 Canal: ${channel.name}`);
    try {
      // Últimos videos del canal
      const url = `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=3&channelId=${channel.channelId}&order=date&key=${YOUTUBE_API_KEY}`;
      const data = await fetchWithTimeout(url);
      const json = JSON.parse(data);
      
      if (json.items) {
        const topicId = await getTopicId(channel.topic.split(',')[0]);
        
        for (const item of json.items) {
          const id = await saveToDB({
            titulo: item.snippet.title,
            contenido: item.snippet.description,
            videoId: item.id.videoId,
            canal: channel.name,
            url: `https://youtube.com/watch?v=${item.id.videoId}`,
            fuente: 'youtube-channel',
            topicId,
            tags: channel.topic.toLowerCase()
          });
          console.log(`   ✅ ${item.snippet.title?.substring(0, 40)}...`);
        }
      }
    } catch (e) {
      console.log(`   ⚠️ Error: ${e.message}`);
    }
  }
  
  console.log('\n🎉 Research financiero completado!');
}

if (require.main === module) {
  runFinanceResearch().then(() => process.exit(0)).catch(e => { console.error(e); process.exit(1); });
}

module.exports = { runFinanceResearch };
