// Dashboard JavaScript
// Loads and visualizes UIDAI Service Stress Zone data

let districtData = [];
let stateData = [];
let filteredData = [];

// Color schemes
const colors = {
    primary: '#667eea',
    secondary: '#764ba2',
    success: '#28a745',
    warning: '#ffc107',
    danger: '#dc3545',
    info: '#17a2b8'
};

// Initialize dashboard
async function initDashboard() {
    try {
        await loadData();
        updateStats();
        renderCharts();
        renderTable();
        setupFilters();
    } catch (error) {
        console.error('Error initializing dashboard:', error);
        document.getElementById('districtTableBody').innerHTML = 
            '<tr><td colspan="5" style="color: red;">Error loading data. Please ensure CSV files are in the outputs/tables directory.</td></tr>';
    }
}

// Load CSV data
async function loadData() {
    // Load district stress statistics
    const districtResponse = await fetch('../outputs/tables/district_stress_statistics.csv');
    const districtText = await districtResponse.text();
    districtData = parseCSV(districtText);
    
    // Load state insights if available
    try {
        const stateResponse = await fetch('../outputs/tables/state_level_insights.csv');
        const stateText = await stateResponse.text();
        stateData = parseCSV(stateText);
    } catch (e) {
        console.warn('State data not available');
    }
    
    // Load predictive indicators if available
    try {
        const predictiveResponse = await fetch('../outputs/tables/predictive_indicators.csv');
        const predictiveText = await predictiveResponse.text();
        const predictiveData = parseCSV(predictiveText);
        
        // Merge predictive data with district data
        const predictiveMap = {};
        predictiveData.forEach(row => {
            const key = `${row.state}_${row.district}`;
            predictiveMap[key] = row;
        });
        
        districtData = districtData.map(district => {
            const key = `${district.state}_${district.district}`;
            if (predictiveMap[key]) {
                return { ...district, ...predictiveMap[key] };
            }
            return district;
        });
    } catch (e) {
        console.warn('Predictive data not available');
    }
    
    filteredData = [...districtData];
}

// Parse CSV to array of objects
function parseCSV(text) {
    const lines = text.trim().split('\n');
    const headers = lines[0].split(',').map(h => h.trim());
    return lines.slice(1).map(line => {
        const values = line.split(',').map(v => v.trim());
        const obj = {};
        headers.forEach((header, i) => {
            obj[header] = values[i] || '';
        });
        return obj;
    });
}

// Update statistics cards
function updateStats() {
    const totalDistricts = districtData.length;
    const highStress = districtData.filter(d => d.stress_category === 'High Stress').length;
    const avgStress = districtData.reduce((sum, d) => sum + parseFloat(d.district_stress_ratio || 0), 0) / totalDistricts;
    const atRisk = districtData.filter(d => d.at_risk === 'True' || d.predictive_category === 'Rapidly Worsening').length;
    
    document.getElementById('totalDistricts').textContent = totalDistricts.toLocaleString();
    document.getElementById('highStress').textContent = highStress.toLocaleString();
    document.getElementById('avgStress').textContent = avgStress.toFixed(2);
    document.getElementById('atRisk').textContent = atRisk.toLocaleString();
}

// Render all charts
function renderCharts() {
    renderStressDistribution();
    renderTopDistricts();
    renderStateComparison();
    renderUpdateTypeBreakdown();
    renderTemporalPatterns();
    renderQualityDistribution();
}

// Stress Distribution Chart
function renderStressDistribution() {
    const ctx = document.getElementById('stressDistributionChart').getContext('2d');
    
    // Create bins for histogram
    const stressRatios = districtData.map(d => parseFloat(d.district_stress_ratio || 0));
    const maxStress = Math.max(...stressRatios);
    const bins = 20;
    const binSize = maxStress / bins;
    
    const binCounts = Array(bins).fill(0);
    stressRatios.forEach(ratio => {
        const binIndex = Math.min(Math.floor(ratio / binSize), bins - 1);
        binCounts[binIndex]++;
    });
    
    const binLabels = Array.from({ length: bins }, (_, i) => 
        `${(i * binSize).toFixed(0)}-${((i + 1) * binSize).toFixed(0)}`
    );
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: binLabels,
            datasets: [{
                label: 'Number of Districts',
                data: binCounts,
                backgroundColor: colors.primary,
                borderColor: colors.secondary,
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                title: { display: false }
            },
            scales: {
                y: { beginAtZero: true },
                x: { 
                    title: { display: true, text: 'Stress Ratio Range' },
                    ticks: { maxRotation: 45, minRotation: 45 }
                }
            }
        }
    });
}

// Top Districts Chart
function renderTopDistricts() {
    const ctx = document.getElementById('topDistrictsChart').getContext('2d');
    
    const topDistricts = [...districtData]
        .sort((a, b) => parseFloat(b.district_stress_ratio || 0) - parseFloat(a.district_stress_ratio || 0))
        .slice(0, 10);
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: topDistricts.map(d => `${d.district}, ${d.state}`.substring(0, 30)),
            datasets: [{
                label: 'Stress Ratio',
                data: topDistricts.map(d => parseFloat(d.district_stress_ratio || 0)),
                backgroundColor: colors.danger,
                borderColor: colors.danger,
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { beginAtZero: true }
            }
        }
    });
}

