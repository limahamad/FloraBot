// simple-chart-solution.js
// A direct, non-interfering solution to create charts after simulation

(function() {
   console.log("Simple chart solution loaded");
   
   // Wait for page to fully load
   window.addEventListener('load', function() {
       // Add the button first, since it doesn't depend on anything else
       addFixButton();
       
       // Add simulation completion detector
       hookSimulation();
       
       // Add tab switch detector
       hookTabSwitch();
   });
   
   // Add a button to manually fix charts
   function addFixButton() {
       // Wait briefly to ensure DOM is ready
       setTimeout(function() {
           const resultsTab = document.getElementById('results');
           if (!resultsTab) return;
           
           const actionsDiv = resultsTab.querySelector('.results-actions');
           if (!actionsDiv) return;
           
           // Create button if it doesn't exist
           if (!document.getElementById('simple-fix-btn')) {
               const button = document.createElement('button');
               button.id = 'simple-fix-btn';
               button.className = 'btn btn-success btn-sm';
               button.style.marginLeft = '15px';
               button.innerHTML = '<i class="fas fa-chart-line"></i> Fix Charts';
               button.onclick = createAllCharts;
               
               actionsDiv.appendChild(button);
               console.log("Fix charts button added");
           }
       }, 500);
   }
   
   // Hook into tab switching
   function hookTabSwitch() {
       document.querySelectorAll('.nav-menu li').forEach(tab => {
           tab.addEventListener('click', function() {
               if (this.dataset.tab === 'results') {
                   // Wait for tab to be visible
                   setTimeout(createAllCharts, 300);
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
               setTimeout(createAllCharts, 1000);
               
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
                   setTimeout(createAllCharts, 500);
               }
           });
       });
       
       const simulationResults = document.getElementById('simulation-results-container');
       if (simulationResults) {
           observer.observe(simulationResults, { attributes: true });
       }
   }
   
   // Create all charts
   function createAllCharts() {
       console.log("Creating all charts");
       
       // Try to get chart data from various sources
       const chartData = fetchChartData();
       
       if (!chartData || !chartData.dates || chartData.dates.length === 0) {
           console.warn("No valid chart data found");
           return;
       }
       
       // Create each chart
       createGrowthChart('growth-results-chart', chartData);
       createBarChart('fertilizer-chart', chartData.dates, chartData.fertilizer_applied, 'Fertilizer (g/m²)', 'Fertilizer Applications', '#9966FF');
       createBarChart('irrigation-chart', chartData.dates, chartData.irrigation_applied, 'Irrigation (mm)', 'Irrigation Applications', '#36A2EB');
       createSoilChart('soil-chart', chartData);
       
       console.log("All charts created successfully");
   }
   
   // Fetch chart data from various possible sources
   function fetchChartData() {
       // Try different possible sources of chart data
       if (window.chartData && window.chartData.dates && window.chartData.dates.length > 0) {
           console.log("Using window.chartData");
           return window.chartData;
       }
       
       // Try to get data from results object if simulation just ran
       const results = document.getElementById('final-fruit-weight');
       if (results && typeof window.latestSimulationResults !== 'undefined') {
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
           
           // Only intercept simulation-season requests
           if (typeof url === 'string' && url.includes('/api/simulate-season')) {
               promise.then(response => {
                   // Clone the response so we can read it twice
                   const clone = response.clone();
                   clone.json().then(data => {
                       if (data.success && data.chart_data) {
                           console.log("Captured simulation data");
                           window.latestSimulationResults = data;
                           window.chartData = data.chart_data;
                           
                           // Schedule chart creation
                           setTimeout(createAllCharts, 800);
                       }
                   }).catch(err => {
                       console.error("Error parsing simulation response:", err);
                   });
               });
           }
           
           return promise;
       };
   }
   
   // Set up data capture
   captureSimulationData();
})();