// Sync API - Endpoints para sincronización
const express = require('express');
const sqlite3 = require('sqlite3').verbose();
const path = require('path');

const app = express();
const PORT = 3002;
const DB_PATH = path.join(__dirname, 'api/research.db');

const db = new sqlite3.Database(DB_PATH);

// Enable CORS for local access
app.use((req, res, next) => {
  res.header('Access-Control-Allow-Origin', '*');
  res.header('Access-Control-Allow-Headers', 'Origin, X-Requested-With, Content-Type, Accept');
  next();
});

// GET /api/sync/research - Get all research
app.get('/api/sync/research', (req, res) => {
  const limit = parseInt(req.query.limit) || 100;
  const offset = parseInt(req.query.offset) || 0;
  const tag = req.query.tag || '';
  
  let sql = 'SELECT * FROM research WHERE 1=1';
  const params = [];
  
  if (tag) {
    sql += ' AND tags LIKE ?';
    params.push(`%${tag}%`);
  }
  
  sql += ' ORDER BY created_at DESC LIMIT ? OFFSET ?';
  params.push(limit, offset);
  
  db.all(sql, params, (err, rows) => {
    if (err) return res.status(500).json({ error: err.message });
    res.json({ count: rows.length, data: rows });
  });
});

// GET /api/sync/stats - Get stats
app.get('/api/sync/stats', (req, res) => {
  db.get(`
    SELECT 
      (SELECT COUNT(*) FROM research) as total,
      (SELECT COUNT(*) FROM research WHERE tags LIKE '%ai%') as ai,
      (SELECT COUNT(*) FROM research WHERE tags LIKE '%finance%' OR tags LIKE '%crypto%' OR tags LIKE '%stock%') as finance,
      (SELECT COUNT(*) FROM research WHERE tags LIKE '%content%') as content
  `, [], (err, row) => {
    if (err) return res.status(500).json({ error: err.message });
    res.json(row);
  });
});

// GET /api/sync/export - Full export
app.get('/api/sync/export', (req, res) => {
  db.all('SELECT * FROM research ORDER BY created_at DESC', [], (err, rows) => {
    if (err) return res.status(500).json({ error: err.message });
    
    // Convert to different formats
    const format = req.query.format || 'json';
    
    if (format === 'json') {
      res.json({ export_date: new Date().toISOString(), count: rows.length, data: rows });
    } else if (format === 'csv') {
      if (rows.length === 0) return res.send('No data');
      
      const headers = Object.keys(rows[0]).join(',');
      const csv = rows.map(r => Object.values(r).map(v => `"${v || ''}"`).join(','));
      res.header('Content-Type', 'text/csv');
      res.send([headers, ...csv].join('\n'));
    }
  });
});

// POST /api/sync/import - Import data
app.post('/api/sync/import', express.json(), (req, res) => {
  const { data } = req.body;
  
  if (!Array.isArray(data)) {
    return res.status(400).json({ error: 'Expected array of records' });
  }
  
  let imported = 0;
  const stmt = db.prepare(`
    INSERT OR REPLACE INTO research 
    (fecha, fuente, titulo, contenido, tags, url, video_id, channel_name, relevance, created_at)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
  `);
  
  data.forEach(r => {
    stmt.run(
      r.fecha || new Date().toISOString().split('T')[0],
      r.fuente || 'sync',
      r.titulo || '',
      r.contenido || '',
      r.tags || '',
      r.url || '',
      r.video_id || '',
      r.channel_name || '',
      r.relevance || 5,
      r.created_at || new Date().toISOString()
    );
    imported++;
  });
  
  stmt.finalize();
  res.json({ imported, message: `Imported ${imported} records` });
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`🔄 Sync API running on http://0.0.0.0:${PORT}`);
  console.log('Endpoints:');
  console.log('  GET /api/sync/research - Get research data');
  console.log('  GET /api/sync/stats - Get stats');
  console.log('  GET /api/sync/export - Full export (json/csv)');
  console.log('  POST /api/sync/import - Import data');
});
