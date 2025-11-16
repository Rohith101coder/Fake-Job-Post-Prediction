# Fake Job Post Predictor

A full-stack application that uses AI/ML to predict whether a job posting is fake or real based on the job description.

## Tech Stack

- **Frontend**: React + Vite
- **Backend**: FastAPI
- **Database**: SQLite
- **ML Model**: Transformers (DistilBERT)

## Project Structure

```
Fakepost/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── requirements.txt     # Python dependencies
│   └── README.md
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # Main React component
│   │   ├── App.css          # Styles
│   │   ├── main.jsx         # React entry point
│   │   └── index.css        # Global styles
│   ├── package.json         # Node dependencies
│   ├── vite.config.js       # Vite configuration
│   └── README.md
└── README.md                # This file
```

## Setup Instructions

### Backend Setup

1. Navigate to the backend folder:
```bash
cd backend
```

2. Create a virtual environment (recommended):
```bash
python -m venv venv
```

3. Activate the virtual environment:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`

4. Install dependencies:
```bash
pip install -r requirements.txt
```

5. Run the server:
```bash
python main.py
```

The API will be available at `http://localhost:8000`
- API Docs: `http://localhost:8000/docs`

### Frontend Setup

1. Navigate to the frontend folder:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

## Usage

1. Start the backend server (port 8000)
2. Start the frontend server (port 3000)
3. Open `http://localhost:3000` in your browser
4. Paste a job description in the text area
5. Click "Predict" to get the prediction
6. View prediction history by clicking "Show Prediction History"

## API Endpoints

- `POST /predict` - Predict if a job post is fake
  - Request body: `{ "description": "job description text" }`
  - Response: `{ "prediction": "FAKE" | "REAL", "confidence": 0.0-1.0, "id": 1 }`

- `GET /history` - Get prediction history
  - Query params: `limit` (default: 10)
  - Response: Array of prediction objects

- `GET /health` - Health check endpoint

## Notes

- The current model uses a sentiment analysis transformer as a baseline. For production use, you should fine-tune a model specifically for fake job post detection.
- The first time you run the backend, it will download the transformer model (~250MB).
- Predictions are stored in SQLite database (`job_predictions.db` in the backend folder).

## Future Improvements

- Fine-tune transformer model on fake job post dataset
- Add user authentication
- Add more features (company verification, salary analysis, etc.)
- Improve model accuracy with better training data

