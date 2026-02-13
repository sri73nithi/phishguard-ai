// ============================================
// PHISHGUARD AI - PREMIUM JAVASCRIPT
// Portfolio-Grade Interactive Features
// ============================================

// ========== GLOBAL VARIABLES ==========
let scanCount = 0;
let startTime = 0;

// ========== PARTICLE BACKGROUND ==========
class ParticleSystem {
    constructor() {
        this.canvas = document.getElementById('particleCanvas');
        this.ctx = this.canvas.getContext('2d');
        this.particles = [];
        this.particleCount = 80;
        this.connectionDistance = 150;
        
        this.init();
        this.animate();
        window.addEventListener('resize', () => this.init());
    }
    
    init() {
        this.canvas.width = window.innerWidth;
        this.canvas.height = window.innerHeight;
        this.particles = [];
        
        for (let i = 0; i < this.particleCount; i++) {
            this.particles.push({
                x: Math.random() * this.canvas.width,
                y: Math.random() * this.canvas.height,
                vx: (Math.random() - 0.5) * 0.5,
                vy: (Math.random() - 0.5) * 0.5,
                radius: Math.random() * 2 + 1
            });
        }
    }
    
    animate() {
        this.ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        // Update and draw particles
        this.particles.forEach(particle => {
            particle.x += particle.vx;
            particle.y += particle.vy;
            
            // Bounce off edges
            if (particle.x < 0 || particle.x > this.canvas.width) particle.vx *= -1;
            if (particle.y < 0 || particle.y > this.canvas.height) particle.vy *= -1;
            
            // Draw particle
            this.ctx.beginPath();
            this.ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2);
            this.ctx.fillStyle = 'rgba(0, 240, 255, 0.5)';
            this.ctx.fill();
        });
        
        // Draw connections
        for (let i = 0; i < this.particles.length; i++) {
            for (let j = i + 1; j < this.particles.length; j++) {
                const dx = this.particles[i].x - this.particles[j].x;
                const dy = this.particles[i].y - this.particles[j].y;
                const distance = Math.sqrt(dx * dx + dy * dy);
                
                if (distance < this.connectionDistance) {
                    const opacity = (1 - distance / this.connectionDistance) * 0.3;
                    this.ctx.beginPath();
                    this.ctx.strokeStyle = `rgba(0, 240, 255, ${opacity})`;
                    this.ctx.lineWidth = 1;
                    this.ctx.moveTo(this.particles[i].x, this.particles[i].y);
                    this.ctx.lineTo(this.particles[j].x, this.particles[j].y);
                    this.ctx.stroke();
                }
            }
        }
        
        requestAnimationFrame(() => this.animate());
    }
}

// Initialize particle system when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    new ParticleSystem();
    initCounters();
    setCurrentDate();
});

// ========== COUNTER ANIMATION ==========
function initCounters() {
    const counters = document.querySelectorAll('.counter');
    
    const observerOptions = {
        threshold: 0.5,
        rootMargin: '0px'
    };
    
    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting && !entry.target.classList.contains('counted')) {
                animateCounter(entry.target);
                entry.target.classList.add('counted');
            }
        });
    }, observerOptions);
    
    counters.forEach(counter => observer.observe(counter));
}

function animateCounter(element) {
    const target = parseInt(element.getAttribute('data-target'));
    const duration = 2000; // 2 seconds
    const increment = target / (duration / 16); // 60fps
    let current = 0;
    
    const updateCounter = () => {
        current += increment;
        if (current < target) {
            element.textContent = Math.floor(current).toLocaleString();
            requestAnimationFrame(updateCounter);
        } else {
            element.textContent = target.toLocaleString();
        }
    };
    
    updateCounter();
}

// ========== SET CURRENT DATE ==========
function setCurrentDate() {
    const dateElement = document.getElementById('scanDate');
    if (dateElement) {
        const now = new Date();
        const options = { month: 'short', day: 'numeric', year: 'numeric' };
        dateElement.textContent = now.toLocaleDateString('en-US', options);
    }
}

// ========== EXAMPLE URL SETTER ==========
function setExample(url) {
    const input = document.getElementById('urlInput');
    input.value = url;
    input.focus();
    
    // Add a subtle animation
    input.style.transform = 'scale(1.02)';
    setTimeout(() => {
        input.style.transform = 'scale(1)';
    }, 200);
}

