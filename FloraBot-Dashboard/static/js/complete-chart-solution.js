// complete-chart-solution.js
// A solution to create all charts including dashboard and results

(function() {
   console.log("Complete chart solution loaded");
   
   // Wait for page to fully load
   window.addEventListener('load', function() {
       // Add the button first, since it doesn't depend on anything else
       addFixButton();
       
       // Add simulation completion detector
       hookSimulation();
       
       // Add tab switch detector
       hookTabSwitch();
       
       // Try to fix dashboard chart right away
       setTimeout(function() {
           createDashboardChart();
       }, 1000);
   });
   
   // Add a button to manually fix charts to both dashboard and results tabs
   function addFixButton() {
       // Wait briefly to ensure DOM is ready
       setTimeout(function() {
           // Add button to results tab
           const resultsTab = document.getElementById('results');
           if (resultsTab) {
               const actionsDiv = resultsTab.querySelector('.results-actions');
               if (actionsDiv && !document.getElementById('fix-results-charts-btn')) {
                   const button = document.createElement('button');
                   button.id = 'fix-results-charts-btn';
                   button.className = 'btn btn-success btn-sm';
                   button.style.marginLeft = '15px';
                   button.innerHTML = '<i class="fas fa-chart-line"></i> Fix Charts';
                   button.onclick = createAllResultsCharts;
                   
                   actionsDiv.appendChild(button);
                   console.log("Fix results charts button added");
               }
           }
           
           // Add button to dashboard tab
           const dashboardTab = document.getElementById('dashboard');
           if (dashboardTab) {
               const chartsDiv = dashboardTab.querySelector('.dashboard-charts');
               if (chartsDiv && !document.getElementById('fix-dashboard-chart-btn')) {
                   const button = document.createElement('button');
                   button.id = 'fix-dashboard-chart-btn';
                   button.className = 'btn btn-outline-primary btn-sm';
                   button.style.margin = '10px 0';
                   button.innerHTML = '<i class="fas fa-sync"></i> Refresh Dashboard Chart';
                   button.onclick = createDashboardChart;
                   
                   chartsDiv.insertBefore(button, chartsDiv.firstChild);
                   console.log("Fix dashboard chart button added");
               }
           }
       }, 500);
   }
   
   // Hook into tab switching
   function hookTabSwitch() {
       document.querySelectorAll('.nav-menu li').forEach(tab => {
           tab.addEventListener('click', function() {
               const tabId = this.dataset.tab;
               
               // Handle results tab
               if (tabId === 'results') {
                   // Wait for tab to be visible
                   setTimeout(createAllResultsCharts, 300);
               }
               
               // Handle dashboard tab
               if (tabId === 'dashboard') {
                   // Wait for tab to be visible
                   setTimeout(createDashboardChart, 300);
               }
           });
       });
   }
   
   // Hook into simulation completion
   function hookSimulation() {
       // Method 1: Override the simulation function
       if (typeof window.runFullSimulation === 'function') {
           const originalFn = window.runFullSimulation;
           window.runFullSimulation = async function() {
               const result = await originalFn.apply(this, arguments);
               
               // After simulation completes
               console.log("Simulation completed, waiting to create charts");
               
               // Update both dashboard and results charts
               setTimeout(function() {
                   createDashboardChart();
                   createAllResultsCharts();
               }, 1000);
               
               return result;
           };
       }
       
       // Method 2: Watch for elements that appear after simulation
       const observer = new MutationObserver(function(mutations) {
           mutations.forEach(function(mutation) {
               if (mutation.type === 'attributes' && 
                   mutation.target.id === 'simulation-results-container' && 
                   mutation.target.style.display === 'block') {
                   console.log("Simulation results container shown, creating charts");
                   setTimeout(function() {
                       createDashboardChart();
                       createAllResultsCharts();
                   }, 500);
               }
           });
       });
       
       const simulationResults = document.getElementById('simulation-results-container');
       if (simulationResults) {
           observer.observe(simulationResults, { attributes: true });
       }
   }
   
   // Create the dashboard chart
   function createDashboardChart() {
       console.log("Creating dashboard chart");
       
       // Try to get chart data
       const chartData = fetchChartData();
       
       if (!chartData || !chartData.dates || chartData.dates.length === 0) {
           console.warn("No valid chart data found for dashboard");
           return;
       }
       
       // Get the dashboard chart container
       const container = document.getElementById('growth-chart');
       if (!container) {
           console.warn("Dashboard chart container not found");
           return;
       }
       
       // Clear container and create canvas
       container.innerHTML = '';
       const canvas = document.createElement('canvas');
       container.appendChild(canvas);
       
       try {
           window.dashboardGrowthChart = new Chart(canvas, {
               type: 'line',
               data: {
                   labels: chartData.dates,
                   datasets: [
                       {
                           label: 'Fruit Weight (g/m²)',
                           data: chartData.fruit_weight,
                           borderColor: '#FF6384',
                           backgroundColor: 'rgba(255, 99, 132, 0.1)',
                           fill: true,
                           tension: 0.4,
                           pointRadius: 3,
                           borderWidth: 2
                       },
                       {
                           label: 'Biomass (g/m²)',
                           data: chartData.biomass,
                           borderColor: '#36A2EB',
                           backgroundColor: 'rgba(54, 162, 235, 0.1)',
                           fill: true,
                           tension: 0.4,
                           pointRadius: 3,
                           borderWidth: 2
                       }
                   ]
               },
               options: {
                   responsive: true,
                   maintainAspectRatio: false,
                   plugins: {
                       title: {
                           display: true,
                           text: 'Tomato Growth Progress',
                           font: {
                               size: 14,
                               weight: 'bold'
                           }
                       }
                   },
                   scales: {
                       y: {
                           beginAtZero: true,
                           title: {
                               display: true,
                               text: 'Weight (g/m²)'
                           }
                       }
                   }
               }
           });
           console.log("Dashboard chart created successfully");
       } catch (error) {
           console.error("Error creating dashboard chart:", error);
       }
   }
   
   // Create all results tab charts
   function createAllResultsCharts() {
       console.log("Creating all results charts");
       
       // Try to get chart data from various sources
       const chartData = fetchChartData();
       
       if (!chartData || !chartData.dates || chartData.dates.length === 0) {
           console.warn("No valid chart data found for results charts");
           return;
       }
       
       // Create each chart
       createGrowthChart('growth-results-chart', chartData);
       createBarChart('fertilizer-chart', chartData.dates, chartData.fertilizer_applied, 'Fertilizer (g/m²)', 'Fertilizer Applications', '#9966FF');
       createBarChart('irrigation-chart', chartData.dates, chartData.irrigation_applied, 'Irrigation (mm)', 'Irrigation Applications', '#36A2EB');
       createSoilChart('soil-chart', chartData);
       
       console.log("All results charts created successfully");
   }
   
   // Fetch chart data from various possible sources
   function fetchChartData() {
       // Try different possible sources of chart data
       if (window.chartData && window.chartData.dates && window.chartData.dates.length > 0) {
           console.log("Using window.chartData");
           return window.chartData;
       }
       
       // Try to get data from results object if simulation just ran
       if (typeof window.latestSimulationResults !== 'undefined' && 
           window.latestSimulationResults.chart_data) {
           console.log("Using latestSimulationResults");
           return window.latestSimulationResults.chart_data;
       }
       
       console.warn("Could not find chart data");
       return null;
   }
   
   // Create growth chart
   function createGrowthChart(containerId, data) {
       const container = document.getElementById(containerId);
       if (!container) return null;
       
       // Clear container and create canvas
       container.innerHTML = '';
       const canvas = document.createElement('canvas');
       container.appendChild(canvas);
       
       try {
           return new Chart(canvas, {
               type: 'line',
               data: {
                   labels: data.dates,
                   datasets: [
                       {
                           label: 'Fruit Weight (g/m²)',
                           data: data.fruit_weight,
                           borderColor: '#FF6384',
                           backgroundColor: 'rgba(255, 99, 132, 0.1)',
                           fill: true,
                           tension: 0.4,
                           pointRadius: 3,
                           borderWidth: 2
                       },
                       {
                           label: 'Biomass (g/m²)',
                           data: data.biomass,
                           borderColor: '#36A2EB',
                           backgroundColor: 'rgba(54, 162, 235, 0.1)',
                           fill: true,
                           tension: 0.4,
                           pointRadius: 3,
                           borderWidth: 2
                       }
                   ]
               },
               options: {
                   responsive: true,
                   maintainAspectRatio: false,
                   plugins: {
                       title: {
                           display: true,
                           text: 'Tomato Growth Over Time',
                           font: {
                               size: 14,
                               weight: 'bold'
                           }
                       }
                   },
                   scales: {
                       y: {
                           beginAtZero: true,
                           title: {
                               display: true,
                               text: 'Weight (g/m²)'
                           }
                       }
                   }
               }
           });
       } catch (error) {
           console.error("Error creating growth chart:", error);
           return null;
       }
   }
   
   // Create bar chart (for fertilizer and irrigation)
   function createBarChart(containerId, labels, data, label, title, color) {
       const container = document.getElementById(containerId);
       if (!container) return null;
       
       // Clear container and create canvas
       container.innerHTML = '';
       const canvas = document.createElement('canvas');
       container.appendChild(canvas);
       
       try {
           return new Chart(canvas, {
               type: 'bar',
               data: {
                   labels: labels,
                   datasets: [
                       {
                           label: label,
                           data: data,
                           backgroundColor: color + 'AA',
                           borderColor: color,
                           borderWidth: 1
                       }
                   ]
               },
               options: {
                   responsive: true,
                   maintainAspectRatio: false,
                   plugins: {
                       title: {
                           display: true,
                           text: title,
                           font: {
                               size: 14,
                               weight: 'bold'
                           }
                       }
                   },
                   scales: {
                       y: {
                           beginAtZero: true,
                           title: {
                               display: true,
                               text: label
                           }
                       }
                   }
               }
           });
       } catch (error) {
           console.error(`Error creating ${title} chart:`, error);
           return null;
       }
   }
   
   // Create soil chart
   function createSoilChart(containerId, data) {
       const container = document.getElementById(containerId);
       if (!container) return null;
       
       // Clear container and create canvas
       container.innerHTML = '';
       const canvas = document.createElement('canvas');
       container.appendChild(canvas);
       
       try {
           return new Chart(canvas, {
               type: 'line',
               data: {
                   labels: data.dates,
                   datasets: [
                       {
                           label: 'Soil Nitrogen (kg/ha)',
                           data: data.soil_n,
                           borderColor: '#FF9F40',
                           backgroundColor: 'rgba(255, 159, 64, 0)',
                           yAxisID: 'y',
                           tension: 0.4,
                           pointRadius: 3,
                           borderWidth: 2
                       },
                       {
                           label: 'Soil Water (mm)',
                           data: data.soil_water,
                           borderColor: '#36A2EB',
                           backgroundColor: 'rgba(54, 162, 235, 0)',
                           yAxisID: 'y',
                           tension: 0.4,
                           pointRadius: 3,
                           borderWidth: 2
                       },
                       {
                           label: 'Water Stress (0-1)',
                           data: data.water_stress,
                           borderColor: '#FF6384',
                           backgroundColor: 'rgba(255, 99, 132, 0)',
                           yAxisID: 'y1',
                           tension: 0.4,
                           pointRadius: 3,
                           borderWidth: 2,
                           borderDash: [5, 5]
                       }
                   ]
               },
               options: {
                   responsive: true,
                   maintainAspectRatio: false,
                   scales: {
                       y: {
                           type: 'linear',
                           display: true,
                           position: 'left',
                           title: {
                               display: true,
                               text: 'Soil N (kg/ha) / Soil Water (mm)'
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
                               text: 'Water Stress (0-1)'
                           },
                           grid: {
                               drawOnChartArea: false
                           }
                       }
                   },
                   plugins: {
                       title: {
                           display: true,
                           text: 'Soil Conditions',
                           font: {
                               size: 14,
                               weight: 'bold'
                           }
                       }
                   }
               }
           });
       } catch (error) {
           console.error("Error creating soil chart:", error);
           return null;
       }
   }
   
   // Add a special hook for simulation completion to capture data
   function captureSimulationData() {
       // Override the fetch function to capture simulation results
       const originalFetch = window.fetch;
       window.fetch = function(url, options) {
           const promise = originalFetch.apply(this, arguments);
           
           // Check if this is a relevant API call
           if (typeof url === 'string') {
               // For simulation-season requests
               if (url.includes('/api/simulate-season')) {
                   promise.then(response => {
                       // Clone the response so we can read it twice
                       const clone = response.clone();
                       clone.json().then(data => {
                           if (data.success && data.chart_data) {
                               console.log("Captured simulation data");
                               window.latestSimulationResults = data;
                               window.chartData = data.chart_data;
                               
                               // Schedule chart creation
                               setTimeout(function() {
                                   createDashboardChart();
                                   createAllResultsCharts();
                               }, 800);
                           }
                       }).catch(err => {
                           console.error("Error parsing simulation response:", err);
                       });
                   });
               }
               // For advance requests
               else if (url.includes('/api/advance')) {
                   promise.then(response => {
                       const clone = response.clone();
                       clone.json().then(data => {
                           if (data.success && data.chart_data) {
                               console.log("Captured advance data");
                               window.chartData = data.chart_data;
                               
                               // Update the dashboard chart
                               setTimeout(createDashboardChart, 300);
                           }
                       }).catch(err => {
                           console.error("Error parsing advance response:", err);
                       });
                   });
               }
               // For init requests
               else if (url.includes('/api/init')) {
                   promise.then(response => {
                       const clone = response.clone();
                       clone.json().then(data => {
                           if (data.success && data.chart_data) {
                               console.log("Captured init data");
                               window.chartData = data.chart_data;
                               
                               // Update the dashboard chart
                               setTimeout(createDashboardChart, 300);
                           }
                       }).catch(err => {
                           console.error("Error parsing init response:", err);
                       });
                   });
               }
           }
           
           return promise;
       };
   }
   
   // Set up data capture
   captureSimulationData();
})();