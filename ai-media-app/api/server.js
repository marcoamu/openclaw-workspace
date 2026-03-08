const express = require('express');
const { execSync } = require('child_process');
const sqlite3 = require('sqlite3').verbose();
const cors = require('cors');
const path = require('path');
const { Pool } = require('pg');

// PostgreSQL connection
const pgPool = new Pool({
  host: 'localhost',
  port: 5432,
  database: 'knowledge_base',
  user: 'postgres', password: 'postgres'
});
const pool = pgPool;

const app = express();
const PORT = 3001;
const DB_PATH = path.join(__dirname, 'media.db');

app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

const db = new sqlite3.Database(DB_PATH);

// ============ PROJECTS ============

// Get all projects
app.get('/api/projects', (req, res) => {
  db.all(`
    SELECT p.*, 
      (SELECT COUNT(*) FROM image_generations WHERE project_id = p.id) as image_count,
      (SELECT COUNT(*) FROM video_generations v 
       JOIN image_generations i ON v.image_generation_id = i.id 
       WHERE i.project_id = p.id) as video_count
    FROM projects p 
    ORDER BY p.updated_at DESC
  `, [], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

// Create project
app.post('/api/projects', (req, res) => {
  const { name, description } = req.body;
  db.run('INSERT INTO projects (name, description) VALUES (?, ?)', 
    [name, description || ''], 
    function(err) {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      res.json({ id: this.lastID, name, description });
    }
  );
});

// Update project
app.put('/api/projects/:id', (req, res) => {
  const { name, description } = req.body;
  db.run('UPDATE projects SET name = ?, description = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?',
    [name, description, req.params.id],
    function(err) {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      res.json({ success: true });
    }
  );
});

// Delete project
app.delete('/api/projects/:id', (req, res) => {
  db.run('DELETE FROM video_generations WHERE image_generation_id IN (SELECT id FROM image_generations WHERE project_id = ?)',
    [req.params.id], () => {
      db.run('DELETE FROM image_generations WHERE project_id = ?', [req.params.id], () => {
        db.run('DELETE FROM projects WHERE id = ?', [req.params.id], function(err) {
          if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
          res.json({ success: true });
        });
      });
    }
  );
});

// ============ IMAGE GENERATIONS ============

// Get images by project
app.get('/api/projects/:projectId/images', (req, res) => {
  db.all(`
    SELECT i.*, 
      (SELECT COUNT(*) FROM video_generations WHERE image_generation_id = i.id) as video_count
    FROM image_generations i 
    WHERE i.project_id = ?
    ORDER BY i.created_at DESC
  `, [req.params.projectId], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

// Create image generation
app.post('/api/images', (req, res) => {
  const { project_id, prompt, negative_prompt, model, parameters } = req.body;
  
  db.run(`INSERT INTO image_generations (project_id, prompt, negative_prompt, model, parameters, status)
    VALUES (?, ?, ?, ?, ?, 'pending')`,
    [project_id, prompt, negative_prompt || '', model || '', JSON.stringify(parameters || {})],
    function(err) {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      
      // Update project timestamp
      db.run('UPDATE projects SET updated_at = CURRENT_TIMESTAMP WHERE id = ?', [project_id]);
      
      res.json({ id: this.lastID, status: 'pending' });
    }
  );
});

// Update image generation (status, path)
app.put('/api/images/:id', (req, res) => {
  const { status, image_path, model, parameters } = req.body;
  const fields = ['updated_at = CURRENT_TIMESTAMP'];
  const values = [];
  
  if (status) { fields.push('status = ?'); values.push(status); }
  if (image_path !== undefined) { fields.push('image_path = ?'); values.push(image_path); }
  if (model) { fields.push('model = ?'); values.push(model); }
  if (parameters) { fields.push('parameters = ?'); values.push(JSON.stringify(parameters)); }
  
  values.push(req.params.id);
  
  db.run(`UPDATE image_generations SET ${fields.join(', ')} WHERE id = ?`, values, function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ success: true });
  });
});

// Regenerate image (creates new version)
app.post('/api/images/:id/regenerate', (req, res) => {
  const { prompt, negative_prompt, model, parameters } = req.body;
  const imageId = req.params.id;
  
  // Get current version
  db.get('SELECT version, project_id FROM image_generations WHERE id = ?', [imageId], (err, row) => {
    if (err || !row) return res.status(404).json({ error: 'Image not found' });
    
    // Save to history
    db.run('INSERT INTO generation_history (generation_type, generation_id, prompt, version) VALUES (?, ?, ?, ?)',
      ['image', imageId, prompt, row.version]);
    
    // Create new version
    db.run(`INSERT INTO image_generations (project_id, prompt, negative_prompt, model, parameters, status, version)
      VALUES (?, ?, ?, ?, ?, 'pending', ?)`,
      [row.project_id, prompt, negative_prompt || '', model || '', JSON.stringify(parameters || {}), row.version + 1],
      function(err) {
        if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
        res.json({ id: this.lastID, version: row.version + 1, status: 'pending' });
      }
    );
  });
});

// Get image history
app.get('/api/images/:id/history', (req, res) => {
  db.all('SELECT * FROM generation_history WHERE generation_type = ? AND generation_id = ? ORDER BY version DESC',
    ['image', req.params.id], (err, rows) => {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      res.json(rows);
    }
  );
});

// ============ VIDEO GENERATIONS ============

// Get videos by image
app.get('/api/images/:imageId/videos', (req, res) => {
  db.all('SELECT * FROM video_generations WHERE image_generation_id = ? ORDER BY created_at DESC',
    [req.params.imageId], (err, rows) => {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      res.json(rows);
    }
  );
});

// Create video generation
app.post('/api/videos', (req, res) => {
  const { image_generation_id, prompt, negative_prompt, model, parameters, duration } = req.body;
  
  db.run(`INSERT INTO video_generations (image_generation_id, prompt, negative_prompt, model, parameters, duration, status)
    VALUES (?, ?, ?, ?, ?, ?, 'pending')`,
    [image_generation_id, prompt, negative_prompt || '', model || '', JSON.stringify(parameters || {}), duration || null],
    function(err) {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      res.json({ id: this.lastID, status: 'pending' });
    }
  );
});

// Update video generation
app.put('/api/videos/:id', (req, res) => {
  const { status, video_path, model, parameters } = req.body;
  const fields = ['updated_at = CURRENT_TIMESTAMP'];
  const values = [];
  
  if (status) { fields.push('status = ?'); values.push(status); }
  if (video_path !== undefined) { fields.push('video_path = ?'); values.push(video_path); }
  if (model) { fields.push('model = ?'); values.push(model); }
  if (parameters) { fields.push('parameters = ?'); values.push(JSON.stringify(parameters)); }
  
  values.push(req.params.id);
  
  db.run(`UPDATE video_generations SET ${fields.join(', ')} WHERE id = ?`, values, function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ success: true });
  });
});

