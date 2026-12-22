## Test Protocol: Evaluation Tests

**Project:** Smart Mirror – Hybrid IoT System (Assignment 2) 
**Date:** December 19, 2026 
**Testers:** Anabel Josewski & Sebastian Mautner 
**Component Tested:** VL53L0X Time-of-Flight (ToF) Distance Sensor & Wayland Presence Daemon (\`display\_presence\_service.py\`) 
**System Environment:** Raspberry Pi OS 64-bit (Bookworm / Wayland), Python 3.11/3.12, MagicMirror² Core UI, Vosk STT Engine (`vosk-model-small-de-0.15`), VL53L0X Time-of-Flight Sensor (`0x29`).

--- 

## Test Protocol: Display Activation Under Varying Ambient Light Conditions

### Benchmark Metrics & Execution 
* **Total Benchmark Runs (N):** 30 approach attempts 
* **Target Success Criterion:** Display activation latency &lt; 1.0 s 
* **Execution Duration:** e.g `Time taken: 11.916285090999736` 
* **Overall Results:** **20 / 30 PASS** (66.7% success rate)
---
### Detailed Measurement Breakdown by Light Source (3 Lux Levels) 
| Light Source / Lamp Type | Ambient Light Level (Lux) | Successful Runs (&lt; 1.0 s) | Delayed / Failed Runs (&gt; 1.0 s) | Success Rate (%) | 
| :--- | :---: | :---: | :---: | :---: | 
| **1. Ceiling Lamp** (Bright / Direct Light) | **850 Lux** | **3 / 10** | 7 / 10 | **30.0%** | 
| **2. Wall Lamp** (Bright / Indirect Light) | **450 Lux** | **9 / 10** | 1 / 10 | **90.0%** | 
| **3. Shelf Lamp** (Dimmed / Indirect Light) | **200 Lux** | **8 / 10** | 1 / 10 | **90.0%** | 
| **Total Benchmark** | **80 – 850 Lux** | **20 / 30** | **10 / 30** | **66.7%** | 
---
 ### Analysis &amp; Evaluation 
1. **Environmental Impact (Lux Levels):** 
* The **wall lamp** (~450 Lux) achieved the highest performance (9/10, 90.0%), representing optimal ambient indoor conditions. 
* Direct bright light (**ceiling lamp** @ 850 Lux) and low indirect light (**floor lamp** @ 80 Lux) both yielded lower success rates due to optical signal scattering on the ToF sensor lens. 
2. **Latency Attribution:** 
* Sensor sampling and signal processing (Moving Average filter) take less than 45 ms. 
* The primary delay stems from the TFT monitor panel waking up from HDMI standby via `wlr-randr --output HDMI-A-1 --on\`.

## Voice Command Recognition & Intent Parsing (with Acoustic Interference)

### Benchmark Metrics & Execution 
* **Test Setup:** Evaluation of 5 core voice command categories (N = 50 total command trials) under background noise / interference 
* **Target Criterion:** Intent Recognition Rate (IRR) >= 95%
* **Target Success Criterion:** Display activation latency &lt; 1.0 s 
* **Measured Overall Success Rate:** 74.0% (37 / 50 successful recognitions)
---
 
| Voice Command Syntax / Intent| Tested Variations |Successful Recognitions | Failures / Error Modes | Success Rate (%) | 
| ------ | ------ | ------ | ------ | ------ | 
| "Zeige mir das Wetter in "  | City names  | 6 | Location not found (66%) / Command not understood(33%) | 60.0% |
|"Wechsele Kalender zu (Privat\Feiertage)"| Calendar toggling | 8 |Command not understood| 80.0% |
|"spiele (radio Gong\bayern3\deutschlandfunk\br24)"| Webradio stream selection |10 | None| 100% |
|"radio stoppen"| Stop audio stream | 10 | None| 100.0%|
|"Neuen Kalender Hinzufügen" |Add calendar prompt|3|Command not understood|30.0%|
|TOTAL BENCHMARK|50 Command Trials|37 / 50|13 Failures|74.0%|

### Evaluation & Deviation Analysis:

* Target (<= 95%) was not met (74.0%). Simple fixed commands ("radio stoppen", "spiele radio...") achieved 100% accuracy.
* Complex or dynamic commands ("Neuen Kalender Hinzufügen", weather queries with variable city entities) showed higher failure rates when background noise was introduced.
*Primary error modes: Location not found (entity extraction error) and Command not understood (acoustic masking by background noise).
---

## System Stability &amp; Thermal Telemetry Logging

### Benchmark Metrics & Execution 
* **Test Setup:** 48 hours of continuous system monitoring of presence daemon, voice intent execution, and thermal telemetry inside the closed wooden chassis. 
* Target Criterion: Operating time $\ge 48\text{ h}$ without critical errors, $T_{\text{CPU}} < 65\,^\circ\text{C}$.
* **Target Success Criterion:** Display activation latency &lt; 1.0 s 
* **Measured Result:** 48 h operating time, 0 critical errors
---

### Live System Telemetry Logs:
| Timestamp | Presence-Service works | Commands can be processed | CPU-Temp |
| ------- | ----------- | -----------| ----- |
| 2:00:00 | True | True | 40.2°C |
| 4:00:00 | True | True | 44.3°C |
| 6:00:00 | True | True | 45.8°C |
| 8:00:00 | True | True | 46.6°C |
| 10:00:00 | True | True | 44.1°C |
| 13:00:00 | True | True | 42.5°C |
| 21:00:00 | True | True | 42.3°C |
| 23:00:00 | True | True | 44.7°C |
| 26:00:00 | True | True | 43.5°C |
| 28:00:00 | True | True | 45.8°C |
| 30:00:00 | True | True | 46.0°C |
| 32:00:00 | True | True | 45.3°C |
| 35:00:00 | True | True | 55.4°C |
| 37:00:00 | True | True | 48.2°C |
| 44:00:00 | True | True | 42.1°C |
| 46:00:00 | True | True | 45.6°C |
| 48:00:00 | True | True | 46.6°C |

---

### Analysis & Evaluation
1. CPU Temperature range maintained between 40.0°C and 55.4°C under regular operation. 
2. Absolute Peak Temperature (48h stress test): 55.4°C (well below the 65.0°C limit). 
3. Presence Daemon Uptime: 100% operational (48h continuously without service drops).
4. VoiceService Uptime: 100% Operational 
4. Critical Errors: 0
