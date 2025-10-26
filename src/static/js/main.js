/**
 * Main JavaScript file for Career Path Advisor
 * Handles interactive functionality and user experience enhancements
 */

// Global variables
let currentAssessmentStep = 1;
let assessmentData = {};

// DOM Ready
document.addEventListener('DOMContentLoaded', function() {
    initializeApp();
});

/**
 * Initialize the application
 */
function initializeApp() {
    setupEventListeners();
    setupFormValidation();
    setupAnimations();
    setupSearchFunctionality();
    setupProgressBars();
}

/**
 * Set up event listeners for interactive elements
 */
function setupEventListeners() {
    // Assessment form submission
    const assessmentForm = document.getElementById('assessmentForm');
    if (assessmentForm) {
        assessmentForm.addEventListener('submit', handleAssessmentSubmission);
    }

    // Skill selection in assessment
    const skillCheckboxes = document.querySelectorAll('input[name="skills"]');
    skillCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', updateSkillCount);
    });

    // Interest selection in assessment
    const interestCheckboxes = document.querySelectorAll('input[name="interests"]');
    interestCheckboxes.forEach(checkbox => {
        checkbox.addEventListener('change', updateInterestCount);
    });

    // Form field changes
    const formFields = document.querySelectorAll('.form-control, .form-select');
    formFields.forEach(field => {
        field.addEventListener('change', validateField);
        field.addEventListener('blur', validateField);
    });

    // Navigation smooth scrolling
    setupSmoothScrolling();

    // Back to top button
    setupBackToTop();
}

/**
 * Handle assessment form submission
 */
function handleAssessmentSubmission(event) {
    event.preventDefault();

    const form = event.target;
    const submitButton = form.querySelector('button[type="submit"]');

    // Validate form
    if (!validateAssessmentForm()) {
        return;
    }

    // Show loading state
    submitButton.innerHTML = '<i class="fas fa-spinner fa-spin me-2"></i>Analyzing...';
    submitButton.disabled = true;
    submitButton.classList.add('loading');

    // Collect form data
    const formData = new FormData(form);
    const data = {
        skills: formData.getAll('skills'),
        interests: formData.getAll('interests'),
        academic_background: formData.get('academic_background'),
        experience_level: formData.get('experience_level'),
        additional_info: formData.get('additional_info')
    };

    // Simulate API call (replace with actual API call)
    setTimeout(() => {
        // Submit form
        form.submit();
    }, 2000);
}

/**
 * Validate assessment form
 */
function validateAssessmentForm() {
    const skills = document.querySelectorAll('input[name="skills"]:checked');
    const academic = document.getElementById('academic_background');
    const experience = document.getElementById('experience_level');

    let isValid = true;

    // Check if at least one skill is selected
    if (skills.length === 0) {
        showFieldError('skills', 'Please select at least one skill');
        isValid = false;
    } else {
        clearFieldError('skills');
    }

    // Check academic background
    if (!academic.value) {
        showFieldError(academic, 'Please select your academic background');
        isValid = false;
    } else {
        clearFieldError(academic);
    }

    // Check experience level
    if (!experience.value) {
        showFieldError(experience, 'Please select your experience level');
        isValid = false;
    } else {
        clearFieldError(experience);
    }

    return isValid;
}

/**
 * Show field error
 */
function showFieldError(field, message) {
    if (typeof field === 'string') {
        // Handle skill/interest checkboxes
        const container = document.querySelector(`label[for="${field}"]`)?.closest('.col-md-6') ||
                         document.querySelector(`input[value="${field}"]`)?.closest('.col-md-6');
        if (container) {
            let errorDiv = container.querySelector('.field-error');
            if (!errorDiv) {
                errorDiv = document.createElement('div');
                errorDiv.className = 'field-error text-danger small mt-1';
                container.appendChild(errorDiv);
            }
            errorDiv.textContent = message;
        }
    } else {
        // Handle form fields
        clearFieldError(field);
        const errorDiv = document.createElement('div');
        errorDiv.className = 'field-error text-danger small mt-1';
        errorDiv.textContent = message;
        field.parentNode.appendChild(errorDiv);
        field.classList.add('is-invalid');
    }
}

/**
 * Clear field error
 */
function clearFieldError(field) {
    if (typeof field === 'string') {
        const container = document.querySelector(`label[for="${field}"]`)?.closest('.col-md-6') ||
                         document.querySelector(`input[value="${field}"]`)?.closest('.col-md-6');
        if (container) {
            const errorDiv = container.querySelector('.field-error');
            if (errorDiv) {
                errorDiv.remove();
            }
        }
    } else {
        const errorDiv = field.parentNode.querySelector('.field-error');
        if (errorDiv) {
            errorDiv.remove();
        }
        field.classList.remove('is-invalid');
    }
}

/**
 * Update skill count display
 */
