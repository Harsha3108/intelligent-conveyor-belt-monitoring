/**
 * charts.js - Chart.js historical analysis charts for ConveyorGuard AI
 */

window.ConveyorCharts = (function () {
  const MAX_POINTS = 20;
  const charts = {};

  const baseOptions = {
    responsive: true,
    maintainAspectRatio: false,
    animation: { duration: 250 },
    plugins: {
      legend: {
        labels: { color: '#94a3b8', font: { size: 11 } },
      },
    },
    scales: {
      x: {
        ticks: { color: '#64748b', maxRotation: 0, autoSkip: true, maxTicksLimit: 6 },
        grid: { color: 'rgba(148, 163, 184, 0.08)' },
      },
      y: {
        ticks: { color: '#94a3b8' },
        grid: { color: 'rgba(148, 163, 184, 0.1)' },
      },
    },
  };

  function createLineChart(canvasId, datasets, yExtra = {}) {
    const ctx = document.getElementById(canvasId);
    if (!ctx || typeof Chart === 'undefined') return null;

    return new Chart(ctx, {
      type: 'line',
      data: { labels: [], datasets },
      options: {
        ...baseOptions,
        scales: {
          ...baseOptions.scales,
          y: { ...baseOptions.scales.y, ...yExtra },
        },
      },
    });
  }

  function initAll() {
    charts.temp = createLineChart(
      'tempChart',
      [
        {
          label: 'Motor Temp (°C)',
          data: [],
          borderColor: '#f59e0b',
          backgroundColor: 'rgba(245, 158, 11, 0.15)',
          tension: 0.3,
          fill: true,
        },
      ],
      { suggestedMin: 20, suggestedMax: 95 }
    );

    charts.current = createLineChart(
      'currentChart',
      [
        {
          label: 'Motor Current (A)',
          data: [],
          borderColor: '#38bdf8',
          backgroundColor: 'rgba(56, 189, 248, 0.15)',
          tension: 0.3,
          fill: true,
        },
      ],
      { suggestedMin: 0, suggestedMax: 5 }
    );

    charts.vibration = createLineChart(
      'vibrationChart',
      [
        {
          label: 'RMS Vibration (g)',
          data: [],
          borderColor: '#10b981',
          backgroundColor: 'rgba(16, 185, 129, 0.12)',
          tension: 0.3,
          fill: true,
        },
        {
          label: 'Peak Vibration (g)',
          data: [],
          borderColor: '#ef4444',
          borderDash: [4, 4],
          tension: 0.3,
          fill: false,
        },
      ],
      { suggestedMin: 0, suggestedMax: 2.5 }
    );

    charts.interval = createLineChart(
      'intervalChart',
      [
        {
          label: 'Joint Interval (ms)',
          data: [],
          borderColor: '#818cf8',
          backgroundColor: 'rgba(129, 140, 248, 0.15)',
          tension: 0.25,
          fill: true,
        },
      ],
      { suggestedMin: 1500, suggestedMax: 4500 }
    );

    charts.anomaly = createLineChart(
      'anomalyChart',
      [
        {
          label: 'AI Anomaly Level (0=Normal, 1=Mild, 2=High)',
          data: [],
          borderColor: '#f43f5e',
          backgroundColor: 'rgba(244, 63, 94, 0.15)',
          stepped: true,
          fill: true,
        },
      ],
      {
        min: 0,
        max: 2.2,
        ticks: {
          color: '#94a3b8',
          stepSize: 1,
          callback: (val) => (val === 0 ? 'Normal' : val === 1 ? 'Mild' : val === 2 ? 'High' : ''),
        },
      }
    );
  }

  function pushPoint(chart, label, values) {
    if (!chart) return;
    chart.data.labels.push(label);
    if (chart.data.labels.length > MAX_POINTS) {
      chart.data.labels.shift();
    }
    values.forEach((v, idx) => {
      chart.data.datasets[idx].data.push(v);
      if (chart.data.datasets[idx].data.length > MAX_POINTS) {
        chart.data.datasets[idx].data.shift();
      }
    });
    chart.update('none');
  }

  function appendTelemetry(data) {
    const label = new Date(data.timestamp || Date.now()).toLocaleTimeString();
    pushPoint(charts.temp, label, [data.temperatureC]);
    pushPoint(charts.current, label, [data.currentA]);
    pushPoint(charts.vibration, label, [data.vibrationRms, data.vibrationPeak]);
    pushPoint(charts.interval, label, [data.jointIntervalMs]);

    const levelMap = { Normal: 0, 'Mild Anomaly': 1, 'High Anomaly': 2 };
    const level = levelMap[data.aiVibrationClass] ?? 0;
    pushPoint(charts.anomaly, label, [level]);
  }

  return {
    initAll,
    appendTelemetry,
  };
})();
