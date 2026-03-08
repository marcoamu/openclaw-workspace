// YouTube Research Agent v2 - Extrae datos reales de YouTube
const sqlite3 = require('sqlite3').verbose();
const { execSync, exec } = require('child_process');
const fs = require('fs');

const DB_PATH = '/root/.openclaw/workspace/data/research.db';
const HOY = new Date().toISOString().split('T')[0];

// Topics de investigación actualizados
const SEARCH_QUERIES = [
  'AI software architecture patterns MCP 2024',
  'model context protocol anthropic tutorial',
  'LLM agent patterns ReAct chain of thought',
  'vector database chroma pinecone tutorial',
  'RAG architecture deep dive 2024',
  'multi-agent AI system design',
  'AI engineering best practices',
  'software architecture for LLM applications'
];

function getDb() {
  return new sqlite3.Database(DB_PATH);
}

function searchYouTube(query) {
  console.log(`🔍 Buscando: ${query}`);
  
  try {
    const cmd = `yt-dlp --flat-playlist -j "https://youtube.com/results?search_query=${encodeURIComponent(query)}" 2>/dev/null | head -10`;
    const output = execSync(cmd, { encoding: 'utf8', maxBuffer: 50*1024*1024 });
    
    const videos = [];
    const lines = output.trim().split('\n');
    
    for (const line of lines) {
      try {
        const video = JSON.parse(line);
        if (video.id && video.title) {
          videos.push({
            videoId: video.id,
            title: video.title,
            description: video.description || '',
            channel: video.channel || video.uploader || '',
            channelId: video.channel_id || '',
            duration: video.duration_string || '',
            url: `https://youtube.com/watch?v=${video.id}`
          });
        }
      } catch(e) {
        // Skip invalid JSON
      }
    }
    
    console.log(`   ✅ ${videos.length} videos encontrados`);
    return videos;
  } catch (e) {
    console.log(`   ❌ Error: ${e.message}`);
    return [];
  }
}

function saveVideo(video, query) {
  return new Promise((resolve, reject) => {
    const db = getDb();
    
    // Determinar tags
    const queryLower = query.toLowerCase();
    let tags = 'ai,research';
    if (queryLower.includes('mcp') || queryLower.includes('protocol')) tags = 'ai,mcp,architecture';
    else if (queryLower.includes('rag')) tags = 'ai,rag,architecture';
    else if (queryLower.includes('vector') || queryLower.includes('chroma')) tags = 'ai,vector-db,architecture';
    else if (queryLower.includes('agent')) tags = 'ai,agent,architecture';
    else if (queryLower.includes('architecture') || queryLower.includes('design')) tags = 'ai,architecture,patterns';
    
    const stmt = db.prepare(`
      INSERT INTO research (fecha, fuente, titulo, contenido, tags, url, video_id, channel_name, topic_id, source_type)
      VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    `);
    
    const contenido = JSON.stringify({
      title: video.title,
      description: video.description,
      duration: video.duration,
      query: query
    });
    
    stmt.run(
      HOY,
      'youtube',
      video.title,
      contenido,
      tags,
      video.url,
      video.videoId,
      video.channel,
      1, // AI Architecture topic
      'youtube-search'
    , function(err) {
      db.close();
      if (err) reject(err);
      else resolve(this.lastID);
    });
    stmt.finalize();
  });
}

async function getTranscript(videoId) {
  return new Promise((resolve) => {
    try {
      const cmd = `yt-dlp --skip-download --write-auto-sub --sub-lang en --no-warnings -o "/tmp/%(id)s" "https://youtube.com/watch?v=${videoId}" 2>&1`;
      execSync(cmd, { timeout: 120, stdio: 'ignore' });
      
      const vttFile = `/tmp/${videoId}.en.vtt`;
      if (fs.existsSync(vttFile)) {
        let content = fs.readFileSync(vttFile, 'utf-8');
        content = content
          .replace(/^WEBVTT.*$/gm, '')
          .replace(/^\d{2}:\d{2}:\d{2}\.\d{3} --> .*$/gm, '')
          .replace(/<[^>]+>/g, '')
          .replace(/\n\n+/g, '\n')
          .trim()
          .substring(0, 8000);
        
        fs.unlinkSync(vttFile);
        resolve(content);
        return;
      }
    } catch(e) {}
    resolve(null);
  });
}

async function runResearch() {
  console.log('🚀 Iniciando investigación YouTube real...\n');
  
  for (const query of SEARCH_QUERIES) {
    console.log(`\n📡 Query: "${query}"`);
    
    const videos = await searchYouTube(query);
    
    for (const video of videos.slice(0, 5)) {
      try {
        const id = await saveVideo(video, query);
        console.log(`   💾 [${id}] ${video.title.substring(0, 50)}...`);
        
        // Opcional: obtener transcript
        // const transcript = await getTranscript(video.videoId);
        // if (transcript) saveTranscript(id, transcript);
        
      } catch(e) {
        console.log(`   ❌ Error guardando: ${e.message}`);
      }
    }
  }
  
  console.log('\n✅ Investigación completada!');
}

if (require.main === module) {
  runResearch()
    .then(() => process.exit(0))
    .catch(e => { console.error(e); process.exit(1); });
}

module.exports = { runResearch };
