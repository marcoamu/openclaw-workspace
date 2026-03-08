// Backlog endpoints
app.get('/api/backlog', (req, res) => {
  db.all('SELECT * FROM backlog ORDER BY priority DESC, created_at DESC', [], (err, rows) => {
    if (err) return res.status(500).json({ error: err.message });
    res.json(rows);
  });
});

app.post('/api/backlog', express.json(), (req, res) => {
  const { title, description, area, priority } = req.body;
  db.run('INSERT INTO backlog (title, description, area, priority) VALUES (?, ?, ?, ?)',
    [title, description, area, priority || 'medium'], function(err) {
    if (err) return res.status(500).json({ error: err.message });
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
