const express = require('express');
const router = express.Router();

module.exports = function(app, pool) {
  // POST /api/research/links
  router.post('/links', async (req, res) => {
    try {
      const { url, titulo, tipo, categoria, tags, notas } = req.body;
      const result = await pool.query(
        `INSERT INTO research_links (url, titulo, tipo, categoria, tags, notas) VALUES ($1, $2, $3, $4, $5, $6) RETURNING *`,
        [url, titulo || url, tipo || 'link', categoria, tags, notas]
      );
      res.json(result.rows[0]);
    } catch(e) { res.status(500).json({error: e.message}); }
  });

  // GET /api/research/links
  router.get('/links', async (req, res) => {
    try {
      const { estado, categoria } = req.query;
      let query = 'SELECT * FROM research_links';
      let conditions = [];
      let params = [];
      
      if (estado) { params.push(estado); conditions.push(`estado = $${params.length}`); }
      if (categoria) { params.push(categoria); conditions.push(`categoria = $${params.length}`); }
      
      if (conditions.length > 0) query += ' WHERE ' + conditions.join(' AND ');
      query += ' ORDER BY created_at DESC';
      
      const result = await pool.query(query, params);
      res.json(result.rows);
    } catch(e) { res.status(500).json({error: e.message}); }
  });

  // GET /api/research/links/:id
  router.get('/links/:id', async (req, res) => {
    try {
      const result = await pool.query('SELECT * FROM research_links WHERE id = $1', [req.params.id]);
      res.json(result.rows[0] || {});
    } catch(e) { res.status(500).json({error: e.message}); }
  });

  // PUT /api/research/links/:id
  router.put('/links/:id', async (req, res) => {
    try {
      const { titulo, categoria, tags, notas, estado, resumen, investigacion } = req.body;
      const result = await pool.query(
        `UPDATE research_links SET titulo=$1, categoria=$2, tags=$3, notas=$4, estado=$5, resumen=$6, investigacion=$7, updated_at=NOW() WHERE id=$8 RETURNING *`,
        [titulo, categoria, tags, notas, estado, resumen, investigacion, req.params.id]
      );
      res.json(result.rows[0]);
    } catch(e) { res.status(500).json({error: e.message}); }
  });

  // DELETE /api/research/links/:id
  router.delete('/links/:id', async (req, res) => {
    try {
      await pool.query('DELETE FROM research_links WHERE id = $1', [req.params.id]);
      res.json({success: true});
    } catch(e) { res.status(500).json({error: e.message}); }
  });

  // POST /api/research/investigar
  router.post('/investigar', async (req, res) => {
    try {
      const { url, id } = req.body;
      
      // Simple content fetch
      const fetchRes = await fetch(url, { headers: { 'User-Agent': 'Mozilla/5.0' } });
      const text = await fetchRes.text();
      
      const titleMatch = text.match(/<title[^>]*>([^<]+)<\/title>/i);
      const title = titleMatch ? titleMatch[1] : url;
      
      const descMatch = text.match(/<meta[^>]*name="description"[^>]*content="([^"]+)"/i);
      const description = descMatch ? descMatch[1] : '';
      
      const maxLength = 4000;
      const content = text.substring(0, maxLength) + (text.length > maxLength ? '...' : '');
      
      const prompt = `Analiza brevemente este contenido:
URL: ${url}
Título: ${title}
Descripción: ${description}

Contenido: ${content}

Responde en español con un resumen de 2-3 líneas.`;

      const ollamaRes = await fetch('http://localhost:11434/api/generate', {
        method: 'POST',
        headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({ model: 'llama3.2:1b', prompt: prompt, stream: false, options: { num_predict: 300 } })
      });
      
      const ollamaData = await ollamaRes.json();
      const analisis = ollamaData.response || 'No se pudo analizar';
      
      await pool.query(
        `UPDATE research_links SET investigacion = $1, estado = 'procesado', resumen = $2, titulo = $3, updated_at = NOW() WHERE id = $4`,
        [analisis, description, title, id]
      );
      
      res.json({ success: true, analisis, title, description });
    } catch(e) {
      res.status(500).json({error: e.message});
    }
  });

  app.use('/api/research', router);
  console.log('✅ Research Routes loaded');
};