function updateSkillCount() {
    const selectedSkills = document.querySelectorAll('input[name="skills"]:checked');
    const skillCount = selectedSkills.length;

    // Update count display if it exists
    let countDisplay = document.getElementById('skillCount');
    if (!countDisplay) {
        countDisplay = document.createElement('div');
        countDisplay.id = 'skillCount';
        countDisplay.className = 'text-muted small mt-1';
        const skillsSection = document.querySelector('.assessment-section');
        if (skillsSection) {
            skillsSection.appendChild(countDisplay);
        }
    }

    countDisplay.textContent = `${skillCount} skill(s) selected`;

    // Visual feedback
    if (skillCount > 0) {
        countDisplay.classList.remove('text-danger');
        countDisplay.classList.add('text-success');
    } else {
        countDisplay.classList.remove('text-success');
        countDisplay.classList.add('text-danger');
    }
}

/**
 * Update interest count display
 */
function updateInterestCount() {
    const selectedInterests = document.querySelectorAll('input[name="interests"]:checked');
    const interestCount = selectedInterests.length;

    // Update count display if it exists
    let countDisplay = document.getElementById('interestCount');
    if (!countDisplay) {
        countDisplay = document.createElement('div');
        countDisplay.id = 'interestCount';
        countDisplay.className = 'text-muted small mt-1';
        const interestsSection = document.querySelector('.assessment-section:last-child');
        if (interestsSection) {
            interestsSection.appendChild(countDisplay);
        }
    }

    countDisplay.textContent = `${interestCount} interest(s) selected`;
}

/**
 * Validate individual form field
 */
function validateField(event) {
    const field = event.target;
    const value = field.value.trim();

    // Remove existing error
    clearFieldError(field);

    // Field-specific validation
    if (field.hasAttribute('required') && !value) {
        showFieldError(field, 'This field is required');
        return false;
    }

    // Email validation
    if (field.type === 'email' && value) {
        const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
        if (!emailRegex.test(value)) {
            showFieldError(field, 'Please enter a valid email address');
            return false;
        }
    }

    return true;
}

/**
 * Set up form validation
 */
function setupFormValidation() {
    // Real-time validation for required fields
    const requiredFields = document.querySelectorAll('[required]');
    requiredFields.forEach(field => {
        field.addEventListener('blur', () => validateField({ target: field }));
    });
}

/**
 * Set up animations
 */
function setupAnimations() {
    // Animate elements on scroll
    const observerOptions = {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    };

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('fade-in-up');
            }
        });
    }, observerOptions);

    // Observe cards and sections
    const animatedElements = document.querySelectorAll('.card, .assessment-section, .recommendation-card');
    animatedElements.forEach(el => observer.observe(el));
}

/**
 * Set up search functionality
 */
function setupSearchFunctionality() {
    const searchInput = document.querySelector('input[type="search"], #searchQuery');
    if (searchInput) {
        searchInput.addEventListener('input', debounce(handleSearch, 300));
    }
}

/**
 * Handle search input
 */
function handleSearch(event) {
    const query = event.target.value.trim();

    if (query.length < 2) {
        // Clear search results or show default content
        return;
    }

    // Implement search logic here
    console.log('Searching for:', query);
}

/**
 * Set up progress bars animation
 */
function setupProgressBars() {
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(bar => {
        const width = bar.style.width;
        bar.style.width = '0%';

        setTimeout(() => {
            bar.style.width = width;
        }, 500);
    });
}

/**
 * Set up smooth scrolling
 */
function setupSmoothScrolling() {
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
}

/**
 * Set up back to top button
 */
function setupBackToTop() {
    // Create back to top button
    const backToTopBtn = document.createElement('button');
    backToTopBtn.innerHTML = '<i class="fas fa-arrow-up"></i>';
    backToTopBtn.className = 'btn btn-primary back-to-top';
    backToTopBtn.style.cssText = `
        position: fixed;
        bottom: 20px;
        right: 20px;
        z-index: 1000;
        display: none;
        width: 50px;
        height: 50px;
        border-radius: 50%;
        box-shadow: 0 2px 10px rgba(0,0,0,0.2);
    `;

    document.body.appendChild(backToTopBtn);

    // Show/hide button based on scroll position
    window.addEventListener('scroll', () => {
        if (window.pageYOffset > 300) {
            backToTopBtn.style.display = 'block';
        } else {
            backToTopBtn.style.display = 'none';
        }
    });

    // Scroll to top when clicked
    backToTopBtn.addEventListener('click', () => {
        window.scrollTo({
            top: 0,
            behavior: 'smooth'
        });
    });
}

/**
 * Utility function: Debounce
 */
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

/**
 * Utility function: Format percentage
 */
function formatPercentage(value) {
    return Math.round(value * 100) + '%';
}

/**
 * Utility function: Show notification
 */
function showNotification(message, type = 'info') {
    const notification = document.createElement('div');
    notification.className = `alert alert-${type} alert-dismissible fade show position-fixed`;
    notification.style.cssText = `
        top: 20px;
        right: 20px;
        z-index: 1050;
        min-width: 300px;
    `;

    notification.innerHTML = `
        ${message}
        <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
    `;

    document.body.appendChild(notification);

    // Auto-remove after 5 seconds
    setTimeout(() => {
        if (notification.parentNode) {
            notification.remove();
        }
    }, 5000);
}

/**
 * Export functions for global use
 */
window.CareerPathAdvisor = {
    showNotification,
    formatPercentage,
    validateAssessmentForm,
    updateSkillCount,
    updateInterestCount
};
