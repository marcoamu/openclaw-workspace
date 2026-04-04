<template>
  <div class="tips-page">
    <div class="header">
      <h1>💡 Claude AI Tips & Tricks</h1>
      <p class="subtitle">35+ técnicas avanzadas para usar Claude como un profesional</p>
      <div class="meta">Fuente: sureprompts.com | Actualizado: 2026-04-02</div>
    </div>

    <!-- Quick Navigation -->
    <div class="nav-card">
      <div class="nav-grid">
        <a v-for="cat in categories" :key="cat.id" :href="'#' + cat.id" class="nav-item">
          <span class="nav-icon">{{ cat.icon }}</span>
          <span>{{ cat.name }}</span>
        </a>
      </div>
    </div>

    <!-- Why Claude is Different -->
    <div class="intro-card">
      <h2>🤖 Por qué Claude es Diferente</h2>
      <div class="diff-grid">
        <div class="diff-item">
          <h3>Instruction Following</h3>
          <p>Claude es excepcional siguiendo instrucciones complejas y multidimensionales. Donde otros modelos pierden el hilo, Claude las honra todas.</p>
        </div>
        <div class="diff-item">
          <h3>200K Token Context</h3>
          <p>~500 páginas de texto en una sola conversación. Puedes pegar codebases enteras, papers de investigación, o manuscritos.</p>
        </div>
        <div class="diff-item">
          <h3>Honesty</h3>
          <p>Claude dice "No estoy seguro" en lugar de inventar. Para investigación y análisis es más confiable.</p>
        </div>
        <div class="diff-item">
          <h3>Tone & Style</h3>
          <p>Por defecto es reflexivo y detallado. Si quieres brevedad, dilo explícitamente.</p>
        </div>
      </div>
    </div>

    <!-- Section 1: Getting Started -->
    <div id="inicio" class="section">
      <h2>1. Empezar Bien</h2>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">1</span>
          <h3>System Prompts para establecer la base</h3>
        </div>
        <p>El tip más impactante: usa System Prompts persistentes que dan forma a todas las respuestas.</p>
        <div class="tip-example">
          <strong>En lugar de:</strong> "Sé conciso" en cada mensaje...
          <br />
          <strong>Haz:</strong> Configúralo una vez en el System Prompt del Proyecto.
        </div>
        <div class="tip-code">
System Prompt: "Responde siempre en español, máximo 3 párrafos por respuesta. Usa ejemplos concretos."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">2</span>
          <h3>Organiza con Projects</h3>
        </div>
        <p>Crea proyectos separados para cada workflow:</p>
        <div class="tip-list">
          <span>📝 "Content Creation"</span>
          <span>💻 "Code Review"</span>
          <span>🔬 "Research"</span>
          <span>👥 "Client: Acme Corp"</span>
        </div>
        <p>Sube archivos de referencia al proyecto. Claude los recordará en todas las conversaciones.</p>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">3</span>
          <h3>Estructura tus prompts con XML Tags</h3>
        </div>
        <p>El arma secreta de Claude. Los tags XML le ayudan a distinguir contenido de instrucciones.</p>
        <div class="tip-code">
&lt;contexto&gt;
Tengo una tienda online de artesanías...
&lt;/contexto&gt;

&lt;tarea&gt;
Redacta un email recovery para carritos abandonados
&lt;/tarea&gt;

