<template>
  <div class="guide-page">
    <div class="header">
      <h1>🏗️ AI Software Architecture Guide 2026</h1>
      <p class="subtitle">El Mejor Arquitecto de Software para IA</p>
      <div class="meta">Compilado: 2026-04-02</div>
    </div>

    <!-- Table of Contents -->
    <div class="toc-card">
      <h2>📑 Índice</h2>
      <div class="toc-grid">
        <a v-for="section in sections" :key="section.id" :href="'#' + section.id" class="toc-item">
          <span class="toc-icon">{{ section.icon }}</span>
          <span>{{ section.title }}</span>
        </a>
      </div>
    </div>

    <!-- Section 1: Principios -->
    <div id="principios" class="section">
      <h2>1. Principios Fundamentales</h2>
      
      <div class="concept-card">
        <h3>1.1 AI-Native Architecture</h3>
        <p class="highlight">Ya no diseñas sistemas que "usan" IA - diseñas sistemas donde la IA es el <strong>core structural constraint</strong>.</p>
        <blockquote>
          "We are no longer designing systems that merely use artificial intelligence; we are designing AI-Native systems where intelligence is the core structural constraint." — Dev.to, 2026
        </blockquote>
      </div>

      <div class="concept-card">
        <h3>1.2 Los 10 Mandamientos del Arquitecto AI</h3>
        <div class="mandamientos">
          <div class="mandamiento" v-for="(m, i) in mandamientos" :key="i">
            <span class="num">{{ i + 1 }}</span>
            <div>
              <strong>{{ m.title }}</strong>
              <p>{{ m.desc }}</p>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- Section 2: Patrones LLM -->
    <div id="patrones" class="section">
      <h2>2. Patrones de Arquitectura LLM</h2>
      
      <div class="concept-card">
        <h3>2.1 Los 7 Patrones de Producción (DZone 2026)</h3>
        <table class="patterns-table">
          <thead>
            <tr><th>Patrón</th><th>Cuándo Usar</th><th>Complejidad</th></tr>
          </thead>
          <tbody>
            <tr v-for="p in patrones" :key="p.name">
              <td><strong>{{ p.name }}</strong></td>
              <td>{{ p.use }}</td>
              <td><span class="stars">{{ p.stars }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="concept-card">
        <h3>2.2 RAG Architecture (2026 Best Practices)</h3>
        <div class="flow-diagram">
          <div class="flow-step">Query</div>
          <span class="flow-arrow">→</span>
          <div class="flow-step">Embedding</div>
          <span class="flow-arrow">→</span>
          <div class="flow-step">Vector DB</div>
          <span class="flow-arrow">→</span>
          <div class="flow-step">Retrieved Docs</div>
          <span class="flow-arrow">→</span>
          <div class="flow-step">LLM</div>
          <span class="flow-arrow">→</span>
          <div class="flow-step success">Response</div>
        </div>
        
        <h4>8 Tipos de RAG:</h4>
        <div class="rag-types">
          <div class="rag-type" v-for="r in ragTypes" :key="r.name" :class="{ advanced: r.advanced }">
            <strong>{{ r.name }}</strong>
            <p>{{ r.desc }}</p>
          </div>
        </div>
      </div>

      <div class="concept-card">
        <h3>2.3 Multi-Agent Systems - Frameworks Comparison 2026</h3>
        <table class="patterns-table">
          <thead>
            <tr><th>Framework</th><th>Mejor Para</th><th>Curva</th><th>Complejidad</th></tr>
          </thead>
          <tbody>
            <tr v-for="f in frameworks" :key="f.name">
              <td><strong>{{ f.name }}</strong></td>
              <td>{{ f.best }}</td>
              <td>{{ f.curve }}</td>
              <td><span class="stars">{{ f.stars }}</span></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Section 3: Vector DBs -->
    <div id="vectordb" class="section">
      <h2>3. Vector Databases</h2>
      
      <div class="concept-card">
        <table class="patterns-table">
          <thead>
            <tr><th>DB</th><th>Tipo</th><th>Mejor Para</th><th>Highlights</th></tr>
          </thead>
          <tbody>
            <tr v-for="db in vectorDBs" :key="db.name">
              <td><strong>{{ db.name }}</strong></td>
              <td>{{ db.type }}</td>
              <td>{{ db.best }}</td>
              <td>{{ db.highlights }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="decision-box">
        <h4>🎯 Quick Decision:</h4>
        <ul>
          <li><strong>Prototyping</strong> → Chroma (local, free)</li>
          <li><strong>Production small-medium</strong> → Qdrant (self-hosted, fast)</li>
          <li><strong>Enterprise scale</strong> → Pinecone (managed, serverless)</li>
          <li><strong>Already Postgres</strong> → pgvector (no new infra)</li>
        </ul>
      </div>
    </div>

    <!-- Section 4: LLMOps -->
    <div id="llmops" class="section">
      <h2>4. LLMOps & Observability</h2>
      
      <div class="quote-box">
        "Choosing the wrong observability platform doesn't just cost money - it costs you sleep at night."
      </div>

      <div class="concept-card">
        <h3>Top Tools Comparison 2026</h3>
        <table class="patterns-table">
          <thead>
            <tr><th>Tool</th><th>Tracing</th><th>Eval</th><th>Cost</th><th>Notas</th></tr>
          </thead>
          <tbody>
            <tr v-for="t in llmopsTools" :key="t.name">
              <td><strong>{{ t.name }}</strong></td>
              <td>{{ t.tracing ? '✅' : '❌' }}</td>
              <td>{{ t.eval ? '✅' : '❌' }}</td>
              <td>{{ t.cost }}</td>
              <td>{{ t.notes }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div class="concept-card">
        <h3>¿Qué Monitorizar?</h3>
        <div class="monitor-grid">
          <div class="monitor-item">⚡ <strong>Latency</strong> - Time to first token, total response time</div>
          <div class="monitor-item">💰 <strong>Token usage</strong> - Per user, per endpoint, cost tracking</div>
          <div class="monitor-item">❌ <strong>Error rates</strong> - Malformed responses, API failures</div>
          <div class="monitor-item">📊 <strong>Retrieval quality</strong> - Are you retrieving relevant docs?</div>
          <div class="monitor-item">🎭 <strong>Hallucination</strong> - Grading answers</div>
        </div>
      </div>
    </div>

    <!-- Section 5: Trends -->
    <div id="tendencias" class="section">
      <h2>5. AI-Native Architecture Trends 2026</h2>
      
      <div class="trend-cards">
        <div class="trend-card">
          <h3>🤖 Edge Computing + AI</h3>
          <p>La tendencia más significativa de 2026: integración completa de IA con Edge Computing.</p>
          <ul>
            <li>⚡ <strong>Real-time inference</strong> - < 100ms latency</li>
            <li>🔒 <strong>Privacy-first</strong> - Data stays local</li>
            <li>📡 <strong>Offline capability</strong> - Edge models work without internet</li>
          </ul>
        </div>
        
        <div class="trend-card">
          <h3>🖼️ Multimodality</h3>
          <p>Text + Image + Audio + Video + 3D</p>
          <p class="example">GPT-4V, Claude Vision, Gemini</p>
        </div>
        
        <div class="trend-card">
          <h3>🚀 Autonomous Agents</h3>
          <ul>
            <li>Self-planning agents</li>
            <li>Tool use / function calling</li>
            <li>Multi-agent collaboration</li>
            <li>Memory and persistence</li>
          </ul>
        </div>
      </div>
    </div>

    <!-- Section 6: Security -->
    <div id="seguridad" class="section">
      <h2>6. Security & Governance</h2>
      
      <div class="concept-card">
        <h3>6.1 AI Security Checklist</h3>
        <div class="checklist">
          <label v-for="item in securityItems" :key="item">
            <input type="checkbox" disabled checked />
            {{ item }}
          </label>
        </div>
      </div>
    </div>

    <!-- Section 7: MLOps -->
    <div id="mlops" class="section">
      <h2>7. MLOps for AI</h2>
      
      <div class="concept-card">
        <h3>Fine-tuning vs RAG vs Prompt Engineering</h3>
        <table class="patterns-table">
          <thead>
            <tr><th>Approach</th><th>When to Use</th><th>Cost</th><th>Flexibility</th></tr>
          </thead>
          <tbody>
            <tr>
              <td><strong>Prompt Engineering</strong></td>
              <td>Most cases</td>
              <td>$0 extra</td>
              <td>High</td>
            </tr>
            <tr>
              <td><strong>RAG</strong></td>
              <td>Knowledge up-to-date</td>
              <td>$embedding</td>
              <td>Very high</td>
            </tr>
            <tr>
              <td><strong>Fine-tuning</strong></td>
              <td>Specific style/format</td>
              <td>$$$$</td>
              <td>Lower</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Section 8: Decision Tree -->
    <div id="decision" class="section">
      <h2>8. Quick Reference - Decision Tree</h2>
      
      <div class="decision-tree">
        <div class="tree-node root">¿Necesitas conocimiento específico?</div>
        <div class="tree-branch">
          <div class="tree-node no">NO → Direct LLM call / Prompt Engineering</div>
          <div class="tree-node yes">YES → ¿Qué tan complejo?</div>
        </div>
        <div class="tree-branch sub">
          <div class="tree-node">Simple Q&A → Naive RAG</div>
          <div class="tree-node">Multi-step → Agentic RAG</div>
          <div class="tree-node">Multi-role → Multi-Agent System</div>
        </div>
      </div>
    </div>

    <!-- Recommended Stack -->
    <div id="stack" class="section">
      <h2>9. My Architecture Preferences (Opinionated)</h2>
      
      <div class="stack-cards">
        <div class="stack-card">
          <h3>Para La Mayoría de Proyectos</h3>
          <div class="stack-item">⚡ <strong>Frontend:</strong> React/Vue + FastAPI</div>
          <div class="stack-item">🧠 <strong>LLM:</strong> OpenRouter (multi-provider)</div>
          <div class="stack-item">🤖 <strong>Agents:</strong> LangGraph (flexibility) o CrewAI (simplicity)</div>
          <div class="stack-item">📚 <strong>RAG:</strong> Qdrant + LangChain</div>
          <div class="stack-item">🔤 <strong>Embeddings:</strong> sentence-transformers (local) o OpenAI</div>
          <div class="stack-item">📊 <strong>Observability:</strong> Langfuse (self-hosted, free)</div>
        </div>
        
        <div class="stack-card enterprise">
          <h3>Para Enterprise</h3>
          <div class="stack-item">☁️ <strong>Cloud:</strong> AWS Bedrock o Azure AI</div>
          <div class="stack-item">🤖 <strong>Agents:</strong> LangGraph + custom orchestration</div>
          <div class="stack-item">📚 <strong>RAG:</strong> Pinecone (managed)</div>
          <div class="stack-item">🔒 <strong>Security:</strong> Full compliance stack</div>
        </div>
      </div>
    </div>

    <div class="footer">
      <p>🧠 AI Software Architecture Guide 2026 | Creado para Monclair</p>
      <p>Última actualización: 2026-04-02</p>
    </div>
  </div>
</template>

<script setup>
const sections = [
  { id: 'principios', title: 'Principios Fundamentales', icon: '📜' },
  { id: 'patrones', title: 'Patrones LLM', icon: '🔄' },
  { id: 'vectordb', title: 'Vector Databases', icon: '🗄️' },
  { id: 'llmops', title: 'LLMOps & Observability', icon: '📊' },
  { id: 'tendencias', title: 'Trends 2026', icon: '🚀' },
  { id: 'seguridad', title: 'Security & Governance', icon: '🔒' },
  { id: 'mlops', title: 'MLOps', icon: '⚙️' },
  { id: 'decision', title: 'Decision Tree', icon: '🌳' },
  { id: 'stack', title: 'Recommended Stack', icon: '🏗️' },
]

const mandamientos = [
  { title: 'Data Readiness', desc: 'Sin datos limpios, no hay IA funcional' },
  { title: 'RAG-First', desc: "No asumas que el modelo lo sabe todo" },
  { title: 'Observability', desc: 'Si no lo mides, no lo mejoras' },
  { title: 'Cost Awareness', desc: 'Cada token tiene un costo' },
  { title: 'Fallbacks', desc: 'Siempre tener plan B cuando el LLM falla' },
  { title: 'Security', desc: 'Prompts injection es real' },
  { title: 'Evaluate Continuously', desc: 'No deploy and forget' },
  { title: 'Human-in-the-Loop', desc: 'Para decisiones críticas' },
  { title: 'Modular', desc: 'Componentes débilmente acoplados' },
  { title: 'Test for AI', desc: 'Tests específicos para comportamiento AI' },
]

const patrones = [
  { name: '1. Direct LLM Call', use: 'Prototipos rápidos, tareas simples', stars: '⭐' },
  { name: '2. RAG', use: 'Conocimiento específico del dominio', stars: '⭐⭐' },
  { name: '3. Agentic Workflow', use: 'Tareas multi-paso, autonomía', stars: '⭐⭐⭐' },
  { name: '4. Multi-Agent Systems', use: 'Tareas complejas divididas en roles', stars: '⭐⭐⭐⭐' },
  { name: '5. Human-in-the-Loop', use: 'Decisiones que requieren aprobación', stars: '⭐⭐' },
  { name: '6. Caching + Memory', use: 'Conversaciones largas, contexto histórico', stars: '⭐⭐' },
  { name: '7. Hybrid Deployment', use: 'On-prem + cloud para compliance', stars: '⭐⭐⭐⭐' },
]

const ragTypes = [
  { name: 'Naive RAG', desc: 'Basic retrieval → generate', advanced: false },
  { name: 'Retrieval-Weighted', desc: 'Score based on relevance', advanced: false },
  { name: 'RAG with Rephrasing', desc: 'Query expansion', advanced: false },
  { name: 'RAG with Reranking', desc: 'Post-retrieval optimization', advanced: false },
  { name: 'Multi-modal RAG', desc: 'Text + images + audio', advanced: false },
  { name: 'Agentic RAG ⭐', desc: 'Meta-agent decomposes tasks', advanced: true },
  { name: 'Graph RAG', desc: 'Knowledge graphs for relationships', advanced: true },
  { name: 'Hybrid RAG', desc: 'Vector + keyword search', advanced: true },
]

const frameworks = [
  { name: 'LangGraph', best: 'Stateful workflows', curve: 'Steep', stars: '⭐⭐⭐⭐' },
  { name: 'CrewAI', best: 'Team-based agents', curve: 'Easy', stars: '⭐⭐' },
  { name: 'AutoGen', best: 'Multi-agent conversations', curve: 'Medium', stars: '⭐⭐⭐' },
  { name: 'OpenAI Agents SDK', best: 'Fast prototyping', curve: 'Easy', stars: '⭐' },
  { name: 'Semantic Kernel', best: 'Enterprise MS ecosystem', curve: 'Medium', stars: '⭐⭐⭐' },
]

const vectorDBs = [
  { name: 'Pinecone', type: 'Managed', best: 'Enterprise, managed preferred', highlights: 'Serverless, worldwide' },
  { name: 'Qdrant', type: 'Self-host/Cloud', best: 'Performance critical', highlights: 'Fastest, self-hostable' },
  { name: 'Weaviate', type: 'Self-host/Cloud', best: 'GraphQL API lovers', highlights: 'Hybrid search built-in' },
  { name: 'Chroma', type: 'Local/Dev', best: 'Prototyping, local dev', highlights: 'Simplest setup' },
  { name: 'pgvector', type: 'PostgreSQL ext', best: 'Already using Postgres', highlights: 'No new infra' },
]

const llmopsTools = [
  { name: 'Langfuse', tracing: true, eval: true, cost: 'Free tier', notes: 'Open source, self-hostable' },
  { name: 'LangSmith', tracing: true, eval: true, cost: '$$$', notes: 'Best for LangChain' },
  { name: 'Arize Phoenix', tracing: true, eval: true, cost: 'Free', notes: 'Open source' },
  { name: 'Weave (W&B)', tracing: true, eval: true, cost: '$$', notes: 'Weights & Biases' },
  { name: 'Maxim AI', tracing: true, eval: true, cost: '$$', notes: 'Newer player' },
]

const securityItems = [
  'Prompt injection prevention',
  'Input validation and sanitization',
  'Rate limiting',
  'Output filtering',
  'Data privacy (GDPR, etc.)',
  'Audit logging',
]
</script>

<style scoped>
.guide-page {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
  background: #0f0f23;
  min-height: 100vh;
}

.header {
  text-align: center;
  padding: 40px 20px;
  background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
  border-radius: 16px;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 36px;
  color: #4ecdc4;
  margin-bottom: 10px;
}

.subtitle {
  font-size: 18px;
  color: #888;
  margin-bottom: 15px;
}

.meta {
  color: #666;
  font-size: 12px;
}

.toc-card {
  background: #1a1a2e;
  padding: 25px;
  border-radius: 12px;
  margin-bottom: 30px;
}

.toc-card h2 {
  color: #4ecdc4;
  margin-bottom: 20px;
}

.toc-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 10px;
}

.toc-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 12px 15px;
  background: #0f0f23;
  border-radius: 8px;
  color: #fff;
  text-decoration: none;
  transition: all 0.2s;
}

.toc-item:hover {
  background: #4ecdc4;
  color: #0f0f23;
}

.toc-icon {
  font-size: 20px;
}

.section {
  background: #1a1a2e;
  padding: 30px;
  border-radius: 12px;
  margin-bottom: 30px;
}

.section h2 {
  color: #4ecdc4;
  font-size: 28px;
  margin-bottom: 25px;
  border-bottom: 2px solid #333;
  padding-bottom: 15px;
}

.concept-card {
  background: #0f0f23;
  padding: 25px;
  border-radius: 12px;
  margin-bottom: 20px;
}

.concept-card h3 {
  color: #fff;
  margin-bottom: 15px;
}

.highlight {
  color: #4ecdc4;
  font-size: 16px;
}

blockquote {
  border-left: 4px solid #4ecdc4;
  padding-left: 15px;
  color: #888;
  font-style: italic;
  margin: 15px 0;
}

.mandamientos {
  display: grid;
  gap: 15px;
}

.mandamiento {
  display: flex;
  gap: 15px;
  align-items: flex-start;
}

.mandamiento .num {
  width: 32px;
  height: 32px;
  background: #4ecdc4;
  color: #0f0f23;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
}

.mandamiento p {
  margin: 5px 0 0;
  color: #888;
  font-size: 14px;
}

.patterns-table {
  width: 100%;
  border-collapse: collapse;
  margin-top: 15px;
}

.patterns-table th,
.patterns-table td {
  padding: 12px;
  text-align: left;
  border-bottom: 1px solid #333;
}

.patterns-table th {
  color: #4ecdc4;
  font-size: 12px;
  text-transform: uppercase;
}

.stars {
  color: #f39c12;
}

.flow-diagram {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  padding: 20px;
  background: #1a1a2e;
  border-radius: 8px;
  margin: 15px 0;
}

.flow-step {
  padding: 10px 15px;
  background: #333;
  border-radius: 6px;
  font-size: 13px;
}

.flow-step.success {
  background: #27ae60;
  color: #fff;
}

.flow-arrow {
  color: #4ecdc4;
  font-size: 20px;
}

.rag-types {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 15px;
  margin-top: 15px;
}

.rag-type {
  background: #1a1a2e;
  padding: 15px;
  border-radius: 8px;
  font-size: 14px;
}

.rag-type.advanced {
  border-left: 3px solid #4ecdc4;
}

.rag-type p {
  margin: 5px 0 0;
  color: #888;
  font-size: 12px;
}

.decision-box {
  background: #16213e;
  padding: 20px;
  border-radius: 8px;
  border-left: 4px solid #4ecdc4;
}

.decision-box h4 {
  color: #4ecdc4;
  margin-bottom: 15px;
}

.decision-box ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.decision-box li {
  padding: 8px 0;
  color: #ccc;
}

.quote-box {
  background: linear-gradient(135deg, #1a3a5a 0%, #0f2d4d 100%);
  padding: 25px;
  border-radius: 12px;
  text-align: center;
  font-size: 18px;
  color: #fff;
  font-style: italic;
  margin-bottom: 20px;
}

.monitor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 15px;
}

.monitor-item {
  background: #1a1a2e;
  padding: 15px;
  border-radius: 8px;
  font-size: 14px;
}

.trend-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 20px;
}

