/**
 * firebase.js - Firebase Realtime Database integration layer (Frontend)
 *
 * SECURITY NOTE:
 * - Only public Firebase Web App config goes here (never Firebase Admin SDK private keys).
 * - Database path structure: /conveyor_monitoring/
 * - In Phase 1 (before Phase 3 Firebase setup), `isConfigured` is false and the
 *   dashboard safely runs in clearly labelled DEMO / SIMULATED DATA mode.
 */

window.ConveyorFirebase = (function () {
  // Dedicated Firebase project for ConveyorGuard AI (do NOT mix with beneficiary-details or other projects)
  const firebaseConfig = {
    apiKey: 'AIzaSyDQIQhaEmBkAGGrMQ3gtXdqURoeLL9FSGM',
    authDomain: 'conveyor-7bf50.firebaseapp.com',
    databaseURL: 'https://conveyor-7bf50-default-rtdb.asia-southeast1.firebasedatabase.app',
    projectId: 'conveyor-7bf50',
    storageBucket: 'conveyor-7bf50.firebasestorage.app',
    messagingSenderId: '377909661168',
    appId: '1:377909661168:web:16ed15c8637e1aa9d9a135',
  };

  let db = null;
  let configured = false;

  function isPlaceholder(val) {
    return !val || val.startsWith('YOUR_');
  }

  function init() {
    if (
      typeof firebase === 'undefined' ||
      isPlaceholder(firebaseConfig.apiKey) ||
      isPlaceholder(firebaseConfig.databaseURL)
    ) {
      configured = false;
      return false;
    }

    try {
      if (!firebase.apps.length) {
        firebase.initializeApp(firebaseConfig);
      }
      db = firebase.database();
      configured = true;
      return true;
    } catch (err) {
      console.error('[ConveyorFirebase] Initialization failed:', err);
      configured = false;
      return false;
    }
  }

  function subscribePath(subpath, onData, onError) {
    if (!configured || !db) return null;
    const clean = subpath ? `/conveyor_monitoring/${subpath}` : '/conveyor_monitoring';
    const ref = db.ref(clean);
    const listener = ref.on(
      'value',
      (snapshot) => {
        if (onData) onData(snapshot.val());
      },
      (error) => {
        console.error(`[ConveyorFirebase] RTDB read error (${clean}):`, error);
        if (onError) onError(error);
      }
    );
    return () => ref.off('value', listener);
  }

  function subscribeConveyorMonitoring(onData, onError) {
    return subscribePath('telemetry', onData, onError);
  }

  function acknowledgeAlert(alertId) {
    if (!configured || !db) return Promise.resolve(false);
    return db
      .ref(`/conveyor_monitoring/alerts/${alertId}`)
      .update({ acknowledged: true, acknowledgedAt: Date.now() })
      .then(() => true)
      .catch((err) => {
        console.error('[ConveyorFirebase] Failed to acknowledge alert:', err);
        return false;
      });
  }

  function addMaintenanceNote(entry) {
    if (!configured || !db) return Promise.resolve(false);
    return db
      .ref('/conveyor_monitoring/maintenance_history')
      .push(entry)
      .then(() => true)
      .catch((err) => {
        console.error('[ConveyorFirebase] Failed to add maintenance note:', err);
        return false;
      });
  }

  return {
    init,
    isConfigured: () => configured,
    subscribePath,
    subscribeConveyorMonitoring,
    acknowledgeAlert,
    addMaintenanceNote,
  };
})();
