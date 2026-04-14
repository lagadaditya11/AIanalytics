# AutoAnalytics Platform

A full-stack web application where businesses can upload CSV files and automatically generate analytics dashboards with visualizations, statistics, and insights.

## 🎯 What This Project Teaches You

This project demonstrates how to build a complete web application from scratch. You'll learn:

### Backend (Python + FastAPI)
- **FastAPI**: Modern, fast web framework for building APIs
- **SQLAlchemy**: Database ORM for working with PostgreSQL
- **Pandas**: Data processing and analysis
- **Architecture patterns**: Separation of concerns, services, routers, models

### Frontend (React + Vite)
- **React**: Component-based UI library
- **React Router**: Client-side navigation
- **Axios**: HTTP client for API calls
- **Recharts**: Data visualization library
- **Custom Hooks**: Reusable stateful logic

### Database
- **PostgreSQL**: Relational database
- **Docker**: Container for easy database setup

### DevOps/Development
- **CORS**: Cross-origin communication between frontend and backend
- **Environment Configuration**: Managing different settings
- **API Design**: RESTful endpoints

## 📁 Project Structure

```
autoanalytics/
├── backend/                    # Python FastAPI Backend
│   ├── app/
│   │   ├── config.py          # Configuration settings
│   │   ├── database.py        # Database setup
│   │   ├── main.py            # Application entry point
│   │   ├── models/            # Database models
│   │   │   ├── upload.py      # Upload model
│   │   │   └── analysis.py    # Analysis model
│   │   ├── routers/           # API endpoints
│   │   │   ├── uploads.py     # File upload endpoints
│   │   │   └── analytics.py   # Analytics endpoints
│   │   ├── services/          # Business logic
│   │   │   ├── csv_processor.py
│   │   │   └── analytics_engine.py
│   │   └── utils/             # Helper utilities
│   ├── uploads/               # Uploaded files storage
│   ├── requirements.txt       # Python dependencies
│   └── ...
│
├── frontend/                   # React Frontend
│   ├── src/
│   │   ├── components/        # Reusable UI components
│   │   │   ├── FileUploader.jsx
│   │   │   ├── ChartRenderer.jsx
│   │   │   └── StatsOverview.jsx
│   │   ├── pages/             # Page components
│   │   │   ├── HomePage.jsx
│   │   │   └── DashboardPage.jsx
│   │   ├── services/          # API integration
│   │   │   └── api.js
│   │   ├── hooks/             # Custom React hooks
│   │   │   └── useApi.js
│   │   ├── App.jsx            # Main app component
│   │   └── main.jsx           # App entry point
│   ├── package.json           # Node dependencies
│   └── vite.config.js         # Vite configuration
│
└── docker-compose.yml          # PostgreSQL setup
```

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- Node.js 16+
- Docker Desktop (for database)

### 1. Start the Database

```bash
# From the project root
docker-compose up -d
```

This starts PostgreSQL on port 5432.

### 2. Start the Backend

```bash
cd backend

# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the server
uvicorn app.main:app --reload
```

The backend will be running at `http://localhost:8000`

**API Documentation**: Visit `http://localhost:8000/docs`

### 3. Start the Frontend

```bash
cd frontend

# Install dependencies
npm install

# Run development server
npm run dev
```

The frontend will be running at `http://localhost:5173`

### 4. Test the Application

1. Open your browser to `http://localhost:5173`
2. Upload a CSV file (try creating one with: date, sales, region columns)
3. See automatic analytics generated!

## 🧪 Testing with Sample Data

Create a simple CSV file `sales.csv`:

```csv
date,sales,region
2024-01-01,1000,North
2024-01-01,1500,South
2024-01-02,1200,North
2024-01-02,1800,South
2024-01-03,1100,North
2024-01-03,2000,South
```

Upload this file and watch the automatic analysis!

## 📚 Learning Resources

### Key Concepts Documented in Code

Each file contains detailed comments explaining:
- **What** the code does
- **Why** it's structured that way
- **How** it works
- **Best practices** used