.trend-card {
  background: #0f0f23;
  padding: 25px;
  border-radius: 12px;
}

.trend-card h3 {
  color: #4ecdc4;
  margin-bottom: 15px;
}

.trend-card ul {
  list-style: none;
  padding: 0;
  margin: 10px 0 0;
}

.trend-card li {
  padding: 8px 0;
  color: #ccc;
  font-size: 14px;
}

.example {
  color: #888;
  font-style: italic;
}

.checklist {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
  gap: 12px;
}

.checklist label {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px;
  background: #1a1a2e;
  border-radius: 6px;
  font-size: 14px;
}

.checklist input {
  width: 18px;
  height: 18px;
}

.decision-tree {
  background: #0f0f23;
  padding: 25px;
  border-radius: 12px;
}

.tree-node {
  padding: 15px 20px;
  background: #1a1a2e;
  border-radius: 8px;
  margin-bottom: 10px;
}

.tree-node.root {
  background: #4ecdc4;
  color: #0f0f23;
  font-weight: bold;
  text-align: center;
}

.tree-node.yes {
  background: #27ae60;
  color: #fff;
}

.tree-node.no {
  background: #e74c3c;
  color: #fff;
}

.tree-branch {
  padding-left: 30px;
  border-left: 3px solid #4ecdc4;
}

.tree-branch.sub {
  padding-left: 60px;
  margin-top: 10px;
}

.stack-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
}

.stack-card {
  background: #0f0f23;
  padding: 25px;
  border-radius: 12px;
}

.stack-card.enterprise {
  border: 2px solid #f39c12;
}

.stack-card h3 {
  color: #4ecdc4;
  margin-bottom: 20px;
}

.stack-item {
  padding: 12px 0;
  border-bottom: 1px solid #333;
  font-size: 14px;
}

.footer {
  text-align: center;
  padding: 30px;
  color: #666;
  font-size: 14px;
}
</style>