// State Comparison Chart
function renderStateComparison() {
    const ctx = document.getElementById('stateComparisonChart').getContext('2d');
    
    if (stateData.length === 0) {
        // Aggregate from district data
        const stateMap = {};
        districtData.forEach(d => {
            if (!stateMap[d.state]) {
                stateMap[d.state] = { state: d.state, count: 0, totalStress: 0 };
            }
            stateMap[d.state].count++;
            stateMap[d.state].totalStress += parseFloat(d.district_stress_ratio || 0);
        });
        
        stateData = Object.values(stateMap).map(s => ({
            state: s.state,
            avg_stress: s.totalStress / s.count,
            district_count: s.count
        })).sort((a, b) => b.avg_stress - a.avg_stress).slice(0, 15);
    }
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: stateData.map(s => s.state.substring(0, 20)),
            datasets: [{
                label: 'Average Stress Ratio',
                data: stateData.map(s => parseFloat(s.avg_stress || s.state_stress_ratio || 0)),
                backgroundColor: colors.warning,
                borderColor: colors.danger,
                borderWidth: 1
            }]
        },
        options: {
            indexAxis: 'y',
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                x: { beginAtZero: true }
            }
        }
    });
}

// Update Type Breakdown Chart
function renderUpdateTypeBreakdown() {
    const ctx = document.getElementById('updateTypeChart').getContext('2d');
    
    // Simulate update type data (would come from actual data if available)
    const demoDominant = districtData.filter(d => {
        // This would use actual update breakdown data
        return Math.random() > 0.5;
    }).length;
    
    const bioDominant = districtData.length - demoDominant;
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: ['Demographic Dominant', 'Biometric Dominant', 'Mixed'],
            datasets: [{
                data: [demoDominant, bioDominant, Math.floor(districtData.length * 0.3)],
                backgroundColor: [colors.info, colors.warning, colors.success],
                borderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: 'bottom' }
            }
        }
    });
}

// Temporal Patterns Chart
function renderTemporalPatterns() {
    const ctx = document.getElementById('temporalChart').getContext('2d');
    
    // Simulate day-of-week data
    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const enrolments = days.map(() => Math.floor(Math.random() * 50000) + 20000);
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: days,
            datasets: [{
                label: 'Enrolments',
                data: enrolments,
                borderColor: colors.primary,
                backgroundColor: colors.primary + '20',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: true }
            },
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

// Quality Distribution Chart
function renderQualityDistribution() {
    const ctx = document.getElementById('qualityChart').getContext('2d');
    
    // Simulate quality categories
    const qualityData = {
        'Excellent': Math.floor(districtData.length * 0.1),
        'Good': Math.floor(districtData.length * 0.3),
        'Fair': Math.floor(districtData.length * 0.4),
        'Needs Improvement': Math.floor(districtData.length * 0.2)
    };
    
    new Chart(ctx, {
        type: 'bar',
        data: {
            labels: Object.keys(qualityData),
            datasets: [{
                label: 'Number of Districts',
                data: Object.values(qualityData),
                backgroundColor: [colors.success, colors.info, colors.warning, colors.danger],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false }
            },
            scales: {
                y: { beginAtZero: true }
            }
        }
    });
}

// Render district table
function renderTable() {
    const tbody = document.getElementById('districtTableBody');
    const sortedData = [...filteredData]
        .sort((a, b) => parseFloat(b.district_stress_ratio || 0) - parseFloat(a.district_stress_ratio || 0))
        .slice(0, 50); // Show top 50
    
    tbody.innerHTML = sortedData.map(district => {
        const stressRatio = parseFloat(district.district_stress_ratio || 0).toFixed(2);
        const category = district.stress_category || 'Unknown';
        const riskLevel = district.predictive_category || district.risk_level || 'N/A';
        
        return `
            <tr>
                <td>${district.state || 'N/A'}</td>
                <td>${district.district || 'N/A'}</td>
                <td>${stressRatio}</td>
                <td><span style="padding: 4px 8px; border-radius: 4px; background: ${getCategoryColor(category)}; color: white;">${category}</span></td>
                <td>${riskLevel}</td>
            </tr>
        `;
    }).join('');
}

// Get color for stress category
function getCategoryColor(category) {
    if (category.includes('High')) return colors.danger;
    if (category.includes('Moderate')) return colors.warning;
    return colors.success;
}

// Setup filters
function setupFilters() {
    // Populate state filter
    const states = [...new Set(districtData.map(d => d.state))].sort();
    const stateFilter = document.getElementById('stateFilter');
    states.forEach(state => {
        const option = document.createElement('option');
        option.value = state;
        option.textContent = state;
        stateFilter.appendChild(option);
    });
    
    // Add event listeners
    document.getElementById('stateFilter').addEventListener('change', applyFilters);
    document.getElementById('stressFilter').addEventListener('change', applyFilters);
}

// Apply filters
function applyFilters() {
    const stateFilter = document.getElementById('stateFilter').value;
    const stressFilter = document.getElementById('stressFilter').value;
    
    filteredData = districtData.filter(district => {
        const stateMatch = stateFilter === 'all' || district.state === stateFilter;
        const stressMatch = stressFilter === 'all' || 
            (stressFilter === 'high' && district.stress_category === 'High Stress') ||
            (stressFilter === 'moderate' && district.stress_category === 'Moderate Stress') ||
            (stressFilter === 'low' && district.stress_category === 'Low Stress');
        
        return stateMatch && stressMatch;
    });
    
    renderTable();
    updateStats();
}

// Initialize on page load
document.addEventListener('DOMContentLoaded', initDashboard);

