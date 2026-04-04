<template>
  <div class="artemis-page">
    <h1>🚀 ARTEMIS II - Mission Tracker</h1>
    
    <!-- Mission Status Banner -->
    <div class="status-banner" :class="missionPhase">
      <div class="status-content">
        <span class="status-label">{{ statusLabel }}</span>
        <span class="status-time">{{ statusTime }}</span>
      </div>
      <div class="countdown" v-if="daysRemaining > 0">
        <span class="countdown-num">{{ daysRemaining }}</span>
        <span class="countdown-label">días para regreso</span>
      </div>
    </div>

    <!-- Crew Section -->
    <div class="section">
      <h2>👨‍🚀 Tripulación</h2>
      <div class="crew-grid">
        <div class="crew-card">
          <div class="crew-photo">
            <img src="https://upload.wikimedia.org/wikipedia/commons/8/86/Reid_Wiseman%2C_NASA_astronaut.jpg" alt="Reid Wiseman" @error="imgError" />
          </div>
          <h3>Reid Wiseman</h3>
          <span class="role">Commander</span>
          <span class="country">🇺🇸 USA</span>
        </div>
        <div class="crew-card">
          <div class="crew-photo">
            <img src="https://upload.wikimedia.org/wikipedia/commons/5/5d/Victor_Glover_portrait.jpg" alt="Victor Glover" @error="imgError" />
          </div>
          <h3>Victor Glover</h3>
          <span class="role">Pilot</span>
          <span class="country">🇺🇸 USA - <strong>Primer afroamericano</strong> en órbita lunar</span>
        </div>
        <div class="crew-card">
          <div class="crew-photo">
            <img src="https://upload.wikimedia.org/wikipedia/commons/7/7e/Christina_Koch_portrait.jpg" alt="Christina Koch" @error="imgError" />
          </div>
          <h3>Christina Koch</h3>
          <span class="role">Mission Specialist</span>
          <span class="country">🇺🇸 USA - <strong>Primera mujer</strong> en órbita lunar</span>
        </div>
        <div class="crew-card">
          <div class="crew-photo">
            <img src="https://upload.wikimedia.org/wikipedia/commons/5/5e/Jeremy_Hansen_portrait.jpg" alt="Jeremy Hansen" @error="imgError" />
          </div>
          <h3>Jeremy Hansen</h3>
          <span class="role">Mission Specialist</span>
          <span class="country">🇨🇦 Canadá - <strong>Primer canadiense</strong> en órbita lunar</span>
        </div>
      </div>
    </div>

    <!-- Mission Timeline -->
    <div class="section">
      <h2>📅 Cronología de la Misión</h2>
      <div class="timeline">
        <div class="timeline-item completed">
          <div class="timeline-marker">✅</div>
          <div class="timeline-content">
            <span class="timeline-date">1 Abril 2026, 10:00 UTC</span>
            <h4>🚀 LANZAMIENTO</h4>
            <p>Despegue desde Kennedy Space Center, Cabo Cañaveral, Florida</p>
            <div class="media-links">
              <a href="https://www.youtube.com/watch?v=m3kR2KK8TEs" target="_blank">📺 Video del lanzamiento</a>
              <a href="https://apnews.com/photo-gallery/artemis-ii-launch-photos-b87b2d017672b6dd323ccf9c224c4909" target="_blank">📸 Fotos AP News</a>
            </div>
          </div>
        </div>
        
        <div class="timeline-item active">
          <div class="timeline-marker">🔄</div>
          <div class="timeline-content">
            <span class="timeline-date">1 Abril 2026</span>
            <h4>🌍 Órbita Terrestre Alta</h4>
            <p>Crew verifica sistemas de Orion y SLS</p>
          </div>
        </div>
        
        <div class="timeline-item pending">
          <div class="timeline-marker">⏳</div>
          <div class="timeline-content">
            <span class="timeline-date">2 Abril 2026</span>
            <h4>🌙 Translunar Injection</h4>
            <p>Encendido de motor para viaje a la Luna</p>
          </div>
        </div>
        
        <div class="timeline-item pending">
          <div class="timeline-marker">⏳</div>
          <div class="timeline-content">
            <span class="timeline-date">3 Abril 2026</span>
            <h4>🌑 Flyby Lunar</h4>
            <p>Máximo acercamiento a 9,500 km de superficie lunar</p>
            <p class="highlight">📸 Foto icónica "Earthrise" esperada</p>
          </div>
        </div>
        
        <div class="timeline-item pending">
          <div class="timeline-marker">⏳</div>
          <div class="timeline-content">
            <span class="timeline-date">3-11 Abril 2026</span>
            <h4>🌍 Viaje de Retourno</h4>
            <p>Regreso a Tierra</p>
          </div>
        </div>
        
        <div class="timeline-item pending">
          <div class="timeline-marker">⏳</div>
          <div class="timeline-content">
            <span class="timeline-date">~11 Abril 2026</span>
            <h4>🌊 Aterrizaje en Pacifico</h4>
            <p>Splashdown cerca de San Diego, California</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Live Updates -->
    <div class="section">
      <h2>📡 Actualizaciones en Vivo</h2>
      <div class="updates">
        <div class="update-card" v-for="update in liveUpdates" :key="update.time">
          <span class="update-time">{{ update.time }}</span>
          <p class="update-text">{{ update.text }}</p>
          <a v-if="update.link" :href="update.link" target="_blank" class="update-link">{{ update.linkText }}</a>
        </div>
      </div>
      <div class="live-sources">
        <a href="https://www.nasa.gov/live" target="_blank" class="source-badge">📡 NASA Live</a>
        <a href="https://www.youtube.com/watch?v=m3kR2KK8TEs" target="_blank" class="source-badge">📺 NASA YouTube</a>
        <a href="https://apnews.com/live/artemis-ii-launch-nasa-moon-rocket" target="_blank" class="source-badge">📰 AP News</a>
      </div>
      <h3 style="margin-top: 20px; color: #4ecdc4;">🛰️ Track Orion en Tiempo Real</h3>
      <div class="live-sources">
        <a href="https://www.nasa.gov/exploration/systems/artemis/Artemis-II-RTW.html" target="_blank" class="source-badge tracker">🛰️ NASA AROW (Oficial)</a>
        <a href="https://issinfo.net/artemis" target="_blank" class="source-badge tracker">🌍 ISS Info (2D Map)</a>
        <a href="https://artemistracker.com/" target="_blank" class="source-badge tracker">🌐 Artemis 3D Tracker</a>
      </div>
    </div>

    <!-- Photos & Videos -->
    <div class="section">
      <h2>📸 Fotos y Videos</h2>
      <div class="media-grid">
        <div class="media-card">
          <img src="https://upload.wikimedia.org/wikipedia/commons/thumb/2/29/Artemis_II_Crew_%28cropped%29.jpg/640px-Artemis_II_Crew_%28cropped%29.jpg" alt="Artemis II Crew" @error="imgError" />
          <p>Tripulación Artemis II</p>
        </div>
        <div class="media-card video">
          <div class="video-placeholder">
            <a href="https://www.youtube.com/watch?v=m3kR2KK8TEs" target="_blank">
              <span class="play-icon">▶️</span>
              <span>Lanzamiento en Vivo</span>
            </a>
          </div>
          <p>Video del lanzamiento</p>
        </div>
        <div class="media-card">
          <img src="https://www.sciencealert.com/images/2026-04/Artemis_II_Launch_01.jpg" alt="Launch" @error="imgError" />
          <p>SLS despegando</p>
        </div>
        <div class="media-card">
          <img src="https://akm-img-a-in.tosbq.com/photo/2026/04/01/1190x794_style_Artemis_II_SLM_Orion_04_ap_240104163303.jpg" alt="Orion" @error="imgError" />
          <p>Orion en el espacio</p>
        </div>
      </div>
      
      <div class="nasa-gallery">
        <a href="https://apnews.com/photo-gallery/artemis-ii-launch-photos-b87b2d017672b6dd323ccf9c224c4909" target="_blank" class="gallery-link">
          🖼️ Más fotos en AP News
        </a>
      </div>
    </div>

    <!-- Mission Stats -->
    <div class="section">
      <h2>📊 Estadísticas de la Misión</h2>
      <div class="stats-grid">
        <div class="stat-card">
          <span class="stat-num">685,000</span>
          <span class="stat-label">millas (~1.1M km)</span>
          <span class="stat-desc">Distancia total del viaje</span>
        </div>
        <div class="stat-card">
          <span class="stat-num">10</span>
          <span class="stat-label">días</span>
          <span class="stat-desc">Duración de la misión</span>
        </div>
        <div class="stat-card">
          <span class="stat-num">9,500</span>
          <span class="stat-label">km</span>
          <span class="stat-desc">Máximo acercamiento lunar</span>
        </div>
        <div class="stat-card">
          <span class="stat-num">50+</span>
          <span class="stat-label">años</span>
          <span class="stat-desc">Desde Apollo 17 (1972)</span>
        </div>
      </div>
    </div>

    <!-- Next Mission -->
    <div class="section">
      <h2>🔮 Próximas Misiones Artemis</h2>
      <div class="missions">
        <div class="mission-card future">
          <h3>Artemis III</h3>
          <p>Primer alunizaje tripulado desde 1972</p>
          <span class="mission-date">Septiembre 2027</span>
        </div>
        <div class="mission-card future">
          <h3>Artemis IV</h3>
          <p>Construcción de lunar Gateway</p>
          <span class="mission-date">2028</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'