// Regenerate video
app.post('/api/videos/:id/regenerate', (req, res) => {
  const { prompt, negative_prompt, model, parameters, duration } = req.params.id;
  const videoId = req.params.id;
  
  db.get('SELECT version, image_generation_id FROM video_generations WHERE id = ?', [videoId], (err, row) => {
    if (err || !row) return res.status(404).json({ error: 'Video not found' });
    
    db.run('INSERT INTO generation_history (generation_type, generation_id, prompt, version) VALUES (?, ?, ?, ?)',
      ['video', videoId, prompt, row.version]);
    
    db.run(`INSERT INTO video_generations (image_generation_id, prompt, negative_prompt, model, parameters, duration, status, version)
      VALUES (?, ?, ?, ?, ?, ?, 'pending', ?)`,
      [row.image_generation_id, prompt, negative_prompt || '', model || '', JSON.stringify(parameters || {}), duration, row.version + 1],
      function(err) {
        if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
        res.json({ id: this.lastID, version: row.version + 1, status: 'pending' });
      }
    );
  });
});

// Get video history
app.get('/api/videos/:id/history', (req, res) => {
  db.all('SELECT * FROM generation_history WHERE generation_type = ? AND generation_id = ? ORDER BY version DESC',
    ['video', req.params.id], (err, rows) => {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      res.json(rows);
    }
  );
});

// ============ STATS ============

app.get('/api/stats', (req, res) => {
  db.get(`
    SELECT 
      (SELECT COUNT(*) FROM projects) as projects,
      (SELECT COUNT(*) FROM image_generations) as images,
      (SELECT COUNT(*) FROM image_generations WHERE status = 'completed') as images_completed,
      (SELECT COUNT(*) FROM video_generations) as videos,
      (SELECT COUNT(*) FROM video_generations WHERE status = 'completed') as videos_completed
  `, [], (err, row) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(row);
  });
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`🚀 AI Media API running on http://0.0.0.0:${PORT}`);
});

// ============ RESEARCH DATA ============
const researchDb = new sqlite3.Database(path.join(__dirname, 'research.db'));

app.get('/api/research/all', (req, res) => {
  const limit = parseInt(req.query.limit) || 100;
  const offset = parseInt(req.query.offset) || 0;
  
  researchDb.all(`
    SELECT * FROM research 
    ORDER BY created_at DESC
    LIMIT ? OFFSET ?
  `, [limit, offset], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

app.get('/api/research/stats', (req, res) => {
  researchDb.getAll(`
    SELECT 
      (SELECT COUNT(*) FROM research) as total,
      (SELECT COUNT(*) FROM research WHERE fuente = 'youtube') as youtube,
      (SELECT COUNT(*) FROM research WHERE tags LIKE '%stock%' OR tags LIKE '%crypto%' OR tags LIKE '%commodity%') as finance,
      (SELECT COUNT(*) FROM research WHERE tags LIKE '%ai%') as ai,
      (SELECT COUNT(*) FROM research WHERE tags LIKE '%content%') as content
  `, [], (err, row) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(row);
  });
});

app.get('/api/research/search', (req, res) => {
  const q = req.query.q || '';
  const tag = req.query.tag || '';
  
  let sql = 'SELECT * FROM research WHERE 1=1';
  const params = [];
  
  if (q) {
    sql += ' AND (titulo LIKE ? OR contenido LIKE ?)';
    params.push(`%${q}%`, `%${q}%`);
  }
  
  if (tag) {
    sql += ' AND tags LIKE ?';
    params.push(`%${tag}%`);
  }
  
  sql += ' ORDER BY created_at DESC LIMIT 50';
  
  db.all(sql, params, (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

// Research direct endpoint for frontend
app.get('/research-data', (req, res) => {
  const limit = parseInt(req.query.limit) || 50;
  
  researchDb.all(`
    SELECT * FROM research 
    ORDER BY created_at DESC
    LIMIT ?
  `, [limit], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    
    const stats = {
      total: rows.length,
      youtube: rows.filter(r => r.fuente?.includes('youtube')).length,
      finance: rows.filter(r => (r.tags || '').includes('stock') || (r.tags || '').includes('crypto')).length,
      ai: rows.filter(r => (r.tags || '').includes('ai')).length,
      content: rows.filter(r => (r.tags || '').includes('content')).length
    };
    
    res.json({ stats, data: rows });
  });
});

// Task Board API
app.get('/api/tasks', (req, res) => {
  const { status, agent } = req.query;
  let sql = 'SELECT * FROM tasks WHERE 1=1';
  const params = [];
  
  if (status) { sql += ' AND status = ?'; params.push(status); }
  if (agent) { sql += ' AND agent = ?'; params.push(agent); }
  
  sql += ' ORDER BY created_at DESC';
  
  db.all(sql, params, (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows || []);
  });
});

app.post('/api/tasks', express.json(), (req, res) => {
  const { title, description, agent, priority, status } = req.body;
  db.run(`
    INSERT INTO tasks (title, description, agent, priority, status, created_at)
    VALUES (?, ?, ?, ?, ?, ?)
  `, [title, description, agent, priority, status || 'todo', new Date().toISOString()], 
  function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ id: this.lastID, message: 'Task created' });
  });
});

app.put('/api/tasks/:id', express.json(), (req, res) => {
  const { status, title, description, priority, agent } = req.body;
  
  // Get current task first
  db.get('SELECT * FROM tasks WHERE id = ?', [req.params.id], (err, row) => {
    if (err || !row) return res.status(404).json({ error: 'Task not found' });
    
    // Update with new values or keep existing
    db.run(`
      UPDATE tasks SET 
        status = COALESCE(?, ?),
        title = COALESCE(?, ?),
        description = COALESCE(?, ?),
        priority = COALESCE(?, ?),
        agent = COALESCE(?, ?)
      WHERE id = ?
    `, [status, row.status, title, row.title, description, row.description, priority, row.priority, agent, row.agent, req.params.id],
    function(err) {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      res.json({ message: 'Task updated' });
    });
  });
});

app.delete('/api/tasks/:id', (req, res) => {
  db.run('DELETE FROM tasks WHERE id = ?', [req.params.id], function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ message: 'Task deleted' });
  });
});

