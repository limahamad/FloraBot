// main.js - Improved implementation for the Tomato Management App with real data visualization

// Global variables
let sessionId = null;
let currentState = null;
let chartData = null;
let growthChart = null;
let growthResultsChart = null;
let fertilizerChart = null;
let irrigationChart = null;
let soilChart = null;
let chartsInitialized = false; // Track whether charts have been initialized
let simulationInProgress = false; // Track if a simulation is running

// Color palette for charts
const chartColors = {
    fruitWeight: {
        border: '#FF6384',
        background: 'rgba(255, 99, 132, 0.1)'
    },
    biomass: {
        border: '#36A2EB',
        background: 'rgba(54, 162, 235, 0.1)'
    },
    fertilizer: {
        border: '#9966FF',
        background: 'rgba(153, 102, 255, 0.6)'
    },
    irrigation: {
        border: '#36A2EB',
        background: 'rgba(54, 162, 235, 0.6)'
    },
    soilN: {
        border: '#FF9F40',
        background: 'rgba(255, 159, 64, 0.1)'
    },
    soilWater: {
        border: '#36A2EB',
        background: 'rgba(54, 162, 235, 0.1)'
    },
    waterStress: {
        border: '#FF6384',
        background: 'rgba(255, 99, 132, 0)'
    }
};

// Helper functions
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', { 
        year: 'numeric', 
        month: 'long', 
        day: 'numeric' 
    });
}

function showLoading(message = "Processing your request...") {
    document.getElementById('loading-message').textContent = message;
    document.getElementById('loading-modal').style.display = 'flex';
}

function hideLoading() {
    document.getElementById('loading-modal').style.display = 'none';
}

function showError(message) {
    console.error("App Error:", message);
    document.getElementById('error-message').textContent = message;
    document.getElementById('error-modal').style.display = 'flex';
}

// Show a success message
function showSuccess(message) {
    const toastDiv = document.createElement('div');
    toastDiv.style.position = 'fixed';
    toastDiv.style.bottom = '20px';
    toastDiv.style.right = '20px';
    toastDiv.style.backgroundColor = '#4CAF50';
    toastDiv.style.color = 'white';
    toastDiv.style.padding = '15px';
    toastDiv.style.borderRadius = '4px';
    toastDiv.style.zIndex = '9999';
    toastDiv.style.boxShadow = '0 2px 5px rgba(0,0,0,0.2)';
    toastDiv.innerHTML = message;
    document.body.appendChild(toastDiv);
    
    setTimeout(() => {
        toastDiv.style.opacity = '0';
        toastDiv.style.transition = 'opacity 0.5s';
        setTimeout(() => document.body.removeChild(toastDiv), 500);
    }, 3000);
}

// Safety function to check if an element exists
function elementExists(elementId) {
    return document.getElementById(elementId) !== null;
}

// Safe function to get canvas context
function getCanvasContext(elementId) {
    try {
        const canvas = document.getElementById(elementId);
        if (!canvas) {
            console.warn(`Canvas element ${elementId} not found`);
            return null;
        }
        return canvas.getContext('2d');
    } catch (error) {
        console.error(`Error getting context for ${elementId}:`, error);
        return null;
    }
}

// Initialize the app
document.addEventListener('DOMContentLoaded', function() {
    console.log("DOM loaded, initializing app...");
    // Set current date
    const today = new Date();
    document.getElementById('current-date-display').textContent = formatDate(today);
    
    // Set default planting date to today
    if (elementExists('planting-date')) {
        document.getElementById('planting-date').valueAsDate = today;
    }
    if (elementExists('modal-planting-date')) {
        document.getElementById('modal-planting-date').valueAsDate = today;
    }

    // Initialize event listeners
    initEventListeners();
    
    // Initialize charts with empty data
    setTimeout(() => {
        try {
            initCharts();
            chartsInitialized = true;
            console.log("Charts initialized and ready for real data");
        } catch (error) {
            console.error("Error initializing charts:", error);
            showError("Failed to initialize charts. Please reload the page.");
        }
    }, 500);
    
    // Remove debug functionality - comment out or remove the debug button
    const debugButton = document.querySelector('button[onclick="window.debugLoadCharts()"]');
    if (debugButton && debugButton.parentNode) {
        debugButton.parentNode.style.display = 'none';
    }
});

