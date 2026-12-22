# Smart Mirror – Hybrid IoT System (Assignment 2)

An energy-efficient, privacy-focused Smart Mirror powered by a **Raspberry Pi 4 Model B**. The system combines a **VL53L0X Time-of-Flight (ToF) laser distance sensor** for automated presence control under Wayland (`wlr-randr`) with a **100% local, offline speech recognition engine (Vosk STT)** for time, weather, calendar, news, and web radio – with no cloud dependency for voice recognition.

**Disclaimer**: Although this repository contains the folder IoT-SmartMirror-Abgabe/SourceCode/MagicMirror/, we did NOT write any part of it, except for config.js and custom.css. We do not claim credit for anything else in that folder.

---

## Table of Contents

1. [System Overview & IoT Architecture](#1-system-overview--iot-architecture)
2. [Hardware Setup & Pinout](#2-hardware-setup--pinout)
3. [Installation & Setup](#3-installation--setup)
4. [Custom Code vs. Frameworks & Signal Processing](#4-custom-code-vs-frameworks--signal-processing)
5. [Testing & Evaluation](#5-testing--evaluation)
6. [Troubleshooting](#6-troubleshooting)
7. [Repository Structure](#7-repository-structure)
8. [Task Distribution & Team](#8-task-distribution--team)

---

## 1. System Overview & IoT Architecture

The system follows the classic 4-layer IoT reference architecture and runs on **Raspberry Pi OS 64-bit (Bookworm with Wayland)**:

- **Layer 1 – Sensing & Actuation:** VL53L0X ToF sensor (I²C, `0x29`, detection < 80 cm), USB microphone, 17" TFT LCD panel, active stereo speakers (3.5 mm + USB power), acrylic two-way mirror sheet, and wooden enclosure with convection ventilation holes.
- **Layer 2 – Network & Edge Access:** I²C bus (`GPIO 2` / `GPIO 3`), ALSA/PortAudio & USB audio, HDMI (`HDMI-A-1`), Wi-Fi on the local network.
- **Layer 3 – Edge Processing & Services:** Display daemon (`display_presence_service.py`), Vosk offline STT (`vosk-model-small-de-0.15`, 16,000 Hz mono), intent parser, startup/update scripts, and **PM2** for 24/7 operation.
- **Layer 4 – Application & UI:** **MagicMirror²** (port `8080`, modules: `clock`, `calendar`, `weather`, `newsfeed`, radio service) plus external data feeds (OpenMeteo API, iCal/Google Calendar, Tagesschau RSS, HTTPS/TLS 1.3 audio streams).

---

## 2. Hardware Setup & Pinout

### 2.1 Components
- Raspberry Pi 4 Model B (1 GB RAM) + passive heatsink set (SoC, RAM, USB controller)
- VL53L0X ToF laser distance sensor (I²C)
- USB plug-and-play microphone
- 17" TFT/LCD monitor (HDMI or DVI-to-HDMI, connected to `HDMI-A-1`)
- Active speakers (3.5 mm audio jack + USB power)
- Two-way mirror film / acrylic mirror + enclosure + internal power strip
- Jumper wires (female-to-female, approx. 40 cm), microSD card (min. 16 GB)

### 2.2 VL53L0X Pinout (Raspberry Pi 4B GPIO)

| VL53L0X Pin | Raspberry Pi Pin | GPIO / Function | Description |
| :--- | :--- | :--- | :--- |
| **VCC** | Pin 1 | 3.3V Power | Power supply (3.3 V) |
| **GND** | Pin 6 | Ground | Ground |
| **SDA** | Pin 3 | GPIO 2 (SDA1) | I²C data line |
| **SCL** | Pin 5 | GPIO 3 (SCL1) | I²C clock line |

**Connections overview:** USB microphone to any free USB port, speakers to 3.5 mm jack and USB power, monitor to `HDMI-A-1`.

### 2.3 OS Preparation
1. Flash Raspberry Pi OS (64-bit, Bookworm with Wayland) using Raspberry Pi Imager.
2. Pre-configure hostname (`smartmirror`), user (`pi`), SSH, and Wi-Fi.
3. Insert the microSD card and enable I²C (see Step 4).

---

## 3. Installation & Setup

### Step 1: System Upgrades & Dependencies
Update the system and install the required system packages:
```bash
sudo apt update && sudo apt upgrade -y
sudo apt install -y \
    git \
    python3-pip \
    python3-pil \
    portaudio19-dev \
    ffmpeg \
    unzip \
    wget \
    i2c-tools \
    wlr-randr

```

### Step 2: Node.js

MagicMirror² requires Node.js 22+ (the project spec targets Node.js 26; if `apt` does not provide a matching release, install via NodeSource or `nvm`):

```bash
sudo apt install -y nodejs
```

### Step 3: Configure MagicMirror² (`config/config.js`)

The central-configuration for the MagicMirror-App is stored in SourceCode/MagicMirror/config/config.js. Additional configuration for the layout is in SourceCode/MagicMirror/config/custom.js. The current state is what worked best for our setup, this may not be the case for everyone.

### Step 4: Enable I²C & Install Python Packages

```bash
sudo raspi-config nonint do_i2c 0
pip install -r requirements.txt --break-system-packages

#Verify sensor address 0x29
sudo i2cdetect -y 1

```

### Step 5: Install Vosk Speech Model (German)

```bash
mkdir -p ~/vosk
cd ~/vosk
wget https://alphacephei.com/vosk/models/vosk-model-small-de-0.15.zip
unzip vosk-model-small-de-0.15.zip
mv vosk-model-small-de-0.15 model
rm vosk-model-small-de-0.15.zip

```
The resulting model directory is: `~/vosk/model`.
If you change this, make sure to also change the MODEL_PATH in SourceCode/Services/Voice/VoiceService.py

### Step 6: Configure PM2 Autostart

```bash
sudo npm install -g pm2
pm2 start ecosystem.config.js
pm2 save
pm2 startup

```

Useful PM2 commands:

```bash
pm2 status
pm2 logs
pm2 restart all

```

---

## 4. Custom Code vs. Frameworks & Signal Processing

| Area | Frameworks / Libraries | Baseline / Model | Custom Logic & Configuration |
| --- | --- | --- | --- |
| **UI & Dashboard** | MagicMirror² Core (local) | Standard modules (`clock`, `calendar`, `weather`, `newsfeed`) | Server mode (`0.0.0.0:8080`), `de-DE` locale, module customization |
| **Sensing & Display** | `adafruit-circuitpython-vl53l0x`, `wlr-randr` | I²C driver (`0x29`) | `display_presence_service.py` (moving average, hysteresis, timeout) |
| **Speech Recognition** | `vosk`, `sounddevice` | `vosk-model-small-de-0.15` (45 MB) | `SourceCode/Services/Voice/` (16 kHz mono, intent parser) |
| **Process Management** | PM2 | Systemd autostart | `ecosystem.config.js`, `start.py`, `updater.py` for 24/7 operation |

### 4.1 Presence Control (`display_presence_service.py`)

* **Filtering:** 5-sample moving average to smooth noise and outliers.
* **Hysteresis & Debouncing:** Turn ON below **80 cm** (`TURN_ON_DISTANCE_CM = 80.0`), turn OFF above **100 cm** (`TURN_OFF_DISTANCE_CM = 100.0`) after a 45 s inactivity timeout.
* **Display commands:**

```bash
wlr-randr --output HDMI-A-1 --on
wlr-randr --output HDMI-A-1 --off

```

### 4.2 Local Voice Control (`SourceCode/Services/Voice/`)

* Fixed **16,000 Hz mono (`S16_LE`)** audio stream via ALSA to prevent buffer overflows.
* Gain tuning via `alsamixer` to avoid clipping.
* Local intent parser (e.g., weather or radio commands) with zero cloud speech upload.

### 4.3 Thermal Management & Fallback (Plan B)

* **Primary:** Passive heatsinks plus top/bottom convection ventilation holes in the enclosure.
* **Fallback (Plan B):** Active 5 V fan wired to GPIO pins if sustained load exceeds thermal limits.

---

## 5. Testing & Evaluation

### 5.1 Diagnostic Suite

#### Hardware & Driver Tests

```bash
python3 "SourceCode/Tests/test_distance.py"
python3 "SourceCode/Tests/test_mic.py"
python3 "SourceCode/Tests/test_speaker.py"
python3 "SourceCode/Tests/test_vosk.py"

```

> **Note:** Expected behavior is documented at the beginning of each test.

#### Software & Integration Tests

```bash
python3 "SourceCode/Tests/test_command_handler.py"
python3 "SourceCode/Tests/unit_test_hand.py"
python3 "SourceCode/Tests/test_calender.py"
python3 "SourceCode/Tests/test_weather.py"
python3 "SourceCode/Tests/test_radio.py"
python3 "SourceCode/Tests/test_alert.py"
python3 "SourceCode/Tests/test_updater.py"
python3 "SourceCode/Tests/test_res_los.py"
python3 "SourceCode/Tests/Inttest1.py"

```

### 5.2 Benchmark Results (Assignment 2)

| Metric | Test Scenario | Target | Measured Result | Status |
| --- | --- | --- | --- | --- |
| **Display Reaction Time** | Proximity test (N = 30) via `wlr-randr` | < 1.0 s in 19/20 | 20 / 30 tests passed | Partially met |
| **Recognition Rate (STT)** | Vosk intent test (N = 50, 0.5 / 1.5 / 2.5 m) | 95% | 74% | Failed |
| **Thermals & Power** | 48-hour stress test (UI + sensors) | CPU < 65 °C, 48 h | Max 55 °C, 48h | Passed |

More Details on this can be found in [Documentation/Test_Protocol.md](Documentation/Test_Protocol.md).

---

## 6. Troubleshooting

1. **Distance Sensor (`OSError: [Errno 121] Remote I/O error` or `0.0 cm`)**
* Remove the protective film from the sensor lens.
* Check I²C wiring and verify address `0x29` with `sudo i2cdetect -y 1`.


2. **Wayland Display Control (`wlr-randr` missing or state unchanged)**
* Install package: `sudo apt install -y wlr-randr`.
* Verify Wayland session: `echo $WAYLAND_DISPLAY` (expected: `wayland-0`).
* Test manually: `wlr-randr --output HDMI-A-1 --off` and `--on`.


3. **USB Microphone & Audio (`ALSA lib pcm_hw.c` or no sound)**
* List devices: `arecord -l` (capture) and `aplay -l` (playback).
* Adjust volume/gain: `alsamixer`.
* Match card index or device name in test scripts to `arecord -l`.

4. **Python Path Resolution (`No such directory`)
* This repository is a clone made by hand for the purpose of handing in the Codebase, we ported it over from the version on our PI by hand.
* It is possible that some paths may still wrong despite our best efforts.
* If an such an error occurs change the path to a valid one.

---

## 7. Repository Structure

```text
IoT_SmartMirror/
├── Documentation/
│   └── Test_Protocol.md
├── Logs/
├── SourceCode/
│   ├── Config/
│   │   ├── calendars.json
│   │   ├── calendar.json
│   │   ├── config.js
│   │   ├── weather_location.js
│   │   └── Calendars.sample.json
│   ├── Services/
│   │   ├── Calender/
│   │   │   ├── Registration/
│   │   │   │   ├── Webapp/
│   │   │   │   │   ├── app.py
│   │   │   │   │   ├── Static/
│   │   │   │   │   └── templates/
│   │   │   │   ├── __init__.py
│   │   │   │   ├── registration_logic.py
│   │   │   │   └── registration_manager.py
│   │   │   ├── __init__.py
│   │   │   └── manager.py
│   │   ├── Radio/
│   │   │   ├── __init__.py
│   │   │   └── radio.py
│   │   ├── Voice/
│   │   │   ├── Command_Handler.py
│   │   │   ├── VoiceService.py
│   │   │   ├── __init__.py
│   │   │   └── Recognition.py
│   │   ├── Weather/
│   │   │   ├── __init__.py
│   │   │   └── Manager.py
│   │   ├── __init__.py
│   │   ├── display_presence_service.py
│   │   ├── start.py
│   │   └── updater.py
│   ├── Tests/
│   │   ├── __init__.py
│   │   ├── Inttest1.py
│   │   ├── test_alert.py
│   │   ├── test_calender.py
│   │   ├── test_command_handler.py
│   │   ├── test_distance.py
│   │   ├── test_mic.py
│   │   ├── test_radio.py
│   │   ├── test_reg_logic.py
│   │   ├── test_reg_manager.py
│   │   ├── test_res_los.py
│   │   ├── test_speaker.py
│   │   ├── test_updater.py
│   │   ├── test_vosk.py
│   │   ├── test_weather.py
│   │   └── unit_test_hand.py
│   ├── __init__.py
│   └── MagicMirror /
│       ├── config /
│       │   ├── config.js
│       │   └── custom.css 
│       └── ...
├── README.md
└── ecosystem.config.js

```

---

## 8. Task Distribution & Team

* **Anabel Josewski:** Hardware procurement & assembly, ToF sensor integration, power supply design, physical enclosure (wooden chassis, cardboard frame), Wayland display presence daemon (`display_presence_service.py`), signal filtering (moving average, hysteresis), and diagnostic test suite (`SourceCode/Tests/`).
* **Sebastian Mautner:** Software architecture, voice processing pipeline (Vosk STT & intent parser), MagicMirror² UI customization, PM2 autostart orchestration (`ecosystem.config.js`), and web radio service.
* **Joint Effort:** System integration, final prototype assembly, testing, and statistical evaluation.

## 9. AI Usage Statement

AI was used in this project to help with coding, all generated code was reviewed by a human before being implemented into the codebase. It was also used to help with configuration issues on the raspberry pi.

```
