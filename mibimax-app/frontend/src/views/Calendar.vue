<template>
  <div class="calendar">
    <h1>📅 Calendario de Eventos</h1>
    
    <div class="controls">
      <button @click="prevMonth">◀</button>
      <span class="month-title">{{ monthName }} {{ year }}</span>
      <button @click="nextMonth">▶</button>
      <button @click="today" class="today-btn">Hoy</button>
    </div>

    <div class="calendar-grid">
      <div class="day-header" v-for="day in weekDays" :key="day">{{ day }}</div>
      <div 
        v-for="(day, index) in calendarDays" 
        :key="index"
        class="day"
        :class="{ 'other-month': !day.currentMonth, 'today': day.isToday }"
        @click="openDay(day)"
      >
        <span class="day-number">{{ day.date }}</span>
        <div class="events">
          <div 
            v-for="event in day.events" 
            :key="event.id"
            class="event-dot"
            :style="{ background: event.color }"
            :title="event.title"
          ></div>
        </div>
      </div>
    </div>

    <div class="sidebar">
      <div class="section">
        <h3>🎂 Cumpleaños</h3>
        <div v-for="b in birthdays" :key="b.id" class="birthday-item">
          <span>{{ b.name }}</span>
          <span class="bdate">{{ formatBirthday(b.birth_date) }}</span>
          <button @click="deleteBirthday(b.id)">🗑️</button>
        </div>
        <div class="add-form">
          <input v-model="newBirthday.name" placeholder="Nombre">
          <input type="date" v-model="newBirthday.date">
          <button @click="addBirthday">+</button>
        </div>
      </div>

      <div class="section">
        <h3>📋 Eventos del día</h3>
        <div v-for="e in selectedDayEvents" :key="e.id" class="event-item">
          <span :style="{ color: e.color }">●</span>
          <span>{{ e.title }}</span>
          <button @click="deleteEvent(e.id)">🗑️</button>
        </div>
        <div class="add-form">
          <input v-model="newEvent.title" placeholder="Evento">
          <input type="date" v-model="newEvent.date">
          <select v-model="newEvent.type">
            <option value="general">General</option>
            <option value="birthday">Cumpleaños</option>
            <option value="task">Tarea</option>
            <option value="reminder">Recordatorio</option>
          </select>
          <button @click="addEvent">+</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'

const weekDays = ['Dom', 'Lun', 'Mar', 'Mié', 'Jue', 'Vie', 'Sáb']
const monthNames = ['Enero', 'Febrero', 'Marzo', 'Abril', 'Mayo', 'Junio', 'Julio', 'Agosto', 'Septiembre', 'Octubre', 'Noviembre', 'Diciembre']

const currentDate = new Date()
const month = ref(currentDate.getMonth())
const year = ref(currentDate.getFullYear())
const events = ref([])
const birthdays = ref([])
const selectedDay = ref(null)

const newEvent = ref({ title: '', date: '', type: 'general' })
const newBirthday = ref({ name: '', date: '' })

const monthName = computed(() => monthNames[month.value])

const calendarDays = computed(() => {
  const days = []
  const firstDay = new Date(year.value, month.value, 1)
  const lastDay = new Date(year.value, month.value + 1, 0)
  const startDate = new Date(firstDay)
  startDate.setDate(startDate.getDate() - firstDay.getDay())
  
  for (let i = 0; i < 42; i++) {
    const d = new Date(startDate)
    d.setDate(startDate.getDate() + i)
    const dateStr = d.toISOString().split('T')[0]
    days.push({
      date: d.getDate(),
      fullDate: dateStr,
      currentMonth: d.getMonth() === month.value,
      isToday: dateStr === currentDate.toISOString().split('T')[0],
      events: events.value.filter(e => e.date === dateStr)
    })
  }
  return days
})

const selectedDayEvents = computed(() => {
  if (!selectedDay.value) return []
  return events.value.filter(e => e.date === selectedDay.value)
})

const prevMonth = () => { if (month.value === 0) { month.value = 11; year.value-- } else month.value-- }
const nextMonth = () => { if (month.value === 11) { month.value = 0; year.value++ } else month.value++ }
const today = () => { month.value = currentDate.getMonth(); year.value = currentDate.getFullYear() }
const openDay = (day) => { selectedDay.value = day.fullDate }

const formatBirthday = (date) => {
  const d = new Date(date)
  return `${d.getDate()}/${d.getMonth() + 1}`
}

const loadEvents = async () => {
  const res = await fetch(`/api/calendar/events?month=${month.value + 1}&year=${year.value}`)
  events.value = await res.json()
}

const loadBirthdays = async () => {
  const res = await fetch('/api/calendar/birthdays')
  birthdays.value = await res.json()
}

const addEvent = async () => {
  if (!newEvent.value.title || !newEvent.value.date) return
  await fetch('/api/calendar/events', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title: newEvent.value.title, date: newEvent.value.date, type: newEvent.value.type })
  })
  newEvent.value = { title: '', date: '', type: 'general' }
  loadEvents()
}

const deleteEvent = async (id) => {
  await fetch(`/api/calendar/events/${id}`, { method: 'DELETE' })
  loadEvents()
}

const addBirthday = async () => {
  if (!newBirthday.value.name || !newBirthday.value.date) return
  await fetch('/api/calendar/birthdays', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name: newBirthday.value.name, birth_date: newBirthday.value.date })
  })
  newBirthday.value = { name: '', date: '' }
  loadBirthdays()
}

const deleteBirthday = async (id) => {
  await fetch(`/api/calendar/birthdays/${id}`, { method: 'DELETE' })
  loadBirthdays()
}

onMounted(() => { loadEvents(); loadBirthdays() })
</script>

<style scoped>
.calendar { display: grid; grid-template-columns: 1fr 300px; gap: 20px; padding: 20px; }
.calendar h1 { grid-column: 1 / -1; font-size: 24px; margin-bottom: 10px; }
.controls { grid-column: 1 / -1; display: flex; gap: 10px; align-items: center; margin-bottom: 20px; }
.controls button { background: #4ecdc4; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; }
.month-title { font-size: 20px; font-weight: bold; margin: 0 20px; }
.calendar-grid { display: grid; grid-template-columns: repeat(7, 1fr); gap: 2px; background: #333; }
.day-header { background: #1a1a2e; padding: 10px; text-align: center; font-weight: bold; }
.day { background: #0f0f23; min-height: 80px; padding: 5px; cursor: pointer; }
.day:hover { background: #1a1a2e; }
.day.other-month { opacity: 0.4; }
.day.today { border: 2px solid #4ecdc4; }
.day-number { font-size: 14px; }
.events { display: flex; flex-wrap: wrap; gap: 2px; margin-top: 5px; }
.event-dot { width: 8px; height: 8px; border-radius: 50%; }
.sidebar { background: #1a1a2e; padding: 20px; border-radius: 12px; }
.section { margin-bottom: 30px; }
.section h3 { margin-bottom: 15px; font-size: 16px; }
.birthday-item, .event-item { display: flex; justify-content: space-between; align-items: center; padding: 8px; background: #0f0f23; margin-bottom: 5px; border-radius: 8px; }
.bdate { color: #f39c12; }
.add-form { display: flex; gap: 5px; margin-top: 10px; }
.add-form input, .add-form select { flex: 1; padding: 8px; border-radius: 8px; border: none; background: #0f0f23; color: white; }
.add-form button { background: #4ecdc4; border: none; padding: 8px 16px; border-radius: 8px; cursor: pointer; }
</style>
