// AI Interview Preparation System - Main JS Logic

document.addEventListener('DOMContentLoaded', () => {
    // 1. Theme Toggle Management
    const themeToggle = document.getElementById("theme-toggle");

    if (themeToggle) {
        themeToggle.addEventListener("click", () => {
            document.body.classList.toggle("dark-mode");
            document.documentElement.classList.toggle("dark-mode");
            
            // Debug logs
            console.log("Toggle clicked");
            console.log(document.body.classList);

            localStorage.setItem("theme",
                document.body.classList.contains("dark-mode") ? "dark" : "light"
            );
            updateThemeIcon();
        });
    }

    function updateThemeIcon() {
        if (!themeToggle) return;
        const isDark = document.body.classList.contains("dark-mode");
        if (isDark) {
            themeToggle.innerHTML = "☀️";
            themeToggle.title = "Switch to Light Mode";
        } else {
            themeToggle.innerHTML = "🌙";
            themeToggle.title = "Switch to Dark Mode";
        }
    }

    // Initial icon state on load
    updateThemeIcon();

    // 2. Alert Messages Auto-Dismiss and Manual Close
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        // Manual close
        const closeBtn = alert.querySelector('.alert-close');
        if (closeBtn) {
            closeBtn.addEventListener('click', () => {
                alert.style.transform = 'translateX(120%)';
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 300);
            });
        }
        
        // Auto dismiss after 5 seconds
        setTimeout(() => {
            if (alert.parentNode) {
                alert.style.transform = 'translateX(120%)';
                alert.style.opacity = '0';
                setTimeout(() => alert.remove(), 300);
            }
        }, 5000);
    });

    // 3. Evaluation Accordion Control
    const accordionHeaders = document.querySelectorAll('.accordion-header');
    accordionHeaders.forEach(header => {
        header.addEventListener('click', () => {
            const item = header.parentElement;
            const isOpen = item.classList.contains('open');
            
            // Close all items first (optional, comment out to allow multi-open)
            document.querySelectorAll('.accordion-item').forEach(i => i.classList.remove('open'));
            
            if (!isOpen) {
                item.classList.add('open');
            }
        });
    });

    // 4. User Dropdown Menu Toggle
    const userMenuBtn = document.getElementById('user-menu-btn');
    const userDropdown = document.getElementById('user-dropdown');
    if (userMenuBtn && userDropdown) {
        userMenuBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            userDropdown.classList.toggle('show');
        });
        document.addEventListener('click', () => {
            userDropdown.classList.remove('show');
        });
    }
});

// Loading Overlay Display helper
function showLoadingOverlay(text = "Analyzing with AI...") {
    // Check if loading overlay already exists
    if (document.getElementById('loading-overlay')) return;
    
    const overlay = document.createElement('div');
    overlay.id = 'loading-overlay';
    overlay.className = 'loading-overlay';
    overlay.innerHTML = `
        <div class="spinner"></div>
        <div class="loading-text">${text}</div>
    `;
    document.body.appendChild(overlay);
}

// Load theme on window load
window.onload = () => {
    if (localStorage.getItem("theme") === "dark") {
        document.body.classList.add("dark-mode");
        document.documentElement.classList.add("dark-mode");
    } else {
        document.body.classList.remove("dark-mode");
        document.documentElement.classList.remove("dark-mode");
    }
    // Update theme icon to match state
    const themeToggle = document.getElementById("theme-toggle");
    if (themeToggle) {
        const isDark = document.body.classList.contains("dark-mode");
        themeToggle.innerHTML = isDark ? "☀️" : "🌙";
    }
};
