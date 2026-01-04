console.log("Vehicle Rental System script loaded.");

// --- Dark/Light Mode Toggle Logic ---
document.addEventListener('DOMContentLoaded', () => {
    const themeToggle = document.getElementById('theme-toggle');
    const body = document.body;
    const savedTheme = localStorage.getItem('theme');
    const prefersDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    if (savedTheme === 'dark') {
        body.classList.add('dark-mode');
    } else if (savedTheme === 'light') {
        body.classList.remove('dark-mode');
    } else if (prefersDark) {
        body.classList.add('dark-mode');
    }

    if (themeToggle) {
        themeToggle.addEventListener('click', () => {
            body.classList.toggle('dark-mode');
        
            if (body.classList.contains('dark-mode')) {
                localStorage.setItem('theme', 'dark');
            } else {
                localStorage.setItem('theme', 'light');
            }
        });
    }
    const addVehicleForm = document.querySelector('form[action*="add_vehicle"]');
    
    if (addVehicleForm) {
        addVehicleForm.addEventListener('submit', (event) => {
            const yearInput = document.querySelector('#year');
            if (yearInput && (parseInt(yearInput.value) > 2025 || parseInt(yearInput.value) < 1990)) {
                console.error('Validation Error: Year is invalid.');
                event.preventDefault(); 
            }
        });
    }
});