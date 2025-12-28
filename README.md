# ROAR Repository

A comprehensive stock market analysis and prediction system using Zerodha API integration with Streamlit frontend.

## Project Overview

This repository contains a stock market prediction system that includes:
- **Streamlit Application**: Interactive web interface for stock analysis (`app22.py`)
- **Core Algorithms**: Advanced calculation algorithms for stock predictions embedded in the application
- **Automated Setup**: Self-contained setup script (`run.py`)

## Project Structure

```
.
├── app22.py              # Main Streamlit application (Production Version)
├── app2.py               # Alternative Streamlit app variant
├── app4.py               # Additional app variant
├── app5mins.py           # 5-minute prediction app
├── run.py                # Universal runner script (auto-setup & run)
├── token_manager.py      # Token management utilities
├── requirements.txt      # Python dependencies
├── commands.txt          # Command reference
├── export_to_guru_logic.ipynb  # Jupyter notebook for data export
└── README.md             # This file
```

## Features

- **Stock Market Analysis**: Real-time data fetching from Zerodha API
- **Multiple Timeframes**: Support for hourly, daily, weekly, and monthly predictions
- **Interactive Dashboard**: User-friendly Streamlit interface
- **Token Management**: Secure token handling system
- **Automated Setup**: One-click setup and run script

## Installation

### Prerequisites
- Python 3.7 or higher
- Zerodha API credentials (ENC_TOKEN)

### Setup

1. Clone the repository:
```bash
git clone https://github.com/JithinGK51/roar_repo.git
cd roar_repo
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Set up environment variables (optional):
Create a `.env` file with your Zerodha credentials:
```
ENC_TOKEN=your_enc_token_here
```

## Usage

### Running the Streamlit Application

**Option 1: Using the automated runner (Recommended)**
```bash
python run.py
```
This script automatically:
- Creates a virtual environment (if missing)
- Installs all dependencies
- Launches the Streamlit app

**Option 2: Manual execution**
```bash
streamlit run app22.py
```
