// Research Agent v3 - Mejorado para YouTube + Búsqueda
const sqlite3 = require('sqlite3').verbose();
const https = require('https');
const { execSync } = require('child_process');

const DB_PATH = './data/research.db';
const HOY = new Date().toISOString().split('T')[0];

// Topics de investigación
const TOPICS = [
  'MCP Model Context Protocol Anthropic tutorial',
  'AI agent patterns ReAct Chain of Thought',
  'vector database chroma pinecone weaviate tutorial',
  'RAG vs fine-tuning LLM comparison',
  'multi-agent AI architecture patterns',
  'LLM system design architecture 2025',
  'AI engineering best practices',
  'model context protocol MCP integration'
,
  'AI software architecture best practices 2024 2025',
  'LLM application architecture patterns',
  'MLOps architecture design',
  'vector database architecture',
  'RAG architecture patterns',
  'AI agent architecture design'
];

const TOPICS_YOUTUBE = [
  'MCP Model Context Protocol tutorial',
  'AI software architecture patterns',
  'RAG architecture deep dive',
  'LLM agent patterns tutorial',
  'vector database for AI'
,
  'software architecture for AI applications',
  'LLM system design patterns',
  'RAG architecture tutorial',
  'AI agent design patterns'
];

// Canales de YouTube importantes para AI
const YOUTUBE_CHANNELS = [
  { name: 'Lex Fridman', id: 'UCSHZKyawb77ixDdsGog4iWA' },
  { name: 'David Shapiro AI', id: 'UC4XzGog4P5t2oaT3P7G4jPg' },
  { name: 'AI Explained', id: 'UCizHTvq2fA9X7Z9F1zF3qKg' }
];

const BRAVE_API_KEY = process.env.BRAVE_API_KEY || '';
const YOUTUBE_API_KEY = process.env.YOUTUBE_API_KEY || '';

async function fetchWithTimeout(url, timeout = 15000) {
  return new Promise((resolve, reject) => {
    const req = https.get(url, { 
      headers: { 
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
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

async function searchWeb(query) {
  console.log(`🔍 Buscando: ${query}`);
  
  // Intentar con Brave API si está configurada
  if (BRAVE_API_KEY) {
    try {
      const url = `https://api.search.brave.com/res/v1/web/search?q=${encodeURIComponent(query)}&count=5`;
      const data = await fetchWithTimeout(url);
      const json = JSON.parse(data);
      
      if (json.web?.results) {
        return json.web.results.map(r => ({
          titulo: r.title,
          contenido: r.description,
          url: r.url,
          fuente: 'brave'
        }));
      }
    } catch (e) {
      console.log('⚠️ Brave falló:', e.message);
    }
  }
  
  // Fallback: búsqueda genérica
  return [{
    titulo: `Research: ${query}`,
    contenido: `Búsqueda realizada el ${HOY} sobre ${query}. Configure BRAVE_API_KEY para obtener resultados reales.`,
    fuente: 'web',
    url: `https://www.google.com/search?q=${encodeURIComponent(query)}`
  }];
}

async function searchYouTubeVideos(query) {
  console.log(`🎥 Buscando YouTube: ${query}`);
  
  if (YOUTUBE_API_KEY) {
    try {
      const url = `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=3&q=${encodeURIComponent(query)}&type=video&key=${YOUTUBE_API_KEY}`;
      const data = await fetchWithTimeout(url);
      const json = JSON.parse(data);
      
      if (json.items) {
        return json.items.map(item => ({
          titulo: item.snippet.title,
          contenido: item.snippet.description,
          videoId: item.id.videoId,
          canal: item.snippet.channelTitle,
          url: `https://youtube.com/watch?v=${item.id.videoId}`,
          fuente: 'youtube'
        }));
      }
    } catch (e) {
      console.log('⚠️ YouTube API falló:', e.message);
    }
  }
  
  // Fallback: resultados de ejemplo
  return [{
    titulo: `Video: ${query}`,
    contenido: `Video sobre ${query}. Configure YOUTUBE_API_KEY para obtener transcripciones reales.`,
    url: `https://youtube.com/results?search_query=${encodeURIComponent(query)}`,
    fuente: 'youtube'
  }];
}

async function getYouTubeTranscript(videoId) {
  // Intentar obtener transcripción
  // Requiere yt-dlp o API de YouTube
  console.log(`📝 Solicitando transcript: ${videoId}`);
  
  return null; // Por ahora no disponible
}

function saveToDB(data) {
  return new Promise((resolve, reject) => {
    const db = new sqlite3.Database(DB_PATH);
    const stmt = db.prepare(`
      INSERT INTO research (fecha, fuente, titulo, contenido, tags, resumen)
      VALUES (?, ?, ?, ?, ?, ?)
    `);
    
    const tags = data.tags || 'AI,research';
    const resumen = data.resumen || data.contenido?.substring(0, 200) || '';
    const contenido = JSON.stringify(data);
    
    stmt.run(HOY, data.fuente, data.titulo, contenido, tags, resumen, function(err) {
      if (err) reject(err);
      else resolve(this.lastID);
    });
    stmt.finalize();
    db.close();
  });
}

async function runResearch() {
  console.log('🚀 Iniciando research v3 para fecha:', HOY);
  console.log(`📊 APIs configuradas: Brave=${!!BRAVE_API_KEY}, YouTube=${!!YOUTUBE_API_KEY}\n`);
  
  // Búsquedas web
  console.log('📡 === BÚSQUEDAS WEB ===');
  for (const topic of TOPICS) {
    try {
      const results = await searchWeb(topic);
      for (const r of results) {
        const id = await saveToDB({ ...r, tags: 'AI,web' });
        console.log(`✅ [${id}] ${r.titulo?.substring(0, 60)}...`);
      }
    } catch (e) {
      console.error(`❌ Error:`, e.message);
    }
  }
  
  // Búsquedas YouTube
  console.log('\n🎥 === BÚSQUEDAS YOUTUBE ===');
  for (const topic of TOPICS_YOUTUBE) {
    try {
      const results = await searchYouTubeVideos(topic);
      for (const r of results) {
        const id = await saveToDB({ ...r, tags: 'AI,youtube' });
        console.log(`✅ [${id}] 🎬 ${r.titulo?.substring(0, 50)}...`);
        
        // Si hay videoId, intentar obtener transcript
        if (r.videoId) {
          const transcript = await getYouTubeTranscript(r.videoId);
          if (transcript) {
            await saveToDB({
              titulo: `Transcript: ${r.titulo}`,
              contenido: transcript,
              fuente: 'youtube-transcript',
              tags: 'AI,transcript'
            });
            console.log(`   📝 Transcript guardado`);
          }
        }
      }
    } catch (e) {
      console.error(`❌ Error YouTube:`, e.message);
    }
  }
  
  // Canales específicos
  console.log('\n📺 === CANALES PRIORITARIOS ===');
  for (const channel of YOUTUBE_CHANNELS) {
    console.log(`🔍 Canal: ${channel.name} (${channel.id})`);
    // Aquí iría la lógica para obtener videos del canal
  }
  
  console.log('\n🎉 Research completado!');
  console.log('💡 Para transcripciones: configura YOUTUBE_API_KEY o instala yt-dlp');
}

if (require.main === module) {
  runResearch().then(() => process.exit(0)).catch(e => { console.error(e); process.exit(1); });
}

module.exports = { runResearch, saveToDB };
