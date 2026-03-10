// Mathematical Logic and UI Controller

const r_max = 50.0;

// Trajectory Cache
const CACHE_RESOLUTION = 1800; 
let fullTrajectoryCache = null;

// DOM Elements
const systemRadios = document.querySelectorAll('input[name="system"]');
const theta0Slider = document.getElementById('theta0');
const theta1Slider = document.getElementById('theta1');
const theta0ValDisp = document.getElementById('theta0-val');
const theta1ValDisp = document.getElementById('theta1-val');
const areaValueDisp = document.getElementById('area-val');

// Initialization
function init() {
    setupEventListeners();
    precomputeFullTrajectory();
    updateDashboard();
    
    // Resize handler for Plotly
    window.addEventListener('resize', () => {
        Plotly.Plots.resize('plot-container');
    });
}

// Event Listeners
function setupEventListeners() {
    systemRadios.forEach(r => r.addEventListener('change', updateDashboard));
    theta0Slider.addEventListener('input', updateDashboard);
    theta1Slider.addEventListener('input', updateDashboard);
}

// Core Math: Calculate Radius for a scalar theta (in radians)
function calculateRadius(theta_rad) {
    const cos_t = Math.cos(theta_rad);
    const sin_t = Math.sin(theta_rad);
    
    // Evaluate the formula
    let r = (sin_t + Math.sqrt(Math.pow(sin_t, 2) + 8 * Math.pow(cos_t, 2))) / (4 * Math.pow(cos_t, 2));

    // Fix exact 270 deg (1.5 pi) limits
    const modTheta = ((theta_rad % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI); // positive modulo
    if (Math.abs(modTheta - 1.5 * Math.PI) < 1e-4) {
        r = 1.0;
    }
    
    // Truncate to maximum radar range avoiding Infinity/NaN jumps
    if (isNaN(r) || !isFinite(r)) {
        r = r_max;
    }
    
    // Clip between -r_max and r_max
    return Math.max(-r_max, Math.min(r_max, r));
}

// Generate an array of points for full trajectory once
function precomputeFullTrajectory() {
    const theta_full_deg = [];
    const r_full = [];
    const x_full = [];
    const y_full = [];

    const step = 360 / CACHE_RESOLUTION;
    for (let i = 0; i <= CACHE_RESOLUTION; i++) {
        const deg = i * step;
        const rad = deg * Math.PI / 180;
        const r = calculateRadius(rad);
        
        theta_full_deg.push(deg);
        r_full.push(r);
        x_full.push(r * Math.cos(rad));
        y_full.push(r * Math.sin(rad));
    }

    fullTrajectoryCache = { theta_full_deg, r_full, x_full, y_full };
}

// Area Integration via Trapezoidal Rule
function trapezoidalRule(y_arr, dx) {
    let area = 0;
    for (let i = 0; i < y_arr.length - 1; i++) {
        area += 0.5 * (y_arr[i] + y_arr[i+1]) * dx;
    }
    return area;
}

// Dashboard Update Cycle
function updateDashboard() {
    const t0 = parseInt(theta0Slider.value);
    const t1 = parseInt(theta1Slider.value);
    const system = document.querySelector('input[name="system"]:checked').value;

    // Update labels
    theta0ValDisp.innerHTML = `${t0}&deg;`;
    theta1ValDisp.innerHTML = `${t1}&deg;`;

    // Calculate Sweep Array
    const theta_sweep_deg = [];
    const points_count = 500; // Resolution for the dynamic sweep
    
    let end_t = t1;
    if (t0 > t1) {
        end_t = t1 + 360; // sweep across the 0/360 boundary
    }
    
    const step = (end_t - t0) / points_count;
    
    const r_sweep = [];
    const theta_sweep_rad = [];
    const integrand = [];

    for (let i = 0; i <= points_count; i++) {
        const d = t0 + i * step;
        theta_sweep_deg.push(d);
        
        const rad = d * Math.PI / 180;
        theta_sweep_rad.push(rad);
        
        const r = calculateRadius(rad);
        r_sweep.push(r);
        
        // Integrand for Area = 0.5 * r^2
        integrand.push(0.5 * Math.pow(r, 2));
    }

    // Calculate Area
    const dx = theta_sweep_rad[1] - theta_sweep_rad[0]; // Constant step in radians
    let area = 0;
    if (points_count > 0 && dx > 0) {
        area = trapezoidalRule(integrand, dx);
    }
    
    // Update metric
    areaValueDisp.innerText = area.toFixed(4);

    // Render Chart
    renderChart(system, theta_sweep_deg, r_sweep, theta_sweep_rad);
}

// Plotly Visualization
function renderChart(system, theta_sweep_deg, r_sweep, theta_sweep_rad) {
    const { theta_full_deg, r_full, x_full, y_full } = fullTrajectoryCache;

    let data = [];
    let layout = {
        font: { family: 'Inter, sans-serif', color: '#8b949e' },
        paper_bgcolor: 'transparent',
        plot_bgcolor: 'transparent',
        margin: { t: 40, r: 40, b: 40, l: 40 },
        showlegend: true,
        legend: { x: 0.02, y: 0.98, bgcolor: 'rgba(22, 27, 34, 0.8)', bordercolor: '#30363d', borderwidth: 1 }
    };

    if (system === 'cartesian') {
        const x_sweep = r_sweep.map((r, i) => r * Math.cos(theta_sweep_rad[i]));
        const y_sweep = r_sweep.map((r, i) => r * Math.sin(theta_sweep_rad[i]));

        // Full Path
        data.push({
            x: x_full,
            y: y_full,
            type: 'scatter',
            mode: 'lines',
            name: 'Trayectoria Completa',
            line: { color: 'rgba(139, 148, 158, 0.4)', width: 2 }
        });

        // Sweep Area
        data.push({
            x: x_sweep,
            y: y_sweep,
            type: 'scatter',
            mode: 'lines',
            name: 'Área Bajo la Curva',
            fill: 'tozeroy',
            line: { color: 'rgba(47, 129, 247, 1)', width: 3 },
            fillcolor: 'rgba(47, 129, 247, 0.2)'
        });

        layout.xaxis = { title: 'X', zeroline: true, showgrid: true, gridcolor: '#30363d', zerolinecolor: '#8b949e' };
        layout.yaxis = { 
            title: 'Y', 
            zeroline: true, 
            showgrid: true, 
            gridcolor: '#30363d', 
            zerolinecolor: '#8b949e',
            scaleanchor: 'x', // Equal proportions
            scaleratio: 1
        };
        layout.hovermode = 'x unified';

    } else if (system === 'polar') {
        // Full Path Polar
        data.push({
            r: r_full,
            theta: theta_full_deg,
            type: 'scatterpolar',
            mode: 'lines',
            name: 'Trayectoria Completa',
            line: { color: 'rgba(139, 148, 158, 0.4)', width: 2 }
        });

        // Sweep Area Polar (Toself algorithm)
        const r_sweep_closed = [0, ...r_sweep, 0];
        const theta_sweep_closed = [theta_sweep_deg[0], ...theta_sweep_deg, theta_sweep_deg[theta_sweep_deg.length - 1]];

        data.push({
            r: r_sweep_closed,
            theta: theta_sweep_closed,
            type: 'scatterpolar',
            mode: 'lines',
            name: 'Área Barrida',
            fill: 'toself',
            line: { color: 'rgba(248, 81, 73, 1)', width: 2 },
            fillcolor: 'rgba(248, 81, 73, 0.2)'
        });

        // Determine max radius dynamically for better zoom, but capped
        const currentMaxR = Math.max(...r_sweep);
        const dynamicExtent = Math.min(Math.max(currentMaxR * 1.2, 5), r_max);

        layout.polar = {
            bgcolor: 'transparent',
            radialaxis: {
                visible: true,
                range: [0, dynamicExtent],
                gridcolor: '#30363d',
                linecolor: '#30363d'
            },
            angularaxis: {
                visible: true,
                direction: "counterclockwise",
                gridcolor: '#30363d',
                linecolor: '#30363d'
            }
        };
    }

    const config = { responsive: true, displayModeBar: false };
    Plotly.react('plot-container', data, layout, config);
}

// Start app
document.addEventListener('DOMContentLoaded', init);