function initEventListeners() {
    try {
        console.log("Initializing event listeners...");
        // Tab navigation
        document.querySelectorAll('.nav-menu li').forEach(item => {
            item.addEventListener('click', function() {
                const targetTab = this.dataset.tab;
                document.querySelectorAll('.nav-menu li').forEach(li => li.classList.remove('active'));
                document.querySelectorAll('.tab-content').forEach(tab => tab.classList.remove('active'));
                
                this.classList.add('active');
                document.getElementById(targetTab).classList.add('active');
                
                // If switching to results tab, refresh charts
                if (targetTab === 'results' && chartData) {
                    try {
                        console.log("Updating results charts due to tab switch");
                        setTimeout(() => updateResultsCharts(chartData), 100);
                    } catch (error) {
                        console.error("Error updating results charts on tab switch:", error);
                    }
                }
            });
        });

        // Sidebar toggle
        if (elementExists('sidebar-toggle')) {
            document.getElementById('sidebar-toggle').addEventListener('click', function() {
                document.querySelector('.app-container').classList.toggle('sidebar-collapsed');
            });
        }

        // Session buttons
        if (elementExists('new-session-btn')) {
            document.getElementById('new-session-btn').addEventListener('click', function() {
                document.getElementById('new-season-modal').style.display = 'flex';
            });
        }

        if (elementExists('start-season-btn')) {
            document.getElementById('start-season-btn').addEventListener('click', startNewSeason);
        }
        
        if (elementExists('confirm-new-season-btn')) {
            document.getElementById('confirm-new-season-btn').addEventListener('click', startNewSeason);
        }

        // Close modal buttons
        document.querySelectorAll('.close, .close-modal').forEach(button => {
            button.addEventListener('click', function() {
                document.querySelectorAll('.modal').forEach(modal => {
                    modal.style.display = 'none';
                });
            });
        });

        // Dashboard buttons
        if (elementExists('get-recommendation-btn')) {
            document.getElementById('get-recommendation-btn').addEventListener('click', getRecommendation);
        }
        
        if (elementExists('advance-7-days-btn')) {
            document.getElementById('advance-7-days-btn').addEventListener('click', function() {
                advanceSimulation(7, true);
            });
        }
        
        if (elementExists('run-simulation-btn')) {
            document.getElementById('run-simulation-btn').addEventListener('click', function() {
                const simTab = document.querySelector('.nav-menu li[data-tab="simulation"]');
                if (simTab) simTab.click();
            });
        }

        // Manual data entry form
        if (elementExists('manual-entry-form')) {
            document.getElementById('manual-entry-form').addEventListener('submit', function(e) {
                e.preventDefault();
                updateCropState();
            });
        }

        // Recommendation tab buttons
        if (elementExists('rec-get-recommendation-btn')) {
            document.getElementById('rec-get-recommendation-btn').addEventListener('click', getRecommendation);
        }
        
        if (elementExists('apply-recommendations-btn')) {
            document.getElementById('apply-recommendations-btn').addEventListener('click', function() {
                advanceSimulation(7, true);
            });
        }
        
        if (elementExists('advance-without-btn')) {
            document.getElementById('advance-without-btn').addEventListener('click', function() {
                advanceSimulation(7, false);
            });
        }

        // Simulation tab buttons
        if (elementExists('start-simulation-btn')) {
            document.getElementById('start-simulation-btn').addEventListener('click', runFullSimulation);
        }

        // Results tab buttons
        if (elementExists('generate-report-btn')) {
            document.getElementById('generate-report-btn').addEventListener('click', generateReport);
        }
        
        if (elementExists('download-data-btn')) {
            document.getElementById('download-data-btn').addEventListener('click', downloadData);
        }
        
        if (elementExists('print-report-btn')) {
            document.getElementById('print-report-btn').addEventListener('click', printReport);
        }
        
        if (elementExists('download-report-btn')) {
            document.getElementById('download-report-btn').addEventListener('click', downloadReportPDF);
        }
        
        console.log("Event listeners initialized successfully");
    } catch (error) {
        console.error("Error initializing event listeners:", error);
        showError("Failed to initialize interface. Please reload the page.");
    }
}

function initCharts() {
    console.log("Initializing charts for real data visualization...");
    
    // Initialize dashboard growth chart
    if (elementExists('growth-chart')) {
        console.log("Initializing growth chart...");
        const growthCtx = getCanvasContext('growth-chart');
        if (growthCtx) {
            growthChart = new Chart(growthCtx, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [
                        {
                            label: 'Fruit Weight (g/m²)',
                            data: [],
                            borderColor: chartColors.fruitWeight.border,
                            backgroundColor: chartColors.fruitWeight.background,
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 5,
                            borderWidth: 2
                        },
                        {
                            label: 'Biomass (g/m²)',
                            data: [],
                            borderColor: chartColors.biomass.border,
                            backgroundColor: chartColors.biomass.background,
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 5,
                            borderWidth: 2
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 1000,
                        easing: 'easeOutQuart'
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: 'Weight (g/m²)',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                callback: function(value) {
                                    return value + ' g/m²';
                                },
                                font: {
                                    size: 11
                                }
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: 'Date',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                font: {
                                    size: 10
                                },
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    },
                    plugins: {
                        legend: {
                            position: 'top',
                            labels: {
                                usePointStyle: true,
                                font: {
                                    size: 12
                                },
                                padding: 15
                            }
                        },
                        title: {
                            display: true,
                            text: 'Tomato Growth Progress (Real-time Model Data)',
                            font: {
                                size: 14,
                                weight: 'bold'
                            },
                            padding: {
                                top: 10,
                                bottom: 10
                            }
                        },
                        tooltip: {
                            mode: 'index',
                            intersect: false,
                            backgroundColor: 'rgba(0, 0, 0, 0.7)',
                            padding: 10,
                            cornerRadius: 4,
                            callbacks: {
                                label: function(context) {
                                    return context.dataset.label + ': ' + context.raw.toFixed(2) + ' g/m²';
                                },
                                title: function(tooltipItems) {
                                    return 'Date: ' + tooltipItems[0].label;
                                }
                            }
                        }
                    }
                }
            });
        } else {
            console.warn("Could not initialize growth chart - context not available");
        }
    }

    // Initialize results charts
    initResultsCharts();
    
    console.log("Charts initialization completed");
}

