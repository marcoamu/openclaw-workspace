/**
 * CSV Import Adapter for bank exports
 * Format: #;FECHA;DESCRIPCION;IMPORTE;TIPO;
 */

const fs = require('fs');
const { Pool } = require('pg');

const pool = new Pool({
  connectionString: 'postgresql://postgres:postgres@localhost:5432/knowledge_base'
});

// Parse the new CSV format
function parseCSV(content) {
  const lines = content.split('\n').filter(l => l.trim());
  const transactions = [];
  
  for (const line of lines) {
    // Skip header or comments
    if (line.startsWith('#') || line.startsWith('FECHA')) continue;
    
    // Split by semicolon
    const parts = line.split(';').map(p => p.trim());
    
    if (parts.length >= 5) {
      const numero = parts[0];
      const fecha = parts[1]; // DD/MM/YYYY
      const descripcion = parts[2];
      const importeRaw = parts[3].trim();
      const tipo = parts[4];
      
      // Convert date
      const [day, month, year] = fecha.split('/');
      const fechaSQL = `${year}-${month}-${day}`;
      
      // Convert amount (European format: 1.234,56 -> 1234.56)
      // Handle: -1,00 or 1.234,56 or 2500,00
      let importe = importeRaw.replace(/\./g, ''); // Remove thousand separators
      importe = importe.replace(',', '.'); // Replace decimal comma with dot
      const monto = Math.abs(parseFloat(importe));
      
      // Determine if income or expense
      const esIngreso = parseFloat(importe) > 0 || tipo.toUpperCase().includes('NOMINA') || tipo.toUpperCase().includes('ABONO');
      
      transactions.push({
        fecha: fechaSQL,
        descripcion: descripcion,
        monto: monto,
        tipo: esIngreso ? 'ingreso' : 'egreso',
        categoria: mapearCategoria(descripcion, tipo)
      });
    }
  }
  
  return transactions;
}

function mapearCategoria(descripcion, tipoOriginal) {
  const desc = descripcion.toLowerCase();
  const tipo = tipoOriginal?.toUpperCase() || '';
  
  // Map TIPO field
  if (tipo.includes('NOMINA') || tipo.includes('ABONO') || tipo.includes('TRASPASO')) {
    return 'Salario';
  }
  
  const mappings = [
    { keywords: ['netflix', 'spotify', 'hbo', 'disney', 'amazon prime', 'suscripcion', 'netflix.com'], categoria: 'Suscripciones' },
    { keywords: ['supermercado', 'carrefour', 'mercadona', 'alcampo', 'dia', 'eroski', 'champion'], categoria: 'Supermercado' },
    { keywords: ['uber', 'cabify', 'taxi', 'gasolina', 'combustible', 'repsol', 'cepsa', 'bp'], categoria: 'Transporte' },
    { keywords: ['restaurante', 'bar', 'cafe', 'cafeteria', 'pizza', 'hamburguesa', 'kfc', 'mcdonald'], categoria: 'Restaurantes' },
    { keywords: ['luz', 'agua', 'gas', 'telefono', 'internet', 'movistar', 'vodafone', 'orange', 'jazztel'], categoria: 'Servicios' },
    { keywords: ['cine', 'entretenimiento', 'ticket'], categoria: 'Entretenimiento' },
    { keywords: ['farmacia', 'doctor', 'hospital', 'clinica', 'medico', 'sanidad'], categoria: 'Salud' },
    { keywords: ['salario', 'nómina', 'nomina', 'payroll'], categoria: 'Salario' },
    { keywords: ['alquiler', 'hipoteca', 'vivienda'], categoria: 'Vivienda' },
    { keywords: ['amazon', 'el corte ingles', 'zara', 'mango', 'tienda', 'shop'], categoria: 'Compras' },
    { keywords: ['curso', 'libro', 'educacion', 'universidad', 'formacion', 'coursera', 'udemy'], categoria: 'Educación' },
    { keywords: ['seguro', 'insurance'], categoria: 'Seguros' },
    { keywords: ['transferencia', 'bizum'], categoria: 'Transferencia' },
    { keywords: ['gym', 'fitness', 'deporte', 'sport'], categoria: 'Deporte' },
  ];
  
  for (const m of mappings) {
    if (m.keywords.some(k => desc.includes(k))) {
      return m.categoria;
    }
  }
  
  return 'Otros Gastos';
}

// Import transactions
async function importTransactions(transactions) {
  let imported = 0;
  
  for (const t of transactions) {
    try {
      await pool.query(
        `INSERT INTO transacciones (fecha, tipo, categoria, monto, descripcion, fuente) 
         VALUES ($1, $2, $3, $4, $5, 'import')`,
        [t.fecha, t.tipo, t.categoria, t.monto, t.descripcion]
      );
      imported++;
    } catch (e) {
      console.log('Error:', e.message);
    }
  }
  
  return imported;
}

// Import from file
async function importFromFile(filePath) {
  const content = fs.readFileSync(filePath, 'utf8');
  const transactions = parseCSV(content);
  const imported = await importTransactions(transactions);
  
  return {
    total: transactions.length,
    imported
  };
}

module.exports = { importFromFile, parseCSV };
