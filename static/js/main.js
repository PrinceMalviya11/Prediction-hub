/**
 * Prediction Hub - Main JavaScript
 */

document.addEventListener('DOMContentLoaded', function () {
    initSidebar();
    initFormValidation();
    initLoadingIndicator();
    initAlertDismiss();
    initAnimations();
});

/* ---------- Sidebar Toggle ---------- */
function initSidebar() {
    const toggle = document.getElementById('sidebarToggle');
    const sidebar = document.getElementById('sidebar');
    const overlay = document.getElementById('sidebarOverlay');
    const mainContent = document.querySelector('.main-content');
    const topbar = document.querySelector('.topbar');

    if (!toggle || !sidebar) return;

    toggle.addEventListener('click', function () {
        sidebar.classList.toggle('active');
        if (overlay) overlay.classList.toggle('active');
    });

    if (overlay) {
        overlay.addEventListener('click', function () {
            sidebar.classList.remove('active');
            overlay.classList.remove('active');
        });
    }

    // Close sidebar on resize to desktop
    window.addEventListener('resize', function () {
        if (window.innerWidth > 992) {
            sidebar.classList.remove('active');
            if (overlay) overlay.classList.remove('active');
        }
    });
}

/* ---------- Form Validation ---------- */
function initFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(function (form) {
        form.addEventListener('submit', function (event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

/* ---------- Loading Indicator ---------- */
function initLoadingIndicator() {
    const predictionForms = document.querySelectorAll('.prediction-form');
    const loadingOverlay = document.getElementById('loadingOverlay');

    predictionForms.forEach(function (form) {
        form.addEventListener('submit', function (event) {
            if (form.checkValidity() && loadingOverlay) {
                loadingOverlay.classList.add('active');
            }
        });
    });
}

/* ---------- Alert Auto Dismiss ---------- */
function initAlertDismiss() {
    const alerts = document.querySelectorAll('.alert-dismissible');
    alerts.forEach(function (alert) {
        setTimeout(function () {
            alert.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            alert.style.opacity = '0';
            alert.style.transform = 'translateY(-10px)';
            setTimeout(function () {
                alert.remove();
            }, 500);
        }, 5000);
    });
}

/* ---------- Animations (Intersection Observer) ---------- */
function initAnimations() {
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver(function (entries) {
        entries.forEach(function (entry) {
            if (entry.isIntersecting) {
                entry.target.style.animationPlayState = 'running';
                observer.unobserve(entry.target);
            }
        });
    }, observerOptions);

    document.querySelectorAll('.animate-in').forEach(function (el) {
        el.style.animationPlayState = 'paused';
        observer.observe(el);
    });
}

/* ---------- Utility: Debounce ---------- */
function debounce(func, wait) {
    let timeout;
    return function () {
        const context = this;
        const args = arguments;
        clearTimeout(timeout);
        timeout = setTimeout(function () {
            func.apply(context, args);
        }, wait);
    };
}

/* ---------- CSRF Token Helper ---------- */
function getCsrfToken() {
    const cookie = document.cookie.split(';').find(c => c.trim().startsWith('csrftoken='));
    return cookie ? cookie.split('=')[1] : '';
}

/* ---------- Delete Confirmation ---------- */
function confirmDelete(event, message) {
    if (!confirm(message || 'Are you sure you want to delete this record?')) {
        event.preventDefault();
        return false;
    }
    return true;
}

/* ---------- Number Animation ---------- */
function animateNumber(element, target, duration) {
    duration = duration || 1000;
    const start = 0;
    const startTime = performance.now();

    function update(currentTime) {
        const elapsed = currentTime - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const eased = 1 - Math.pow(1 - progress, 3);
        const current = Math.floor(start + (target - start) * eased);
        element.textContent = current;
        if (progress < 1) {
            requestAnimationFrame(update);
        } else {
            element.textContent = target;
        }
    }

    requestAnimationFrame(update);
}

// Animate stat numbers on page load
document.addEventListener('DOMContentLoaded', function () {
    document.querySelectorAll('[data-animate-number]').forEach(function (el) {
        const target = parseInt(el.getAttribute('data-animate-number'));
        if (!isNaN(target)) {
            animateNumber(el, target);
        }
    });
});
