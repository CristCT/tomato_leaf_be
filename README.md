---
title: ScanVeg AI Backend
emoji: 🍅
colorFrom: green
colorTo: red
sdk: docker
app_port: 7860
pinned: false
license: mit
---

# 🍅 ScanVeg AI Backend

REST API for tomato leaf disease classification using artificial intelligence.

## 🚀 Features

- **FastAPI**: Modern and fast API with automatic documentation
- **TensorFlow**: Deep learning model for image classification
- **Automatic download**: Model downloads automatically from Hugging Face
- **Supabase integration**: Cloud database for analytics and data storage
- **Analytics dashboard**: Complete analytics with disease distribution and statistics
- **CORS configured**: Ready to connect with React frontend
- **Interactive documentation**: Available at `/docs`
- **Modular architecture**: Organized with routers, services, and utilities

## 📡 Endpoints

### Main Routes

#### GET `/`
Basic service information

#### GET `/api/ping`
Service health check

**Response:**
```json
{
  "success": true,
  "message": "Service running correctly",
  "data": {
    "status": "healthy",
    "service": "ScanVeg AI Backend",
    "model_loaded": true
  }
}
```

### Scan Routes

#### POST `/api/scan`
Classify tomato leaf image

**Parameters:**
- `image`: Image file (JPG, PNG, GIF)

**Response:**
```json
{
  "success": true,
  "message": "Classification completed successfully",
  "data": {
    "prediction": "Tomato_Early_blight",
    "confidence": 95.67,
    "status": "diseased",
    "processing_time": 0.234,
    "all_predictions": {
      "Tomato_Early_blight": 95.67,
      "Tomato_Late_blight": 2.31,
      "Tomato_healthy": 1.12,
      "Tomato_Bacterial_spot": 0.90
    },
    "model_used": true,
    "analysis_id": 123
  }
}
```

#### GET `/api/model/info`
AI model information

**Response:**
```json
{
  "success": true,
  "message": "Model information obtained successfully",
  "data": {
    "model_loaded": true,
    "model_url": "https://huggingface.co/risehit/tomato_leaf_classifier/resolve/main/models/tomato_leaf_classifier.keras",
    "available_classes": [
      "Tomato_Bacterial_spot",
      "Tomato_Early_blight",
      "Tomato_Late_blight",
      "Tomato_Leaf_Mold",
      "Tomato_Septoria_leaf_spot",
      "Tomato_Spider_mites_Two_spotted_spider_mite",
      "Tomato__Target_Spot",
      "Tomato__Tomato_YellowLeaf__Curl_Virus",
      "Tomato__Tomato_mosaic_virus",
      "Tomato_healthy"
    ],
    "total_classes": 10
  }
}
```

### Analytics Routes

#### GET `/api/analytics/statistics`
General statistics

**Response:**
```json
{
  "success": true,
  "data": {
    "total_analyses": 1250,
    "healthy_plants": 450,
    "diseased_plants": 800,
    "most_common_disease": "Tomato_Early_blight"
  }
}
```

#### GET `/api/analytics/recent?page=1&page_size=10`
Recent analyses with pagination

#### GET `/api/analytics/diseases`
Disease distribution

#### GET `/api/analytics/weekly?week_start=2024-01-01&week_end=2024-01-07`
Weekly statistics

#### GET `/api/analytics/analysis/{id}`
Get specific analysis by ID

## 🔧 Configuration

### Environment Variables

**Required:**
- `SUPABASE_URL`: Your Supabase project URL
- `SUPABASE_ANON_KEY`: Your Supabase anonymous key

**Optional:**
- `MODEL_URL`: Hugging Face model URL (default: tomato_leaf_classifier)
- `MODEL_PATH`: Local model path (default: /tmp/tomato_leaf_classifier.keras)
- `PORT`: Server port (default: 7860)
- `HOST`: Server host (default: 0.0.0.0)
- `FRONTEND_URL`: Frontend URL for CORS (production)
- `LOG_LEVEL`: Logging level (default: INFO)
- `MAX_IMAGE_SIZE`: Maximum image size in bytes (default: 5MB)

### Frontend Compatible

This backend is configured to work with:
- Production: Configurable via `FRONTEND_URL` environment variable
- Development: `http://localhost:3000`, `http://localhost:5173`, `http://localhost:5174`