// ========== MAIN URL CHECKING FUNCTION ==========
function checkUrl() {
    const urlInput = document.getElementById('urlInput');
    const scanBtn = document.getElementById('scanBtn');
    const loader = document.getElementById('loader');
    const btnText = document.getElementById('btnText');
    const btnIcon = document.getElementById('btnIcon');
    const errorMsg = document.getElementById('errorMsg');
    const errorText = document.getElementById('errorText');
    const resultSection = document.getElementById('resultSection');
    
    const url = urlInput.value.trim();
    
    // Reset UI
    errorMsg.classList.add('hidden');
    resultSection.classList.add('hidden');
    resultSection.classList.remove('safe', 'phishing');
    
    // Validation
    if (!url) {
        showError('Please enter a URL to analyze');
        return;
    }
    
    // Basic URL validation
    try {
        new URL(url);
    } catch (e) {
        showError('Please enter a valid URL (e.g., https://example.com)');
        return;
    }
    
    // Start loading state
    setLoadingState(true);
    startTime = Date.now();
    
    // API Call to Flask backend
    fetch('/predict', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({ url: url })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            throw new Error(data.error);
        }
        
        // Increment scan count
        scanCount++;
        updateScanCount();
        
        // Calculate scan time
        const scanTime = ((Date.now() - startTime) / 1000).toFixed(2);
        
        // Display results
        displayResult(data, scanTime);
    })
    .catch(err => {
        showError(err.message || 'An error occurred during analysis. Please try again.');
    })
    .finally(() => {
        setLoadingState(false);
    });
}

// ========== HELPER FUNCTIONS ==========
function setLoadingState(isLoading) {
    const scanBtn = document.getElementById('scanBtn');
    const loader = document.getElementById('loader');
    const btnText = document.getElementById('btnText');
    const btnIcon = document.getElementById('btnIcon');
    
    if (isLoading) {
        loader.classList.remove('hidden');
        btnText.classList.add('hidden');
        btnIcon.classList.add('hidden');
        scanBtn.disabled = true;
    } else {
        loader.classList.add('hidden');
        btnText.classList.remove('hidden');
        btnIcon.classList.remove('hidden');
        scanBtn.disabled = false;
    }
}

function showError(message) {
    const errorMsg = document.getElementById('errorMsg');
    const errorText = document.getElementById('errorText');
    
    errorText.textContent = message;
    errorMsg.classList.remove('hidden');
    
    // Auto-hide after 5 seconds
    setTimeout(() => {
        errorMsg.classList.add('hidden');
    }, 5000);
}

function updateScanCount() {
    const totalScansElement = document.getElementById('totalScans');
    if (totalScansElement) {
        totalScansElement.textContent = scanCount;
    }
}

