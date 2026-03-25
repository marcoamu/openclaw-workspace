import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Finanzas from '../views/Finanzas.vue'
import Content from '../views/Content.vue'
import Agents from '../views/Agents.vue'
import Research from '../views/Research.vue'
import About from '../views/About.vue'
import Login from '../views/Login.vue'
import Kanban from '../views/Kanban.vue'
import ResearchResults from '../views/ResearchResults.vue'
import News from '../views/News.vue'
import Market from '../views/Market.vue'
import AgentDojo from '../views/AgentDojo.vue'
import Podcast from '../views/Podcast.vue'
import Videos from '../views/Videos.vue'
import Newsletter from '../views/Newsletter.vue'
import Analytics from '../views/Analytics.vue'
import ResearchLinks from '../views/ResearchLinks.vue'
import Creators from '../views/Creators.vue'
import Settings from '../views/Settings.vue'
import Calendar from '../views/Calendar.vue'
import AIIdeas from "../views/AIIdeas.vue"
import PromptEnhancer from "../views/PromptEnhancer.vue"


const routes = [
  { path: '/', name: 'Home', component: Home },
  { path: '/finanzas', name: 'Finanzas', component: Finanzas },
  { path: '/content', name: 'Content', component: Content },
  { path: '/agents', name: 'Agents', component: Agents },
  { path: '/research', name: 'Research', component: Research },
  { path: '/about', name: 'About', component: About },
  { path: '/login', name: 'Login', component: Login },
  { path: '/kanban', name: 'Kanban', component: Kanban },
  { path: '/research-results', name: 'ResearchResults', component: ResearchResults },
  { path: '/news', name: 'News', component: News },
  { path: '/market', name: 'Market', component: Market },
  { path: '/agent-dojo', name: 'AgentDojo', component: AgentDojo },
  { path: '/podcast', name: 'Podcast', component: Podcast },
  { path: '/videos', name: 'Videos', component: Videos },
  { path: '/newsletter', name: 'Newsletter', component: Newsletter },
  { path: '/analytics', name: 'Analytics', component: Analytics },
  { path: '/research-links', name: 'ResearchLinks', component: ResearchLinks },
  { path: '/creators', name: 'Creators', component: Creators },
  { path: '/settings', name: 'Settings', component: Settings },
  { path: '/calendar', name: 'Calendar', component: Calendar },
  { path: '/ideas', name: 'AIIdeas', component: AIIdeas },
  { path: '/prompts', name: 'PromptEnhancer', component: PromptEnhancer },,,
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (!token && to.path !== '/login') {
    next('/login')
  } else {
    next()
  }
})

export default router
