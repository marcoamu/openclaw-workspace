/**
 * Módulo de Finanzas - OpenClaw
 * Control de gastos, ingresos y análisis de ahorro
 */

const { Pool } = require('pg');
const multer = require('multer');
const path = require('path');
const fs = require('fs');
const http = require('http');

const pool = new Pool({
  connectionString: 'postgresql://postgres:postgres@localhost:5432/knowledge_base'
});

const upload = multer({ dest: '/tmp/' });

// ========== TRANSACCIONES ==========
async function getTransacciones(req, res) {
  try {
    const { mes, anio, tipo, categoria, limit = 100, offset = 0 } = req.query;
    let query = 'SELECT * FROM transacciones WHERE 1=1';
    let params = [];
    let paramCount = 1;
    if (mes) { query += ` AND mes = $${paramCount}`; params.push(mes); paramCount++; }
    if (anio) { query += ` AND anio = $${paramCount}`; params.push(anio); paramCount++; }
    if (tipo) { query += ` AND tipo = $${paramCount}`; params.push(tipo); paramCount++; }
    if (categoria) { query += ` AND categoria = $${paramCount}`; params.push(categoria); paramCount++; }
    query += ' ORDER BY fecha DESC LIMIT $' + paramCount + ' OFFSET $' + (paramCount + 1);
    params.push(parseInt(limit), parseInt(offset));
    const result = await pool.query(query, params);
    res.json(result.rows);
  } catch (error) { res.status(500).json({ error: error.message }); }
}

async function createTransaccion(req, res) {
  try {
    const { fecha, tipo, categoria, monto, descripcion, tags } = req.body;
    const result = await pool.query(
      `INSERT INTO transacciones (fecha, tipo, categoria, monto, descripcion, tags) VALUES ($1, $2, $3, $4, $5, $6) RETURNING *`,
      [fecha, tipo, categoria, monto, descripcion, tags || []]
    );
    res.json(result.rows[0]);
  } catch (error) { res.status(500).json({ error: error.message }); }
}

