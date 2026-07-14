# Satellite Frame Interpolation (SatInterpNet)

A deep learning research repository for the temporal interpolation and reconstruction of intermediate GOES satellite observations using deep neural networks (CNNs, ConvLSTM, Transformers, and Optical Flow).

---

## 🌟 Overview

Satellite image collections often suffer from temporal gaps due to sensor schedules, downlink limitations, or atmospheric occlusions. **SatInterpNet** focuses on reconstructing high-fidelity intermediate frames between consecutive satellite captures (specifically targeting **NOAA GOES-16 MCMIPF** multispectral imagery) using state-of-the-art spatiotemporal deep learning models.

---

## 📂 Repository Structure

```text
SatInterpNet/
│
├── configs/            # Configuration files (YAML/JSON) for model architecture & training
├── datasets/           # Dataset loaders and pre-downloaded sample patches (.gitignored raw data)
├── models/             # PyTorch implementation of CNN, ConvLSTM, Transformer & Optical Flow architectures
├── preprocessing/      # Cloud masking, band normalization, and spatiotemporal alignment utilities
├── scripts/            # Standalone execution scripts for authentication and connection testing
│   ├── authenticate_gee.py      # Earth Engine OAuth authenticator
│   └── test_gee_connection.py   # Connection verification test against GOES ImageCollection
├── tests/              # Unit tests for data loaders, preprocessing pipelines, and model blocks
├── utils/              # Client helpers and common tools
│   └── gee_client.py            # Robust Google Earth Engine client with .env auto-discovery
│
├── requirements.txt    # Required Python dependencies
└── .gitignore          # Excludes environment credentials, dataset payloads, and cache files
```

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have Python **3.9+** installed along with an active Google Account registered for free academic/non-commercial access to **Google Earth Engine (GEE)**.

### 2. Installation
Clone the repository and install dependencies:

```bash
git clone https://github.com/Koushikdev15/SATELLITE-FRAME-INTERPOLATION.git
cd SATELLITE-FRAME-INTERPOLATION
pip install -r requirements.txt
```

### 3. Google Earth Engine Setup
Create a `.env` file in the root directory (protected by `.gitignore`) and add your registered Google Cloud Project ID:

```env
GEE_PROJECT_ID=satellite-project-502405
```

Authenticate with Earth Engine:
```bash
python scripts/authenticate_gee.py
# Or using CLI: earthengine authenticate
```

Verify your Earth Engine connection:
```bash
python scripts/test_gee_connection.py
```

Expected output:
```text
Google Earth Engine connected successfully.
Project ID: satellite-project-502405
GOES collection size: 374674
GEE connection test passed.
```

---

## 🔬 Research Methods

1. **Optical Flow & Warping (`models/optical_flow.py`)**: Motion estimation across GOES bands using coarse-to-fine feature warping.
2. **ConvLSTM Recurrent Networks (`models/convlstm.py`)**: Capturing long-range temporal dependencies and cloud advection dynamics.
3. **Vision Transformers (`models/transformer.py`)**: Self-attention architectures for spatiotemporal interpolation across multi-spectral channels.

---

## 🛡️ License & Acknowledgments

This research is supported by Google Earth Engine's non-commercial academic access program (`NOAA/GOES/16/MCMIPF` imagery provided by NOAA).
