// Simple internationalization system
const translations = {
  es: {
    // General
    "Dashboard": "Panel",
    "Refresh": "Actualizar",
    "Loading": "Cargando...",
    "Error": "Error",
    "Success": "Éxito",
    "Cancel": "Cancelar",
    "Save": "Guardar",
    "Delete": "Eliminar",
    "Edit": "Editar",
    "Add": "Añadir",
    "Search": "Buscar",
    "Filter": "Filtrar",
    "All": "Todos",
    "Active": "Activos",
    "Inactive": "Inactivos",
    
    // Dashboard
    "Tasks": "Tareas",
    "YouTube Creators": "Creadores YouTube",
    "TikTok Creators": "Creadores TikTok",
    "Research": "Investigaciones",
    "Total": "Total",
    "Followers": "Seguidores",
    "Distribution": "Distribución",
    "By Status": "Por Estado",
    "By Platform": "Por Plataforma",
    "Top Creators": "Top Creadores",
    "Recent Activity": "Actividad Reciente",
    "Backlog": "Pendiente",
    "To Do": "Por Hacer",
    "In Progress": "En Progreso",
    "Review": "Revisión",
    "Done": "Completado",
    "in": "en",
    
    // Content
    "Content": "Contenido",
    "View": "Ver",
    "Extract": "Extraer",
    "Transcribe": "Transcribir",
    "Rating": "Calificación",
    
    // System
    "System": "Sistema",
    "CPU": "CPU",
    "Memory": "Memoria",
    "Disk": "Disco",
    "Uptime": "Tiempo activo",
    "Temperature": "Temperatura"
  },
  en: {
    "Dashboard": "Dashboard",
    "Refresh": "Refresh",
    "Loading": "Loading...",
    "Error": "Error",
    "Success": "Success",
    "Cancel": "Cancel",
    "Save": "Save",
    "Delete": "Delete",
    "Edit": "Edit",
    "Add": "Add",
    "Search": "Search",
    "Filter": "Filter",
    "All": "All",
    "Active": "Active",
    "Inactive": "Inactive",
    "Tasks": "Tasks",
    "YouTube Creators": "YouTube Creators",
    "TikTok Creators": "TikTok Creators",
    "Research": "Research",
    "Total": "Total",
    "Followers": "Followers",
    "Distribution": "Distribution",
    "By Status": "By Status",
    "By Platform": "By Platform",
    "Top Creators": "Top Creators",
    "Recent Activity": "Recent Activity",
    "Backlog": "Backlog",
    "To Do": "To Do",
    "In Progress": "In Progress",
    "Review": "Review",
    "Done": "Done",
    "in": "in",
    "Content": "Content",
    "View": "View",
    "Extract": "Extract",
    "Transcribe": "Transcribe",
    "Rating": "Rating",
    "System": "System",
    "CPU": "CPU",
    "Memory": "Memory",
    "Disk": "Disk",
    "Uptime": "Uptime",
    "Temperature": "Temperature"
  }
};

let currentLang = localStorage.getItem('lang') || 'es';

function t(key) {
  return translations[currentLang][key] || translations['es'][key] || key;
}

function setLang(lang) {
  currentLang = lang;
  localStorage.setItem('lang', lang);
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    el.textContent = t(key);
  });
  // Dispatch event for custom handling
  window.dispatchEvent(new CustomEvent('langChanged', { detail: lang }));
}

function getLang() {
  return currentLang;
}

// Auto-apply on load
document.addEventListener('DOMContentLoaded', () => {
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const key = el.getAttribute('data-i18n');
    el.textContent = t(key);
  });
});