const missionPhase = ref('in-flight')
const statusLabel = ref('🚀 EN VUELO')
const statusTime = ref('')

const daysRemaining = computed(() => {
  const splashdown = new Date('2026-04-11')
  const now = new Date()
  const diff = Math.ceil((splashdown - now) / (1000 * 60 * 60 * 24))
  return diff > 0 ? diff : 0
})

const liveUpdates = ref([
  { time: '1 Abr 19:30 UTC', text: 'Orion achieves nominal orbit. All systems functioning properly.', link: 'https://www.nasa.gov/live', linkText: 'NASA Live' },
  { time: '1 Abr 18:45 UTC', text: 'Core Stage ignition confirmed. Main engines operating at 109% thrust.', link: null },
  { time: '1 Abr 18:30 UTC', text: 'SLS/Orion stack has cleared the tower. Beginning ascent.', link: 'https://www.youtube.com/watch?v=m3kR2KK8TEs', linkText: 'Watch Launch' },
  { time: '1 Abr 10:00 UTC', text: '🎉 ARTEMIS II HA EMPRENDIDO VUELO!', link: null },
])

const imgError = (e) => {
  e.target.style.display = 'none'
}

let timer = null

onMounted(() => {
  timer = setInterval(() => {
    statusTime.value = new Date().toLocaleTimeString('es-ES', { timeZone: 'UTC', hour: '2-digit', minute: '2-digit' }) + ' UTC'
  }, 1000)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
})
</script>