// === AGENT AUTOMATION ===

// Get tasks for specific agent
app.get('/api/agent/:name/tasks', (req, res) => {
  const agent = req.params.name;
  db.all('SELECT * FROM tasks WHERE agent = ? ORDER BY created_at DESC', [agent], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

// Agent claim task (move from todo to inprogress)
app.post('/api/agent/:name/claim/:taskId', (req, res) => {
  const agent = req.params.name;
  const taskId = req.params.taskId;
  
  // Allow claiming if agent matches OR if agent is general
  db.run(`UPDATE tasks SET status = 'inprogress', started_at = ?, agent = COALESCE(agent, ?) WHERE id = ?`, 
    [new Date().toISOString(), agent, taskId], function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    
    // Log activity
    db.run('INSERT INTO activity_log (agent, task_id, action) VALUES (?, ?, ?)',
      [agent, taskId, 'claimed'], () => {});
    
    res.json({ message: 'Task claimed' });
  });
});

// Agent complete task
app.post('/api/agent/:name/complete/:taskId', express.json(), (req, res) => {
  const agent = req.params.name;
  const taskId = req.params.taskId;
  const comment = req.body?.comment || '';
  const now = new Date().toISOString();
  
  db.get('SELECT started_at FROM tasks WHERE id = ?', [taskId], (err, row) => {
    let timeSpent = 0;
    if (row && row.started_at) {
      timeSpent = Math.floor((new Date(now) - new Date(row.started_at)) / 1000);
    }
    
    db.run('UPDATE tasks SET status = ?, completed_at = ?, time_spent = ?, comments = ? WHERE id = ?',
      ['done', now, timeSpent, comment, taskId], function(err) {
      if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
      
      // Update agent stats
      db.run(`INSERT INTO agent_stats (agent, tasks_completed, last_active) VALUES (?, 1, ?)
        ON CONFLICT(agent) DO UPDATE SET 
        tasks_completed = tasks_completed + 1,
        tasks_total_time = tasks_total_time + ?,
        last_active = ?`, [agent, now, timeSpent, now], () => {});
      
      // Log activity
      db.run('INSERT INTO activity_log (agent, task_id, action, details) VALUES (?, ?, ?, ?)',
        [agent, taskId, 'completed', comment || 'time: ' + timeSpent + 's'], () => {});
      
      res.json({ message: 'Task completed', time_spent: timeSpent, comment });
    });
  });
});

// Get agent stats
app.get('/api/agent/stats', (req, res) => {
  db.all('SELECT * FROM agent_stats ORDER BY tasks_completed DESC', [], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

// Get activity log
app.get('/api/activity', (req, res) => {
  const limit = parseInt(req.query.limit) || 50;
  db.all('SELECT * FROM activity_log ORDER BY timestamp DESC LIMIT ?', [limit], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

// Get dashboard stats
app.get('/api/dashboard/stats', (req, res) => {
  db.get(`SELECT 
    (SELECT COUNT(*) FROM tasks) as total_tasks,
    (SELECT COUNT(*) FROM tasks WHERE status = 'todo') as todo,
    (SELECT COUNT(*) FROM tasks WHERE status = 'inprogress') as inprogress,
    (SELECT COUNT(*) FROM tasks WHERE status = 'review') as review,
    (SELECT COUNT(*) FROM tasks WHERE status = 'done') as done,
    (SELECT SUM(time_spent) FROM tasks WHERE status = 'done') as total_time
  `, [], (err, row) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(row);
  });
});
// Backlog endpoints
app.get('/api/backlog', (req, res) => {
  db.all('SELECT * FROM backlog ORDER BY priority DESC, created_at DESC', [], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

app.post('/api/backlog', express.json(), (req, res) => {
  const { title, description, area, priority } = req.body;
  db.run('INSERT INTO backlog (title, description, area, priority) VALUES (?, ?, ?, ?)',
    [title, description, area, priority || 'medium'], function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ id: this.lastID, message: 'Backlog item created' });
  });
});

// Get next task for agent
app.get('/api/agent/:name/next-task', (req, res) => {
  const agent = req.params.name;
  
  // First: get task assigned to this agent
  db.get('SELECT * FROM tasks WHERE agent = ? AND status = ? ORDER BY priority DESC, created_at ASC LIMIT 1',
    [agent, 'todo'], (err, task) => {
    
    if (task) return res.json(task);
    
    // Second: get task from backlog for this agent's area
    const areaMap = { research: 'research,ai,content', finance: 'finance,crypto,stock', frontend: 'frontend,ui,design', backend: 'backend,api,devops' };
    const areas = areaMap[agent] || 'general';
    
    db.get('SELECT * FROM backlog WHERE area IN (?) AND status = ? ORDER BY priority DESC LIMIT 1',
      [areas, 'backlog'], (err2, backlogItem) => {
      
      if (backlogItem) {
        // Move from backlog to task
        db.run('UPDATE backlog SET status = ? WHERE id = ?', ['in_progress', backlogItem.id], () => {});
        const newTask = {
          title: backlogItem.title,
          description: backlogItem.description,
          agent: agent,
          priority: backlogItem.priority,
          status: 'todo',
          backlog_id: backlogItem.id
        };
        return res.json({ task: newTask, from_backlog: true });
      }
      
      res.json({ message: 'No tasks available' });
    });
  });
});

// === AGENTS CONFIG ===

// Get all agents config
app.get('/api/agents/config', (req, res) => {
  db.all('SELECT * FROM agents_config ORDER BY id', [], (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

// Update agent config
app.put('/api/agents/config/:name', express.json(), (req, res) => {
  const { emoji, description, objectives, topics, active } = req.body;
  const name = req.params.name;
  
  db.run(`UPDATE agents_config SET 
    emoji = COALESCE(?, emoji),
    description = COALESCE(?, description),
    objectives = COALESCE(?, objectives),
    topics = COALESCE(?, topics),
    active = COALESCE(?, active),
    last_updated = datetime('now')
  WHERE name = ?`, [emoji, description, objectives, topics, active, name],
  function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ message: 'Agent config updated' });
  });
});

// Create new agent
app.post('/api/agents/config', express.json(), (req, res) => {
  const { name, emoji, description, objectives, topics } = req.body;
  
  db.run(`INSERT INTO agents_config (name, emoji, description, objectives, topics) VALUES (?, ?, ?, ?, ?)`,
    [name, emoji, description, objectives, topics],
  function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ id: this.lastID, message: 'Agent created' });
  });
});

// === TASK PROPOSALS ===

// Request more info on a task
app.post('/api/tasks/:id/request-info', express.json(), (req, res) => {
  const { question, agent } = req.body;
  db.run(`UPDATE tasks SET info_requested = 1, info_question = ?, info_asked_by = ? WHERE id = ?`,
    [question, agent, req.params.id], function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    db.run('INSERT INTO activity_log (agent, task_id, action, details) VALUES (?, ?, ?, ?)',
      [agent, req.params.id, 'info_requested', question], () => {});
    res.json({ message: 'Info requested' });
  });
});

// Propose changes to a task
app.post('/api/tasks/:id/propose', express.json(), (req, res) => {
  const { proposal_text, agent } = req.body;
  db.run(`UPDATE tasks SET proposal_text = ?, proposal_agent = ?, proposal_status = 'pending' WHERE id = ?`,
    [proposal_text, agent, req.params.id], function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    db.run('INSERT INTO activity_log (agent, task_id, action, details) VALUES (?, ?, ?, ?)',
      [agent, req.params.id, 'proposed', proposal_text.substring(0, 100)], () => {});
    res.json({ message: 'Proposal added' });
  });
});

// Accept a proposal
app.post('/api/tasks/:id/accept-proposal', (req, res) => {
  db.get('SELECT proposal_text FROM tasks WHERE id = ?', [req.params.id], (err, row) => {
    if (!row || !row.proposal_text) return res.status(400).json({ error: 'No proposal' });
    
    db.run(`UPDATE tasks SET 
      description = proposal_text,
      proposal_text = NULL,
      proposal_agent = NULL,
      proposal_status = NULL
    WHERE id = ?`, [req.params.id], function(err) {
      res.json({ message: 'Proposal accepted' });
    });
  });
});

// Reject a proposal
app.post('/api/tasks/:id/reject-proposal', (req, res) => {
  db.run(`UPDATE tasks SET proposal_text = NULL, proposal_agent = NULL, proposal_status = NULL WHERE id = ?`,
    [req.params.id], function(err) {
    res.json({ message: 'Proposal rejected' });
  });
});

// Answer info request
app.post('/api/tasks/:id/answer-info', express.json(), (req, res) => {
  const { answer } = req.body;
  db.run(`UPDATE tasks SET info_requested = 0, info_answer = ? WHERE id = ?`,
    [answer, req.params.id], function(err) {
    res.json({ message: 'Answer recorded' });
  });
});

// Add result/comment to task
app.post('/api/tasks/:id/result', express.json(), (req, res) => {
  const { result_text, agent } = req.body;
  db.run('UPDATE tasks SET result_text = ?, completed_notes = ? WHERE id = ?',
    [result_text, agent, req.params.id], function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ message: 'Result added' });
  });
});

