// Auth check - sessions expire after 1 hour of inactivity
(function() {
  var lastActivity = localStorage.getItem('lastActivity');
  var now = Date.now();
  
  // Reset activity on any user interaction
  document.addEventListener('click', function() {
    localStorage.setItem('lastActivity', Date.now());
  });
  document.addEventListener('keypress', function() {
    localStorage.setItem('lastActivity', Date.now());
  });
  
  // Check if session expired (1 hour = 3600000 ms)
  if (lastActivity && (now - parseInt(lastActivity)) > 3600000) {
    localStorage.removeItem('auth');
    localStorage.removeItem('user');
    localStorage.removeItem('loginTime');
    localStorage.removeItem('lastActivity');
  }
  
  if (!localStorage.getItem('auth') && !window.location.pathname.includes('login.html')) {
    window.location.href = '/login.html';
  } else if (localStorage.getItem('auth')) {
    // Update last activity on load
    localStorage.setItem('lastActivity', Date.now());
  }
})();
