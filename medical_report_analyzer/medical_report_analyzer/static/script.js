// Additional interactive features

// File validation helper
function validateFile(file) {
    const validTypes = ['application/pdf', 'image/png', 'image/jpeg', 'image/jpg'];
    const maxSize = 16 * 1024 * 1024; // 16MB
    
    if (!validTypes.includes(file.type) && !file.name.match(/\.(pdf|png|jpg|jpeg)$/i)) {
        return { valid: false, error: 'Please upload a PDF or image file' };
    }
    
    if (file.size > maxSize) {
        return { valid: false, error: 'File size must be less than 16MB' };
    }
    
    return { valid: true };
}

// Copy to clipboard functionality
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        showNotification('Copied to clipboard!', 'success');
    }).catch(() => {
        showNotification('Failed to copy', 'error');
    });
}

// Show notification
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `notification notification-${type}`;
    notification.textContent = message;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        notification.remove();
    }, 3000);
}

// Print specific section
function printSection(elementId) {
    const element = document.getElementById(elementId);
    const originalContent = document.body.innerHTML;
    
    document.body.innerHTML = element.outerHTML;
    window.print();
    document.body.innerHTML = originalContent;
}

// Export as PDF (simplified)
function exportAsPDF() {
    window.print(); // Basic print functionality
}

// Track user progress
let currentStep = 1;
function updateProgress(step) {
    const progressBar = document.getElementById('progressBar');
    if (progressBar) {
        const percentage = (step / 5) * 100;
        progressBar.style.width = percentage + '%';
        progressBar.textContent = Math.round(percentage) + '%';
    }
}

// Initialize tooltips
document.addEventListener('DOMContentLoaded', function() {
    // Add tooltips to medical terms
    const medicalTerms = document.querySelectorAll('.medical-term');
    medicalTerms.forEach(term => {
        term.setAttribute('title', 'Medical term - hover for definition');
    });
    
    // Add animation to cards
    const cards = document.querySelectorAll('.feature-card, .risk-card, .specialist-card');
    cards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateY(-5px)';
        });
        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateY(0)';
        });
    });
    
    // Initialize progress tracking
    const path = window.location.pathname;
    if (path.includes('upload')) updateProgress(2);
    else if (path.includes('analysis')) updateProgress(3);
    else if (path.includes('explanation')) updateProgress(4);
    else if (path.includes('consultation')) updateProgress(5);
});