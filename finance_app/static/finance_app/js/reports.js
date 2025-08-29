// Additional chart configurations and interactivity
document.addEventListener('DOMContentLoaded', function() {
    // Add budget progress bar animations
    const progressBars = document.querySelectorAll('.progress-bar');
    progressBars.forEach(bar => {
        bar.style.transition = 'width 1s ease-in-out';
    });
    
    // Add export button functionality
    const exportButtons = document.querySelectorAll('.export-btn');
    exportButtons.forEach(btn => {
        btn.addEventListener('click', function() {
            const format = this.dataset.format;
            // Handle export logic
        });
    });
});