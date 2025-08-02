# 🎵 Songs Inventory Management System

A modern, full-stack music inventory management application built with **FastAPI** backend and **Streamlit** frontend, featuring a MySQL database for data persistence.

## ✨ Features

### 🎯 Core Functionality
- **CRUD Operations**: Create, Read, Update, Delete songs
- **Advanced Search**: Full-text search with multiple filters
- **Statistics Dashboard**: Comprehensive analytics and insights
- **Modern UI**: Responsive design with dark/light theme support
- **Real-time Updates**: Live data synchronization

### 🎨 User Interface
- **Dashboard**: Overview with key metrics and charts
- **Song Management**: Add, edit, delete songs with validation
- **Search & Filter**: Advanced search with multiple criteria
- **Statistics**: Detailed analytics and data visualization
- **Responsive Design**: Works on desktop and mobile

### 🔧 Technical Features
- **RESTful API**: FastAPI with automatic OpenAPI documentation
- **Database**: MySQL with SQLAlchemy ORM
- **Async Operations**: High-performance async database operations
- **Type Safety**: Full type hints and validation
- **Error Handling**: Comprehensive error management

## 🚀 Quick Start

### Prerequisites
- Python 3.12+
- MySQL Server
- Git

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/rishiarka/SongsInventoryAPIUI.git
   cd SongsInventoryAPIUI
   ```

2. **Set up virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp env.example .env
   # Edit .env with your database settings
   ```

5. **Set up database**
   ```bash
   make db-init
   make db-seed
   ```

6. **Run the application**
   ```bash
   # Terminal 1: Start API server
   make api-run
   
   # Terminal 2: Start Streamlit UI
   make ui-run
   ```

## 🌐 Access Points

- **🎵 Streamlit UI**: http://localhost:8501
- **🔧 API Documentation**: http://localhost:8000/docs
- **📊 API Health**: http://localhost:8000/health

## 📁 Project Structure

```
songs-inventory-management/
├── app/                    # FastAPI backend
│   ├── api/               # API routes
│   ├── database/          # Database models and connection
│   ├── schemas/           # Pydantic schemas
│   ├── services/          # Business logic
│   └── main.py           # FastAPI application
├── streamlit_app/         # Streamlit frontend
│   └── main.py           # Streamlit application
├── scripts/               # Database setup scripts
├── tests/                 # Test suite
├── requirements.txt       # Python dependencies
├── pyproject.toml        # Project configuration
├── Makefile              # Development commands
└── README.md             # This file
```

## 🛠️ Development

### Available Commands

```bash
# Database operations
make db-init              # Initialize database
make db-seed              # Seed with sample data
make db-reset             # Reset database

# API operations
make api-run              # Start API server
make api-test             # Test API endpoints

# UI operations
make ui-run               # Start Streamlit UI
make ui-test              # Test UI functionality

# Code quality
make format               # Format code with Black
make lint                 # Lint with ruff
make type-check           # Type checking with mypy
make test                 # Run all tests
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/health` | Health check |
| `GET` | `/api/v1/songs` | List songs with pagination |
| `GET` | `/api/v1/songs/{id}` | Get specific song |
| `POST` | `/api/v1/songs` | Create new song |
| `PUT` | `/api/v1/songs/{id}` | Update song |
| `DELETE` | `/api/v1/songs/{id}` | Delete song |
| `GET` | `/api/v1/songs/search` | Search songs |
| `GET` | `/api/v1/songs/stats` | Get statistics |

## 🧪 Testing

### Run Tests
```bash
# Run all tests
make test

# Run specific test categories
pytest tests/api/         # API tests
pytest tests/services/    # Service tests
pytest tests/ui/          # UI tests
```

### API Testing
```bash
# Test API endpoints
curl http://localhost:8000/health
curl http://localhost:8000/api/v1/songs
curl http://localhost:8000/api/v1/songs/stats
```

## 🎨 UI Features

### Dashboard
- **Key Metrics**: Total songs, artists, albums, genres
- **Charts**: Genre distribution, year trends
- **Recent Songs**: Latest additions to inventory

### Song Management
- **Add Songs**: Form with validation
- **Edit Songs**: Pre-populated edit forms
- **Delete Songs**: Confirmation dialogs
- **Search**: Advanced search with filters

### Statistics
- **Overview**: Comprehensive analytics
- **Charts**: Interactive data visualization
- **Tables**: Detailed data breakdowns

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `env.example`:

```env
# Database Configuration
DATABASE_HOST=localhost
DATABASE_PORT=3306
DATABASE_NAME=songs_inventory
DATABASE_USER=root
DATABASE_PASSWORD=

# API Configuration
API_HOST=0.0.0.0
API_PORT=8000
DEBUG=true

# Streamlit Configuration
STREAMLIT_PORT=8501
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **FastAPI**: Modern, fast web framework
- **Streamlit**: Rapid web app development
- **SQLAlchemy**: Database toolkit and ORM
- **MySQL**: Reliable database system

## 📞 Support

For support, please open an issue on GitHub or contact the maintainers.

---

**🎵 Built with ❤️ for music lovers everywhere!** 