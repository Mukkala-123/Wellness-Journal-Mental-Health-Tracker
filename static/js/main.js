// Wellness Journal Main JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Initialize popovers
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });

    // Smooth scrolling for anchor links
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('.needs-validation');
    forms.forEach(form => {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });

    // Auto-save functionality for forms
    const autoSaveForms = document.querySelectorAll('[data-auto-save]');
    autoSaveForms.forEach(form => {
        const inputs = form.querySelectorAll('input, textarea, select');
        inputs.forEach(input => {
            input.addEventListener('input', debounce(function() {
                saveFormData(form);
            }, 2000));
        });
    });

    // Load saved form data
    autoSaveForms.forEach(form => {
        loadFormData(form);
    });

    // Mood tracking enhancements
    initializeMoodTracking();
    
    // Journal editor enhancements
    initializeJournalEditor();
    
    // Analytics enhancements
    initializeAnalytics();
});

// Utility Functions
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function saveFormData(form) {
    const formData = new FormData(form);
    const data = {};
    for (let [key, value] of formData.entries()) {
        data[key] = value;
    }
    localStorage.setItem(`form_${form.id || 'default'}`, JSON.stringify(data));
    showNotification('Form data saved automatically', 'info');
}

function loadFormData(form) {
    const savedData = localStorage.getItem(`form_${form.id || 'default'}`);
    if (savedData) {
        try {
            const data = JSON.parse(savedData);
            Object.keys(data).forEach(key => {
                const input = form.querySelector(`[name="${key}"]`);
                if (input) {
                    if (input.type === 'checkbox' || input.type === 'radio') {
                        input.checked = data[key] === 'on' || input.value === data[key];
                    } else {
                        input.value = data[key];
                    }
                }
            });
        } catch (e) {
            console.error('Error loading saved form data:', e);
        }
    }
}

function clearFormData(form) {
    localStorage.removeItem(`form_${form.id || 'default'}`);
}

// Mood Tracking Functions
function initializeMoodTracking() {
    const moodSlider = document.getElementById('mood_score');
    const moodDisplay = document.getElementById('mood_score_display');
    
    if (moodSlider && moodDisplay) {
        moodSlider.addEventListener('input', function() {
            updateMoodDisplay();
            updateMoodColor();
        });
        
        // Initialize display
        updateMoodDisplay();
        updateMoodColor();
    }

    // Emoji selection
    const emojiRadios = document.querySelectorAll('input[name="mood_emoji"]');
    emojiRadios.forEach(radio => {
        radio.addEventListener('change', function() {
            updateSliderFromEmoji(this.value);
        });
    });
}

function updateMoodDisplay() {
    const slider = document.getElementById('mood_score');
    const display = document.getElementById('mood_score_display');
    if (slider && display) {
        display.textContent = slider.value;
    }
}

function updateMoodColor() {
    const slider = document.getElementById('mood_score');
    const display = document.getElementById('mood_score_display');
    if (slider && display) {
        const value = parseInt(slider.value);
        let color = '#6c757d'; // Default gray
        
        if (value <= 3) color = '#dc3545'; // Red
        else if (value <= 5) color = '#ffc107'; // Yellow
        else if (value <= 7) color = '#17a2b8'; // Blue
        else color = '#28a745'; // Green
        
        display.style.backgroundColor = color;
        display.style.color = 'white';
    }
}

function updateSliderFromEmoji(emoji) {
    const slider = document.getElementById('mood_score');
    if (!slider) return;
    
    const emojiScores = {
        '😢': 1, '😔': 2, '😐': 5, '🙂': 7, '😊': 8, '😄': 9, '🤗': 8, '😌': 6, '😴': 4, '🤔': 5, '😤': 3
    };
    
    const score = emojiScores[emoji] || 5;
    slider.value = score;
    updateMoodDisplay();
    updateMoodColor();
}

// Journal Editor Functions
function initializeJournalEditor() {
    const contentTextarea = document.getElementById('content');
    if (!contentTextarea) return;
    
    // Add word count
    addWordCount(contentTextarea);
    
    // Add auto-save
    contentTextarea.addEventListener('input', debounce(function() {
        autoSaveJournal();
    }, 30000)); // Auto-save every 30 seconds
    
    // Add keyboard shortcuts
    contentTextarea.addEventListener('keydown', function(e) {
        // Ctrl+S to save
        if (e.ctrlKey && e.key === 's') {
            e.preventDefault();
            document.querySelector('form').submit();
        }
        
        // Tab to indent
        if (e.key === 'Tab') {
            e.preventDefault();
            const start = this.selectionStart;
            const end = this.selectionEnd;
            this.value = this.value.substring(0, start) + '    ' + this.value.substring(end);
            this.selectionStart = this.selectionEnd = start + 4;
        }
    });
}

