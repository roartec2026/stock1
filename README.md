# ROAR Repository

A comprehensive stock market analysis and prediction system using Zerodha API integration with Streamlit frontend and modular backend architecture.

## Project Overview

This repository contains a complete stock market prediction system that includes:
- **Streamlit Application**: Interactive web interface for stock analysis (`app22.py`)
- **Modular Backend**: RESTful API built with Flask (`roarshatsto/repos/`)
- **Stock Dashboard**: Frontend web interface (`roarshatsto/stock/`)
- **Core Algorithms**: Advanced calculation algorithms for stock predictions

## Project Structure

```
.
├── app22.py              # Main Streamlit application
├── app2.py               # Alternative Streamlit app
├── app4.py               # Additional app variant
├── app5mins.py           # 5-minute prediction app
├── run.py                # Universal runner script (auto-setup & run)
├── token_manager.py      # Token management utilities
├── requirements.txt      # Python dependencies
├── commands.txt          # Command reference
├── export_to_guru_logic.ipynb  # Jupyter notebook for data export
│
├── roarshatsto/
│   ├── repos/           # Modular backend API
│   │   ├── algorithms/  # Core calculation algorithms
│   │   ├── api/         # Flask API routes
│   │   ├── services/    # Business logic layer
│   │   ├── utils/       # Utility functions
│   │   └── run.py       # Backend entry point
│   │
│   └── stock/           # Frontend web interface
│       ├── index.html
│       ├── script.js
│       └── style.css
│
└── README.md            # This file
```

## Features

- **Stock Market Analysis**: Real-time data fetching from Zerodha API
- **Multiple Timeframes**: Support for hourly, daily, weekly, and monthly predictions
- **Interactive Dashboard**: User-friendly Streamlit interface
- **RESTful API**: Modular backend for integration with frontend applications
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
- Creates a virtual environment
- Installs all dependencies
- Launches the Streamlit app

**Option 2: Manual execution**
```bash
streamlit run app22.py
```

### Running the Backend API

Navigate to the backend directory:
```bash
cd roarshatsto/repos
python run.py
```

The API will start on `http://localhost:5000`

See `roarshatsto/repos/README.md` for detailed API documentation.

## Main Applications

### app22.py
Main Streamlit application with comprehensive stock analysis features including:
- Real-time stock data visualization
- Multiple prediction algorithms
- Token management
- Dark/Light theme support
- Government-style UI design

### Backend API (roarshatsto/repos/)
RESTful API endpoints:
- `GET /api/health` - Health check
- `GET /api/tickers` - Get available tickers
- `POST /api/predict` - Generate predictions
- `POST /api/generate-all` - Generate all timeframe predictions

## Dependencies

Key Python packages:
- `streamlit` - Web application framework
- `pandas` - Data manipulation
- `numpy` - Numerical computing
- `scipy` - Scientific computing
- `requests` - HTTP library
- `python-dotenv` - Environment variable management

See `requirements.txt` for complete list.

## Notes

- **ENC_TOKEN**: Required for Zerodha API access. Can be provided through the UI or environment variables.
- **Token Management**: The system includes secure token storage and management functionality.
- **Algorithms**: Core calculation algorithms remain unchanged from original implementation.

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]

## Author

JithinGK51

