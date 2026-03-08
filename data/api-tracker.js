// API Usage Tracker - Controla uso de APIs
const fs = require('fs');
const path = require('path');

const TRACKER_FILE = path.join(__dirname, '.api-usage', 'youtube-api.json');
const DAILY_LIMIT = 8000; // Dejar margen de 2000

function load() {
  try {
    if (fs.existsSync(TRACKER_FILE)) {
      return JSON.parse(fs.readFileSync(TRACKER_FILE, 'utf-8'));
    }
  } catch (e) {}
  return { date: null, count: 0 };
}

function save(data) {
  fs.writeFileSync(TRACKER_FILE, JSON.stringify(data, null, 2));
}

function checkAndIncrement() {
  const today = new Date().toISOString().split('T')[0];
  let data = load();
  
  // Reset si es nuevo día
  if (data.date !== today) {
    data = { date: today, count: 0 };
  }
  
  if (data.count >= DAILY_LIMIT) {
    console.log(`⚠️ LÍMITE API ALCANZADO (${data.count}/${DAILY_LIMIT})`);
    return false;
  }
  
  data.count++;
  save(data);
  console.log(`📊 API calls hoy: ${data.count}/${DAILY_LIMIT}`);
  return true;
}

function getUsage() {
  const data = load();
  const today = new Date().toISOString().split('T')[0];
  
  if (data.date !== today) {
    return { date: today, count: 0, limit: DAILY_LIMIT, remaining: DAILY_LIMIT };
  }
  
  return {
    date: data.date,
    count: data.count,
    limit: DAILY_LIMIT,
    remaining: DAILY_LIMIT - data.count
  };
}

module.exports = { checkAndIncrement, getUsage };
