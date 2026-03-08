// Transcript Fetcher v2 - Descarga transcripciones usando exec
const sqlite3 = require('sqlite3').verbose();
const { exec } = require('child_process');
const fs = require('fs');

const DB_PATH = '/root/.openclaw/workspace/data/research.db';
const TEMP_DIR = '/tmp/transcripts';

if (!fs.existsSync(TEMP_DIR)) {
  fs.mkdirSync(TEMP_DIR, { recursive: true });
}

function getDb() {
  return new sqlite3.Database(DB_PATH);
}

function getVideosWithoutTranscripts(limit = 10) {
  return new Promise((resolve, reject) => {
    const db = getDb();
    db.all(`
      SELECT id, video_id, titulo 
      FROM research 
      WHERE video_id IS NOT NULL 
      AND video_id != ''
      ORDER BY RANDOM()
      LIMIT ?
    `, [limit], (err, rows) => {
      db.close();
      if (err) reject(err);
      else resolve(rows);
    });
  });
}

function downloadTranscript(videoId) {
  return new Promise((resolve) => {
    const outputFile = `${TEMP_DIR}/${videoId}.en.vtt`;
    
    // Use exec with timeout
    exec(
      `yt-dlp --skip-download --write-auto-sub --sub-lang en --no-warnings -o "${TEMP_DIR}/%(id)s" "https://youtube.com/watch?v=${videoId}" 2>&1`,
      { timeout: 180, maxBuffer: 50 * 1024 * 1024 },
      (error, stdout, stderr) => {
        if (fs.existsSync(outputFile)) {
          let content = fs.readFileSync(outputFile, 'utf-8');
          content = content
            .replace(/^WEBVTT.*$/gm, '')
            .replace(/^\d{2}:\d{2}:\d{2}\.\d{3} --> .*$/gm, '')
            .replace(/<[^>]+>/g, '')
            .replace(/\n\n+/g, '\n')
            .trim()
            .substring(0, 8000);
          fs.unlinkSync(outputFile);
          resolve(content);
        } else {
          resolve(null);
        }
      }
    );
  });
}

function updateContent(id, content) {
  return new Promise((resolve, reject) => {
    const db = getDb();
    db.run('UPDATE research SET contenido = ? WHERE id = ?', [content, id], function(err) {
      db.close();
      if (err) reject(err);
      else resolve(this.changes);
    });
  });
}

async function fetchTranscripts(limit = 10) {
  console.log('🎬 Buscando videos sin transcripción...');
  
  const videos = await getVideosWithoutTranscripts(limit);
  console.log(`   Encontrados: ${videos.length}`);
  
  let success = 0;
  for (const video of videos) {
    if (!video.video_id) continue;
    
    console.log(`   📝 ${video.titulo?.substring(0, 40)}...`);
    
    try {
      const transcript = await downloadTranscript(video.video_id);
      
      if (transcript && transcript.length > 50) {
        await updateContent(video.id, transcript);
        console.log(`      ✅ ${transcript.length} chars`);
        success++;
      } else {
        console.log(`      ⚠️ Sin transcripción disponible`);
      }
    } catch (e) {
      console.log(`      ❌ Error: ${e.message}`);
    }
  }
  
  console.log(`\n✅ Completado: ${success}/${videos.length} transcripciones`);
  return success;
}

if (require.main === module) {
  const limit = parseInt(process.argv[2]) || 20;
  fetchTranscripts(limit)
    .then(() => process.exit(0))
    .catch(e => { console.error(e); process.exit(1); });
}

module.exports = { fetchTranscripts };