Start with:
1. `backend/app/config.py` - Configuration management
2. `backend/app/database.py` - Database setup
3. `backend/app/services/csv_processor.py` - File processing
4. `backend/app/services/analytics_engine.py` - Data analysis
5. `frontend/src/services/api.js` - Frontend API calls
6. `frontend/src/hooks/useApi.js` - React hooks

## 🔧 Development Workflow

### Backend Development
```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

The `--reload` flag automatically restarts the server when you save changes.

### Frontend Development
```bash
cd frontend
npm run dev
```

Vite provides instant hot module replacement - changes appear immediately.

### Database Changes
If you modify models, you need to:
1. Stop the backend
2. Delete the database: `docker-compose down -v`
3. Restart: `docker-compose up -d`
4. Restart the backend (tables are auto-created)

## 📝 API Endpoints

### Uploads
- `POST /api/v1/uploads/` - Upload CSV file
- `GET /api/v1/uploads/` - List all uploads
- `GET /api/v1/uploads/{id}` - Get specific upload
- `DELETE /api/v1/uploads/{id}` - Delete upload

### Analytics
- `GET /api/v1/analytics/` - List all analyses
- `GET /api/v1/analytics/{id}` - Get analysis results
- `GET /api/v1/analytics/{id}/charts` - Get chart recommendations
- `POST /api/v1/analytics/{id}/chart-data` - Generate chart data
- `GET /api/v1/analytics/{id}/insights` - Get insights
- `GET /api/v1/analytics/{id}/stats` - Get statistics
- `GET /api/v1/analytics/{id}/correlations` - Get correlations

## 🎨 Features

### Automatic Analytics
- ✅ CSV file upload with validation
- ✅ Automatic data type detection
- ✅ Summary statistics calculation
- ✅ Smart chart recommendations
- ✅ Correlation analysis
- ✅ Insight detection
- ✅ Data preview

### Visualizations
- Line charts (time series)
- Bar charts (categories)
- Pie charts (distributions)
- Scatter plots (relationships)
- Histograms (distributions)

## 🔒 Security Notes (for learning)

This project is for **educational purposes**. In production, you'd want:
- Authentication/Authorization
- File size limits (already implemented: 10MB)
- File type validation (already implemented: CSV only)
- SQL injection protection (SQLAlchemy handles this)
- XSS protection
- HTTPS/TLS
- Environment variables for secrets

## 🐛 Troubleshooting

### Database connection error
```
Ensure PostgreSQL is running: docker-compose ps
Check logs: docker-compose logs postgres
```

### CORS errors in browser
```
Ensure backend is running on port 8000
Vite proxy is configured in vite.config.js
```

### Port already in use
```
Change ports in:
- docker-compose.yml (5432)
- backend: port in uvicorn command (8000)
- frontend/vite.config.js (5173)
```

## 📖 Next Steps

Once you understand this project, you could:
1. **Add Authentication**: Login system with JWT tokens
2. **Support More Formats**: Excel, JSON, Parquet
3. **Advanced Analytics**: Machine learning predictions
4. **Export Reports**: PDF generation
5. **Real-time Updates**: WebSockets for live data
6. **User Dashboards**: Save and customize dashboards

## 💡 Key Takeaways

**What Makes This Project Special:**

1. **Automatic Analysis**: No manual configuration needed
2. **Smart Charts**: Automatically chooses visualization types
3. **Full Stack**: Complete frontend + backend
4. **Well Documented**: Every line explained
5. **Modern Stack**: Latest tools and best practices

**Architecture Highlights:**

- **Separation of Concerns**: Each file has one job
- **Service Layer**: Business logic separate from API
- **Custom Hooks**: Reusable React logic
- **Type Safety**: Comments explain types throughout
- **Error Handling**: Graceful error management

## 📄 License

This project is for educational purposes.

---

**Happy Learning! 🎓**

Questions? The code comments explain everything in detail!