function addWordCount(textarea) {
    const wordCountDiv = document.createElement('div');
    wordCountDiv.className = 'word-count text-muted small mt-2';
    wordCountDiv.style.textAlign = 'right';
    
    function updateWordCount() {
        const text = textarea.value;
        const words = text.trim().split(/\s+/).filter(word => word.length > 0).length;
        const characters = text.length;
        wordCountDiv.textContent = `${words} words, ${characters} characters`;
    }
    
    textarea.addEventListener('input', updateWordCount);
    textarea.parentNode.appendChild(wordCountDiv);
    updateWordCount();
}

function autoSaveJournal() {
    const title = document.getElementById('title')?.value || '';
    const content = document.getElementById('content')?.value || '';
    
    if (content.trim()) {
        const journalData = {
            title: title,
            content: content,
            timestamp: new Date().toISOString()
        };
        
        localStorage.setItem('auto_save_journal', JSON.stringify(journalData));
        showNotification('Journal entry auto-saved', 'info');
    }
}

function loadAutoSavedJournal() {
    const savedData = localStorage.getItem('auto_save_journal');
    if (savedData) {
        try {
            const data = JSON.parse(savedData);
            const titleInput = document.getElementById('title');
            const contentTextarea = document.getElementById('content');
            
            if (titleInput && data.title) titleInput.value = data.title;
            if (contentTextarea && data.content) contentTextarea.value = data.content;
            
            // Show restore option
            showRestoreOption();
        } catch (e) {
            console.error('Error loading auto-saved journal:', e);
        }
    }
}

function showRestoreOption() {
    const restoreDiv = document.createElement('div');
    restoreDiv.className = 'alert alert-info alert-dismissible fade show';
    restoreDiv.innerHTML = `
        <i class="fas fa-info-circle"></i>
        You have an auto-saved journal entry. 
        <button type="button" class="btn btn-sm btn-outline-info ms-2" onclick="restoreAutoSaved()">
            Restore
        </button>
        <button type="button" class="btn btn-sm btn-outline-secondary ms-1" onclick="clearAutoSaved()">
            Discard
        </button>
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    const form = document.querySelector('form');
    form.parentNode.insertBefore(restoreDiv, form);
}

function restoreAutoSaved() {
    loadAutoSavedJournal();
    clearAutoSaved();
}

function clearAutoSaved() {
    localStorage.removeItem('auto_save_journal');
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        if (alert.textContent.includes('auto-saved')) {
            alert.remove();
        }
    });
}

// Analytics Functions
function initializeAnalytics() {
    // Add chart responsiveness
    window.addEventListener('resize', debounce(function() {
        if (typeof Plotly !== 'undefined') {
            const charts = document.querySelectorAll('.plotly-graph-div');
            charts.forEach(chart => {
                Plotly.Plots.resize(chart);
            });
        }
    }, 250));
}

// Notification System
function showNotification(message, type = 'info', duration = 3000) {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = 'top: 20px; right: 20px; z-index: 9999; min-width: 300px;';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, duration);
}

// Accessibility Enhancements
function initializeAccessibility() {
    // Add skip links
    const skipLink = document.createElement('a');
    skipLink.href = '#main-content';
    skipLink.className = 'sr-only sr-only-focusable btn btn-primary';
    skipLink.textContent = 'Skip to main content';
    document.body.insertBefore(skipLink, document.body.firstChild);
    
    // Add ARIA labels to interactive elements
    const buttons = document.querySelectorAll('button:not([aria-label])');
    buttons.forEach(button => {
        if (!button.textContent.trim()) {
            button.setAttribute('aria-label', 'Button');
        }
    });
    
    // Announce page changes for screen readers
    const mainContent = document.querySelector('main');
    if (mainContent) {
        mainContent.setAttribute('role', 'main');
        mainContent.id = 'main-content';
    }
}

// Initialize accessibility features
document.addEventListener('DOMContentLoaded', initializeAccessibility);

// Export functions for global access
window.WellnessJournal = {
    showNotification,
    saveFormData,
    loadFormData,
    clearFormData,
    autoSaveJournal,
    loadAutoSavedJournal,
    restoreAutoSaved,
    clearAutoSaved
};

