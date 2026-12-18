/**
 * static/js/main.js
 * AI-Based Placement Preparation and Career Recommendation System
 * Phase 0 — Base JavaScript
 */

document.addEventListener('DOMContentLoaded', function () {

    // ----------------------------------------------------------------
    // Mobile sidebar toggle
    // ----------------------------------------------------------------
    const menuToggle = document.getElementById('menuToggle');
    const sidebar    = document.getElementById('sidebar');
    const overlay    = document.getElementById('overlay');

    function openSidebar() {
        sidebar && sidebar.classList.add('open');
        overlay && overlay.classList.add('show');
    }

    function closeSidebar() {
        sidebar && sidebar.classList.remove('open');
        overlay && overlay.classList.remove('show');
    }

    menuToggle && menuToggle.addEventListener('click', openSidebar);
    overlay    && overlay.addEventListener('click', closeSidebar);

    // ----------------------------------------------------------------
    // Auto-dismiss flash alerts after 5 seconds
    // ----------------------------------------------------------------
    const alerts = document.querySelectorAll('.alert-auto-dismiss');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = 'opacity 0.5s ease';
            alert.style.opacity = '0';
            setTimeout(function () { alert.remove(); }, 500);
        }, 5000);
    });

    // ----------------------------------------------------------------
    // Animate progress bars on load
    // ----------------------------------------------------------------
    const progressBars = document.querySelectorAll('.progress-bar-custom[data-width]');
    progressBars.forEach(function (bar) {
        const target = bar.getAttribute('data-width');
        setTimeout(function () {
            bar.style.width = target + '%';
        }, 300);
    });

    // ----------------------------------------------------------------
    // Active sidebar link highlighting
    // ----------------------------------------------------------------
    const navLinks = document.querySelectorAll('.sidebar-nav .nav-link');
    const currentPath = window.location.pathname;

    navLinks.forEach(function (link) {
        const href = link.getAttribute('href');
        if (href && currentPath === href) {
            link.classList.add('active');
        }
    });

});