// ========== DISPLAY RESULTS ==========
function displayResult(data, scanTime) {
    const resultSection = document.getElementById('resultSection');
    const statusIcon = document.getElementById('statusIcon');
    const resultTitle = document.getElementById('resultTitle');
    const resultDesc = document.getElementById('resultDesc');
    const scoreValue = document.getElementById('scoreValue');
    const scoreFill = document.getElementById('scoreFill');
    const scanTimeElement = document.getElementById('scanTime');
    const recommendationText = document.getElementById('recommendationText');
    
    // Feature elements
    const featLength = document.getElementById('featLength');
    const featDots = document.getElementById('featDots');
    const featHttps = document.getElementById('featHttps');
    const featIP = document.getElementById('featIP');
    const featHyphens = document.getElementById('featHyphens');
    const featAt = document.getElementById('featAt');
    
    // Show result section with animation
    resultSection.classList.remove('hidden');
    
    // Scroll to results
    setTimeout(() => {
        resultSection.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    }, 100);
    
    // Determine if phishing
    const isPhishing = data.result === 'Phishing' || data.result === 'phishing' || 
                       data.result === 1 || data.result === '1';
    const confidence = parseFloat(data.confidence);
    
    // Update status
    if (isPhishing) {
        resultSection.classList.add('phishing');
        statusIcon.innerHTML = '<i class="fas fa-triangle-exclamation"></i>';
        resultTitle.textContent = '⚠️ Phishing Threat Detected';
        resultDesc.textContent = 'This URL exhibits malicious characteristics. Do not proceed.';
        recommendationText.textContent = 'We strongly recommend avoiding this website. It shows multiple indicators commonly associated with phishing attacks. Do not enter any personal information, credentials, or financial data.';
    } else {
        resultSection.classList.add('safe');
        statusIcon.innerHTML = '<i class="fas fa-shield-check"></i>';
        resultTitle.textContent = '✓ URL Appears Safe';
        resultDesc.textContent = 'No significant phishing indicators detected.';
        recommendationText.textContent = 'Our analysis suggests this URL is likely legitimate. However, always exercise caution when entering sensitive information online and verify the authenticity of websites through multiple sources.';
    }
    
    // Update scan time
    if (scanTimeElement) {
        scanTimeElement.textContent = scanTime;
    }
    
    // Update confidence score with animation
    setTimeout(() => {
        scoreFill.style.width = confidence + '%';
        
        // Animate the score value
        animateValue(scoreValue, 0, confidence, 1500);
    }, 100);
    
    // Update features
    const features = data.features || [];
    
    // Handle both array and object formats
    if (Array.isArray(features)) {
        // Array format: [length, host_len, path_len, dots, hyphens, @, ?, &, %, =, ip, https, ratio]
        featLength.textContent = features[0] || '-';
        featDots.textContent = features[3] || '-';
        featHyphens.textContent = features[4] || '-';
        featAt.textContent = features[5] ? '✓ Yes' : '✗ No';
        featIP.textContent = features[10] ? '✓ Yes' : '✗ No';
        featHttps.textContent = features[11] ? '✓ Yes' : '✗ No';
    } else {
        // Object format
        featLength.textContent = features.url_length || features.length || '-';
        featDots.textContent = features.num_dots || features.dots || '-';
        featHyphens.textContent = features.num_hyphens || features.hyphens || '-';
        featAt.textContent = features.has_at || features.at ? '✓ Yes' : '✗ No';
        featIP.textContent = features.has_ip || features.ip ? '✓ Yes' : '✗ No';
        featHttps.textContent = features.is_https || features.https ? '✓ Yes' : '✗ No';
    }
}

// ========== ANIMATE NUMBER VALUE ==========
function animateValue(element, start, end, duration) {
    const range = end - start;
    const increment = range / (duration / 16);
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            element.textContent = end.toFixed(1) + '%';
            clearInterval(timer);
        } else {
            element.textContent = current.toFixed(1) + '%';
        }
    }, 16);
}

// ========== RESET SCANNER ==========
function resetScanner() {
    const urlInput = document.getElementById('urlInput');
    const resultSection = document.getElementById('resultSection');
    const errorMsg = document.getElementById('errorMsg');
    
    // Clear input
    urlInput.value = '';
    
    // Hide results and errors
    resultSection.classList.add('hidden');
    errorMsg.classList.add('hidden');
    
    // Focus input
    urlInput.focus();
    
    // Scroll to scanner
    document.querySelector('.scanner-section').scrollIntoView({ 
        behavior: 'smooth', 
        block: 'center' 
    });
}

// ========== SHARE RESULT ==========
function shareResult() {
    const resultTitle = document.getElementById('resultTitle').textContent;
    const scoreValue = document.getElementById('scoreValue').textContent;
    
    const shareText = `PhishGuard AI Analysis Result:\n${resultTitle}\nConfidence: ${scoreValue}\n\nAnalyzed with PhishGuard AI - Advanced Phishing Detection`;
    
    // Check if Web Share API is supported
    if (navigator.share) {
        navigator.share({
            title: 'PhishGuard AI - Scan Result',
            text: shareText
        }).catch(err => console.log('Error sharing:', err));
    } else {
        // Fallback: Copy to clipboard
        navigator.clipboard.writeText(shareText).then(() => {
            // Show success feedback
            const btn = event.target.closest('button');
            const originalText = btn.innerHTML;
            btn.innerHTML = '<i class="fas fa-check"></i> Copied!';
            
            setTimeout(() => {
                btn.innerHTML = originalText;
            }, 2000);
        }).catch(err => {
            console.error('Failed to copy:', err);
            alert('Unable to share. Please try again.');
        });
    }
}

