document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('prediction-form');
    const predictButton = document.getElementById('predict-button');
    const resetButton = document.getElementById('reset-button');
    const predictionResult = document.getElementById('prediction-result');

    // Reset button functionality
    resetButton.addEventListener('click', () => {
        form.reset();
        predictionResult.innerHTML = `
            <div class="text-center py-4">
                <i class="fas fa-microscope display-1 text-muted mb-3"></i>
                <h4 class="text-muted">Awaiting Analysis</h4>
                <p class="text-muted mb-0">Enter your values and click "Analyze Results"</p>
            </div>
        `;
        predictionResult.classList.remove('has-result', 'result-positive', 'result-negative');
    });

    // Predict button functionality
    predictButton.addEventListener('click', () => {
        // Validate inputs
        const serumcreatinine = parseFloat(document.getElementById('serum_creatinine').value);
        const hemoglobinn = parseFloat(document.getElementById('hemoglobin').value);
        const triglyceridee = parseFloat(document.getElementById('triglyceride').value);
        const totchole = parseFloat(document.getElementById('tot_chole').value);

        if (!serumcreatinine || !hemoglobinn || !triglyceridee || !totchole) {
            showError('Please fill in all fields with valid numbers');
            return;
        }

        // Show loading state
        predictionResult.innerHTML = `
            <div class="text-center py-4">
                <div class="spinner-border text-primary mb-3" style="width: 3rem; height: 3rem;" role="status">
                    <span class="visually-hidden">Loading...</span>
                </div>
                <h4 class="text-primary">Analyzing Results...</h4>
                <p class="text-muted mb-0">Processing your biomarkers with AI</p>
            </div>
        `;
        predictionResult.classList.add('has-result');

        // Create payload
        const payload = JSON.stringify({
            serum_creatinine: serumcreatinine,
            hemoglobin: hemoglobinn,
            triglyceride: triglyceridee,
            tot_chole: totchole
        });

        // Make API call
        fetch('http://localhost:8000/predict/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: payload,
        })
            .then(response => {
                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }
                return response.json();
            })
            .then(data => {
                console.log('Prediction received:', data.prediction);

                // Update UI based on prediction
                if (data.prediction === 0) {
                    displayResult(
                        'Risk Detected',
                        'Potential smoking and drinking habits identified based on biomarker analysis.',
                        'fas fa-exclamation-triangle',
                        'result-positive'
                    );
                } else {
                    displayResult(
                        'NO Risk Profile',
                        'Biomarkers suggest healthy lifestyle with no significant smoking/drinking patterns.',
                        'fas fa-check-circle',
                        'result-negative'
                    );
                }
            })
            .catch(error => {
                console.error('Error:', error);
                showError('Connection failed. Please ensure the server is running at http://localhost:8000');
            });
    });

    // Helper function to display results
    function displayResult(title, message, icon, resultClass) {
        predictionResult.innerHTML = `
            <div class="text-center">
                <i class="${icon} result-icon ${resultClass === 'result-positive' ? 'text-danger' : 'text-success'}"></i>
                <h3 class="mb-3">${title}</h3>
                <p class="mb-4">${message}</p>
                <div class="row mt-4">
                    <div class="col-6">
                        <div class="bg-dark rounded p-3">
                            <small class="text-muted d-block">Recommendation</small>
                            <span class="text-white">Consult healthcare provider</span>
                        </div>
                    </div>
                    <div class="col-6">
                        <div class="bg-dark rounded p-3">
                            <small class="text-muted d-block">Confidence</small>
                            <span class="text-white">AI Model v2.1</span>
                        </div>
                    </div>
                </div>
            </div>
        `;
        predictionResult.classList.remove('result-positive', 'result-negative');
        predictionResult.classList.add('has-result', resultClass);
    }

    // Helper function to show errors
    function showError(message) {
        predictionResult.innerHTML = `
            <div class="text-center py-4">
                <i class="fas fa-exclamation-circle result-icon text-warning"></i>
                <h4 class="text-warning">Error</h4>
                <p class="text-muted">${message}</p>
            </div>
        `;
        predictionResult.classList.remove('result-positive', 'result-negative');
        predictionResult.classList.add('has-result');
    }

    // Add input validation
    const inputs = document.querySelectorAll('input[type="number"]');
    inputs.forEach(input => {
        input.addEventListener('input', (e) => {
            if (e.target.value < 0) {
                e.target.value = 0;
            }
        });
    });
});