## 🏗️ Architecture

```
app.py                             # Main FastAPI application
├── app/
│   ├── routers/
│   │   ├── main.py                # Main routes (/, /ping)
│   │   ├── scan.py                # Scan routes (/api/scan, /api/model/info)
│   │   └── analytics.py           # Analytics routes (/api/analytics/*)
│   ├── services/
│   │   ├── prediction_service.py  # AI prediction service
│   │   └── database_service.py    # Supabase database service
│   ├── database/
│   │   └── database.py            # Database connection and utilities
│   └── utils/
│       ├── image_utils.py         # Image processing utilities
│       └── response_utils.py      # Response formatting utilities
├── config/
│   └── config.py                  # Application configuration
├── requirements.txt               # Python dependencies
├── Dockerfile                     # Docker configuration
└── .env.example                   # Environment variables template
```

## 🚀 Deployment on Hugging Face Spaces

1. **Create new Space:**
   - Go to [huggingface.co/new-space](https://huggingface.co/new-space)
   - Name: `scanveg-ai-backend`
   - SDK: `Docker`
   - Hardware: `CPU` (free tier)

2. **Upload files:**
   ```bash
   git clone https://huggingface.co/spaces/your-username/scanveg-ai-backend
   cd scanveg-ai-backend
   
   # Copy backend files
   cp -r /path/to/backend/* .
   
   git add .
   git commit -m "Initial backend setup"
   git push
   ```

3. **Configure environment variables:**
   - In Space settings, add:
     - `SUPABASE_URL`: Your Supabase project URL
     - `SUPABASE_ANON_KEY`: Your Supabase anonymous key
     - `FRONTEND_URL`: Your frontend domain (optional)

## 🧪 Local Testing

### Prerequisites
- Python 3.11+
- Supabase account and project
- Environment variables configured

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your Supabase credentials
# SUPABASE_URL=https://your-project.supabase.co
# SUPABASE_ANON_KEY=your_anonymous_key

# Run server
python app.py

# Or with uvicorn
uvicorn app:app --host 0.0.0.0 --port 7860 --reload
```

### Available URLs
- **API**: `http://localhost:7860`
- **Documentation**: `http://localhost:7860/docs`
- **Health check**: `http://localhost:7860/api/ping`
- **Analytics**: `http://localhost:7860/api/analytics/statistics`

## 📝 Notes

### Model Information
- **Automatic download**: Model downloads automatically on first use
- **Model size**: ~200MB
- **Initial load time**: 3-5 seconds
- **Supported formats**: JPG, PNG, GIF
- **Maximum image size**: 5MB (configurable)

### Disease Classes
The model can detect 10 different tomato leaf conditions:
- `Tomato_Bacterial_spot`
- `Tomato_Early_blight`
- `Tomato_Late_blight`
- `Tomato_Leaf_Mold`
- `Tomato_Septoria_leaf_spot`
- `Tomato_Spider_mites_Two_spotted_spider_mite`
- `Tomato__Target_Spot`
- `Tomato__Tomato_YellowLeaf__Curl_Virus`
- `Tomato__Tomato_mosaic_virus`
- `Tomato_healthy`

### Database
- **Supabase**: Cloud PostgreSQL database
- **Analytics**: Complete analytics dashboard with statistics
- **Data persistence**: All analyses are stored for historical tracking

## 🔗 Links

- **Frontend**: [mcd-scanveg-ai.pages.dev](https://mcd-scanveg-ai.pages.dev)
- **Model**: [Hugging Face Hub](https://huggingface.co/risehit/tomato_leaf_classifier)
- **API Documentation**: `/docs` (when deployed)
- **Supabase**: [supabase.com](https://supabase.com)

## 📊 Database Schema

### analysis_results table
```sql
CREATE TABLE analysis_results (
    id SERIAL PRIMARY KEY,
    filename VARCHAR(255) NOT NULL,
    prediction VARCHAR(100) NOT NULL,
    confidence DECIMAL(5,2) NOT NULL,
    status VARCHAR(20) NOT NULL,
    processing_time DECIMAL(10,3),
    all_predictions JSONB,
    model_used BOOLEAN DEFAULT true,
    image_info JSONB,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);
```
