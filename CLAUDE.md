# Tomato Spectrometer — Project Plan

## Overview

A DIY spectrometer using a diffraction grating + OV2640 camera (XIAO ESP32-S3 Sense) in a dark box
with a light slit. Captures spectral images of tomatoes, classifies ripeness using a trained SVM model.

**Hardware:**
- Seeed Studio XIAO ESP32-S3 Sense (OV2640 camera)
- TeleAgriCulture Board V2.1 (ESP32-S3, on V2_Lab WiFi — separate device, sensor data only)
- Mac (runs Python pipeline, HTTP server, ML training)
- Diffraction grating + dark box enclosure (to be built)

**Network:** Both devices join V2_Lab WiFi. Mac is reachable via mDNS (`macbook.local`). No static IP or router admin access required.

**4 Ripeness Classes:** `green` | `turning` | `ripe` | `overripe`

---

## ML Pipeline (end-to-end)

```
XIAO firmware (C++)
    │  HTTP POST image over V2_Lab WiFi
    ▼
Mac receiver script (Flask)
    │
    ├── training mode → save to training_data/<class>/ folder
    │       ↓
    │   scripts/images_to_csv.py  →  training_data/tomato_data.csv
    │       ↓
    │   scripts/train_model.py  →  models/tomato_classifier.pkl
    │
    └── inference mode → preprocess → classify → print ripeness + confidence
```

---

## Project Structure

```
tomato-spectrometer/
├── firmware/               # PlatformIO project for XIAO ESP32-S3 Sense
├── scripts/
│   ├── receiver.py         # Flask server: receives images from XIAO
│   ├── images_to_csv.py    # Converts training_data/ folders → CSV
│   ├── train_model.py      # Trains SVM → saves .pkl
│   └── classify.py         # Inference: loads .pkl, classifies single image
├── training_data/
│   ├── green/
│   ├── turning/
│   ├── ripe/
│   └── overripe/
├── models/                 # Saved .pkl model files
└── CLAUDE.md
```

---

## Phase Plan

---

### Phase 1 — XIAO Firmware & Camera Verification ✅ IN PROGRESS

**Goal:** XIAO ESP32-S3 Sense connects to V2_Lab WiFi, captures a frame with the OV2640
camera, and POSTs it to the Mac. Verify the image arrives and is readable.

**Steps:**

1. [ ] Install VS Code + PlatformIO extension
2. [ ] Create a new PlatformIO project in `firmware/` targeting `Seeed XIAO ESP32S3`
3. [ ] Add dependencies to `platformio.ini`:
       - `espressif32` platform
       - `esp32-camera` library
4. [ ] Write firmware (`firmware/src/main.cpp`):
       - Connect to V2_Lab WiFi (hardcode SSID + password for now)
       - Initialize OV2640 camera with correct pin mapping for XIAO ESP32-S3 Sense
       - Capture a single JPEG frame on button press (or at 5-second intervals)
       - HTTP POST the JPEG to `http://<mac-hostname>.local:5000/upload`
5. [ ] Write a minimal Mac receiver (`scripts/receiver.py`):
       - Flask server on port 5000
       - `/upload` endpoint saves incoming image to `training_data/` and returns 200
6. [ ] Test end-to-end: XIAO captures → POSTs → Mac receives → image saved to disk
7. [ ] Verify saved image visually — confirm camera is working and image is not corrupted

**Definition of done:** A JPEG from the XIAO camera appears in `training_data/` on the Mac
with correct content visible in Preview.

---

### Phase 2 — Spectrometer Enclosure & Spectral Image Quality

**Goal:** Build the dark box with diffraction grating and light slit. Verify the spectral
band appears cleanly in the captured image.

**Steps:**

1. [ ] Build dark box enclosure with slit
2. [ ] Mount diffraction grating over camera
3. [ ] Capture spectral images of a known light source (phone flashlight)
4. [ ] Adjust slit width, grating angle, and camera exposure for clean spectral band
5. [ ] Confirm the 28x28 crop will capture the meaningful spectral region

**Definition of done:** Captured image shows a clear spectral band across a dark background.

---

### Phase 3 — Training Image Collection

**Goal:** Collect labeled training images for all 4 ripeness classes.

**Steps:**

1. [ ] Update `scripts/receiver.py` to accept a `?class=green` query parameter and
       route saved images to the correct subfolder
2. [ ] Establish a consistent capture protocol (same distance, same lighting, same angle)
3. [ ] Capture minimum 50 images per class (200 total) — more is better
4. [ ] Review saved images to cull blurry or misaligned frames

**Definition of done:** `training_data/` has ≥50 images per class, all visually consistent.

---

### Phase 4 — CSV Generation & Model Training

**Goal:** Convert training images to CSV and train the SVM classifier.

**Steps:**

1. [ ] Run `scripts/images_to_csv.py` — walks all 4 class subfolders automatically,
       outputs `training_data/tomato_data.csv`
2. [ ] Run `scripts/train_model.py`:
       - Loads CSV
       - Applies StandardScaler (feature normalization)
       - Trains linear SVM with `probability=True`
       - Reports accuracy on 25% test split
       - Saves model to `models/tomato_classifier.pkl`
3. [ ] Evaluate accuracy — target >85% on test set for first pass

**Definition of done:** `models/tomato_classifier.pkl` exists, accuracy reported on console.

---

### Phase 5 — Inference Pipeline

**Goal:** Point the XIAO at a tomato, press a button, get a ripeness prediction on the Mac.

**Steps:**

1. [ ] Update `scripts/receiver.py` with inference mode:
       - Receives image from XIAO
       - Preprocesses: grayscale → 28x28 → flatten
       - Loads `.pkl` (once at startup)
       - Returns prediction + confidence to terminal
2. [ ] Set probability thresholds per class (start at 0.70, tune from results)
3. [ ] Test with tomatoes at each ripeness stage
4. [ ] Log predictions to a CSV with timestamp for review

**Definition of done:** Script prints `Ripe (88% confidence)` when pointed at a ripe tomato.

---

### Phase 6 — Refinement (future)

- Increase training data volume
- Experiment with other classifiers (Random Forest, k-NN, small CNN)
- Add a display or LED indicator on the XIAO for field use (no Mac required)
- Correlate with TeleAgriCulture Board sensor data (temperature, humidity)
- Package inference as a standalone Mac app