<style scoped>
.artemis-page { padding: 20px; max-width: 1400px; margin: 0 auto; }
.artemis-page h1 { font-size: 32px; margin-bottom: 20px; text-align: center; }
.artemis-page h2 { font-size: 22px; margin: 25px 0 15px; color: #4ecdc4; }

.section { background: #1a1a2e; border-radius: 12px; padding: 20px; margin-bottom: 20px; }

/* Status Banner */
.status-banner { display: flex; justify-content: space-between; align-items: center; padding: 20px; border-radius: 12px; margin-bottom: 20px; }
.status-banner.in-flight { background: linear-gradient(135deg, #1a4a1a, #0f3d0f); border: 2px solid #27ae60; }
.status-banner.returning { background: linear-gradient(135deg, #1a3a5a, #0f2d4d); border: 2px solid #3498db; }
.status-label { font-size: 24px; font-weight: bold; color: #27ae60; }
.status-time { color: #888; margin-left: 15px; }
.countdown { text-align: right; }
.countdown-num { display: block; font-size: 48px; font-weight: bold; color: #fff; }
.countdown-label { color: #888; font-size: 14px; }

/* Crew Grid */
.crew-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 15px; }
.crew-card { background: #0f0f23; border-radius: 12px; padding: 15px; text-align: center; }
.crew-photo { width: 120px; height: 120px; border-radius: 50%; overflow: hidden; margin: 0 auto 10px; background: #333; }
.crew-photo img { width: 100%; height: 100%; object-fit: cover; }
.crew-card h3 { margin: 5px 0; font-size: 16px; }
.role { display: block; color: #4ecdc4; font-size: 13px; }
.country { display: block; color: #888; font-size: 11px; margin-top: 5px; }

/* Timeline */
.timeline { position: relative; padding-left: 30px; }
.timeline::before { content: ''; position: absolute; left: 10px; top: 0; bottom: 0; width: 3px; background: #333; }
.timeline-item { position: relative; padding-bottom: 20px; }
.timeline-marker { position: absolute; left: -34px; width: 24px; height: 24px; border-radius: 50%; background: #333; display: flex; align-items: center; justify-content: center; font-size: 12px; }
.timeline-item.completed .timeline-marker { background: #27ae60; }
.timeline-item.active .timeline-marker { background: #3498db; animation: pulse 2s infinite; }
.timeline-item.pending .timeline-marker { background: #555; }

@keyframes pulse { 0%, 100% { transform: scale(1); } 50% { transform: scale(1.2); } }

.timeline-date { font-size: 12px; color: #888; }
.timeline-content h4 { margin: 5px 0; color: #fff; }
.timeline-content p { margin: 5px 0; color: #ccc; font-size: 14px; }
.timeline-content .highlight { color: #4ecdc4; font-weight: bold; }
.media-links { margin-top: 10px; display: flex; gap: 15px; }
.media-links a { color: #3498db; font-size: 13px; }

/* Live Updates */
.updates { margin-bottom: 15px; }
.update-card { background: #0f0f23; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 3px solid #3498db; }
.update-time { font-size: 11px; color: #888; }
.update-text { margin: 5px 0; font-size: 14px; }
.update-link { font-size: 12px; color: #3498db; }
.live-sources { display: flex; gap: 10px; flex-wrap: wrap; }
.source-badge { background: #333; padding: 8px 15px; border-radius: 20px; color: #fff; font-size: 13px; text-decoration: none; }
.source-badge:hover { background: #4ecdc4; color: #0f0f23; }
.source-badge.tracker { background: #1a3a5a; border: 1px solid #3498db; }
.source-badge.tracker:hover { background: #2980b9; }

/* Media Grid */
.media-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr)); gap: 15px; }
.media-card { background: #0f0f23; border-radius: 8px; overflow: hidden; }
.media-card img { width: 100%; height: 150px; object-fit: cover; }
.media-card p { padding: 10px; font-size: 12px; color: #888; margin: 0; }
.media-card.video .video-placeholder { width: 100%; height: 150px; background: #333; display: flex; align-items: center; justify-content: center; }
.media-card.video a { color: #fff; text-decoration: none; display: flex; flex-direction: column; align-items: center; }
.play-icon { font-size: 40px; }
.nasa-gallery { margin-top: 15px; text-align: center; }
.gallery-link { display: inline-block; background: #4ecdc4; color: #0f0f23; padding: 12px 25px; border-radius: 25px; font-weight: bold; text-decoration: none; }

/* Stats */
.stats-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(180px, 1fr)); gap: 15px; }
.stat-card { background: #0f0f23; padding: 20px; border-radius: 12px; text-align: center; }
.stat-num { display: block; font-size: 36px; font-weight: bold; color: #4ecdc4; }
.stat-label { display: block; color: #888; font-size: 14px; margin: 5px 0; }
.stat-desc { display: block; color: #666; font-size: 11px; }

/* Missions */
.missions { display: grid; grid-template-columns: repeat(auto-fill, minmax(250px, 1fr)); gap: 15px; }
.mission-card { background: #0f0f23; padding: 20px; border-radius: 12px; border: 1px solid #333; }
.mission-card.future { border-color: #555; }
.mission-card h3 { margin: 0 0 10px; color: #fff; }
.mission-card p { margin: 0 0 10px; color: #ccc; font-size: 14px; }
.mission-date { display: inline-block; background: #333; padding: 5px 12px; border-radius: 15px; font-size: 12px; color: #888; }
</style>
