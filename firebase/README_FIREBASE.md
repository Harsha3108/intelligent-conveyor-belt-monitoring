# Phase 3: Dedicated Firebase Project Setup Guide

Dedicated Firebase Project: **`conveyor-7bf50`**
Database URL: `https://conveyor-7bf50-default-rtdb.asia-southeast1.firebasedatabase.app/`

All project data is stored under `/conveyor_monitoring/`.

## 1. Create the New Firebase Project & Realtime Database
1. Open [Firebase Console](https://console.firebase.google.com/) and click **Add project** (name it `conveyor-belt-monitoring`).
2. In the left menu, go to **Build -> Realtime Database -> Create Database**.
3. Choose your region (e.g., `asia-southeast1` / Singapore) and start in **locked mode**, then copy your new Database URL (`https://<your-new-project>-default-rtdb.<region>.firebasedatabase.app`).

## 2. Apply Security Rules
1. Open **Realtime Database -> Rules**.
2. Copy the contents of `firebase/database.rules.json` and click **Publish**.

## 3. Configure Frontend (`frontend/js/firebase.js`)
1. Go to **Project Settings -> Your apps -> Add app -> Web (`</>`)**.
2. Copy the entire `firebaseConfig` (`apiKey`, `authDomain`, `databaseURL`, `projectId`, `storageBucket`, `messagingSenderId`, `appId`) into `frontend/js/firebase.js`.
3. Never put any Firebase Admin SDK private keys in `frontend/`.

## 4. Configure Backend (`backend/secrets/firebase-service-account.json`)
1. Go to **Project Settings -> Service accounts -> Generate new private key**.
2. Save the downloaded JSON file to `backend/secrets/firebase-service-account.json`.
3. Update `backend/.env` with your new `FIREBASE_DATABASE_URL`.
