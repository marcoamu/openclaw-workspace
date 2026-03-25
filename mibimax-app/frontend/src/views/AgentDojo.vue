<template>
  <div class="dojo">
    <div class="header">
      <h1>🎮 Agent Dojo</h1>
      <button @click="refresh">🔄</button>
    </div>
    
    <!-- Agent Details -->
    <div class="agents-detail">
      <div v-for="agent in agents" :key="agent.id" class="agent-card" :class="agent.status">
        <div class="agent-icon">{{ agent.emoji }}</div>
        <div class="agent-info">
          <div class="agent-type">{{ agent.type }}</div>
          <div class="agent-task">
            <span v-if="agent.status === 'idle'">☕ En pausa</span>
            <span v-else-if="agent.status === 'thinking'">💭 {{ agent.currentTask }}</span>
            <span v-else>{{ agent.currentTask }}</span>
          </div>
        </div>
        <div class="agent-status">
          <span v-if="agent.status === 'working'">⚡</span>
          <span v-else-if="agent.status === 'thinking'">💭</span>
          <span v-else>{{ agent.idleIcon }}</span>
        </div>
      </div>
    </div>

    <div class="status">
      <span>{{ workingCount }} ⚡</span>
      <span>{{ thinkingCount }} 💭</span>
      <span>{{ idleCount }} ☕</span>
    </div>

    <!-- Office with Desks -->
    <div class="office">
      <div class="wall"></div>
      <div class="floor"></div>
      
      <!-- Window -->
      <div class="window">
        <div class="pane"></div>
        <div class="pane"></div>
        <div class="pane"></div>
        <div class="pane"></div>
      </div>
      
      <!-- Shelves -->
      <div class="shelf s1"><span>📚</span></div>
      <div class="shelf s2"><span>📦</span></div>
      
      <!-- 4 Desks -->
      <div class="desk d1"><span class="desk-icon">🔍</span></div>
      <div class="desk d2"><span class="desk-icon">💰</span></div>
      <div class="desk d3"><span class="desk-icon">🎨</span></div>
      <div class="desk d4"><span class="desk-icon">⚙️</span></div>
      
      <!-- Common desk items -->
      <div class="plant">🪴</div>
      <div class="coffee-station">
        <div class="machine">☕</div>
      </div>
      
      <!-- Agents -->
      <div 
        v-for="agent in agents" 
        :key="agent.id"
        class="agent"
        :class="agent.status"
        :style="{ left: agent.x + 'px', top: agent.y + 'px' }"
      >
        <div v-if="agent.currentTask && agent.status !== 'idle'" class="bubble">{{ agent.currentTask.substring(0, 12) }}</div>
        <div v-else-if="agent.status === 'idle'" class="bubble idle">{{ agent.idleIcon }}</div>
        <div class="icon">{{ agent.emoji }}</div>
      </div>
    </div>

    <div class="activity">
      <div v-for="log in logs" :key="log.id" class="log">
        <span>{{ log.emoji }} {{ log.msg?.substring(0, 35) }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import axios from 'axios'

const API = ''

// Desk positions for each agent
const DESKS = {
  research: { x: 40, y: 130 },
  finance: { x: 90, y: 130 },
  frontend: { x: 220, y: 130 },
  backend: { x: 270, y: 130 }
}

const agents = ref([
  { id: 1, emoji: '🔍', type: 'research', status: 'idle', currentTask: '', idleIcon: '☕', x: 150, y: 80, tx: 150, ty: 80 },
  { id: 2, emoji: '💰', type: 'finance', status: 'idle', currentTask: '', idleIcon: '☕', x: 150, y: 80, tx: 150, ty: 80 },
  { id: 3, emoji: '🎨', type: 'frontend', status: 'idle', currentTask: '', idleIcon: '☕', x: 150, y: 80, tx: 150, ty: 80 },
  { id: 4, emoji: '⚙️', type: 'backend', status: 'idle', currentTask: '', idleIcon: '☕', x: 150, y: 80, tx: 150, ty: 80 },
])

const logs = ref([])
let zzTimer = 0

const workingCount = computed(() => agents.value.filter(a => a.status === 'working').length)
const thinkingCount = computed(() => agents.value.filter(a => a.status === 'thinking').length)
const idleCount = computed(() => agents.value.filter(a => a.status === 'idle').length)

const fetchStatus = async () => {
  try {
    const res = await axios.get(API + '/api/kanban/tasks')
    const tasks = res.data
    const inProgress = tasks.filter(t => t.status === 'inprogress')
    const review = tasks.filter(t => t.status === 'review')
    
    agents.value.forEach(Agent => {
      const myTasks = inProgress.filter(t => t.agent === Agent.type || (t.title && t.title.toLowerCase().includes(Agent.type)))
      const reviewTasks = review.filter(t => t.agent === Agent.type || (t.title && t.title.toLowerCase().includes(Agent.type)))
      
      if (myTasks.length > 0) {
        Agent.status = 'working'
        Agent.currentTask = myTasks[0].title || 'Trabajando...'
        // Go to desk when working
        const desk = DESKS[Agent.type]
        Agent.tx = desk.x
        Agent.ty = desk.y
      } else if (reviewTasks.length > 0) {
        Agent.status = 'thinking'
        Agent.currentTask = 'Analizando...'
        // Stay at desk when thinking
        const desk = DESKS[Agent.type]
        Agent.tx = desk.x + (Math.random() * 20 - 10)
        Agent.ty = desk.y + (Math.random() * 10 - 5)
      } else {
        Agent.status = 'idle'
        Agent.currentTask = ''
        // Move around the office freely
        Agent.tx = 30 + Math.random() * 280
        Agent.ty = 30 + Math.random() * 120
      }
    })
  } catch (e) { 
    console.error(e) 
  }
}

const animate = () => {
  // Update idle icons
  zzTimer++
  if (zzTimer > 30) {
    zzTimer = 0
    agents.value.forEach(Agent => {
      if (Agent.status === 'idle') {
        Agent.idleIcon = Math.random() > 0.7 ? '😴' : '☕'
      }
    })
  }
  
  // Movement
  agents.value.forEach(Agent => {
    Agent.x += (Agent.tx - Agent.x) * 0.03
    Agent.y += (Agent.ty - Agent.y) * 0.03
    
    // Only add wobble when idle (free movement)
    if (Agent.status === 'idle') {
      Agent.x += (Math.random() - 0.5) * 1.5
      Agent.y += (Math.random() - 0.5) * 1.5
    }
  })
}

let i1, i2
onMounted(() => { 
  fetchStatus() 
  i1 = setInterval(fetchStatus, 5000) 
  i2 = setInterval(animate, 50) 
})
onUnmounted(() => { clearInterval(i1); clearInterval(i2) })
const refresh = fetchStatus
</script>

<style scoped>
.dojo { padding: 15px; background: #0a0a14; min-height: 100vh; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.header h1 { font-size: 20px; background: linear-gradient(90deg, #ff6b6b, #4ecdc4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.header button { background: #2d2d44; border: none; font-size: 14px; padding: 6px 10px; border-radius: 6px; cursor: pointer; }

.agents-detail { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-bottom: 10px; }
.agent-card { display: flex; align-items: center; gap: 8px; padding: 8px 12px; background: #1a1a2e; border-radius: 8px; border-left: 3px solid #555; }
.agent-card.working { border-left-color: #4ecdc4; }
.agent-card.thinking { border-left-color: #f39c12; }
.agent-card.idle { border-left-color: #555; }

.agent-icon { font-size: 18px; }
.agent-info { flex: 1; min-width: 0; }
.agent-type { font-size: 11px; font-weight: bold; color: #888; text-transform: uppercase; }
.agent-task { font-size: 10px; color: #aaa; }
.agent-status { font-size: 14px; }

.status { display: flex; gap: 12px; margin-bottom: 10px; padding: 6px 12px; background: #1a1a2e; border-radius: 6px; color: #777; font-size: 11px; }

.office { position: relative; height: 200px; background: #1e1e32; border-radius: 12px; overflow: hidden; border: 2px solid #333; }

.wall { position: absolute; top: 0; left: 0; right: 0; height: 60%; background: linear-gradient(180deg, #2a2a45 0%, #232338 100%); }
.floor { position: absolute; bottom: 0; left: 0; right: 0; height: 40%; background: linear-gradient(180deg, #3d3d5c 0%, #2d2d44 100%); }

.window { position: absolute; top: 12px; left: 12px; width: 40px; height: 32px; background: #1a1a2e; border: 2px solid #444; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 2px; padding: 2px; }
.pane { background: linear-gradient(135deg, #4a5568, #2d3748); border-radius: 2px; }

.shelf { position: absolute; background: #4a4a6a; height: 3px; width: 28px; border-radius: 2px; }
.shelf span { position: absolute; top: -14px; left: 50%; transform: translateX(-50%); font-size: 12px; }
.s1 { top: 15px; right: 15px; }
.s2 { top: 28px; right: 20px; }

/* Desks */
.desk { position: absolute; width: 35px; height: 25px; background: linear-gradient(180deg, #6b5b95, #4a3f6e); border-radius: 3px; border: 2px solid #8b7bb5; display: flex; align-items: center; justify-content: center; }
.desk-icon { font-size: 14px; opacity: 0.5; }
.d1 { left: 30px; bottom: 35px; }  /* research */
.d2 { left: 80px; bottom: 35px; }  /* finance */
.d3 { right: 80px; bottom: 35px; }  /* frontend */
.d4 { right: 30px; bottom: 35px; } /* backend */

.plant { position: absolute; bottom: 35px; left: 130px; font-size: 16px; }
.coffee-station { position: absolute; top: 55px; right: 15px; }
.machine { font-size: 14px; }

.agent { position: absolute; display: flex; flex-direction: column; align-items: center; transition: all 0.2s ease; }

.icon { font-size: 16px; width: 22px; height: 22px; background: #2d2d44; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 2px solid #444; font-size: 12px; }

.agent.working .icon { border-color: #4ecdc4; animation: work 0.4s infinite alternate; box-shadow: 0 0 6px #4ecdc480; }
.agent.thinking .icon { border-color: #f39c12; animation: think 0.8s infinite; }
.agent.idle .icon { border-color: #555; }

@keyframes work { from { transform: scale(1); } to { transform: scale(1.1); } }
@keyframes think { 0%, 100% { transform: rotate(-4deg); } 50% { transform: rotate(4deg); } }

.bubble { position: absolute; top: -14px; background: #fff; color: #000; padding: 2px 5px; border-radius: 5px; font-size: 10px; white-space: nowrap; }
.bubble::after { content: ''; position: absolute; bottom: -3px; left: 50%; transform: translateX(-50%); border-left: 3px solid transparent; border-right: 3px solid transparent; border-top: 3px solid #fff; }
.bubble.idle { background: #555; color: #fff; font-size: 12px; padding: 2px 6px; }
.bubble.idle::after { border-top-color: #555; }

.activity { margin-top: 10px; background: #1a1a2e; border-radius: 8px; padding: 8px; }
.log { padding: 4px; font-size: 10px; color: #666; border-bottom: 1px solid #333; }
</style>
