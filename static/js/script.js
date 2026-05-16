// Campus Resource Hub - Interactive JavaScript

// Mobile Navigation Toggle
const navToggle = document.querySelector('.nav-toggle');
const navMenu = document.querySelector('.nav-menu');

if (navToggle) {
    navToggle.addEventListener('click', () => {
        navMenu.classList.toggle('active');
    });
}

// Close mobile menu when clicking on a link
const navLinks = document.querySelectorAll('.nav-link');
navLinks.forEach(link => {
    link.addEventListener('click', () => {
        navMenu.classList.remove('active');
    });
});

// Flash Message Auto-close
const flashMessages = document.querySelectorAll('.flash-message');
flashMessages.forEach(message => {
    const closeBtn = message.querySelector('.flash-close');
    if (closeBtn) {
        closeBtn.addEventListener('click', () => {
            message.style.display = 'none';
        });
    }
    
    // Auto-close after 5 seconds
    setTimeout(() => {
        message.style.display = 'none';
    }, 5000);
});

// Smooth scroll for anchor links
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function (e) {
        e.preventDefault();
        const target = document.querySelector(this.getAttribute('href'));
        if (target) {
            target.scrollIntoView({
                behavior: 'smooth'
            });
        }
    });
});

// Add loading animation to buttons (non-submit buttons only)
const buttons = document.querySelectorAll('.btn:not([type="submit"])');
buttons.forEach(button => {
    button.addEventListener('click', function(e) {
        const originalText = this.innerHTML;
        this.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Loading...';
        this.disabled = true;
        
        // Revert after 3 seconds (in case of error)
        setTimeout(() => {
            this.innerHTML = originalText;
            this.disabled = false;
        }, 3000);
    });
});

// Search functionality enhancement
const searchInputs = document.querySelectorAll('input[type="text"][name="search"]');
searchInputs.forEach(input => {
    input.addEventListener('keyup', function(e) {
        if (e.key === 'Enter') {
            this.closest('form').submit();
        }
    });
});

// Filter form auto-submit on change
const filterSelects = document.querySelectorAll('.filter-form select');
filterSelects.forEach(select => {
    select.addEventListener('change', function() {
        // Don't auto-submit if there's a search input with value
        const searchInput = this.closest('form').querySelector('input[type="text"]');
        if (!searchInput || !searchInput.value) {
            this.closest('form').submit();
        }
    });
});

// Confirm delete actions
const deleteButtons = document.querySelectorAll('.btn-danger');
deleteButtons.forEach(button => {
    button.addEventListener('click', function(e) {
        if (this.getAttribute('href')) {
            const message = 'Are you sure you want to delete this item?';
            if (!confirm(message)) {
                e.preventDefault();
            }
        }
    });
});

// File input validation
const fileInputs = document.querySelectorAll('input[type="file"]');
fileInputs.forEach(input => {
    input.addEventListener('change', function() {
        const file = this.files[0];
        if (file) {
            const maxSize = 16 * 1024 * 1024; // 16MB
            const allowedTypes = ['pdf', 'docx', 'doc', 'ppt', 'pptx', 'jpg', 'jpeg', 'png'];
            const fileExtension = file.name.split('.').pop().toLowerCase();
            
            if (file.size > maxSize) {
                alert('File size must be less than 16MB');
                this.value = '';
                return;
            }
            
            if (!allowedTypes.includes(fileExtension)) {
                alert('Invalid file type. Allowed types: PDF, DOCX, PPT, JPG, PNG');
                this.value = '';
                return;
            }
        }
    });
});

// Add animation to cards on scroll
const observerOptions = {
    threshold: 0.1,
    rootMargin: '0px 0px -50px 0px'
};

const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
        if (entry.isIntersecting) {
            entry.target.classList.add('fade-in');
            observer.unobserve(entry.target);
        }
    });
}, observerOptions);

const cards = document.querySelectorAll('.note-card, .notice-card, .quick-link-card, .stat-card');
cards.forEach(card => {
    observer.observe(card);
});

// Dynamic date formatting
const dateElements = document.querySelectorAll('[data-date]');
dateElements.forEach(element => {
    const date = new Date(element.getAttribute('data-date'));
    const options = { year: 'numeric', month: 'long', day: 'numeric' };
    element.textContent = date.toLocaleDateString('en-US', options);
});

