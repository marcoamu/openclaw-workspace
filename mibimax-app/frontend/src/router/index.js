import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Finanzas from '../views/Finanzas.vue'
import Creators from '../views/Creators.vue'
import Content from '../views/Content.vue'
import Agents from '../views/Agents.vue'
import News from '../views/News.vue'
import Market from '../views/Market.vue'
import AgentDojo from '../views/AgentDojo.vue'
import Podcast from '../views/Podcast.vue'
import Videos from '../views/Videos.vue'
import Newsletter from '../views/Newsletter.vue'
import Analytics from '../views/Analytics.vue'
import ResearchLinks from '../views/ResearchLinks.vue'
import CreatorsView from '../views/Creators.vue'
import Settings from '../views/Settings.vue'
import Calendar from '../views/Calendar.vue'
import AIIdeas from '../views/AIIdeas.vue'
import Research from '../views/Research.vue'
import About from '../views/About.vue'
import Login from '../views/Login.vue'
import Kanban from '../views/Kanban.vue'
import ResearchResults from '../views/ResearchResults.vue'
import PromptEnhancer from '../views/PromptEnhancer.vue'
import Dashboard from '../views/Dashboard.vue'
import PlanUsage from '../views/PlanUsage.vue'
import PlanSettings from '../views/PlanSettings.vue'
import ModelGuides from '../views/ModelGuides.vue'
import Artemis from '../views/Artemis.vue'
import AIArchitectGuide from '../views/AIArchitectGuide.vue'
import ClaudeTips from '../views/ClaudeTips.vue'
import ResearchHub from '../views/ResearchHub.vue'
import Prompts from '../views/Prompts.vue'
import AnalyzedContent from '../views/AnalyzedContent.vue'
import AutoReflexion from '../views/AutoReflexion.vue'
import ImportCSV from '../views/ImportCSV.vue'

const routes = [
  { path: '/', redirect: '/home' },
  { path: '/home', name: 'Home', component: Home },
  { path: '/finanzas', name: 'Finanzas', component: Finanzas },
  { path: '/creators', name: 'Creators', component: Creators },
  { path: '/content', name: 'Content', component: Content },
  { path: '/agents', name: 'Agents', component: Agents },
  { path: '/news', name: 'News', component: News },
  { path: '/market', name: 'Market', component: Market },
  { path: '/agent-dojo', name: 'AgentDojo', component: AgentDojo },
  { path: '/podcast', name: 'Podcast', component: Podcast },
  { path: '/videos', name: 'Videos', component: Videos },
  { path: '/newsletter', name: 'Newsletter', component: Newsletter },
  { path: '/analytics', name: 'Analytics', component: Analytics },
  { path: '/research-links', name: 'ResearchLinks', component: ResearchLinks },
  { path: '/settings', name: 'Settings', component: Settings },
  { path: '/calendar', name: 'Calendar', component: Calendar },
  { path: '/ai-ideas', name: 'AIIdeas', component: AIIdeas },
  { path: '/research', name: 'Research', component: Research },
  { path: '/prompts', name: 'Prompts', component: Prompts },
  { path: '/analyzed-content', name: 'AnalyzedContent', component: AnalyzedContent },
  { path: '/auto-reflexion', name: 'AutoReflexion', component: AutoReflexion },
  { path: '/about', name: 'About', component: About },
  { path: '/login', name: 'Login', component: Login },
  { path: '/kanban', name: 'Kanban', component: Kanban },
  { path: '/research-results', name: 'ResearchResults', component: ResearchResults },
  { path: '/prompt-enhancer', name: 'PromptEnhancer', component: PromptEnhancer },
  { path: '/dashboard', name: 'Dashboard', component: Dashboard },
  { path: '/plan-usage', name: 'PlanUsage', component: PlanUsage },
  { path: '/plan-settings', name: 'PlanSettings', component: PlanSettings },
  { path: '/model-guides', name: 'ModelGuides', component: ModelGuides },
  { path: '/artemis', name: 'Artemis', component: Artemis },
  { path: '/ai-architect', name: 'AIArchitectGuide', component: AIArchitectGuide },
  { path: '/claude-tips', name: 'ClaudeTips', component: ClaudeTips },
  { path: '/import-csv', name: 'ImportCSV', component: ImportCSV },
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router
