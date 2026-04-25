# FairLens - AI Fairness & Bias Detection Platform

FairLens is a comprehensive platform designed to audit machine learning models for bias and ensure algorithmic fairness. It provides a seamless workflow from data ingestion to interactive fairness simulation and detailed reporting.

## 🚀 Features

- **Automated Bias Detection**: Scans datasets for disparate impact, statistical parity, and equalized odds across protected attributes (e.g., gender, race, age).
- **Interactive Simulations**: Real-time threshold adjustment to see how decisions affect different demographic groups.
- **Micro-UI Dashboard**: Cinematic, high-fidelity dashboard with "Pixel Perfect" design and smooth GSAP animations.
- **Multi-format Reporting**: Export comprehensive audit results in PDF and JSON formats.
- **Diagnostic Shuffler**: Interactive UI components for comparing different fairness metrics.

## 🛠 Tech Stack

### Backend
- **Core**: Python 3.11, FastAPI
- **Data Science**: Pandas, NumPy, Scikit-learn
- **Reporting**: ReportLab (PDF generation)
- **Database**: SQLite (SQLAlchemy)

### Frontend
- **Framework**: React 19 (Vite)
- **Styling**: Tailwind CSS, Vanilla CSS (Glassmorphism)
- **Animations**: GSAP (GreenSock Animation Platform)
- **Icons**: Lucide React

### Deployment & Infrastructure
- **Containerization**: Docker, Docker Compose
- **Cloud**: Google Cloud Platform (Cloud Run)

## 📁 Project Structure

```text
SolutionChallenge/
├── fairlens/
│   ├── backend/            # FastAPI Backend
│   │   ├── main.py         # Entry point
│   │   ├── models/         # SQLAlchemy Models
│   │   ├── routers/        # API Routes
│   │   ├── services/       # Fairness Logic & Metrics
│   │   └── Dockerfile      # Backend Container Config
│   ├── frontend/           # Vite + React Frontend
│   │   ├── src/            # React Components & Logic
│   │   ├── public/         # Static Assets
│   │   └── Dockerfile      # Frontend Container Config
│   └── docker-compose.yml  # Orchestration for local dev
├── start.bat               # One-click local start script
└── README.md               # You are here
```

## 🏁 Getting Started

### Prerequisites
- Docker & Docker Compose
- Node.js (v20+)
- Python (v3.11+)

### Local Development (Manual)

1. **Backend**:
   ```bash
   cd fairlens/backend
   pip install -r requirements.txt
   uvicorn main:app --reload
   ```

2. **Frontend**:
   ```bash
   cd fairlens/frontend
   npm install
   npm run dev
   ```

### Local Development (Docker)
```bash
docker-compose up --build
```

### Quick Start (Windows)
Double-click `start.bat` in the root directory.

## 🔄 Data Flow

1. **Upload**: User uploads a CSV dataset via the React frontend.
2. **Configure**: User selects the Target Variable and Protected Attributes (e.g., "Gender").
3. **Analyze**: Backend computes fairness metrics (Statistical Parity, Disparate Impact, etc.).
4. **Simulate**: Frontend sends updated thresholds; Backend recalculates outcomes in real-time.
5. **Export**: Backend generates a PDF report summarizing the audit findings.

## ✍️ Author

**Aditya Arote**
- GitHub: [@AdityaArote](https://github.com/AdityaArote)
- Project: Solution Challenge 2026

---
*Built with ❤️ for a fairer AI future.*