// ========== IMPORTACIÓN CSV ==========
async function importCSV(req, res) {
  try {
    if (!req.file) return res.status(400).json({ error: 'No se proporcionó archivo' });
    const csv = fs.readFileSync(req.file.path, 'utf8');
    const lines = csv.split('\n').filter(l => l.trim());
    const headers = lines[0].toLowerCase().split(',').map(h => h.trim());
    const colFecha = headers.findIndex(h => h.includes('fecha'));
    const colDesc = headers.findIndex(h => h.includes('descripcion'));
    const colMonto = headers.findIndex(h => h.includes('monto'));
    let imported = 0;
    for (let i = 1; i < lines.length; i++) {
      try {
        const cols = lines[i].split(',').map(c => c.trim().replace(/"/g, ''));
        if (cols.length < 2) continue;
        const fecha = cols[colFecha] || cols[0];
        const descripcion = cols[colDesc] || cols[1] || '';
        let monto = parseFloat((cols[colMonto] || cols[2] || '0').replace(/[^0-9.-]/g, ''));
        const tipo = monto >= 0 ? 'ingreso' : 'egreso';
        monto = Math.abs(monto);
        const categoria = await autoDetectarCategoria(descripcion);
        await pool.query(`INSERT INTO transacciones (fecha, tipo, categoria, monto, descripcion, fuente) VALUES ($1, $2, $3, $4, $5, $6)`,
          [fecha, tipo, categoria, monto, descripcion, 'import']);
        imported++;
      } catch (e) { }
    }
    fs.unlinkSync(req.file.path);
    res.json({ success: true, imported });
  } catch (error) { res.status(500).json({ error: error.message }); }
}

async function autoDetectarCategoria(descripcion) {
  const desc = descripcion.toLowerCase();
  const mappings = [
    { keywords: ['netflix', 'spotify', 'hbo'], categoria: 'Suscripciones' },
    { keywords: ['supermercado', 'carrefour', 'mercadona'], categoria: 'Supermercado' },
    { keywords: ['uber', 'gasolina', 'transporte'], categoria: 'Transporte' },
    { keywords: ['restaurante', 'bar', 'cafe'], categoria: 'Restaurantes' },
    { keywords: ['luz', 'agua', 'telefono', 'internet'], categoria: 'Servicios' },
    { keywords: ['salario', 'nómina'], categoria: 'Salario' },
    { keywords: ['alquiler', 'vivienda'], categoria: 'Vivienda' },
  ];
  for (const m of mappings) {
    if (m.keywords.some(k => desc.includes(k))) return m.categoria;
  }
  return 'Otros Gastos';
}

// ========== REPORTES ==========
async function reporteMes(req, res) {
  try {
    const mesActual = parseInt(req.query.mes) || new Date().getMonth() + 1;
    const anioActual = parseInt(req.query.anio) || new Date().getFullYear();
    console.log('>>> Getting porCategoria...'); const porCategoria = await pool.query(
      `SELECT t.categoria, SUM(t.monto) as total, COUNT(*) as count
       FROM transacciones t
       LEFT JOIN categorias_financieras c ON t.categoria = c.nombre
       WHERE t.tipo = 'egreso' AND t.mes = $1 AND t.anio = $2 AND COALESCE(c.es_inversion, FALSE) = FALSE
       GROUP BY t.categoria ORDER BY total DESC`,
      [mesActual, anioActual]
    );
    const ingresos = await pool.query(`SELECT COALESCE(SUM(monto), 0) as total FROM transacciones WHERE tipo = 'ingreso' AND mes = $1 AND anio = $2`, [mesActual, anioActual]);
    const egresos = await pool.query(`SELECT COALESCE(SUM(monto), 0) as total FROM transacciones WHERE tipo = 'egreso' AND mes = $1 AND anio = $2`, [mesActual, anioActual]);
    res.json({
      periodo: { mes: mesActual, anio: anioActual },
      totales: { ingresos: parseFloat(ingresos.rows[0].total), egresos: parseFloat(egresos.rows[0].total), balance: parseFloat(ingresos.rows[0].total) - parseFloat(egresos.rows[0].total) },
      porCategoria: porCategoria.rows
    });
  } catch (error) { res.status(500).json({ error: error.message }); }
}

async function reporteAnio(req, res) {
  try {
    const anioActual = parseInt(req.query.anio) || new Date().getFullYear();
    const result = await pool.query(`SELECT mes, tipo, SUM(monto) as total FROM transacciones WHERE anio = $1 GROUP BY mes, tipo ORDER BY mes`, [anioActual]);
    const mensual = [];
    for (let m = 1; m <= 12; m++) {
      const ing = result.rows.find(r => r.mes === m && r.tipo === 'ingreso');
      const egr = result.rows.find(r => r.mes === m && r.tipo === 'egreso');
      mensual.push({ mes: m, ingresos: ing ? parseFloat(ing.total) : 0, egresos: egr ? parseFloat(egr.total) : 0 });
    }
    res.json({ anio: anioActual, mensual });
  } catch (error) { res.status(500).json({ error: error.message }); }
}

// ========== ANÁLISIS ==========
async function analisisPropuestas(req, res) {
  try {
    const propuestas = [];
    const mesActual = parseInt(req.query.mes) || new Date().getMonth() + 1;
    const anioActual = parseInt(req.query.anio) || new Date().getFullYear();
    
    // Get expenses
    const noEsenciales = await pool.query(
      `SELECT categoria, SUM(monto) as total FROM transacciones t
       JOIN categorias_financieras c ON t.categoria = c.nombre
       WHERE t.tipo = 'egreso' AND c.es_necesaria = false AND t.fecha >= CURRENT_DATE - INTERVAL '30 days'
       GROUP BY categoria ORDER BY total DESC`
    );
    
    const gastoActual = await pool.query(`SELECT COALESCE(SUM(monto), 0) as total FROM transacciones WHERE tipo = 'egreso' AND mes = $1 AND anio = $2`);
    const ingresoMensual = await pool.query(`SELECT COALESCE(SUM(monto), 0) as total FROM transacciones WHERE tipo = 'ingreso' AND mes = $1 AND anio = $2`);
    
    const actual = parseFloat(gastoActual.rows[0].total);
    const ingreso = parseFloat(ingresoMensual.rows[0].total);
    
    if (noEsenciales.rows.length > 0) {
      const totalNoEsenciales = noEsenciales.rows.reduce((sum, r) => sum + parseFloat(r.total), 0);
      propuestas.push({
        tipo: 'no_esencial', titulo: 'Reduce gastos no esenciales', descripcion: `€${totalNoEsenciales.toFixed(2)} en categorías no esenciales.`,
        potencial_ahorro: totalNoEsenciales * 0.3, detalles: noEsenciales.rows.slice(0,5).map(r => `${r.categoria}: €${parseFloat(r.total).toFixed(2)}`)
      });
    }
    
    if (ingreso > 0) {
      const tasaAhorro = ((ingreso - actual) / ingreso) * 100;
      propuestas.push({
        tipo: 'tasa_ahorro', titulo: 'Tu tasa de ahorro', descripcion: `Ahorras el ${tasaAhorro.toFixed(1)}% de tus ingresos.`,
        potencial_ahorro: ingreso * 0.2, detalles: [`Ingresos: €${ingreso.toFixed(2)}`, `Gastos: €${actual.toFixed(2)}`]
      });
    }
    
    // Try AI analysis
    let aiAnalysis = null;
    try {
      const gastosStr = noEsenciales.rows.map(g => `${g.categoria}: €${parseFloat(g.total).toFixed(2)}`).join(', ');
      if (gastosStr) {
        const aiResult = await getOllamaAnalysis(gastosStr);
        if (aiResult) aiAnalysis = aiResult;
      }
    } catch(e) { console.log('AI analysis error:', e.message); }
    
    res.json({ propuestas, aiAnalysis, resumen: { total_gastos_mes: actual, ingresos: ingreso } });
  } catch (error) { res.status(500).json({ error: error.message }); }
}

async function getOllamaAnalysis(gastosData) {
  return new Promise((resolve) => {
    const prompt = `Gastos: ${gastosData}. Dame 2 consejos breves para ahorrar.`;
    const data = JSON.stringify({ model: 'llama3.2:1b', prompt, stream: false });
    const options = { hostname: 'localhost', port: 11434, path: '/api/generate', method: 'POST', headers: { 'Content-Type': 'application/json', 'Content-Length': data.length } };
    const req = http.request(options, (res) => {
      let body = '';
      res.on('data', c => body += c);
      res.on('end', () => {
        try {
          const json = JSON.parse(body);
          resolve(json.response?.substring(0, 300) || null);
        } catch { resolve(null); }
      });
    });
    req.on('error', () => resolve(null));
    req.write(data);
    req.end();
  });
}

// ========== DASHBOARD ==========
async function dashboard(req, res) {
  try {
    const mesActual = parseInt(req.query.mes) || new Date().getMonth() + 1;
    const anioActual = parseInt(req.query.anio) || new Date().getFullYear();
    
    const meses = parseInt(req.query.meses) || 3;
    
    // Calculate start date (meses months ago)
    const fechaInicio = new Date(anioActual, mesActual - 1);
    fechaInicio.setMonth(fechaInicio.getMonth() - meses);
    const mesInicio = fechaInicio.getMonth() + 1;
    const anioInicio = fechaInicio.getFullYear();
    
    const ultimosGastos = await pool.query(`SELECT fecha, categoria, monto, descripcion FROM transacciones WHERE tipo = 'egreso' ORDER BY fecha DESC LIMIT 10`);
    console.log('>>> Getting porCategoria...'); const porCategoria = await pool.query(`SELECT categoria, SUM(monto) as total, COUNT(*) as count FROM transacciones t 
        JOIN categorias_financieras c ON t.categoria = c.nombre 
        WHERE t.tipo = 'egreso' AND COALESCE(c.es_inversion, FALSE) = FALSE 
        GROUP BY categoria ORDER BY total DESC`);
    
    // Get evolution for all months (all years)
    const evolucion = await pool.query(`SELECT t.mes, t.anio, t.tipo, SUM(t.monto) as total FROM transacciones t 
      LEFT JOIN categorias_financieras c ON t.categoria = c.nombre 
      WHERE COALESCE(c.es_inversion, FALSE) = FALSE 
      GROUP BY t.mes, t.anio, t.tipo ORDER BY t.anio DESC, t.mes DESC`);
    
    // Get balance for the last X months
    let balance;
    if (meses <= 12) {
      balance = await pool.query(`SELECT COALESCE(SUM(CASE WHEN t.tipo = 'ingreso' THEN t.monto ELSE 0 END), 0) as ingresos, COALESCE(SUM(CASE WHEN t.tipo = 'egreso' THEN t.monto ELSE 0 END), 0) as egresos 
      FROM transacciones t 
      LEFT JOIN categorias_financieras c ON t.categoria = c.nombre 
      WHERE (t.anio > $1 OR (t.anio = $1 AND t.mes >= $2)) AND COALESCE(c.es_inversion, FALSE) = FALSE`, [anioInicio, mesInicio]);
    } else {
      balance = await pool.query(`SELECT COALESCE(SUM(CASE WHEN t.tipo = 'ingreso' THEN t.monto ELSE 0 END), 0) as ingresos, COALESCE(SUM(CASE WHEN t.tipo = 'egreso' THEN t.monto ELSE 0 END), 0) as egresos 
      FROM transacciones t 
      LEFT JOIN categorias_financieras c ON t.categoria = c.nombre 
      WHERE COALESCE(c.es_inversion, FALSE) = FALSE`);
    }
    
    // Get all-time balance (calculated from evolucion)
    const metas = await pool.query(`SELECT * FROM metas_ahorro WHERE estado = 'activa'`);
    res.json({
      ultimosGastos: ultimosGastos.rows,
      porCategoria: porCategoria.rows,
      evolucion: evolucion.rows,
      metas: metas.rows,
      mesesAnalizados: meses,
      balance: { ingresos: parseFloat(balance.rows[0].ingresos), egresos: parseFloat(balance.rows[0].egresos), balance: parseFloat(balance.rows[0].ingresos) - parseFloat(balance.rows[0].egresos) },
    });
  } catch (error) { res.status(500).json({ error: error.message }); }
}

// ========== CATEGORÍAS ==========
async function getCategorias(req, res) { try { const result = await pool.query('SELECT * FROM categorias_financieras ORDER BY tipo, nombre'); res.json(result.rows); } catch { res.status(500).json({ error: error.message }); } }
async function createCategoria(req, res) { try { const { nombre, tipo, color, icono, es_necesaria } = req.body; const result = await pool.query(`INSERT INTO categorias_financieras (nombre, tipo, color, icono, es_necesaria) VALUES ($1, $2, $3, $4, $5) RETURNING *`, [nombre, tipo, color || '#8b5cf6', icono || '💰', es_necesaria || false]); res.json(result.rows[0]); } catch { res.status(500).json({ error: error.message }); } }

// ========== METAS ==========
async function getMetas(req, res) { try { const result = await pool.query('SELECT * FROM metas_ahorro ORDER BY created_at DESC'); res.json(result.rows); } catch { res.status(500).json({ error: error.message }); } }
async function createMeta(req, res) { try { const { nombre, objetivo, fecha_objetivo } = req.body; const result = await pool.query(`INSERT INTO metas_ahorro (nombre, objetivo, fecha_objetivo) VALUES ($1, $2, $3) RETURNING *`, [nombre, objetivo, fecha_objetivo]); res.json(result.rows[0]); } catch { res.status(500).json({ error: error.message }); } }
async function updateMeta(req, res) { try { const { id } = req.params; const { ahorrado, estado } = req.body; const result = await pool.query(`UPDATE metas_ahorro SET ahorrado = COALESCE($1, ahorrado), estado = COALESCE($2, estado) WHERE id = $3 RETURNING *`, [ahorrado, estado, id]); res.json(result.rows[0]); } catch { res.status(500).json({ error: error.message }); } }

module.exports = { getTransacciones, createTransaccion, importCSV, reporteMes, reporteAnio, analisisPropuestas, dashboard, getCategorias, createCategoria, getMetas, createMeta, updateMeta, upload };

// Get available periods
function getPeriodos(req, res) {
  const query = `
    SELECT DISTINCT EXTRACT(MONTH FROM fecha::date) as mes, EXTRACT(YEAR FROM fecha::date) as anio
    FROM transacciones
    ORDER BY anio DESC, mes DESC
  `;
  
  pool.query(query, [], (err, rows) => {
    if (err) {
      console.log('Error getPeriodos:', err.message);
      return res.status(500).json({ error: err.message });
    }
    res.json(rows.rows);
  });
}

module.exports.getPeriodos = getPeriodos;

// Update categoria
function updateCategoria(req, res) {
  const { id } = req.params;
  const { nombre, tipo, icono, color } = req.body;
  
  pool.query(
    'UPDATE categorias_financieras SET nombre = $1, tipo = $2, icono = $3, color = $4 WHERE id = $5',
    [nombre, tipo, icono, color, id],
    (err) => {
      if (err) {
        console.log('Error updateCategoria:', err.message);
        return res.status(500).json({ error: err.message });
      }
      res.json({ success: true });
    }
  );
}

module.exports.updateCategoria = updateCategoria;

// Get reglas
function getReglas(req, res) {
  pool.query('SELECT * FROM categorias_reglas ORDER BY id DESC', [], (err, rows) => {
    if (err) {
      console.log('Error getReglas:', err.message);
      return res.status(500).json({ error: err.message });
    }
    res.json(rows.rows);
  });
}

// Create regla
function createRegla(req, res) {
  const { keyword, categoria, tipo } = req.body;
  pool.query(
    'INSERT INTO categorias_reglas (keyword, categoria, tipo) VALUES ($1, $2, $3)',
    [keyword, categoria, tipo || 'egreso'],
    (err) => {
      if (err) {
        console.log('Error createRegla:', err.message);
        return res.status(500).json({ error: err.message });
      }
      res.json({ success: true });
    }
  );
}

// Update regla
function updateRegla(req, res) {
  const { id } = req.params;
  const { keyword, categoria, tipo } = req.body;
  pool.query(
    'UPDATE categorias_reglas SET keyword = $1, categoria = $2, tipo = $3 WHERE id = $4',
    [keyword, categoria, tipo, id],
    (err) => {
      if (err) {
        console.log('Error updateRegla:', err.message);
        return res.status(500).json({ error: err.message });
      }
      res.json({ success: true });
    }
  );
}

// Delete regla
function deleteRegla(req, res) {
  const { id } = req.params;
  pool.query('DELETE FROM categorias_reglas WHERE id = $1', [id], (err) => {
    if (err) {
      console.log('Error deleteRegla:', err.message);
      return res.status(500).json({ error: err.message });
    }
    res.json({ success: true });
  });
}

module.exports.getReglas = getReglas;
module.exports.createRegla = createRegla;
module.exports.updateRegla = updateRegla;
module.exports.deleteRegla = deleteRegla;

// Auto categorizar transacciones - re-categoriza TODO basado en reglas
function categorizarAuto(req, res) {
  pool.query('SELECT * FROM categorias_reglas', [], (err, reglas) => {
    if (err) return res.status(500).json({ error: err.message });
    
    // Get ALL transacciones
    pool.query('SELECT id, descripcion, categoria FROM transacciones', [], (err2, trans) => {
      if (err2) return res.status(500).json({ error: err2.message });
      
      let actualizados = 0;
      let promises = [];
      
      trans.rows.forEach(t => {
        const desc = (t.descripcion || '').toLowerCase();
        reglas.rows.forEach(r => {
          if (desc.includes(r.keyword.toLowerCase())) {
            if (t.categoria !== r.categoria) {
              promises.push(pool.query('UPDATE transacciones SET categoria = $1 WHERE id = $2', [r.categoria, t.id]));
              actualizados++;
            }
          }
        });
      });
      
      Promise.all(promises).then(() => {
        res.json({ actualizados });
      }).catch(e => res.status(500).json({ error: e.message }));
    });
  });
}

module.exports.categorizarAuto = categorizarAuto;