// ========== KEYBOARD SHORTCUTS ==========
document.addEventListener('keydown', (e) => {
    // Enter key on input
    if (e.key === 'Enter' && document.activeElement.id === 'urlInput') {
        checkUrl();
    }
    
    // Escape key to reset
    if (e.key === 'Escape') {
        const resultSection = document.getElementById('resultSection');
        if (!resultSection.classList.contains('hidden')) {
            resetScanner();
        }
    }
});

// ========== SMOOTH SCROLL FOR ANCHOR LINKS ==========
document.querySelectorAll('a[href^="#"]').forEach(anchor => {
    anchor.addEventListener('click', function(e) {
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

// ========== EASTER EGG: KONAMI CODE ==========
let konamiCode = [];
const konamiPattern = ['ArrowUp', 'ArrowUp', 'ArrowDown', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowLeft', 'ArrowRight', 'b', 'a'];

document.addEventListener('keydown', (e) => {
    konamiCode.push(e.key);
    konamiCode = konamiCode.slice(-10);
    
    if (konamiCode.join(',') === konamiPattern.join(',')) {
        activateEasterEgg();
        konamiCode = [];
    }
});

function activateEasterEgg() {
    // Add a fun effect
    document.body.style.animation = 'rainbow 2s ease infinite';
    
    // Create CSS keyframes if not exists
    if (!document.getElementById('rainbow-animation')) {
        const style = document.createElement('style');
        style.id = 'rainbow-animation';
        style.textContent = `
            @keyframes rainbow {
                0% { filter: hue-rotate(0deg); }
                100% { filter: hue-rotate(360deg); }
            }
        `;
        document.head.appendChild(style);
    }
    
    // Show message
    const message = document.createElement('div');
    message.style.cssText = `
        position: fixed;
        top: 50%;
        left: 50%;
        transform: translate(-50%, -50%);
        background: linear-gradient(135deg, #00f0ff, #a855f7);
        color: white;
        padding: 2rem 3rem;
        border-radius: 20px;
        font-size: 1.5rem;
        font-weight: bold;
        z-index: 10000;
        box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
        text-align: center;
    `;
    message.textContent = '🎉 You found the secret! 🎉';
    document.body.appendChild(message);
    
    setTimeout(() => {
        message.remove();
        document.body.style.animation = '';
    }, 3000);
}

// ========== PERFORMANCE: DEBOUNCE INPUT ==========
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

// Add input validation indicator
const urlInput = document.getElementById('urlInput');
if (urlInput) {
    urlInput.addEventListener('input', debounce((e) => {
        const value = e.target.value.trim();
        if (value) {
            try {
                new URL(value);
                urlInput.style.borderColor = 'rgba(16, 185, 129, 0.5)';
            } catch {
                urlInput.style.borderColor = 'rgba(239, 68, 68, 0.3)';
            }
        } else {
            urlInput.style.borderColor = '';
        }
    }, 300));
}

// ========== ACCESSIBILITY ENHANCEMENTS ==========
// Add keyboard navigation hints
document.querySelectorAll('button').forEach(button => {
    button.addEventListener('focus', function() {
        this.style.outline = '2px solid var(--primary-cyan)';
        this.style.outlineOffset = '4px';
    });
    
    button.addEventListener('blur', function() {
        this.style.outline = '';
        this.style.outlineOffset = '';
    });
});

// ========== CONSOLE EASTER EGG ==========
console.log('%c🛡️ PhishGuard AI', 'font-size: 24px; font-weight: bold; color: #00f0ff; text-shadow: 0 0 10px #00f0ff;');
console.log('%cBuilt with ❤️ for cybersecurity', 'font-size: 14px; color: #94a3b8;');
console.log('%cInterested in the code? Check out the source!', 'font-size: 12px; color: #64748b; font-style: italic;');

// ========== AUTO-FOCUS ON PAGE LOAD ==========
window.addEventListener('load', () => {
    const urlInput = document.getElementById('urlInput');
    if (urlInput) {
        // Small delay to ensure smooth page load
        setTimeout(() => {
            urlInput.focus();
        }, 500);
    }
});