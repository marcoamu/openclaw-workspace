import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Finanzas from '../views/Finanzas.vue'
import Content from '../views/Content.vue'
import Agents from '../views/Agents.vue'
import Research from '../views/Research.vue'
import Podcast from '../views/Podcast.vue'
import Newsletter from '../views/Newsletter.vue'
import Analytics from '../views/Analytics.vue'
import ResearchLinks from '../views/ResearchLinks.vue'
import Creators from '../views/Creators.vue'
import Settings from '../views/Settings.vue'

const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/finanzas', name: 'Finanzas', component: Finanzas },
  { path: '/content', name: 'Content', component: Content },
  { path: '/agents', name: 'Agents', component: Agents },
  { path: '/research', name: 'Research', component: Research },
  { path: '/podcast', name: 'Podcast', component: Podcast },
  { path: '/newsletter', name: 'Newsletter', component: Newsletter },
  { path: '/analytics', name: 'Analytics', component: Analytics },
  { path: '/research-links', name: 'ResearchLinks', component: ResearchLinks },
  { path: '/creators', name: 'Creators', component: Creators },
  { path: '/settings', name: 'Settings', component: Settings }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