function initResultsCharts() {
    // Results - Growth chart
    if (elementExists('growth-results-chart')) {
        console.log("Initializing growth results chart...");
        const growthResultsCtx = getCanvasContext('growth-results-chart');
        if (growthResultsCtx) {
            growthResultsChart = new Chart(growthResultsCtx, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [
                        {
                            label: 'Fruit Weight (g/m²)',
                            data: [],
                            borderColor: chartColors.fruitWeight.border,
                            backgroundColor: chartColors.fruitWeight.background,
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 5,
                            borderWidth: 2
                        },
                        {
                            label: 'Biomass (g/m²)',
                            data: [],
                            borderColor: chartColors.biomass.border,
                            backgroundColor: chartColors.biomass.background,
                            fill: true,
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 5,
                            borderWidth: 2
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 1000,
                        easing: 'easeOutQuart'
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: 'Weight (g/m²)',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                callback: function(value) {
                                    return value + ' g/m²';
                                },
                                font: {
                                    size: 11
                                }
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: 'Date',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                font: {
                                    size: 10
                                },
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'Tomato Growth Over Time (Model Simulation)',
                            font: {
                                size: 14,
                                weight: 'bold'
                            },
                            padding: {
                                top: 10,
                                bottom: 10
                            }
                        },
                        legend: {
                            position: 'top',
                            labels: {
                                usePointStyle: true,
                                font: {
                                    size: 12
                                },
                                padding: 15
                            }
                        },
                        tooltip: {
                            mode: 'index',
                            intersect: false,
                            backgroundColor: 'rgba(0, 0, 0, 0.7)',
                            padding: 10,
                            cornerRadius: 4,
                            callbacks: {
                                label: function(context) {
                                    return context.dataset.label + ': ' + context.raw.toFixed(2) + ' g/m²';
                                },
                                title: function(tooltipItems) {
                                    return 'Date: ' + tooltipItems[0].label;
                                }
                            }
                        }
                    }
                }
            });
        } else {
            console.warn("Could not initialize growth results chart - context not available");
        }
    }

    // Fertilizer chart
    if (elementExists('fertilizer-chart')) {
        console.log("Initializing fertilizer chart...");
        const fertilizerCtx = getCanvasContext('fertilizer-chart');
        if (fertilizerCtx) {
            fertilizerChart = new Chart(fertilizerCtx, {
                type: 'bar',
                data: {
                    labels: [],
                    datasets: [
                        {
                            label: 'Fertilizer (g/m²)',
                            data: [],
                            backgroundColor: chartColors.fertilizer.background,
                            borderColor: chartColors.fertilizer.border,
                            borderWidth: 1,
                            borderRadius: 3
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 1000,
                        easing: 'easeOutQuart'
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: 'Fertilizer (g/m²)',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                callback: function(value) {
                                    return value + ' g/m²';
                                },
                                font: {
                                    size: 11
                                }
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: 'Date',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                font: {
                                    size: 10
                                },
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'Fertilizer Applications (Model Recommendations)',
                            font: {
                                size: 14,
                                weight: 'bold'
                            },
                            padding: {
                                top: 10,
                                bottom: 10
                            }
                        },
                        legend: {
                            display: false
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.7)',
                            padding: 10,
                            cornerRadius: 4,
                            callbacks: {
                                label: function(context) {
                                    return 'Fertilizer: ' + context.raw.toFixed(2) + ' g/m²';
                                },
                                title: function(tooltipItems) {
                                    return 'Date: ' + tooltipItems[0].label;
                                }
                            }
                        }
                    }
                }
            });
        } else {
            console.warn("Could not initialize fertilizer chart - context not available");
        }
    }

    // Irrigation chart
    if (elementExists('irrigation-chart')) {
        console.log("Initializing irrigation chart...");
        const irrigationCtx = getCanvasContext('irrigation-chart');
        if (irrigationCtx) {
            irrigationChart = new Chart(irrigationCtx, {
                type: 'bar',
                data: {
                    labels: [],
                    datasets: [
                        {
                            label: 'Irrigation (mm)',
                            data: [],
                            backgroundColor: chartColors.irrigation.background,
                            borderColor: chartColors.irrigation.border,
                            borderWidth: 1,
                            borderRadius: 3
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 1000,
                        easing: 'easeOutQuart'
                    },
                    scales: {
                        y: {
                            beginAtZero: true,
                            title: {
                                display: true,
                                text: 'Irrigation (mm)',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                callback: function(value) {
                                    return value + ' mm';
                                },
                                font: {
                                    size: 11
                                }
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: 'Date',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                font: {
                                    size: 10
                                },
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'Irrigation Applications (Model Recommendations)',
                            font: {
                                size: 14,
                                weight: 'bold'
                            },
                            padding: {
                                top: 10,
                                bottom: 10
                            }
                        },
                        legend: {
                            display: false
                        },
                        tooltip: {
                            backgroundColor: 'rgba(0, 0, 0, 0.7)',
                            padding: 10,
                            cornerRadius: 4,
                            callbacks: {
                                label: function(context) {
                                    return 'Irrigation: ' + context.raw.toFixed(2) + ' mm';
                                },
                                title: function(tooltipItems) {
                                    return 'Date: ' + tooltipItems[0].label;
                                }
                            }
                        }
                    }
                }
            });
        } else {
            console.warn("Could not initialize irrigation chart - context not available");
        }
    }

    // Soil conditions chart
    if (elementExists('soil-chart')) {
        console.log("Initializing soil chart...");
        const soilCtx = getCanvasContext('soil-chart');
        if (soilCtx) {
            soilChart = new Chart(soilCtx, {
                type: 'line',
                data: {
                    labels: [],
                    datasets: [
                        {
                            label: 'Soil Nitrogen (kg/ha)',
                            data: [],
                            borderColor: chartColors.soilN.border,
                            backgroundColor: chartColors.soilN.background,
                            yAxisID: 'y',
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 5,
                            borderWidth: 2
                        },
                        {
                            label: 'Soil Water (mm)',
                            data: [],
                            borderColor: chartColors.soilWater.border,
                            backgroundColor: chartColors.soilWater.background,
                            yAxisID: 'y',
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 5,
                            borderWidth: 2
                        },
                        {
                            label: 'Water Stress (0-1)',
                            data: [],
                            borderColor: chartColors.waterStress.border,
                            backgroundColor: chartColors.waterStress.background,
                            yAxisID: 'y1',
                            tension: 0.4,
                            pointRadius: 3,
                            pointHoverRadius: 5,
                            borderWidth: 2,
                            borderDash: [5, 5]
                        }
                    ]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    animation: {
                        duration: 1000,
                        easing: 'easeOutQuart'
                    },
                    scales: {
                        y: {
                            type: 'linear',
                            display: true,
                            position: 'left',
                            title: {
                                display: true,
                                text: 'Soil N (kg/ha) / Soil Water (mm)',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            grid: {
                                color: 'rgba(0, 0, 0, 0.05)'
                            }
                        },
                        y1: {
                            type: 'linear',
                            display: true,
                            position: 'right',
                            min: 0,
                            max: 1,
                            title: {
                                display: true,
                                text: 'Water Stress (0-1)',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            grid: {
                                drawOnChartArea: false,
                                color: 'rgba(255, 99, 132, 0.1)'
                            }
                        },
                        x: {
                            title: {
                                display: true,
                                text: 'Date',
                                font: {
                                    weight: 'bold',
                                    size: 12
                                }
                            },
                            ticks: {
                                font: {
                                    size: 10
                                },
                                maxRotation: 45,
                                minRotation: 45
                            }
                        }
                    },
                    plugins: {
                        title: {
                            display: true,
                            text: 'Soil Conditions Over Time (Model Simulation)',
                            font: {
                                size: 14,
                                weight: 'bold'
                            },
                            padding: {
                                top: 10,
                                bottom: 10
                            }
                        },
                        legend: {
                            position: 'top',
                            labels: {
                                usePointStyle: true,
                                font: {
                                    size: 12
                                },
                                padding: 15
                            }
                        },
                        tooltip: {
                            mode: 'index',
                            intersect: false,
                            backgroundColor: 'rgba(0, 0, 0, 0.7)',
                            padding: 10,
                            cornerRadius: 4,
                            callbacks: {
                                label: function(context) {
                                    if (context.dataset.label === 'Soil Nitrogen (kg/ha)') {
                                        return context.dataset.label + ': ' + context.raw.toFixed(2) + ' kg/ha';
                                    } else if (context.dataset.label === 'Soil Water (mm)') {
                                        return context.dataset.label + ': ' + context.raw.toFixed(2) + ' mm';
                                    } else {
                                        return context.dataset.label + ': ' + context.raw.toFixed(2);
                                    }
                                },
                                title: function(tooltipItems) {
                                    return 'Date: ' + tooltipItems[0].label;
                                }
                            }
                        }
                    }
                }
            });
        } else {
            console.warn("Could not initialize soil chart - context not available");
        }
    }
}

async function startNewSeason() {
    const plantingDateField = elementExists('modal-planting-date') ? 
                              document.getElementById('modal-planting-date') : 
                              document.getElementById('planting-date');
    
    if (!plantingDateField || !plantingDateField.value) {
        showError("Please select a planting date");
        return;
    }
    
    const plantingDate = plantingDateField.value;
    
    showLoading("Initializing new growing season with model data...");
    
    try {
        const response = await fetch('/api/init', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                planting_date: plantingDate
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            console.log("New season started successfully with real model data:", data);
            sessionId = data.session_id;
            
            if (elementExists('session-id')) {
                document.getElementById('session-id').textContent = sessionId;
            }
            
            updateCurrentState(data.current_state);
            
            // Store real chart data from model
            if (data.chart_data) {
                chartData = data.chart_data;
                updateCharts();
            }
            
            // Enable buttons
            document.querySelectorAll('[disabled]').forEach(element => {
                element.removeAttribute('disabled');
            });
            
            // Close modal if open
            document.getElementById('new-season-modal').style.display = 'none';
            
            // Make sure charts are initialized
            if (!chartsInitialized) {
                try {
                    initCharts();
                    chartsInitialized = true;
                } catch (error) {
                    console.error("Error initializing charts:", error);
                }
            }
            
            // Reset charts
            resetCharts();

            // Fetch initial recommendation
            getRecommendation();
            
            showSuccess("New growing season started successfully");
        } else {
            showError(data.error || "Failed to start new season");
        }
    } catch (error) {
        console.error("Network error in startNewSeason:", error);
        showError("Network error: " + error.message);
    } finally {
        hideLoading();
    }
}

function updateCurrentState(state) {
    if (!state) {
        console.warn("Cannot update state: state data is null or undefined");
        return;
    }
    
    currentState = state;
    
    // Update dashboard display
    try {
        if (elementExists('growth-stage')) {
            document.getElementById('growth-stage').textContent = state.growth_stage.toFixed(2);
        }
        
        if (elementExists('fruit-weight')) {
            document.getElementById('fruit-weight').textContent = state.fruit_weight.toFixed(2);
        }
        
        if (elementExists('biomass')) {
            document.getElementById('biomass').textContent = state.biomass.toFixed(2);
        }
        
        if (elementExists('soil-n')) {
            document.getElementById('soil-n').textContent = state.soil_n.toFixed(2);
        }
        
        if (elementExists('soil-water')) {
            document.getElementById('soil-water').textContent = state.soil_water.toFixed(2);
        }
        
        if (elementExists('water-stress')) {
            document.getElementById('water-stress').textContent = state.water_stress.toFixed(2);
        }
        
        if (elementExists('days-since-planting')) {
            document.getElementById('days-since-planting').textContent = state.days_since_planting;
        }
        
        // Update growth stage progress bar
        if (elementExists('growth-stage-bar')) {
            const progressPercentage = (state.growth_stage / 2.0) * 100;
            document.getElementById('growth-stage-bar').style.width = `${progressPercentage}%`;
            
            // Change color based on stage
            let barColor;
            if (state.growth_stage < 0.5) {
                barColor = '#4CAF50'; // Vegetative - Green
            } else if (state.growth_stage < 1.5) {
                barColor = '#FF9800'; // Fruiting - Orange
            } else {
                barColor = '#F44336'; // Ripening - Red
            }
            document.getElementById('growth-stage-bar').style.backgroundColor = barColor;
        }
        
        // Update manual entry form
        if (elementExists('manual-growth-stage')) {
            document.getElementById('manual-growth-stage').value = state.growth_stage;
        }
        
        if (elementExists('manual-fruit-weight')) {
            document.getElementById('manual-fruit-weight').value = state.fruit_weight;
        }
        
        if (elementExists('manual-biomass')) {
            document.getElementById('manual-biomass').value = state.biomass;
        }
        
        if (elementExists('manual-soil-n')) {
            document.getElementById('manual-soil-n').value = state.soil_n;
        }
        
        if (elementExists('manual-soil-water')) {
            document.getElementById('manual-soil-water').value = state.soil_water;
        }
        
        if (elementExists('manual-water-stress')) {
            document.getElementById('manual-water-stress').value = state.water_stress;
        }
        
        if (elementExists('manual-days-since-planting')) {
            document.getElementById('manual-days-since-planting').value = state.days_since_planting;
        }
    } catch (error) {
        console.error("Error updating UI with current state:", error);
    }
}

async function getRecommendation() {
    if (!sessionId) {
        showError("No active session. Please start a new season first.");
        return;
    }
    
    showLoading("Getting AI recommendations based on model data...");
    
    try {
        const response = await fetch(`/api/recommendation?session_id=${sessionId}`);
        const data = await response.json();
        
        if (data.success) {
            const rec = data.recommendation;
            
            // Store real chart data from model
            if (data.chart_data) {
                chartData = data.chart_data;
                updateCharts();
            }
            
            // Update recommendation displays
            if (elementExists('fertilizer-recommendation')) {
                document.getElementById('fertilizer-recommendation').innerHTML = `
                    <div class="recommendation-content">
                        <div class="recommendation-header">
                            <div class="rec-status ${rec.fert_action > 0 ? 'status-needed' : 'status-ok'}">
                                ${rec.fert_action > 0 ? 'Application Needed' : 'No Application Needed'}
                            </div>
                            <div class="rec-growth-stage">
                                Crop Growth Stage: ${rec.growth_stage.toFixed(2)} / 2.0
                            </div>
                        </div>
                        <div class="recommendation-body">
                            <div class="rec-amount">
                                <span class="rec-label">Recommended Amount:</span>
                                <span class="rec-value">${rec.fertilizer_amount.toFixed(1)} g/m²</span>
                                <span class="rec-value-secondary">(${rec.fertilizer_amount_per_ha.toFixed(1)} kg/ha)</span>
                            </div>
                            <div class="rec-reasoning">
                                <span class="rec-label">Reasoning:</span>
                                <span class="rec-text">${rec.fert_reasoning}</span>
                            </div>
                            <div class="rec-soil-status">
                                <span class="rec-label">Current Soil N:</span>
                                <span class="rec-value">${rec.soil_n.toFixed(1)} kg/ha</span>
                            </div>
                        </div>
                    </div>
                `;
            }
            
            if (elementExists('irrigation-recommendation')) {
                document.getElementById('irrigation-recommendation').innerHTML = `
                    <div class="recommendation-content">
                        <div class="recommendation-header">
                            <div class="rec-status ${rec.water_stress > 0.3 ? 'status-needed' : 'status-ok'}">
                                ${rec.water_stress > 0.3 ? 'Irrigation Needed' : 'Water Status Good'}
                            </div>
                            <div class="rec-stress-level">
                                Water Stress: ${rec.water_stress.toFixed(2)} / 1.0
                            </div>
                        </div>
                        <div class="recommendation-body">
                            <div class="rec-amount">
                                <span class="rec-label">Recommended Amount:</span>
                                <span class="rec-value">${rec.irrigation_amount.toFixed(1)} mm</span>
                            </div>
                            <div class="rec-reasoning">
                                <span class="rec-label">Reasoning:</span>
                                <span class="rec-text">${rec.irr_reasoning}</span>
                            </div>
                            <div class="rec-soil-status">
                                <span class="rec-label">Current Soil Water:</span>
                                <span class="rec-value">${rec.soil_water.toFixed(1)} mm</span>
                            </div>
                        </div>
                    </div>
                `;
            }
            
            // Update current state with recommendation data
            updateCurrentState({
                growth_stage: rec.growth_stage,
                fruit_weight: rec.fruit_weight,
                biomass: rec.biomass,
                soil_n: rec.soil_n,
                soil_water: rec.soil_water,
                water_stress: rec.water_stress,
                days_since_planting: rec.days_since_planting,
                current_date: rec.day
            });
            
            showSuccess("Recommendations updated successfully");
        } else {
            showError(data.error || "Failed to get recommendations from model");
        }
    } catch (error) {
        console.error("Network error in getRecommendation:", error);
        showError("Network error: " + error.message);
    } finally {
        hideLoading();
    }
}

async function updateCropState() {
    if (!sessionId) {
        showError("No active session. Please start a new season first.");
        return;
    }
    
    const manualData = {
        session_id: sessionId,
        growth_stage: document.getElementById('manual-growth-stage').value,
        fruit_weight: document.getElementById('manual-fruit-weight').value,
        biomass: document.getElementById('manual-biomass').value,
        soil_n: document.getElementById('manual-soil-n').value,
        soil_water: document.getElementById('manual-soil-water').value,
        water_stress: document.getElementById('manual-water-stress').value,
        days_since_planting: document.getElementById('manual-days-since-planting').value
    };
    
    showLoading("Updating crop state in model...");
    
    try {
        const response = await fetch('/api/update-crop', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(manualData)
        });
        
        const data = await response.json();
        
        if (data.success) {
            updateCurrentState(data.current_state);
            
            // Store real chart data from model
            if (data.chart_data) {
                chartData = data.chart_data;
                updateCharts();
            }
            
            showSuccess("Crop state updated successfully");
            
            // Refresh recommendations based on new state
            getRecommendation();
        } else {
            showError(data.error || "Failed to update crop state in model");
        }
    } catch (error) {
        console.error("Network error in updateCropState:", error);
        showError("Network error: " + error.message);
    } finally {
        hideLoading();
    }
}

async function advanceSimulation(days, applyRecommendation) {
    if (!sessionId) {
        showError("No active session. Please start a new season first.");
        return;
    }
    
    showLoading(`Advancing model simulation by ${days} days...`);
    
    try {
        const response = await fetch('/api/advance', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId,
                days: days,
                apply_recommendation: applyRecommendation
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            // Update current state with real model data
            updateCurrentState({
                growth_stage: data.result.growth_stage,
                fruit_weight: data.result.fruit_weight,
                biomass: data.result.biomass,
                soil_n: data.result.soil_n,
                soil_water: data.result.soil_water,
                water_stress: data.result.water_stress,
                days_since_planting: data.result.days_since_planting,
                current_date: data.result.day
            });
            
            // Update date display
            if (elementExists('current-date-display')) {
                document.getElementById('current-date-display').textContent = 
                    formatDate(data.result.day);
            }
            
            // Store real chart data from model
            if (data.chart_data) {
                chartData = data.chart_data;
                updateCharts();
                
                // Also update results charts in case they're visible
                updateResultsCharts(data.chart_data);
            } else {
                // Fallback to fetch history if chart data not included
                await fetchHistoryAndChartData();
            }
            
            showSuccess(`Advanced by ${days} days successfully`);
            
            // Get new recommendations based on model
            getRecommendation();
        } else {
            showError(data.error || "Failed to advance simulation in model");
        }
    } catch (error) {
        console.error("Network error in advanceSimulation:", error);
        showError("Network error: " + error.message);
    } finally {
        hideLoading();
    }
}

async function runFullSimulation() {
    if (!sessionId) {
        showError("No active session. Please start a new season first.");
        return;
    }
    
    if (simulationInProgress) {
        showError("A simulation is already in progress. Please wait for it to complete.");
        return;
    }
    
    const interval = parseInt(document.getElementById('interval-days').value || "7");
    const applyRecommendations = document.getElementById('apply-recommendations-check').checked;
    
    showLoading("Running full season simulation with model...");
    simulationInProgress = true;
    
    if (elementExists('simulation-status')) {
        document.getElementById('simulation-status').innerHTML = `
            <div class="status-message">
                <i class="fas fa-spinner fa-spin"></i>
                <p>Simulating full growing season using crop model...</p>
            </div>
        `;
    }
    
    try {
        const response = await fetch('/api/simulate-season', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                session_id: sessionId,
                interval: interval,
                apply_recommendations: applyRecommendations
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            console.log("Model simulation completed successfully:", data);
            const results = data.results;
            
            // Store the chart data for later use
            chartData = data.chart_data;
            
            // Update simulation status
            if (elementExists('simulation-status')) {
                document.getElementById('simulation-status').innerHTML = `
                    <div class="status-message status-success">
                        <i class="fas fa-check-circle"></i>
                        <p>Model simulation completed successfully in ${results.days_simulated} days</p>
                    </div>
                `;
            }
            
            // Show results container
            if (elementExists('simulation-results-container')) {
                document.getElementById('simulation-results-container').style.display = 'block';
            }
            
            // Update summary values with real model data
            if (elementExists('final-fruit-weight')) {
                document.getElementById('final-fruit-weight').textContent = results.final_fruit_weight.toFixed(2);
            }
            
            if (elementExists('final-biomass')) {
                document.getElementById('final-biomass').textContent = results.final_biomass.toFixed(2);
            }
            
            if (elementExists('days-to-harvest')) {
                document.getElementById('days-to-harvest').textContent = results.days_to_harvest;
            }
            
            if (elementExists('total-fertilizer')) {
                document.getElementById('total-fertilizer').textContent = results.total_fertilizer.toFixed(2);
            }
            
            if (elementExists('total-water')) {
                document.getElementById('total-water').textContent = results.total_irrigation.toFixed(2);
            }
            
            // Calculate N efficiency (g fruit / g fertilizer)
            const n_efficiency = results.total_fertilizer > 0 ? 
                (results.final_fruit_weight / results.total_fertilizer).toFixed(2) : "N/A";
            
            if (elementExists('n-efficiency')) {
                document.getElementById('n-efficiency').textContent = n_efficiency;
            }
            
            // Enable report and download buttons
            if (elementExists('generate-report-btn')) {
                document.getElementById('generate-report-btn').removeAttribute('disabled');
            }
            
            if (elementExists('download-data-btn')) {
                document.getElementById('download-data-btn').removeAttribute('disabled');
            }
            
            // Make sure charts are initialized before we update them
            if (!chartsInitialized) {
                initCharts();
                chartsInitialized = true;
            }
            
            // Intentionally update charts BEFORE switching tabs
            updateResultsCharts(chartData);
            
            // Trigger a tab switch to ensure charts are visible 
            setTimeout(() => {
                // Switch to the results tab
                const resultsTab = document.querySelector('.nav-menu li[data-tab="results"]');
                if (resultsTab) {
                    resultsTab.click();
                    
                    // After tab switch, force chart update again to ensure they render
                    setTimeout(() => {
                        console.log("Forcing chart update after tab switch");
                        updateResultsCharts(chartData);
                    }, 200);
                }
            }, 500);
            
            showSuccess("Full season simulation completed successfully");
            
        } else {
            if (elementExists('simulation-status')) {
                document.getElementById('simulation-status').innerHTML = `
                    <div class="status-message status-error">
                        <i class="fas fa-exclamation-circle"></i>
                        <p>Model simulation failed: ${data.error || "Unknown error"}</p>
                    </div>
                `;
            }
            showError(data.error || "Failed to run model simulation");
        }
    } catch (error) {
        console.error("Network error in runFullSimulation:", error);
        if (elementExists('simulation-status')) {
            document.getElementById('simulation-status').innerHTML = `
                <div class="status-message status-error">
                    <i class="fas fa-exclamation-circle"></i>
                    <p>Network error: ${error.message}</p>
                </div>
            `;
        }
        showError("Network error: " + error.message);
    } finally {
        hideLoading();
        simulationInProgress = false;
    }
}

async function fetchHistoryAndChartData() {
    if (!sessionId) return;
    
    try {
        const response = await fetch(`/api/history?session_id=${sessionId}`);
        const data = await response.json();
        
        if (data.success) {
            // Store real chart data for later use
            chartData = data.chart_data;
            
            // Update charts with new data
            updateCharts();
        }
    } catch (error) {
        console.error("Error fetching history:", error);
    }
}

function updateCharts() {
    if (!chartsInitialized) {
        console.warn("Cannot update charts: charts not initialized");
        initCharts();
        chartsInitialized = true;
    }

    if (!chartData || !chartData.dates || chartData.dates.length === 0) {
        console.warn("Cannot update charts: no real chart data available");
        return;
    }
    
    try {
        // Update dashboard growth chart with real model data
        if (growthChart) {
            growthChart.data.labels = chartData.dates;
            growthChart.data.datasets[0].data = chartData.fruit_weight;
            growthChart.data.datasets[1].data = chartData.biomass;
            growthChart.update();
            console.log("Updated growth chart with real model data");
        }
        
        // Update results charts too if they're visible
        const resultsTab = document.getElementById('results');
        if (resultsTab && resultsTab.classList.contains('active')) {
            updateResultsCharts(chartData);
        }
        
        // Dispatch event to notify other components
        document.dispatchEvent(new CustomEvent('chartDataUpdated', { 
            detail: { chartData: chartData }
        }));
    } catch (error) {
        console.error("Error updating charts with real data:", error);
    }
}

function updateResultsCharts(data) {
    console.log("Updating results charts with new data");
    
    if (!data || !data.dates || data.dates.length === 0) {
        console.warn("Cannot update results charts: no valid chart data available");
        return;
    }
    
    // Initialize charts if they don't exist
    if (!chartsInitialized) {
        console.log("Charts not initialized, initializing now...");
        initCharts();
        chartsInitialized = true;
    }
    
    try {
        // Update growth results chart with real model data
        if (growthResultsChart) {
            growthResultsChart.data.labels = data.dates;
            growthResultsChart.data.datasets[0].data = data.fruit_weight;
            growthResultsChart.data.datasets[1].data = data.biomass;
            growthResultsChart.update();
            console.log("Updated growth results chart");
        } else {
            console.warn("Growth results chart not available");
            if (elementExists('growth-results-chart')) {
                // Try reinitializing the chart
                const growthResultsCtx = getCanvasContext('growth-results-chart');
                if (growthResultsCtx) {
                    initResultsCharts();
                    
                    // After initialization, try again
                    setTimeout(() => updateResultsCharts(data), 100);
                    return;
                }
            }
        }
        
        // Update fertilizer chart with real model data
        if (fertilizerChart) {
            fertilizerChart.data.labels = data.dates;
            fertilizerChart.data.datasets[0].data = data.fertilizer_applied;
            fertilizerChart.update();
            console.log("Updated fertilizer chart");
        } else {
            console.warn("Fertilizer chart not available");
        }
        
        // Update irrigation chart with real model data
        if (irrigationChart) {
            irrigationChart.data.labels = data.dates;
            irrigationChart.data.datasets[0].data = data.irrigation_applied;
            irrigationChart.update();
            console.log("Updated irrigation chart");
        } else {
            console.warn("Irrigation chart not available");
        }
        
        // Update soil conditions chart with real model data
        if (soilChart) {
            soilChart.data.labels = data.dates;
            soilChart.data.datasets[0].data = data.soil_n;
            soilChart.data.datasets[1].data = data.soil_water;
            soilChart.data.datasets[2].data = data.water_stress;
            soilChart.update();
            console.log("Updated soil chart");
        } else {
            console.warn("Soil chart not available");
        }
        
        // Enable report and download buttons
        if (elementExists('generate-report-btn')) {
            document.getElementById('generate-report-btn').removeAttribute('disabled');
        }
        
        if (elementExists('download-data-btn')) {
            document.getElementById('download-data-btn').removeAttribute('disabled');
        }
        
        // Force charts to be visible
        document.querySelectorAll('.chart-container').forEach(container => {
            if (container.style.display === 'none') {
                container.style.display = 'block';
            }
        });
        
        // Dispatch event to notify other components
        document.dispatchEvent(new CustomEvent('chartDataUpdated', { 
            detail: { chartData: data }
        }));
    } catch (error) {
        console.error("Error updating results charts with real model data:", error);
    }
}

function resetCharts() {
    if (!chartsInitialized) {
        console.warn("Cannot reset charts: charts not initialized");
        return;
    }
    
    try {
        // Reset all charts to empty state
        if (growthChart) {
            growthChart.data.labels = [];
            growthChart.data.datasets[0].data = [];
            growthChart.data.datasets[1].data = [];
            growthChart.update();
        }
        
        if (growthResultsChart) {
            growthResultsChart.data.labels = [];
            growthResultsChart.data.datasets[0].data = [];
            growthResultsChart.data.datasets[1].data = [];
            growthResultsChart.update();
        }
        
        if (fertilizerChart) {
            fertilizerChart.data.labels = [];
            fertilizerChart.data.datasets[0].data = [];
            fertilizerChart.update();
        }
        
        if (irrigationChart) {
            irrigationChart.data.labels = [];
            irrigationChart.data.datasets[0].data = [];
            irrigationChart.update();
        }
        
        if (soilChart) {
            soilChart.data.labels = [];
            soilChart.data.datasets[0].data = [];
            soilChart.data.datasets[1].data = [];
            soilChart.data.datasets[2].data = [];
            soilChart.update();
        }
        
        console.log("Charts reset successfully");
    } catch (error) {
        console.error("Error resetting charts:", error);
    }
}

function generateReport() {
    if (!chartData || !sessionId) {
        showError("No simulation data available. Please run a simulation with the model first.");
        return;
    }
    
    if (!elementExists('report-container')) {
        showError("Report container not found in the DOM.");
        return;
    }
    
    const reportContainer = document.getElementById('report-container');
    const plantingDate = elementExists('planting-date') ? 
                         document.getElementById('planting-date').value : 
                         "Unknown";
    
    try {
        // Get final values from real model data
        const finalIndex = chartData.dates.length - 1;
        const finalFruitWeight = chartData.fruit_weight[finalIndex];
        const finalBiomass = chartData.biomass[finalIndex];
        const daysToHarvest = chartData.dates.length;
        const totalFertilizer = chartData.fertilizer_applied.reduce((sum, val) => sum + val, 0);
        const totalIrrigation = chartData.irrigation_applied.reduce((sum, val) => sum + val, 0);
        const nEfficiency = totalFertilizer > 0 ? (finalFruitWeight / totalFertilizer).toFixed(2) : "N/A";
        
        // Generate report HTML with real model data
        reportContainer.innerHTML = `
            <div class="report-content">
                <div class="report-header">
                    <h2>Tomato Growth Season Report (Model Simulation)</h2>
                    <div class="report-meta">
                        <p><strong>Session ID:</strong> ${sessionId}</p>
                        <p><strong>Planting Date:</strong> ${formatDate(plantingDate)}</p>
                        <p><strong>Report Generated:</strong> ${formatDate(new Date().toISOString())}</p>
                    </div>
                </div>
                
                <div class="report-section">
                    <h3>Season Summary</h3>
                    <div class="report-summary-grid">
                        <div class="report-summary-item">
                            <div class="summary-label">Final Fruit Weight:</div>
                            <div class="summary-value">${finalFruitWeight.toFixed(2)} g/m²</div>
                        </div>
                        <div class="report-summary-item">
                            <div class="summary-label">Final Biomass:</div>
                            <div class="summary-value">${finalBiomass.toFixed(2)} g/m²</div>
                        </div>
                        <div class="report-summary-item">
                            <div class="summary-label">Days to Harvest:</div>
                            <div class="summary-value">${daysToHarvest} days</div>
                        </div>
                        <div class="report-summary-item">
                            <div class="summary-label">Total Fertilizer:</div>
                            <div class="summary-value">${totalFertilizer.toFixed(2)} g/m²</div>
                        </div>
                        <div class="report-summary-item">
                            <div class="summary-label">Total Irrigation:</div>
                            <div class="summary-value">${totalIrrigation.toFixed(2)} mm</div>
                        </div>
                        <div class="report-summary-item">
                            <div class="summary-label">N Efficiency:</div>
                            <div class="summary-value">${nEfficiency} g/g</div>
                        </div>
                    </div>
                </div>
                
                <div class="report-section">
                    <h3>Management Log</h3>
                    <table class="report-table">
                        <thead>
                            <tr>
                                <th>Date</th>
                                <th>Fertilizer (g/m²)</th>
                                <th>Irrigation (mm)</th>
                                <th>Fruit Weight (g/m²)</th>
                                <th>Biomass (g/m²)</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${chartData.dates.map((date, i) => `
                                <tr>
                                    <td>${date}</td>
                                    <td>${chartData.fertilizer_applied[i].toFixed(2)}</td>
                                    <td>${chartData.irrigation_applied[i].toFixed(2)}</td>
                                    <td>${chartData.fruit_weight[i].toFixed(2)}</td>
                                    <td>${chartData.biomass[i].toFixed(2)}</td>
                                </tr>
                            `).join('')}
                        </tbody>
                    </table>
                </div>
                
                <div class="report-section">
                    <h3>Conclusions & Recommendations</h3>
                    <p>Based on the model simulation results, this growing season achieved a final fruit yield of 
                       ${finalFruitWeight.toFixed(2)} g/m² over ${daysToHarvest} days, with a nitrogen use efficiency of 
                       ${nEfficiency} g of fruit per g of nitrogen applied.</p>
                       
                    <p>For future crops, consider the following recommendations:</p>
                    <ul>
                        <li>Apply fertilizer more strategically during the early growth stage (0.0-0.5) to establish strong vegetative growth.</li>
                        <li>Ensure adequate irrigation during flowering and fruit set stages (0.5-1.5) to maximize yield potential.</li>
                        <li>Monitor soil nitrogen and water status closely to avoid stress conditions that limit productivity.</li>
                    </ul>
                </div>
            </div>
        `;
        
        // Show report modal
        document.getElementById('report-modal').style.display = 'flex';
    } catch (error) {
        console.error("Error generating report with model data:", error);
        showError("Failed to generate report: " + error.message);
    }
}

function downloadData() {
    if (!chartData || !sessionId) {
        showError("No model simulation data available. Please run a simulation first.");
        return;
    }
    
    try {
        // Create CSV data from real model data
        let csvContent = "data:text/csv;charset=utf-8,";
        csvContent += "Date,Fertilizer (g/m²),Irrigation (mm),Fruit Weight (g/m²),Biomass (g/m²),Soil N (kg/ha),Soil Water (mm),Water Stress\n";
        
        chartData.dates.forEach((date, i) => {
            csvContent += `${date},${chartData.fertilizer_applied[i]},${chartData.irrigation_applied[i]},`;
            csvContent += `${chartData.fruit_weight[i]},${chartData.biomass[i]},`;
            csvContent += `${chartData.soil_n[i]},${chartData.soil_water[i]},${chartData.water_stress[i]}\n`;
        });
        
        // Create download link
        const encodedUri = encodeURI(csvContent);
        const link = document.createElement("a");
        link.setAttribute("href", encodedUri);
        link.setAttribute("download", `tomato_model_data_${sessionId}.csv`);
        document.body.appendChild(link);
        
        // Download file
        link.click();
        document.body.removeChild(link);
        
        showSuccess("Data downloaded successfully");
    } catch (error) {
        console.error("Error downloading model data:", error);
        showError("Failed to download data: " + error.message);
    }
}

function printReport() {
    window.print();
}

function downloadReportPDF() {
    if (!elementExists('report-container')) {
        showError("Report container not found. Please generate a report with model data first.");
        return;
    }
    
    const element = document.getElementById('report-container');
    
    try {
        html2pdf()
            .set({
                margin: 1,
                filename: `tomato_model_report_${sessionId}.pdf`,
                image: { type: 'jpeg', quality: 0.98 },
                html2canvas: { scale: 2 },
                jsPDF: { unit: 'in', format: 'letter', orientation: 'portrait' }
            })
            .from(element)
            .save();
        
        showSuccess("PDF report downloaded successfully");
    } catch (error) {
        console.error("Error downloading PDF of model data:", error);
        showError("Failed to generate PDF: " + error.message);
    }
}