&lt;formato&gt;
- Asunto irresistible
- Cuerpo máximo 100 palabras
- CTA claro
&lt;/formato&gt;
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">4</span>
          <h3>Technique de Prefill</h3>
        </div>
        <p>Puedes iniciar la respuesta de Claude con texto específico. Muy útil para API.</p>
        <div class="tip-example">
          <strong>Para JSON:</strong> Inicia con <code>{</code> y Claude continuará produciendo JSON válido.
          <br />
          <strong>Para formato:</strong> Inicia con <code>## Análisis\n\n**Resumen:**</code> y Claude seguirá tu estructura.
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">5</span>
          <h3>Controla Artifacts intencionalmente</h3>
        </div>
        <div class="artifact-commands">
          <div class="cmd"><code>→ Crear artifact:</code> "Create this as an artifact"</div>
          <div class="cmd"><code>→ Sin artifact:</code> "Respond inline — don't create an artifact"</div>
          <div class="cmd"><code>→ Tipo específico:</code> "Create a React component artifact"</div>
        </div>
      </div>
    </div>

    <!-- Section 2: Writing -->
    <div id="escritura" class="section">
      <h2>2. Escritura y Edición</h2>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">6</span>
          <h3>Empareja cualquier voz de escritura</h3>
        </div>
        <p>Claude replica tonos excepcionalmente bien. Dale al menos 150 palabras de ejemplo.</p>
        <div class="tip-code">
"Pega este texto y replica exactamente el mismo tono, estructura de oraciones y personalidad: [tu texto]"
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">7</span>
          <h3>Estructura para contenido largo</h3>
        </div>
        <p>Proceso de 2 pasos para artículos largos:</p>
        <div class="steps">
          <div class="step">1️⃣ <strong>Pide estructura:</strong> "Dame el esquema de un artículo de 2000 palabras sobre X"</div>
          <div class="step">2️⃣ <strong>Escribe sección por sección:</strong> "Escribe la introducción según el esquema"</div>
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">8</span>
          <h3>Pasadas de edición específicas</h3>
        </div>
        <p>En lugar de "mejora mi texto" (vago), haz pasadas específicas:</p>
        <div class="passes">
          <div class="pass clarity">📌 Pass de Claridad: "Elimina jerga innecesaria"</div>
          <div class="pass concise">✂️ Pass de Concisión: "Reduce a la mitad sin perder esencia"</div>
          <div class="pass style">🎨 Pass de Estilo: "Usa oraciones más directas"</div>
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">9</span>
          <h3>Calibra el tono con un espectro</h3>
        </div>
        <p>En lugar de "hazlo profesional", usa un espectro preciso:</p>
        <div class="tip-example">
          "En escala de 1 (conversacional con amigos) a 10 (formal para abogados), este email debe ser 3."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">10</span>
          <h3>Markdown estructurado</h3>
        </div>
        <p>Claude produce excelente markdown. Sé explícito:</p>
        <div class="tip-list">
          <span><code>## </code> para headers</span>
          <span><code>**bold**</code> para términos clave</span>
          <span><code>- </code> para listas escaneables</span>
          <span><code>| tabla |</code> para datos comparativos</span>
          <span><code>> </code> para callouts importantes</span>
        </div>
      </div>
    </div>

    <!-- Section 3: Research -->
    <div id="investigacion" class="section">
      <h2>3. Investigación y Análisis</h2>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">11</span>
          <h3>Pide el análisis completo</h3>
        </div>
        <p>Claude tiende a ser cauteloso. Si necesitas una posición firme:</p>
        <div class="tip-example">
          "Dame tu mejor evaluación incluso si no estás 100% seguro. Es preferible una opinión clara con caveats a ninguna opinión."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">12</span>
          <h3>Usa citations cuando investigas</h3>
        </div>
        <div class="tip-example">
          "Investiga este tema y dame 5 fuentes con enlaces. Inclúyelas como [1], [2], etc. en el texto."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">13</span>
          <h3>El método "Research Powerhouse"</h3>
        </div>
        <p>Transforma Claude en una herramienta de investigación seria:</p>
        <div class="tip-list">
          <span>🔍 "Identifica los 3 argumentos principales de este paper"</span>
          <span>⚖️ "Dónde están las debilidades o contradicciones?"</span>
          <span>📊 "Compara con estudios similares de los últimos 2 años"</span>
          <span>📝 "Resume en 500 palabras con puntos clave"</span>
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">14</span>
          <h3>Chain de pensamiento</h3>
        </div>
        <p>Activa el proceso de razonamiento paso a paso:</p>
        <div class="tip-example">
          "Antes de darme la respuesta final, muéstrame tu razonamiento paso a paso. Think out loud."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">15</span>
          <h3>Comparaciones lado a lado</h3>
        </div>
        <div class="tip-example">
          "Compara [A] vs [B] en una tabla: pros, contras, costo, mejor caso de uso, peor caso de uso."
        </div>
      </div>
    </div>

    <!-- Section 4: Coding -->
    <div id="codigo" class="section">
      <h2>4. Código y Desarrollo</h2>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">16</span>
          <h3>Pega código completo para review</h3>
        </div>
        <p>Gracias al context de 200K tokens, pega archivos enteros. Claude puede:</p>
        <div class="tip-list">
          <span>🔍 Code review completo</span>
          <span>🐛 Identificar bugs</span>
          <span>⚡ Proponer optimizaciones</span>
          <span>📝 Añadir documentación</span>
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">17</span>
          <h3>Especifica el stack completo</h3>
        </div>
        <div class="tip-example">
          "Estoy usando React 18, TypeScript, TailwindCSS, React Query. Implementa este componente siguiendo estas tecnologías específicas."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">18</span>
          <h3>Pide tests junto al código</h3>
        </div>
        <div class="tip-example">
          "Escribe el componente Y los tests unitarios con Vitest. Include edge cases."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">19</span>
          <h3>Múltiples soluciones</h3>
        </div>
        <div class="tip-example">
          "Muéstrame 3 formas de implementar X: una simple, una escalable, una con mejor performance. Explica trade-offs de cada una."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">20</span>
          <h3>Explica código desconocido</h3>
        </div>
        <div class="tip-example">
          "Explica este regex/código línea por línea como si fuera un niño de 10 años. Dame un ejemplo de cada parte."
        </div>
      </div>
    </div>

    <!-- Section 5: Productivity -->
    <div id="productividad" class="section">
      <h2>5. Productividad</h2>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">21</span>
          <h3>El prompt /ghost para tono natural</h3>
        </div>
        <p>El trick más viral. Añade antes de tu prompt:</p>
        <div class="ghost-prompt">
          <code>/ghost</code> → Escribe de forma más natural y conversacional
        </div>
        <div class="use-cases">
          <span>📝 Blog posts</span>
          <span>📧 Emails</span>
          <span>💼 LinkedIn content</span>
          <span>✍️ Escritura creativa</span>
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">22</span>
          <h3>Elimina tareas repetitivas</h3>
        </div>
        <p>8 prompts que eliminan trabajo repetitivo:</p>
        <div class="prompts-list">
          <div class="sp-prompt">
            <strong>Organizar:</strong> "Convierte estas notas en bullets estructurados con prioridades"
          </div>
          <div class="sp-prompt">
            <strong>Limpiar:</strong> "Remueve el fluff de este texto y déjalo conciso"
          </div>
          <div class="sp-prompt">
            <strong>Traducir:</strong> "Traduce esto a [idioma] manteniendo el tono original"
          </div>
          <div class="sp-prompt">
            <strong>Resumir:</strong> "Resumelo en 3 bullets que capture lo esencial"
          </div>
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">23</span>
          <h3>Scrum standup en 30 segundos</h3>
        </div>
        <div class="tip-example">
          "Basado en estos commits del día: [pega commits]. Redacta mi standup en formato: Qué hice, Qué haré, Bloqueos."
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">24</span>
          <h3>Drafting de emails</h3>
        </div>
        <div class="steps">
          <div class="step">1️⃣ "Redacta un cold email para [situación]"</div>
          <div class="step">2️⃣ "El tono es muy formal. Hazlo más conversacional, como si escribiera a un colega"</div>
          <div class="step">3️⃣ "Ahora acortalo a máximo 100 palabras"</div>
        </div>
      </div>

      <div class="tip-card">
        <div class="tip-header">
          <span class="tip-num">25</span>
          <h3>Decision matrix</h3>
        </div>
        <div class="tip-example">
          "Evaluando [decisión] vs [alternativa]. Crea una matriz con: costo, tiempo, riesgo, beneficio a 1 año, alineación con mis valores."
        </div>
      </div>
    </div>

    <!-- Section 6: Advanced -->
    <div id="avanzado" class="section">
      <h2>6. Técnicas Avanzadas</h2>

      <div class="tip-card advanced">
        <div class="tip-header">
          <span class="tip-num">26</span>
          <h3>Long-context strategies</h3>
        </div>
        <p>Para documentos enormes, usa estos strategies:</p>
        <div class="tip-list">
          <span>📑 "Resume las primeras 50 páginas y dime los temas clave"</span>
          <span>📑 "Ahora enfócate en el capítulo 3 con más detalle"</span>
          <span>📑 "Conecta lo que aprendí con el contexto anterior"</span>
        </div>
      </div>

      <div class="tip-card advanced">
        <div class="tip-header">
          <span class="tip-num">27</span>
          <h3>Extended thinking (if available)</h3>
        </div>
        <p>Para problemas complejos que requieren razonamiento profundo:</p>
        <div class="tip-example">
          "Usa extended thinking para resolver este problema. Muéstrame tu proceso de razonamiento completo."
        </div>
      </div>

      <div class="tip-card advanced">
        <div class="tip-header">
          <span class="tip-num">28</span>
          <h3>Workflow chaining</h3>
        </div>
        <p>Encadena Claude con otros tools:</p>
        <div class="workflow">
          <div class="w-step">Claude → Analiza datos</div>
          <div class="w-arrow">→</div>
          <div class="w-step">Genera SQL</div>
          <div class="w-arrow">→</div>
          <div class="w-step">Ejecuta en DB</div>
          <div class="w-arrow">→</div>
          <div class="w-step">Claude → Visualiza resultados</div>
        </div>
      </div>

      <div class="tip-card advanced">
        <div class="tip-header">
          <span class="tip-num">29</span>
          <h3>Conditional prompts</h3>
        </div>
        <div class="tip-example">
          "SI el usuario pide código, incluye tests y documentación.
          SI el usuario pide análisis, incluye datos y fuentes.
          SI pide opinión, da una posición clara con sus razones."
        </div>
      </div>

      <div class="tip-card advanced">
        <div class="tip-header">
          <span class="tip-num">30</span>
          <h3>Persona switching</h3>
        </div>
        <p>Cambia perspectivas rápidamente:</p>
        <div class="tip-list">
          <span>🎯 "Respóndeme como un VC evaluando mi pitch"</span>
          <span>👤 "Ahora como mi CTO, qué problemas ves?"</span>
          <span>⚠️ "Ahora como un abogado, qué riesgos identificas?"</span>
        </div>
      </div>
    </div>

    <!-- Bonus: Quick Commands -->
    <div id="comandos" class="section">
      <h2>7. Comandos Rápidos</h2>

      <div class="commands-grid">
        <div class="cmd-card">
          <code>/help</code>
          <p>Muestra comandos disponibles</p>
        </div>
        <div class="cmd-card">
          <code>/priority</code>
          <p>Resalta lo más importante</p>
        </div>
        <div class="cmd-card">
          <code>/short</code>
          <p>Respuesta ultra concisa</p>
        </div>
        <div class="cmd-card">
          <code>/expand</code>
          <p>Respuesta más detallada</p>
        </div>
        <div class="cmd-card">
          <code>/code</code>
          <p>Formatea como código</p>
        </div>
        <div class="cmd-card">
          <code>/compare</code>
          <p>Compara dos cosas</p>
        </div>
      </div>
    </div>

    <!-- Pro Tips Summary -->
    <div class="pro-summary">
      <h2>⭐ Los 5 Tips más Poderosos</h2>
      <div class="pro-grid">
        <div class="pro-tip">
          <span class="pro-num">1</span>
          <p><strong>System Prompts</strong> - Configúralos una vez, benefíciate siempre</p>
        </div>
        <div class="pro-tip">
          <span class="pro-num">2</span>
          <p><strong>XML Tags</strong> - Estructura = mejor output</p>
        </div>
        <div class="pro-tip">
          <span class="pro-num">3</span>
          <p><strong>Prefill</strong> - Controla el inicio de la respuesta</p>
        </div>
        <div class="pro-tip">
          <span class="pro-num">4</span>
          <p><strong>Pasadas específicas</strong> - Mejor que "mejora esto"</p>
        </div>
        <div class="pro-tip">
          <span class="pro-num">5</span>
          <p><strong>/ghost</strong> - Tono natural, sin detectores</p>
        </div>
      </div>
    </div>

    <div class="footer">
      <p>💡 Claude AI Tips & Tricks | Compilado para Monclair</p>
      <p>Fuentes: sureprompts.com, tomsguide.com, eweek.com | 2026-04-02</p>
    </div>
  </div>
</template>

<script setup>
const categories = [
  { id: 'inicio', name: 'Empezar Bien', icon: '🚀' },
  { id: 'escritura', name: 'Escritura', icon: '✍️' },
  { id: 'investigacion', name: 'Investigación', icon: '🔬' },
  { id: 'codigo', name: 'Código', icon: '💻' },
  { id: 'productividad', name: 'Productividad', icon: '⚡' },
  { id: 'avanzado', name: 'Avanzado', icon: '🎯' },
  { id: 'comandos', name: 'Comandos', icon: '⌨️' },
]
</script>

<style scoped>
.tips-page {
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
  background: #0f0f23;
  min-height: 100vh;
}

.header {
  text-align: center;
  padding: 40px 20px;
  background: linear-gradient(135deg, #1a1a2e 0%, #2d1b4e 100%);
  border-radius: 16px;
  margin-bottom: 30px;
}

.header h1 {
  font-size: 36px;
  color: #a855f7;
  margin-bottom: 10px;
}

.subtitle {
  font-size: 18px;
  color: #ccc;
  margin-bottom: 15px;
}

.meta {
  color: #666;
  font-size: 12px;
}

.nav-card {
  background: #1a1a2e;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 30px;
}

.nav-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 18px;
  background: #0f0f23;
  border-radius: 20px;
  color: #fff;
  text-decoration: none;
  transition: all 0.2s;
  font-size: 14px;
}

.nav-item:hover {
  background: #a855f7;
  color: #fff;
}

.nav-icon {
  font-size: 18px;
}

.intro-card {
  background: linear-gradient(135deg, #1a1a2e 0%, #2d1b4e 100%);
  padding: 30px;
  border-radius: 12px;
  margin-bottom: 30px;
  border: 1px solid #a855f7;
}

.intro-card h2 {
  color: #a855f7;
  margin-bottom: 20px;
  text-align: center;
}

.diff-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 15px;
}

.diff-item h3 {
  color: #fff;
  font-size: 15px;
  margin-bottom: 8px;
}

.diff-item p {
  color: #aaa;
  font-size: 13px;
  line-height: 1.5;
}

.section {
  background: #1a1a2e;
  padding: 30px;
  border-radius: 12px;
  margin-bottom: 30px;
}

.section h2 {
  color: #fff;
  font-size: 24px;
  margin-bottom: 25px;
  padding-bottom: 15px;
  border-bottom: 2px solid #333;
}

.tip-card {
  background: #0f0f23;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 20px;
  border-left: 4px solid #a855f7;
}

.tip-card.advanced {
  border-left-color: #f59e0b;
}

.tip-header {
  display: flex;
  align-items: center;
  gap: 15px;
  margin-bottom: 15px;
}

.tip-num {
  width: 36px;
  height: 36px;
  background: #a855f7;
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
}

.tip-card.advanced .tip-num {
  background: #f59e0b;
}

.tip-header h3 {
  color: #fff;
  font-size: 18px;
  margin: 0;
}

.tip-example {
  background: #1a1a2e;
  padding: 15px;
  border-radius: 8px;
  margin: 15px 0;
  font-size: 14px;
  color: #ccc;
  line-height: 1.6;
}

.tip-example code {
  background: #333;
  padding: 2px 6px;
  border-radius: 4px;
  color: #a855f7;
}

.tip-code {
  background: #1e1e2e;
  padding: 15px;
  border-radius: 8px;
  font-family: monospace;
  font-size: 13px;
  color: #8be9fd;
  white-space: pre-wrap;
  overflow-x: auto;
}

.tip-list {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  margin: 10px 0;
}

.tip-list span {
  background: #1a1a2e;
  padding: 8px 12px;
  border-radius: 6px;
  font-size: 13px;
  color: #ccc;
}

.tip-list code {
  color: #a855f7;
  background: #2d2d3d;
  padding: 2px 6px;
  border-radius: 4px;
}

.steps {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 15px 0;
}

.step {
  background: #1a1a2e;
  padding: 12px 15px;
  border-radius: 8px;
  font-size: 14px;
  color: #ccc;
}

.passes {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 15px 0;
}

.pass {
  padding: 12px 15px;
  border-radius: 8px;
  font-size: 14px;
}

.pass.clarity { background: #1e3a5f; border-left: 3px solid #3498db; }
.pass.concise { background: #1e3a2f; border-left: 3px solid #27ae60; }
.pass.style { background: #3a2d1e; border-left: 3px solid #f39c12; }

.artifact-commands {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin: 15px 0;
}

.cmd {
  background: #1a1a2e;
  padding: 10px 15px;
  border-radius: 6px;
  font-size: 14px;
}

.cmd code {
  color: #a855f7;
  margin-right: 10px;
}

.ghost-prompt {
  background: #1a1a2e;
  padding: 15px;
  border-radius: 8px;
  margin: 15px 0;
  text-align: center;
}

.ghost-prompt code {
  background: #a855f7;
  color: #fff;
  padding: 5px 15px;
  border-radius: 20px;
  font-size: 16px;
}

.use-cases {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
  justify-content: center;
  margin-top: 10px;
}

.use-cases span {
  background: #2d2d3d;
  padding: 6px 12px;
  border-radius: 15px;
  font-size: 13px;
}

.prompts-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
  margin: 15px 0;
}

.sp-prompt {
  background: #1a1a2e;
  padding: 12px 15px;
  border-radius: 8px;
  font-size: 14px;
}

.sp-prompt strong {
  color: #a855f7;
}

.workflow {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  margin: 15px 0;
}

.w-step {
  background: #1a1a2e;
  padding: 10px 12px;
  border-radius: 6px;
  font-size: 13px;
}

.w-arrow {
  color: #a855f7;
  font-size: 18px;
}

.commands-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
  gap: 15px;
}

.cmd-card {
  background: #0f0f23;
  padding: 20px;
  border-radius: 10px;
  text-align: center;
  border: 1px solid #333;
}

.cmd-card code {
  display: block;
  background: #a855f7;
  color: #fff;
  padding: 8px 15px;
  border-radius: 6px;
  font-size: 14px;
  margin-bottom: 10px;
}

.cmd-card p {
  color: #888;
  font-size: 12px;
  margin: 0;
}

.pro-summary {
  background: linear-gradient(135deg, #2d1b4e 0%, #1a1a2e 100%);
  padding: 30px;
  border-radius: 12px;
  margin-bottom: 30px;
  border: 2px solid #a855f7;
}

.pro-summary h2 {
  color: #a855f7;
  text-align: center;
  margin-bottom: 25px;
}

.pro-grid {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.pro-tip {
  display: flex;
  align-items: center;
  gap: 15px;
  background: #0f0f23;
  padding: 15px 20px;
  border-radius: 10px;
}

.pro-num {
  width: 30px;
  height: 30px;
  background: #a855f7;
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
}

.pro-tip p {
  margin: 0;
  color: #ccc;
  font-size: 14px;
}

.pro-tip strong {
  color: #fff;
}

.footer {
  text-align: center;
  padding: 30px;
  color: #666;
  font-size: 14px;
}
</style>
