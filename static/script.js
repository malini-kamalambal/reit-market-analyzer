document.addEventListener('DOMContentLoaded', () => {
    const btnRun = document.getElementById('btn-run');
    const queryInput = document.getElementById('query-input');
    const resultsSection = document.getElementById('results-section');
    const analysisOutput = document.getElementById('analysis-output');
    const exampleItems = document.querySelectorAll('.example-list li');

    // Populate query from examples
    exampleItems.forEach(item => {
        item.addEventListener('click', () => {
            const queryText = item.querySelector('p').textContent;
            queryInput.value = queryText;
            queryInput.focus();
        });
    });

    // Tab Switching Logic
    const navResearch = document.getElementById('nav-research');
    const navCritique = document.getElementById('nav-critique');
    const viewResearch = document.getElementById('view-research');
    const viewCritique = document.getElementById('view-critique');

    if (navResearch && navCritique && viewResearch && viewCritique) {
        navResearch.addEventListener('click', (e) => {
            e.preventDefault();
            navResearch.classList.add('active');
            navCritique.classList.remove('active');
            viewResearch.classList.remove('hidden');
            viewCritique.classList.add('hidden');
        });

        navCritique.addEventListener('click', (e) => {
            e.preventDefault();
            navCritique.classList.add('active');
            navResearch.classList.remove('active');
            viewCritique.classList.remove('hidden');
            viewResearch.classList.add('hidden');
        });
    }

    // Run Analysis
    btnRun.addEventListener('click', async () => {
        const query = queryInput.value.trim();
        if (!query) {
            alert('Please enter a query or select an example.');
            return;
        }

        // Show loading state
        btnRun.disabled = true;
        btnRun.textContent = 'Analyzing...';
        
        // Reset results
        resultsSection.classList.add('hidden');
        
        try {
            const response = await fetch('/api/query', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ prompt: query })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            // Render results using marked.js
            analysisOutput.innerHTML = marked.parse(data.report);
            
            const auditOutput = document.getElementById('audit-output');
            if (auditOutput && data.audit) {
                auditOutput.innerHTML = marked.parse(data.audit);
            } else if (auditOutput) {
                auditOutput.innerHTML = 'No audit feedback available.';
            }
            
            // Auto-switch to Research view to show results
            navResearch.classList.add('active');
            navCritique.classList.remove('active');
            viewResearch.classList.remove('hidden');
            viewCritique.classList.add('hidden');

            // Show results section
            resultsSection.classList.remove('hidden');
            
            // Smooth scroll to results
            resultsSection.scrollIntoView({ behavior: 'smooth' });

        } catch (error) {
            console.error('Error during analysis:', error);
            alert('An error occurred during analysis. Please try again.');
        } finally {
            // Reset button state
            btnRun.disabled = false;
            btnRun.textContent = 'Run Analysis';
        }
    });

    // Simulate random network activity movements
    const progressBars = document.querySelectorAll('.progress');
    setInterval(() => {
        progressBars.forEach(bar => {
            const currentWidth = parseInt(bar.style.width);
            const delta = Math.floor(Math.random() * 11) - 5; // -5 to +5
            let newWidth = currentWidth + delta;
            newWidth = Math.max(10, Math.min(95, newWidth)); // Keep between 10% and 95%
            bar.style.width = `${newWidth}%`;
        });
    }, 3000);
});
