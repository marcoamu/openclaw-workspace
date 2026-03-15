<template>
  <div class="dojo">
    <div class="header">
      <h1>🎮 Agent Dojo</h1>
      <button @click="refresh">🔄</button>
    </div>
    
    <div class="status">
      <span>{{ workingCount }} ⚡</span>
      <span>{{ thinkingCount }} 💭</span>
      <span>{{ idleCount }} ☕</span>
    </div>

    <!-- Office -->
    <div class="office">
      <!-- Background elements -->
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
      
      <!-- Desk -->
      <div class="desk">
        <div class="computer">🖥️</div>
        <div class="keyboard">⌨️</div>
        <div class="mouse">🖱️</div>
        <div class="plant">🪴</div>
      </div>
      
      <!-- Coffee station -->
      <div class="coffee">
        <div class="machine">☕</div>
        <div class="cup"></div>
      </div>
      
      <!-- Agents -->
      <div 
        v-for="agent in agents" 
        :key="agent.id"
        class="agent"
        :class="agent.status"
        :style="{ left: agent.x + 'px', top: agent.y + 'px' }"
      >
        <div class="icon">{{ agent.emoji }}</div>
        <div v-if="agent.currentTask" class="bubble">{{ agent.currentTask.substring(0, 12) }}</div>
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

const agents = ref([
  { id: 1, emoji: '🔍', type: 'research', status: 'idle', currentTask: '', x: 80, y: 80, tx: 80, ty: 80 },
  { id: 2, emoji: '💰', type: 'finance', status: 'idle', currentTask: '', x: 180, y: 80, tx: 180, ty: 80 },
  { id: 3, emoji: '🎨', type: 'frontend', status: 'idle', currentTask: '', x: 80, y: 150, tx: 80, ty: 150 },
  { id: 4, emoji: '⚙️', type: 'backend', status: 'idle', currentTask: '', x: 180, y: 150, tx: 180, ty: 150 },
])

const logs = ref([])
const workingCount = computed(() => agents.value.filter(a => a.status === 'working').length)
const thinkingCount = computed(() => agents.value.filter(a => a.status === 'thinking').length)
const idleCount = computed(() => agents.value.filter(a => a.status === 'idle').length)

const fetchStatus = async () => {
  try {
    const res = await axios.get(API + '/api/kanban/tasks')
    const tasks = res.data
    const inProgress = tasks.filter(t => t.status === 'inprogress')
    const review = tasks.filter(t => t.status === 'review')
    
    agents.value.forEach(agent => {
      const myTasks = inProgress.filter(t => t.agent === agent.type || t.title?.toLowerCase().includes(agent.type))
      const reviewTasks = review.filter(t => t.agent === agent.type)
      
      if (myTasks.length > 0) {
        agent.status = 'working'
        agent.currentTask = myTasks[0].title
        agent.tx = 50 + Math.random() * 200
        agent.ty = 40 + Math.random() * 180
      } else if (reviewTasks.length > 0) {
        agent.status = 'thinking'
        agent.currentTask = '💭'
      } else {
        agent.status = 'idle'
        agent.currentTask = ''
        agent.tx = 50 + Math.random() * 200
        agent.ty = 40 + Math.random() * 180
      }
    })
  } catch (e) { console.error(e) }
}

const animate = () => {
  agents.value.forEach(agent => {
    agent.x += (agent.tx - agent.x) * 0.02
    agent.y += (agent.ty - agent.y) * 0.02
  })
}

let i1, i2
onMounted(() => { fetchStatus(); i1 = setInterval(fetchStatus, 8000); i2 = setInterval(animate, 50) })
onUnmounted(() => { clearInterval(i1); clearInterval(i2) })
const refresh = fetchStatus
</script>

<style scoped>
.dojo { padding: 15px; background: #0a0a14; min-height: 100vh; }
.header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
.header h1 { font-size: 20px; background: linear-gradient(90deg, #ff6b6b, #4ecdc4); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }
.header button { background: #2d2d44; border: none; font-size: 14px; padding: 6px 10px; border-radius: 6px; cursor: pointer; }

.status { display: flex; gap: 12px; margin-bottom: 10px; padding: 6px 12px; background: #1a1a2e; border-radius: 6px; color: #777; font-size: 11px; }

.office { position: relative; height: 240px; background: #1e1e32; border-radius: 12px; overflow: hidden; border: 2px solid #333; }

.wall { position: absolute; top: 0; left: 0; right: 0; height: 65%; background: linear-gradient(180deg, #2a2a45 0%, #232338 100%); }
.floor { position: absolute; bottom: 0; left: 0; right: 0; height: 35%; background: linear-gradient(180deg, #3d3d5c 0%, #2d2d44 100%); }

/* Window */
.window { position: absolute; top: 15px; left: 15px; width: 50px; height: 40px; background: #1a1a2e; border: 2px solid #444; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 2px; padding: 3px; }
.pane { background: linear-gradient(135deg, #4a5568, #2d3748); border-radius: 2px; }

/* Shelves */
.shelf { position: absolute; background: #4a4a6a; height: 4px; width: 35px; border-radius: 2px; }
.shelf span { position: absolute; top: -18px; left: 50%; transform: translateX(-50%); font-size: 14px; }
.s1 { top: 20px; right: 20px; }
.s2 { top: 35px; right: 25px; }

/* Desk */
.desk { position: absolute; bottom: 20px; left: 50%; transform: translateX(-50%); width: 120px; height: 25px; background: linear-gradient(180deg, #6b5b95, #4a3f6e); border-radius: 3px; border-top: 3px solid #8b7bb5; }
.computer { position: absolute; top: -20px; left: 10px; font-size: 16px; }
.keyboard { position: absolute; top: -8px; left: 35px; font-size: 8px; }
.mouse { position: absolute; top: -8px; left: 55px; font-size: 8px; }
.plant { position: absolute; top: -18px; right: 10px; font-size: 14px; }

/* Coffee */
.coffee { position: absolute; bottom: 50px; right: 15px; }
.machine { font-size: 18px; }
.cup { position: absolute; top: 5px; right: -8px; width: 8px; height: 6px; background: #fff; border-radius: 0 0 3px 3px; }

/* Agents */
.agent { position: absolute; display: flex; flex-direction: column; align-items: center; transition: all 0.3s ease; }

.icon { font-size: 20px; width: 28px; height: 28px; background: #2d2d44; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 2px solid #444; font-size: 14px; }

.agent.working .icon { border-color: #4ecdc4; animation: work 0.4s infinite alternate; box-shadow: 0 0 8px #4ecdc480; }
.agent.thinking .icon { border-color: #f39c12; animation: think 0.8s infinite; }
.agent.idle .icon { border-color: #555; }

@keyframes work { from { transform: scale(1); } to { transform: scale(1.1); } }
@keyframes think { 0%, 100% { transform: rotate(-4deg); } 50% { transform: rotate(4deg); } }

.bubble { position: absolute; top: -18px; background: #fff; color: #000; padding: 2px 6px; border-radius: 6px; font-size: 8px; white-space: nowrap; }
.bubble::after { content: ''; position: absolute; bottom: -4px; left: 50%; transform: translateX(-50%); border-left: 4px solid transparent; border-right: 4px solid transparent; border-top: 4px solid #fff; }

.activity { margin-top: 10px; background: #1a1a2e; border-radius: 8px; padding: 8px; }
.log { padding: 4px; font-size: 10px; color: #666; border-bottom: 1px solid #333; }
</style>