// === SYSTEM LOGS ===

app.get('/api/logs', (req, res) => {
  const limit = parseInt(req.query.limit) || 100;
  const service = req.query.service;
  const level = req.query.level;
  
  let sql = 'SELECT * FROM system_logs WHERE 1=1';
  const params = [];
  
  if (service) { sql += ' AND service = ?'; params.push(service); }
  if (level) { sql += ' AND level = ?'; params.push(level); }
  
  sql += ' ORDER BY timestamp DESC LIMIT ?';
  params.push(limit);
  
  db.all(sql, params, (err, rows) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(rows);
  });
});

app.post('/api/logs', express.json(), (req, res) => {
  const { service, level, message, details } = req.body;
  db.run('INSERT INTO system_logs (service, level, message, details) VALUES (?, ?, ?, ?)',
    [service, level || 'info', message, details], function(err) {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json({ id: this.lastID });
  });
});

// Get single task
app.get('/api/tasks/:id', (req, res) => {
  db.get('SELECT * FROM tasks WHERE id = ?', [req.params.id], (err, row) => {
    if (err) { console.log("Error:", err.message); return res.status(500).json({ error: err.message }); }
    res.json(row);
  });
});

// Research Data API
app.get('/api/research-data', async (req, res) => {
  const limit = parseInt(req.query.limit) || 50;
  
  try {
    const result = await pgPool.query(`
      SELECT i.id, i.tema as title, i.resumen as description, i.fecha as created_at, i.estado as status
      FROM investigaciones i
      ORDER BY i.fecha DESC
      LIMIT $1
    `, [limit]);
    res.json(result.rows);
  } catch(e) {
    console.log("Research data error:", e.message);
    res.status(500).json({ error: e.message });
  }
});

