// Main JavaScript file for HungerMoksha
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Auto-hide alerts after 5 seconds
    const alerts = document.querySelectorAll('.alert');
    alerts.forEach(alert => {
        setTimeout(() => {
            if (alert && alert.parentNode) {
                alert.style.transition = 'opacity 0.5s';
                alert.style.opacity = '0';
                setTimeout(() => {
                    if (alert.parentNode) {
                        alert.parentNode.removeChild(alert);
                    }
                }, 500);
            }
        }, 5000);
    });

    // Add fade-in animation to cards
    const cards = document.querySelectorAll('.card, .feature-card, .donation-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        setTimeout(() => {
            card.style.transition = 'all 0.5s ease';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, index * 100);
    });

    // Form validation enhancement
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('submit', function(e) {
            const submitBtn = form.querySelector('button[type="submit"]');
            if (submitBtn) {
                submitBtn.disabled = true;
                submitBtn.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Processing...';
                
                // Re-enable button after 5 seconds (fallback)
                setTimeout(() => {
                    submitBtn.disabled = false;
                    submitBtn.innerHTML = submitBtn.getAttribute('data-original-text') || 'Submit';
                }, 5000);
            }
        });

        // Store original button text
        const submitBtn = form.querySelector('button[type="submit"]');
        if (submitBtn) {
            submitBtn.setAttribute('data-original-text', submitBtn.innerHTML);
        }
    });

    // Add hover effects to donation cards
    const donationCards = document.querySelectorAll('.donation-card, .donation-item');
    donationCards.forEach(card => {
        card.addEventListener('mouseenter', function() {
            this.style.transform = 'translateX(5px)';
            this.style.boxShadow = '0 5px 15px rgba(111, 66, 193, 0.2)';
        });

        card.addEventListener('mouseleave', function() {
            this.style.transform = 'translateX(0)';
            this.style.boxShadow = 'none';
        });
    });

    // Smooth scrolling for anchor links
    const anchorLinks = document.querySelectorAll('a[href^="#"]');
    anchorLinks.forEach(link => {
        link.addEventListener('click', function(e) {
            e.preventDefault();
            const targetId = this.getAttribute('href').substring(1);
            const targetElement = document.getElementById(targetId);
            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });

    // Add loading animation to claim buttons
    const claimButtons = document.querySelectorAll('a[href*="claim_donation"]');
    claimButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            this.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Claiming...';
            this.style.pointerEvents = 'none';
        });
    });

    // Auto-refresh dashboard data every 30 seconds (for real-time updates)
    if (window.location.pathname.includes('dashboard')) {
        setInterval(() => {
            // Only refresh if page is visible
            if (!document.hidden) {
                // You could implement AJAX refresh here
                // For now, we'll just add a visual indicator
                const refreshIndicator = document.createElement('div');
                refreshIndicator.className = 'position-fixed top-0 end-0 m-3 bg-primary text-white p-2 rounded';
                refreshIndicator.innerHTML = '<i class="fas fa-sync-alt fa-spin me-2"></i>Checking for updates...';
                refreshIndicator.style.zIndex = '9999';
                document.body.appendChild(refreshIndicator);
                
                setTimeout(() => {
                    if (refreshIndicator.parentNode) {
                        refreshIndicator.parentNode.removeChild(refreshIndicator);
                    }
                }, 2000);
            }
        }, 30000);
    }

    // Add confirm dialog for verification actions
    const verifyButtons = document.querySelectorAll('a[href*="verify_ngo"]');
    verifyButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to verify this NGO?')) {
                e.preventDefault();
            }
        });
    });

    // Date input validation (prevent past dates for pickup time)
    const pickupTimeInput = document.getElementById('pickup_time');
    if (pickupTimeInput) {
        const now = new Date();
        const minDate = new Date(now.getTime() + (30 * 60000)); // 30 minutes from now
        pickupTimeInput.min = minDate.toISOString().slice(0, 16);
    }

    // Best before date validation
    const bestBeforeInput = document.getElementById('best_before');
    if (bestBeforeInput) {
        const today = new Date().toISOString().split('T')[0];
        bestBeforeInput.min = today;
    }

    // Character counter for text areas
    const textareas = document.querySelectorAll('textarea');
    textareas.forEach(textarea => {
        const maxLength = textarea.getAttribute('maxlength');
        if (maxLength) {
            const counter = document.createElement('small');
            counter.className = 'text-muted';
            counter.style.display = 'block';
            counter.style.textAlign = 'right';
            textarea.parentNode.appendChild(counter);

            const updateCounter = () => {
                const remaining = maxLength - textarea.value.length;
                counter.textContent = `${remaining} characters remaining`;
                if (remaining < 50) {
                    counter.className = 'text-warning';
                } else if (remaining < 20) {
                    counter.className = 'text-danger';
                } else {
                    counter.className = 'text-muted';
                }
            };

            textarea.addEventListener('input', updateCounter);
            updateCounter();
        }
    });

    // Add success animation for successful actions
    const successMessages = document.querySelectorAll('.alert-success');
    successMessages.forEach(message => {
        message.style.animation = 'slideIn 0.5s ease-out';
    });

    // Mobile menu enhancement
    const navbarToggler = document.querySelector('.navbar-toggler');
    if (navbarToggler) {
        navbarToggler.addEventListener('click', function() {
            this.style.transform = 'rotate(90deg)';
            setTimeout(() => {
                this.style.transform = 'rotate(0deg)';
            }, 300);
        });
    }

    console.log('HungerMoksha platform initialized successfully!');
});

// Utility functions
function showLoading(element) {
    if (element) {
        element.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Loading...';
        element.disabled = true;
    }
}

function hideLoading(element, originalText) {
    if (element) {
        element.innerHTML = originalText;
        element.disabled = false;
    }
}

function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.top = '20px';
    notification.style.right = '20px';
    notification.style.zIndex = '9999';
    notification.style.minWidth = '300px';
    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;
    
    document.body.appendChild(notification);
    
    setTimeout(() => {
        if (notification.parentNode) {
            notification.style.opacity = '0';
            setTimeout(() => {
                if (notification.parentNode) {
                    notification.parentNode.removeChild(notification);
                }
            }, 300);
        }
    }, 5000);
}

// Export functions for global use
window.HungerMoksha = {
    showLoading,
    hideLoading,
    showNotification
};
