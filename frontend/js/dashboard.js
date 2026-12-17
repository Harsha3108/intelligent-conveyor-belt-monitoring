/**
 * dashboard.js - Main dashboard controller, DOM updates, alerts, maintenance log,
 * and Phase 1 Demo Simulation mode (automatically yields to Firebase when configured).
 */

(function () {
  const state = {
    demoPaused: false,
    scenario: 'normal',
    hallCount: 12,
    missingCount: 0,
    fanOn: false,
    alerts: [],
    lastAlertKeys: {},
    cameraHistory: [],
    maintenance: [
      {
        date: '2026-12-16 14:20',
        condition: 'Healthy',
        note: 'Initial belt splice alignment and magnetic marker verified.',
      },
      {
        date: '2026-12-17 09:15',
        condition: 'Healthy',
        note: 'MPU6050 I2C & LM393 3144 Hall sensor bench check completed.',
      },
    ],
  };

  function setBadge(el, text, variant) {
    if (!el) return;
    el.className = `badge badge-${variant}`;
    el.textContent = text;
  }

  function drawSimulatedCameraFrame(damageClass, confidence) {
    const canvas = document.getElementById('cameraPreviewCanvas');
    if (!canvas) return;
    const ctx = canvas.getContext('2d');
    const w = canvas.width;
    const h = canvas.height;

    // Dark conveyor belt background
    ctx.fillStyle = '#0f172a';
    ctx.fillRect(0, 0, w, h);

    // Belt surface
    ctx.fillStyle = '#1e293b';
    ctx.fillRect(40, 60, w - 80, h - 120);

    // Belt texture lines
    ctx.strokeStyle = '#334155';
    ctx.lineWidth = 2;
    for (let x = 60; x < w - 60; x += 45) {
      ctx.beginPath();
      ctx.moveTo(x, 60);
      ctx.lineTo(x, h - 60);
      ctx.stroke();
    }

    // Belt joint splice seam
    ctx.strokeStyle = damageClass === 'Healthy' ? '#10b981' : damageClass === 'Minor Damage' ? '#f59e0b' : '#ef4444';
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(w / 2, 60);
    ctx.lineTo(w / 2, h - 60);
    ctx.stroke();

    // Magnetic marker near joint
    ctx.fillStyle = '#38bdf8';
    ctx.fillRect(w / 2 + 12, 85, 22, 14);
    ctx.fillStyle = '#e2e8f0';
    ctx.font = '11px monospace';
    ctx.fillText('MAG MARKER', w / 2 + 40, 96);

    // Simulated defect highlight when not Healthy
    if (damageClass !== 'Healthy') {
      ctx.strokeStyle = '#ef4444';
      ctx.lineWidth = 2;
      ctx.strokeRect(w / 2 - 28, h / 2 - 30, 56, 60);
      ctx.fillStyle = '#fca5a5';
      ctx.font = 'bold 12px sans-serif';
      ctx.fillText('ANOMALY REGION (DEMO)', w / 2 - 78, h / 2 - 40);
    }

    // Watermark
    ctx.fillStyle = 'rgba(248, 250, 252, 0.65)';
    ctx.font = '12px monospace';
    ctx.fillText(`ESP32-CAM DEMO FRAME • ${new Date().toLocaleTimeString()}`, 14, 24);

    const lbl = document.getElementById('camOverlayLabel');
    const conf = document.getElementById('camOverlayConf');
    if (lbl) lbl.textContent = `Class: ${damageClass} (Demo Mode)`;
    if (conf) conf.textContent = `Conf: ${confidence}%`;
  }

  function addAlertIfNew(key, severity, sensor, message) {
    const now = Date.now();
    // Alert deduplication cooldown: 15 seconds in demo
    if (state.lastAlertKeys[key] && now - state.lastAlertKeys[key] < 15000) {
      return;
    }
    state.lastAlertKeys[key] = now;
    state.alerts.unshift({
      id: `alt_${now}_${Math.floor(Math.random() * 1000)}`,
      severity,
      sensor,
      message,
      timestamp: new Date(now).toLocaleTimeString(),
      acknowledged: false,
    });
    if (state.alerts.length > 25) state.alerts.pop();
    renderAlerts();
  }

  function renderAlerts() {
    const container = document.getElementById('alertList');
    const filter = document.getElementById('alertFilterSelect')?.value || 'all';
    if (!container) return;

    const filtered = state.alerts.filter((a) => {
      if (filter === 'critical') return a.severity === 'critical';
      if (filter === 'warning') return a.severity === 'warning';
      if (filter === 'unack') return !a.acknowledged;
      return true;
    });

    if (!filtered.length) {
      container.innerHTML = `<p class="kpi-meta">No alerts matching filter.</p>`;
      return;
    }

    container.innerHTML = filtered
      .map(
        (a) => `
      <div class="alert-item severity-${a.severity} ${a.acknowledged ? 'acknowledged' : ''}">
        <div>
          <div class="alert-title">[${a.severity.toUpperCase()}] ${a.message}</div>
          <div class="alert-meta">Sensor: ${a.sensor} &bull; ${a.timestamp} ${a.acknowledged ? '&bull; Acknowledged' : ''}</div>
        </div>
        ${a.acknowledged
            ? '<span class="badge badge-muted">Ack</span>'
            : `<button class="btn btn-sm" onclick="window.ackAlert('${a.id}')">Acknowledge</button>`
          }
      </div>`
      )
      .join('');
  }

  window.ackAlert = function (id) {
    const found = state.alerts.find((a) => a.id === id);
    if (found) {
      found.acknowledged = true;
      renderAlerts();
      if (window.ConveyorFirebase.isConfigured()) {
        window.ConveyorFirebase.acknowledgeAlert(id);
      }
    }
  };

  function renderMaintenance() {
    const tbody = document.getElementById('maintenanceTableBody');
    if (!tbody) return;
    tbody.innerHTML = state.maintenance
      .map((m) => {
        const badgeClass = m.condition === 'Healthy' ? 'normal' : m.condition === 'Repaired' ? 'info' : 'warning';
        return `
        <tr>
          <td>${m.date}</td>
          <td><span class="badge badge-${badgeClass}">${m.condition}</span></td>
          <td>${m.note}</td>
        </tr>`;
      })
      .join('');
  }

  function updateCameraHistory(damageClass, confidence) {
    const timeStr = new Date().toLocaleTimeString();
    state.cameraHistory.unshift({ time: timeStr, damageClass, confidence });
    if (state.cameraHistory.length > 6) state.cameraHistory.pop();

    const strip = document.getElementById('cameraHistoryStrip');
    if (!strip) return;
    strip.innerHTML = state.cameraHistory
      .map(
        (item) => `
      <div class="camera-thumb">
        <div style="font-weight: 700; color: var(--text-primary);">${item.damageClass}</div>
        <div style="color: var(--text-secondary);">${item.confidence}% &bull; ${item.time}</div>
      </div>`
      )
      .join('');
  }

  function applyTelemetryToUI(data) {
    const nowStr = new Date(data.timestamp || Date.now()).toLocaleTimeString();
    document.getElementById('lastUpdateText').textContent = nowStr;

    // Top status badges
    const sysBadge = document.getElementById('systemOnlineBadge');
    sysBadge.className = `badge badge-${data.systemOnline ? 'normal' : 'danger'}`;
    sysBadge.innerHTML = `<span class="pulse-dot"></span> ${data.systemOnline ? 'System Online' : 'ESP32 Offline'}`;

    setBadge(
      document.getElementById('motorStatusBadge'),
      `Motor: ${data.motorRunning ? 'Running' : 'Stopped'}`,
      data.motorRunning ? 'info' : 'muted'
    );

    // KPI Cards
    document.getElementById('kpiSystemValue').textContent = data.systemOnline ? 'Active' : 'Offline';
    document.getElementById('kpiSystemMeta').textContent = `Wi-Fi RSSI: ${data.rssiDbm} dBm • Buzzer: ${data.buzzerActive ? 'ACTIVE' : 'Idle'}`;
    setBadge(document.getElementById('kpiSystemBadge'), data.systemOnline ? 'Online' : 'Offline', data.systemOnline ? 'normal' : 'danger');

    document.getElementById('kpiCurrentValue').textContent = `${data.currentA.toFixed(2)} A`;
    setBadge(document.getElementById('kpiMotorBadge'), data.motorRunning ? 'Running' : 'Stopped', data.motorRunning ? 'normal' : 'muted');

    // Belt Joint Status (explicitly distinguishes missing marker vs abnormal interval vs monitoring error)
    const jointEl = document.getElementById('kpiJointValue');
    const jointBadge = document.getElementById('kpiJointBadge');
    jointEl.textContent = data.jointStatus;
    const jointVariant =
      data.jointStatus === 'Normal'
        ? 'normal'
        : data.jointStatus === 'Abnormal Detection Interval'
          ? 'warning'
          : 'danger';
    setBadge(jointBadge, data.jointStatus, jointVariant);

    // Temperature & Fan (with hysteresis)
    document.getElementById('kpiTempValue').textContent = `${data.temperatureC.toFixed(1)} °C`;
    setBadge(document.getElementById('kpiFanBadge'), `Fan: ${data.fanOn ? 'ON' : 'OFF'}`, data.fanOn ? 'warning' : 'muted');

    // Vibration AI KPI
    document.getElementById('kpiVibValue').textContent = `${data.vibrationRms.toFixed(2)} g`;
    const vibVariant =
      data.aiVibrationClass === 'Normal' ? 'normal' : data.aiVibrationClass === 'Mild Anomaly' ? 'warning' : 'danger';
    setBadge(document.getElementById('kpiVibBadge'), data.aiVibrationClass, vibVariant);

    // Live Sensors
    document.getElementById('hallCount').textContent = data.hallDetections;
    document.getElementById('hallInterval').textContent = `${data.jointIntervalMs} ms`;
    document.getElementById('hallExpected').textContent = `${data.expectedIntervalMs} ms`;
    document.getElementById('hallMissing').textContent = data.missingDetections;
    setBadge(document.getElementById('hallStateBadge'), data.jointStatus, jointVariant);

    document.getElementById('mpuAccel').textContent = `${data.ax.toFixed(2)} / ${data.ay.toFixed(2)} / ${data.az.toFixed(2)}`;
    document.getElementById('mpuGyro').textContent = `${data.gx.toFixed(1)} / ${data.gy.toFixed(1)} / ${data.gz.toFixed(1)}`;
    document.getElementById('mpuRmsPeak').textContent = `${data.vibrationRms.toFixed(2)} / ${data.vibrationPeak.toFixed(2)} g`;
    document.getElementById('mpuStdMag').textContent = `${data.vibrationStd.toFixed(2)} / ${data.accelMag.toFixed(2)} g`;

    document.getElementById('acsCurrent').textContent = `${data.currentA.toFixed(2)} A`;
    document.getElementById('dsTemp').textContent = `${data.temperatureC.toFixed(1)} °C`;
    document.getElementById('fanStatusText').textContent = data.fanOn ? 'ON (Cooling)' : 'OFF';
    document.getElementById('buzzerStatusText').textContent = data.buzzerActive ? 'ALARMING' : 'SILENT';
    setBadge(document.getElementById('relayBadge'), `Relay: ${data.fanOn ? 'ON' : 'OFF'}`, data.fanOn ? 'warning' : 'muted');

    // AI & Camera
    document.getElementById('aiVibClass').textContent = data.aiVibrationClass;
    document.getElementById('aiVibMeta').textContent = `${data.aiVibConfidence}% • ${nowStr}`;
    document.getElementById('aiCamClass').textContent = data.cameraDamageClass;
    document.getElementById('aiCamMeta').textContent = `${data.cameraConfidence}% • ${nowStr}`;
    document.getElementById('camCaptureTime').textContent = `Captured: ${nowStr}`;

    drawSimulatedCameraFrame(data.cameraDamageClass, data.cameraConfidence);
    updateCameraHistory(data.cameraDamageClass, data.cameraConfidence);
    window.ConveyorCharts.appendTelemetry(data);
  }

  function generateDemoTelemetry() {
    const s = state.scenario;
    const rand = (min, max) => min + Math.random() * (max - min);

    let temp = rand(38, 44);
    let current = rand(1.3, 1.55);
    let rms = rand(0.14, 0.24);
    let peak = rms + rand(0.1, 0.22);
    let interval = Math.round(rand(2440, 2560));
    let jointStatus = 'Normal';
    let aiVibClass = 'Normal';
    let aiVibConf = Math.round(rand(91, 97));
    let camClass = 'Healthy';
    let camConf = Math.round(rand(89, 96));
    let buzzer = false;

    if (s === 'abnormal_interval') {
      interval = Math.round(rand(3100, 3600));
      jointStatus = 'Abnormal Detection Interval';
      aiVibClass = 'Mild Anomaly';
      rms = rand(0.45, 0.68);
      peak = rms + rand(0.25, 0.45);
      camClass = 'Minor Damage';
      buzzer = true;
      addAlertIfNew('abnormal_int', 'warning', 'LM393 3144 Hall', `Abnormal joint interval (${interval} ms vs 2500 ms expected).`);
    } else if (s === 'missing_marker') {
      interval = 0;
      state.missingCount += 1;
      jointStatus = 'Missing Marker Detection';
      camClass = 'Moderate Damage';
      buzzer = true;
      addAlertIfNew('missing_marker', 'critical', 'LM393 3144 Hall', 'Missing magnetic marker detection (verify sensor alignment vs joint rupture).');
    } else if (s === 'high_vibration') {
      rms = rand(1.1, 1.55);
      peak = rms + rand(0.6, 0.95);
      current = rand(2.4, 3.1);
      aiVibClass = 'High Anomaly';
      aiVibConf = Math.round(rand(86, 95));
      camClass = 'Severe Damage';
      buzzer = true;
      addAlertIfNew('high_vib', 'critical', 'MPU6050', `High vibration anomaly detected (RMS ${rms.toFixed(2)} g).`);
    } else if (s === 'overheat') {
      temp = rand(80.5, 86.0);
      current = rand(2.1, 2.6);
      buzzer = true;
      addAlertIfNew('overheat', 'critical', 'DHT11', `Motor temperature ${temp.toFixed(1)}°C >= 80°C threshold. Cooling fan ON.`);
    } else {
      state.hallCount += 1;
    }

    // Hysteresis demo logic: ON >= 80°C, OFF <= 30°C
    if (temp >= 80) state.fanOn = true;
    else if (temp <= 30) state.fanOn = false;

    return {
      timestamp: Date.now(),
      systemOnline: true,
      motorRunning: true,
      rssiDbm: Math.round(rand(-64, -52)),
      hallDetections: state.hallCount,
      jointIntervalMs: interval,
      expectedIntervalMs: 2500,
      missingDetections: state.missingCount,
      jointStatus,
      ax: rand(-0.08, 0.08) * (rms * 4),
      ay: rand(-0.08, 0.08) * (rms * 4),
      az: 0.98 + rand(-0.05, 0.05),
      gx: rand(-2.5, 2.5) * (rms * 5),
      gy: rand(-2.5, 2.5) * (rms * 5),
      gz: rand(-1.5, 1.5) * (rms * 5),
      accelMag: 1.0 + rms * 0.4,
      vibrationRms: rms,
      vibrationStd: rms * 0.35,
      vibrationPeak: peak,
      currentA: current,
      temperatureC: temp,
      fanOn: state.fanOn,
      buzzerActive: buzzer,
      aiVibrationClass: aiVibClass,
      aiVibConfidence: aiVibConf,
      cameraDamageClass: camClass,
      cameraConfidence: camConf,
    };
  }

  document.addEventListener('DOMContentLoaded', () => {
    window.ConveyorCharts.initAll();
    renderMaintenance();
    renderAlerts();

    const scenarioSelect = document.getElementById('scenarioSelect');
    if (scenarioSelect) {
      scenarioSelect.addEventListener('change', (e) => {
        state.scenario = e.target.value;
      });
    }

    const toggleBtn = document.getElementById('toggleStreamBtn');
    if (toggleBtn) {
      toggleBtn.addEventListener('click', () => {
        state.demoPaused = !state.demoPaused;
        toggleBtn.textContent = state.demoPaused ? 'Resume Demo' : 'Pause Demo';
      });
    }

    const alertFilter = document.getElementById('alertFilterSelect');
    if (alertFilter) {
      alertFilter.addEventListener('change', renderAlerts);
    }

    const maintForm = document.getElementById('maintenanceForm');
    if (maintForm) {
      maintForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const noteInput = document.getElementById('maintNoteInput');
        const condSelect = document.getElementById('maintConditionSelect');
        const note = noteInput.value.trim();
        if (!note) return;

        const entry = {
          date: new Date().toLocaleString(),
          condition: condSelect.value,
          note,
        };
        state.maintenance.unshift(entry);
        renderMaintenance();
        noteInput.value = '';

        if (window.ConveyorFirebase.isConfigured()) {
          window.ConveyorFirebase.addMaintenanceNote(entry);
        }
      });
    }

    const firebaseReady = window.ConveyorFirebase.init();
    if (firebaseReady) {
      document.getElementById('demoBanner').style.display = 'none';
      setBadge(document.getElementById('dataModeBadge'), 'LIVE FIREBASE', 'normal');

      window.ConveyorFirebase.subscribePath('telemetry', (payload) => {
        if (payload && typeof payload.temperatureC === 'number') {
          applyTelemetryToUI({
            ...payload,
            cameraDamageClass: payload.cameraDamageClass || 'Healthy',
            cameraConfidence: payload.cameraConfidence || 85,
          });
        }
      });

      window.ConveyorFirebase.subscribePath('alerts', (rawAlerts) => {
        if (!rawAlerts) return;
        state.alerts = Object.values(rawAlerts)
          .sort((a, b) => (b.timestamp || 0) - (a.timestamp || 0))
          .map((a) => ({
            ...a,
            timestamp: new Date(a.timestamp || Date.now()).toLocaleTimeString(),
          }));
        renderAlerts();
      });

      window.ConveyorFirebase.subscribePath('camera_latest', (cam) => {
        if (!cam) return;
        const cls = cam.cameraDamageClass || 'Healthy';
        const conf = cam.confidence || 0;
        const tsStr = new Date(cam.capturedAt || Date.now()).toLocaleTimeString();

        document.getElementById('aiCamClass').textContent = cls;
        document.getElementById('aiCamMeta').textContent = `${conf}% • ${tsStr}`;
        document.getElementById('camCaptureTime').textContent = `Captured: ${tsStr}`;

        const imgEl = document.getElementById('cameraLiveImg');
        const canvasEl = document.getElementById('cameraPreviewCanvas');
        if (cam.imageUrl && imgEl) {
          imgEl.onload = () => {
            imgEl.style.display = 'block';
            if (canvasEl) canvasEl.style.display = 'none';
          };
          imgEl.onerror = () => {
            imgEl.style.display = 'none';
            if (canvasEl) canvasEl.style.display = 'block';
            drawSimulatedCameraFrame(cls, conf);
          };
          imgEl.src = cam.imageUrl;
          document.getElementById('camOverlayLabel').textContent = `Class: ${cls}`;
          document.getElementById('camOverlayConf').textContent = `Conf: ${conf}%`;
        } else {
          drawSimulatedCameraFrame(cls, conf);
        }
        updateCameraHistory(cls, conf);
      });

      window.ConveyorFirebase.subscribePath('maintenance_history', (rawMaint) => {
        if (!rawMaint) return;
        state.maintenance = Object.values(rawMaint)
          .sort((a, b) => (b.timestamp || 0) - (a.timestamp || 0))
          .map((m) => ({
            date: m.date || new Date(m.timestamp || Date.now()).toLocaleString(),
            condition: m.condition || 'Healthy',
            note: m.note || '',
          }));
        renderMaintenance();
      });
    } else {
      // Phase 1 Demo Mode tick
      applyTelemetryToUI(generateDemoTelemetry());
      setInterval(() => {
        if (!state.demoPaused) {
          applyTelemetryToUI(generateDemoTelemetry());
        }
      }, 2500);
    }
  });
})();