// Admin dashboard section switching
function showSection(sectionId) {
    // Hide all sections
    document.querySelectorAll('.admin-section').forEach(section => {
        section.classList.remove('active');
    });
    
    // Show selected section
    const targetSection = document.getElementById('section-' + sectionId);
    if (targetSection) {
        targetSection.classList.add('active');
    }
    
    // Update nav buttons
    document.querySelectorAll('.admin-nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });
    event.target.closest('.admin-nav-btn').classList.add('active');
}

// Toggle form visibility
function toggleForm(formId) {
    const form = document.getElementById(formId);
    if (form) {
        form.classList.toggle('hidden');
    }
}

// Initialize tooltips (if using a tooltip library)
document.querySelectorAll('[data-tooltip]').forEach(element => {
    element.addEventListener('mouseenter', function() {
        const tooltip = document.createElement('div');
        tooltip.className = 'tooltip';
        tooltip.textContent = this.getAttribute('data-tooltip');
        tooltip.style.position = 'absolute';
        tooltip.style.backgroundColor = '#333';
        tooltip.style.color = '#fff';
        tooltip.style.padding = '5px 10px';
        tooltip.style.borderRadius = '4px';
        tooltip.style.fontSize = '12px';
        tooltip.style.zIndex = '1000';
        document.body.appendChild(tooltip);
        
        const rect = this.getBoundingClientRect();
        tooltip.style.top = (rect.top - tooltip.offsetHeight - 10) + 'px';
        tooltip.style.left = (rect.left + (rect.width / 2) - (tooltip.offsetWidth / 2)) + 'px';
        
        this.addEventListener('mouseleave', function() {
            tooltip.remove();
        }, { once: true });
    });
});

// Add active state to navigation based on current page
const currentPath = window.location.pathname;
document.querySelectorAll('.nav-link').forEach(link => {
    const linkPath = link.getAttribute('href');
    if (currentPath === linkPath || (currentPath.startsWith(linkPath) && linkPath !== '/')) {
        link.classList.add('active');
    }
});

// Performance: Lazy load images
if ('IntersectionObserver' in window) {
    const imageObserver = new IntersectionObserver((entries, observer) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                const img = entry.target;
                img.src = img.dataset.src;
                img.classList.remove('lazy');
                observer.unobserve(img);
            }
        });
    });
    
    document.querySelectorAll('img.lazy').forEach(img => {
        imageObserver.observe(img);
    });
}

// Add keyboard shortcuts
document.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + K to focus search
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        const searchInput = document.querySelector('input[type="text"][name="search"]');
        if (searchInput) {
            searchInput.focus();
        }
    }
    
    // Escape to close modals or forms
    if (e.key === 'Escape') {
        document.querySelectorAll('.admin-form:not(.hidden)').forEach(form => {
            form.classList.add('hidden');
        });
    }
});

// Console welcome message
console.log('%c Campus Resource Hub ', 'background: #2563eb; color: white; padding: 5px 10px; border-radius: 5px;');
console.log('Welcome to the Campus Resource Hub! Built with Flask, MySQL, and modern web technologies.');

// Error handling for failed image loads
document.querySelectorAll('img').forEach(img => {
    img.addEventListener('error', function() {
        this.src = '/static/images/placeholder.png';
        this.alt = 'Image not available';
    });
});

// Add to local storage for recent searches
const searchInput = document.querySelector('input[type="text"][name="search"]');
if (searchInput) {
    searchInput.addEventListener('submit', function() {
        const searchTerm = this.value;
        if (searchTerm) {
            let recentSearches = JSON.parse(localStorage.getItem('recentSearches') || '[]');
            if (!recentSearches.includes(searchTerm)) {
                recentSearches.unshift(searchTerm);
                recentSearches = recentSearches.slice(0, 5); // Keep only 5 recent searches
                localStorage.setItem('recentSearches', JSON.stringify(recentSearches));
            }
        }
    });
}

// Print functionality
function printPage() {
    window.print();
}

// Export functionality (for admin tables)
function exportTableToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    if (!table) return;
    
    const rows = table.querySelectorAll('tr');
    const csv = [];
    
    rows.forEach(row => {
        const rowData = [];
        row.querySelectorAll('td, th').forEach(cell => {
            rowData.push(cell.textContent);
        });
        csv.push(rowData.join(','));
    });
    
    const csvContent = csv.join('\n');
    const blob = new Blob([csvContent], { type: 'text/csv' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = filename;
    a.click();
    window.URL.revokeObjectURL(url);
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    // Add loading class to body
    document.body.classList.add('loaded');
    
    // Check for flash messages and auto-scroll to them
    const flashContainer = document.querySelector('.flash-messages');
    if (flashContainer && flashContainer.children.length > 0) {
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
});

// Service Worker Registration (for PWA support)
if ('serviceWorker' in navigator) {
    window.addEventListener('load', () => {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('ServiceWorker registration successful');
            })
            .catch(error => {
                console.log('ServiceWorker registration failed');
            });
    });
}