app.listen(3001, () => console.log('🚀 AI Media API running on http://0.0.0.0:3001'));

// =====================
// INVESTIGACIONES API
// =====================

// Get all investigaciones
app.get('/api/investigaciones', async (req, res) => {
  try {
    const result = await pgPool.query(`
      SELECT i.*, 
        (SELECT COUNT(*) FROM insights WHERE investigacion_id = i.id) as insights_count,
        (SELECT COUNT(*) FROM investigacion_fuentes WHERE investigacion_id = i.id) as fuentes_count
      FROM investigaciones i 
      ORDER BY i.fecha DESC
    `);
    res.json(result.rows);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Get investigacion by ID
app.get('/api/investigaciones/:id', async (req, res) => {
  try {
    const result = await pgPool.query('SELECT * FROM investigaciones WHERE id = $1', [req.params.id]);
    if (result.rows.length === 0) return res.status(404).json({ error: 'Not found' });
    res.json(result.rows[0]);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Get insights for investigacion
app.get('/api/investigaciones/:id/insights', async (req, res) => {
  try {
    const result = await pgPool.query('SELECT * FROM insights WHERE investigacion_id = $1 ORDER BY impacto DESC', [req.params.id]);
    res.json(result.rows);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Get fuentes for investigacion
app.get('/api/investigaciones/:id/fuentes', async (req, res) => {
  try {
    const result = await pgPool.query(`
      SELECT f.* FROM fuentes f
      JOIN investigacion_fuentes if ON f.id = if.fuente_id
      WHERE if.investigacion_id = $1
    `, [req.params.id]);
    res.json(result.rows);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Create investigacion
app.post('/api/investigaciones', express.json(), async (req, res) => {
  try {
    const { tema, dominio, hipotesis, resumen, conclusion, score_calidad } = req.body;
    const result = await pgPool.query(`
      INSERT INTO investigaciones (tema, dominio, hipotesis, resumen, conclusion, score_calidad, estado)
      VALUES ($1, $2, $3, $4, $5, $6, 'completada')
      RETURNING id
    `, [tema, dominio, hipotesis, resumen, conclusion, score_calidad || 0.5]);
    res.json({ id: result.rows[0].id });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Add fuente to investigacion
app.post('/api/investigaciones/:id/fuentes', express.json(), async (req, res) => {
  try {
    const { url, titulo, dominio, autoridad_score, fecha_publicacion } = req.body;
    const invId = req.params.id;
    
    // Insert fuente
    const fResult = await pgPool.query(`
      INSERT INTO fuentes (url, titulo, dominio, autoridad_score, fecha_publicacion, tipo)
      VALUES ($1, $2, $3, $4, $5, 'article')
      RETURNING id
    `, [url, titulo || dominio, dominio, autoridad_score, fecha_publicacion]);
    
    // Link to investigacion
    await pgPool.query(`
      INSERT INTO investigacion_fuentes (investigacion_id, fuente_id, relevancia)
      VALUES ($1, $2, $3)
    `, [invId, fResult.rows[0].id, 1.0]);
    
    res.json({ id: fResult.rows[0].id });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// TikTok Creators API
app.get('/api/creators', async (req, res) => {
  try {
    const result = await pgPool.query('SELECT * FROM tiktok_creators ORDER BY followers DESC');
    res.json(result.rows);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

app.put('/api/creators/:username/toggle', async (req, res) => {
  try {
    const { activo } = req.body;
    await pgPool.query('UPDATE tiktok_creators SET activo = $1 WHERE username = $2', [activo, req.params.username]);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Save research instructions
app.put('/api/instructions', express.text({ type: 'text/markdown', limit: '1mb' }), async (req, res) => {
  try {
    const fs = require('fs');
    const path = '/root/.openclaw/workspace/agents/proposer/RESEARCH_INSTRUCTIONS.md';
    fs.writeFileSync(path, req.body);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Get research instructions
app.get('/api/instructions', async (req, res) => {
  try {
    const fs = require('fs');
    const path = '/root/.openclaw/workspace/agents/proposer/RESEARCH_INSTRUCTIONS.md';
    const content = fs.readFileSync(path, 'utf8');
    res.send(content);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Update creator details
app.put('/api/creators/:username', express.json(), async (req, res) => {
  try {
    const { username } = req.params;
    const { descripcion, foto_url, evaluacion, categoria, temas } = req.body;
    
    let updates = [];
    let params = [];
    let paramCount = 1;
    
    if (descripcion !== undefined) {
      updates.push(`descripcion = $${paramCount++}`);
      params.push(descripcion);
    }
    if (foto_url !== undefined) {
      updates.push(`foto_url = $${paramCount++}`);
      params.push(foto_url);
    }
    if (evaluacion !== undefined) {
      updates.push(`evaluacion = $${paramCount++}`);
      params.push(evaluacion);
    }
    if (categoria !== undefined) {
      updates.push(`categoria = $${paramCount++}`);
      params.push(categoria);
    }
    if (temas !== undefined) {
      updates.push(`temas = $${paramCount++}`);
      params.push(temas);
    }
    
    if (updates.length === 0) {
      return res.status(400).json({ error: 'No fields to update' });
    }
    
    updates.push(`ultimo_check = NOW()`);
    
    params.push(username);
    
    await pgPool.query(
      `UPDATE tiktok_creators SET ${updates.join(', ')} WHERE username = $${paramCount}`,
      params
    );
    
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// YouTube Creators API
app.get('/api/creators/youtube', async (req, res) => {
  try {
    const result = await pgPool.query('SELECT * FROM youtube_creators ORDER BY subscribers DESC');
    res.json(result.rows);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

app.get('/api/creators/youtube/:username', async (req, res) => {
  try {
    const result = await pgPool.query('SELECT * FROM youtube_creators WHERE username = $1', [req.params.username]);
    if (result.rows.length === 0) return res.status(404).json({ error: 'Not found' });
    res.json(result.rows[0]);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

app.put('/api/creators/youtube/:username', express.json(), async (req, res) => {
  try {
    const { username } = req.params;
    const { channel_name, subscribers, categoria, evaluacion, temas, mejor_video_views, mejor_video_titulo, foto_url, descripcion, activo } = req.body;
    
    let updates = [];
    let params = [];
    let paramCount = 1;
    
    const fields = { channel_name, subscribers, categoria, evaluacion, temas, mejor_video_views, mejor_video_titulo, foto_url, descripcion, activo };
    
    for (const [key, value] of Object.entries(fields)) {
      if (value !== undefined) {
        updates.push(`${key} = $${paramCount++}`);
        params.push(value);
      }
    }
    
    if (updates.length === 0) {
      return res.status(400).json({ error: 'No fields to update' });
    }
    
    updates.push(`ultimo_check = NOW()`);
    params.push(username);
    
    await pgPool.query(`UPDATE youtube_creators SET ${updates.join(', ')} WHERE username = $${paramCount}`, params);
    
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Get all tracking config
app.get('/api/tracking', async (req, res) => {
  try {
    const tiktok = await pgPool.query(`
      SELECT tc.*, tc.id as config_id, tc.activo as tracking_activo,
             t.username, t.display_name, t.foto_url, t.categoria, t.followers
      FROM tracking_config tc
      JOIN tiktok_creators t ON tc.creator_id = t.id
      WHERE tc.plataforma = 'tiktok'
    `);
    
    const youtube = await pgPool.query(`
      SELECT tc.*, tc.id as config_id, tc.activo as tracking_activo,
             y.username, y.channel_name as display_name, y.foto_url, y.categoria, y.followers as followers
      FROM tracking_config tc
      JOIN youtube_creators y ON tc.creator_id = y.id
      WHERE tc.plataforma = 'youtube'
    `);
    
    res.json({ tiktok: tiktok.rows, youtube: youtube.rows });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Add creator to tracking
app.post('/api/tracking', express.json(), async (req, res) => {
  try {
    const { creator_id, plataforma } = req.body;
    await pgPool.query(
      `INSERT INTO tracking_config (creator_id, plataforma, activo) VALUES ($1, $2, true) ON CONFLICT DO NOTHING`,
      [creator_id, plataforma]
    );
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Toggle tracking
app.put('/api/tracking/:id', express.json(), async (req, res) => {
  try {
    const { activo } = req.body;
    await pgPool.query('UPDATE tracking_config SET activo = $1, ultimo_track = NOW() WHERE id = $2', [activo, req.params.id]);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Remove from tracking
app.delete('/api/tracking/:id', async (req, res) => {
  try {
    await pgPool.query('DELETE FROM tracking_config WHERE id = $1', [req.params.id]);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Save content
app.post('/api/content', express.json(), async (req, res) => {
  try {
    const { creator_username, plataforma, titulo, views, likes, video_url, fecha_publicacion, transcripcion } = req.body;
    
    // Get creator ID
    let creatorId;
    let table;
    
    if (plataforma === 'youtube') {
      const result = await pgPool.query('SELECT id FROM youtube_creators WHERE username = $1', [creator_username]);
      if (result.rows.length === 0) return res.status(404).json({ error: 'Creator not found' });
      creatorId = result.rows[0].id;
      table = 'content_tracking_yt';
    } else {
      const result = await pgPool.query('SELECT id FROM tiktok_creators WHERE username = $1', [creator_username]);
      if (result.rows.length === 0) return res.status(404).json({ error: 'Creator not found' });
      creatorId = result.rows[0].id;
      table = 'content_tracking';
    }
    
    await pgPool.query(`
      INSERT INTO ${table} (creator_id, plataforma, titulo, views, likes, video_url, fecha_publicacion, transcripcion, fecha_extraccion)
      VALUES ($1, $2, $3, $4, $5, $6, $7, $8, NOW())
    `, [creatorId, plataforma, titulo, views || 0, likes || 0, video_url, fecha_publicacion, transcripcion || '']);
    
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});


// Get extracted content
app.get('/api/content', async (req, res) => {
  try {
    const tiktok = await pgPool.query(`
      SELECT ct.*, t.username as creator_name
      FROM content_tracking ct
      LEFT JOIN tiktok_creators t ON ct.creator_id = t.id
      ORDER BY ct.fecha_extraccion DESC
    `);
    
    const youtube = await pgPool.query(`
      SELECT ct.*, y.username as creator_name
      FROM content_tracking_yt ct
      LEFT JOIN youtube_creators y ON ct.creator_id = y.id
      ORDER BY ct.fecha_extraccion DESC
    `);
    
    res.json({ tiktok: tiktok.rows, youtube: youtube.rows });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Get content simple
app.get('/api/content-simple', async (req, res) => {
  try {
    const tiktok = await pgPool.query(`
      SELECT ct.id, ct.titulo, ct.calificacion, ct.transcripcion_status, ct.views, ct.likes, ct.fecha_publicacion, ct.fecha_extraccion, ct.transcripcion, ct.video_url,
             t.username, t.foto_url, t.categoria
      FROM content_tracking ct
      JOIN tiktok_creators t ON ct.creator_id = t.id
      ORDER BY ct.fecha_extraccion DESC NULLS LAST
    `);
    
    const youtube = await pgPool.query(`
      SELECT ct.id, ct.titulo, ct.calificacion, ct.transcripcion_status, ct.views, ct.likes, ct.fecha_publicacion, ct.fecha_extraccion, ct.transcripcion, ct.video_url,
             y.username, y.channel_name, y.foto_url, y.categoria
      FROM content_tracking_yt ct
      JOIN youtube_creators y ON ct.creator_id = y.id
      ORDER BY ct.fecha_extraccion DESC NULLS LAST
    `);
    
    res.json({ tiktok: tiktok.rows, youtube: youtube.rows });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Transcribe a video
app.post('/api/content/:id/transcribe', express.json(), async (req, res) => {
  try {
    const { id } = req.params;
    const { video_url, plataforma } = req.body;
    
    let transcripcion = '';
    
    if (video_url.includes('youtube.com') || video_url.includes('youtu.be')) {
      // Run transcription script
      try {
        require('child_process').execSync(
          'bash /root/.openclaw/workspace/scripts/transcribe_youtube.sh "' + video_url + '"',
          { timeout: 60 }
        );
      } catch(e) {
        console.log('Transcription error:', e.message);
      }
    } else if (video_url.includes('tiktok.com')) {
      // TikTok - need to download and transcribe with whisper
      // For now, mark as needing manual transcription
      transcripcion = '[TikTok - requiere transcripción manual con Whisper]';
    }
    
    // Update in database
    const table = plataforma === 'youtube' ? 'content_tracking_yt' : 'content_tracking';
    await pgPool.query(`UPDATE ${table} SET transcripcion = $1, transcripcion_status = $2 WHERE id = $3`, [transcripcion, 'completed', id]);
    
    res.json({ success: true, transcripcion: transcripcion?.substring(0, 100) });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Delete content
app.delete('/api/content/:id', async (req, res) => {
  try {
    const { id } = req.params;
    const { plataforma } = req.query;
    
    const table = plataforma === 'youtube' ? 'content_tracking_yt' : 'content_tracking';
    await pgPool.query(`DELETE FROM ${table} WHERE id = $1`, [id]);
    
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Transcribe with Whisper (for TikTok)
app.post('/api/content/:id/transcribe-whisper', express.json(), async (req, res) => {
  try {
    const { id } = req.params;
    const { video_url, plataforma } = req.body;
    
    if (!video_url) {
      return res.status(400).json({ error: 'No video_url provided' });
    }
    
    const videoId = video_url.match(/video\/(\d+)/)?.[1] || video_url.match(/v=([^&]+)/)?.[1] || id.substring(0,8);
    const dbTable = plataforma === 'youtube' ? 'content_tracking_yt' : 'content_tracking';
    
    await pgPool.query('UPDATE ' + dbTable + " SET transcripcion_status = 'transcribing' WHERE id = $1", [id]);
    
    require('child_process').spawn('bash', [
      '/root/.openclaw/workspace/scripts/run_transcribe.sh',
      video_url,
      videoId
    ], { detached: true, stdio: 'ignore' }).unref();
    
    res.json({ success: true, message: 'Transcription started in background' });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});


// Update content rating
app.put('/api/content/:id/rating', express.json(), async (req, res) => {
  try {
    const { id } = req.params;
    const { calificacion, plataforma } = req.body;
    
    const table = plataforma === 'youtube' ? 'content_tracking_yt' : 'content_tracking';
    await pgPool.query(`UPDATE ${table} SET calificacion = $1 WHERE id = $2`, [calificacion, id]);
    
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Extract content from tracking creators
// Run extraction via shell script
app.post('/api/tracking/extract', async (req, res) => {
  try {
    const { plataforma, limite } = req.body;
    const limit = limite || 5;
    
    require('child_process').exec(
      'nohup bash /root/.openclaw/workspace/scripts/extract-simple.sh ' + plataforma + ' ' + limit + ' > /tmp/extract_api.log 2>&1 &'
    );
    
    res.json({ success: true, message: 'Extracción iniciada en background' });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});


// Update creator
app.put('/api/creators/youtube/:id', express.json(), async (req, res) => {
  try {
    const { id } = req.params;
    const { activo } = req.body;
    
    await pgPool.query(`UPDATE youtube_creators SET activo = $1 WHERE id = $2`, [activo, id]);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

app.put('/api/creators/:id', express.json(), async (req, res) => {
  try {
    const { id } = req.params;
    const { activo } = req.body;
    
    await pgPool.query(`UPDATE tiktok_creators SET activo = $1 WHERE id = $2`, [activo, id]);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Get tracking list
app.get('/api/tracking/list', async (req, res) => {
  try {
    const result = await pgPool.query('SELECT * FROM tracking_config WHERE activo = true');
    res.json(result.rows);
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Add to tracking
app.post('/api/tracking/add', express.json(), async (req, res) => {
  try {
    const { creator_id, plataforma } = req.body;
    await pgPool.query(`
      INSERT INTO tracking_config (creator_id, plataforma, activo)
      VALUES ($1, $2, true)
      ON CONFLICT DO NOTHING
    `, [creator_id, plataforma]);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Remove from tracking
app.post('/api/tracking/remove', express.json(), async (req, res) => {
  try {
    const { creator_id, plataforma } = req.body;
    await pgPool.query(`
      DELETE FROM tracking_config WHERE creator_id = $1 AND plataforma = $2
    `, [creator_id, plataforma]);
    res.json({ success: true });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Run extraction via shell script
app.post('/api/tracking/extract', async (req, res) => {
  try {
    const { plataforma, limite } = req.body;
    const limit = limite || 5;
    
    // Run extraction in background
    require('child_process').exec(
      'nohup bash /root/.openclaw/workspace/scripts/extract-simple.sh ' + plataforma + ' ' + limit + ' > /tmp/extract_api.log 2>&1 &'
    );
    
    res.json({ success: true, message: 'Extracción iniciada en background' });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Migration: add comments column
app.get('/api/migrate/add-comments', (req, res) => {
  db.run("ALTER TABLE tasks ADD COLUMN comments TEXT DEFAULT ''", (err) => {
    if (err && !err.message.includes('duplicate')) {
      return res.status(500).json({ error: err.message });
    }
    res.json({ success: true, message: 'Column comments added' });
  });
});

// System stats API
const os = require('os');

app.get('/api/system-stats', (req, res) => {
  const cpuPercent = os.loadavg()[0] * 100 / os.cpus().length;
  
  // Get disk info (simplified for Linux)
  const { execSync } = require('child_process');
  let diskUsed = 0, diskTotal = 0;
  try {
    const df = execSync("df -B1 / | tail -1", { encoding: 'utf8' });
    const parts = df.trim().split(/\s+/);
    diskTotal = parseInt(parts[1]) || 100000000000;
    diskUsed = parseInt(parts[2]) || 0;
  } catch(e) {}
  
  // Get temperature if available
  let temp = '--';
  try {
    const tempOut = execSync("cat /sys/class/thermal/thermal_zone0/temp 2>/dev/null || echo ''", { encoding: 'utf8' });
    if (tempOut) temp = (parseInt(tempOut) / 1000).toFixed(0);
  } catch(e) {}
  
  // Get process count
  let processes = '--';
  try {
    processes = execSync("ps aux | wc -l", { encoding: 'utf8' }).trim();
  } catch(e) {}
  
  res.json({
    cpu: {
      percent: cpuPercent,
      cores: os.cpus().length,
      model: os.cpus()[0]?.model || 'Unknown'
    },
    memory: {
      total: os.totalmem(),
      used: os.totalmem() - os.freemem(),
      free: os.freemem()
    },
    disk: {
      total: diskTotal,
      used: diskUsed,
      free: diskTotal - diskUsed
    },
    uptime: os.uptime(),
    loadAvg: os.loadavg(),
    processes: processes,
    temp: temp
  });
});

// Update YouTube creator info using YouTube API
app.post('/api/creators/youtube/:id/update', async (req, res) => {
  const { id } = req.params;
  const YOUTUBE_API_KEY = 'AIzaSyAO5VLoXf9d5DYo-30MKH2uYCs7Pofq1_4';
  
  try {
    const creator = await pgPool.query('SELECT * FROM youtube_creators WHERE id = $1', [id]);
    if (creator.rows.length === 0) {
      return res.status(404).json({ error: 'Creator not found' });
    }
    
    const c = creator.rows[0];
    const username = c.username;
    
    // First, get channel ID from username
    const searchUrl = `https://www.googleapis.com/youtube/v3/search?part=snippet&maxResults=1&q=${encodeURIComponent(username)}&type=channel&key=${YOUTUBE_API_KEY}`;
    const searchRes = await fetch(searchUrl);
    const searchData = await searchRes.json();
    
    if (!searchData.items || searchData.items.length === 0) {
      return res.status(404).json({ error: 'Channel not found' });
    }
    
    const channelId = searchData.items[0].snippet.channelId;
    const channelName = searchData.items[0].snippet.title;
    const channelDesc = searchData.items[0].snippet.description;
    const thumbnail = searchData.items[0].snippet.thumbnails?.default?.url;
    
    // Get channel stats
    const statsUrl = `https://www.googleapis.com/youtube/v3/channels?part=statistics&id=${channelId}&key=${YOUTUBE_API_KEY}`;
    const statsRes = await fetch(statsUrl);
    const statsData = await statsRes.json();
    
    let followers = c.followers || 0;
    if (statsData.items && statsData.items[0]) {
      followers = parseInt(statsData.items[0].statistics.subscriberCount) || 0;
    }
    
    // Update database
    await pgPool.query(
      `UPDATE youtube_creators SET 
        channel_name = COALESCE(NULLIF($1, ''), channel_name),
        descripcion = COALESCE(NULLIF($2, ''), descripcion),
        foto_url = COALESCE(NULLIF($3, ''), foto_url),
        subscribers = $4,
        ultimo_check = NOW()
       WHERE id = $5`,
      [channelName, channelDesc, thumbnail, followers, id]
    );
    
    res.json({ success: true, message: 'Updated', followers: followers, channel: channelName });
  } catch(e) {
    res.status(500).json({ error: e.message });
  }
});

// Update TikTok creator info
app.post('/api/creators/tiktok/:id/update', async (req, res) => {
  const { id } = req.params;
  try {
    const creator = await pgPool.query('SELECT * FROM tiktok_creators WHERE id = $1', [id]);
    if (creator.rows.length === 0) return res.status(404).json({ error: 'Not found' });
    const c = creator.rows[0];
    await pgPool.query('UPDATE tiktok_creators SET ultimo_check = NOW() WHERE id = $1', [id]);
    res.json({ success: true, message: 'Actualizado!', followers: c.followers || 0 });
  } catch(e) { res.status(500).json({ error: e.message }); }
});
