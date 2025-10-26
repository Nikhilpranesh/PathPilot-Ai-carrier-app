# PathPilot - Career Guidance Platform

An intelligent career recommendation system that helps students and job seekers discover their ideal career path by analyzing skills, interests, and academic background while considering current job market trends.

## 🚀 Features

- **Personalized Career Recommendations**: Uses NLP and ML to match users with suitable careers
- **Skills Gap Analysis**: Identifies skills you have vs. skills needed for target careers
- **Learning Resources**: Provides free resources to fill skill gaps
- **Job Market Trends**: Incorporates real-time job market data for better recommendations
- **Modern Web Interface**: Clean, responsive UI built with Flask and Bootstrap
- **REST API**: Programmatic access for integration with other systems

## 🏗️ Architecture

- **Backend**: Flask with modular architecture
- **ML/NLP**: scikit-learn (TF-IDF, cosine similarity), NLTK/spaCy
- **Database**: MongoDB with PyMongo (NoSQL database)
- **Frontend**: Jinja templates + Bootstrap + JavaScript
- **Deployment**: Docker + Gunicorn

## 📋 Prerequisites

- Python 3.8+
- pip
- MongoDB (running locally or cloud instance)
- Docker (optional, for containerized deployment)

## 🛠️ Installation

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd career-path-advisor
   ```

2. **Create virtual environment**

   ```bash
   python -m venv venv
   # On Windows
   venv\Scripts\activate
   # On macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**

   ```bash
   cp .env.example .env
   # Edit .env with your configuration
   ```

5. **Start MongoDB**

   ```bash
   # Install MongoDB locally or use cloud instance
   # Update .env with your MongoDB connection string
   ```

6. **Initialize database and seed data**
   ```bash
   python src/scripts/seed_mongodb.py
   ```

## 🚀 Running the Application

### Development Mode

```bash
python src/app.py
```

### Production Mode

```bash
gunicorn -c docker/gunicorn.conf.py src.wsgi:app
```

### Using Docker

```bash
docker build -t pathpilot .
docker run -p 8000:8000 pathpilot
```

## 🧪 Testing

Run the test suite:

```bash
python -m pytest src/tests/
```

## 📚 API Documentation

### Authentication Endpoints

#### User Registration

```http
POST /api/v1/users/signup
Content-Type: application/json

{
  "username": "test_user",
  "email": "test@example.com",
  "password": "secure_password123",
  "first_name": "Test",
  "last_name": "User",
  "academic_background": "Computer Science",
  "experience_level": "beginner",
  "skills": ["python", "basic programming"],
  "interests": ["web development", "data science"]
}
```

#### User Login

```http
POST /api/v1/users/login
Content-Type: application/json

{
  "email": "test@example.com",
  "password": "secure_password123"
}
```

#### Get User Profile

```http
GET /api/v1/users/profile
Authorization: Bearer {JWT_TOKEN}
```

#### Update User Profile

```http
PUT /api/v1/users/profile
Authorization: Bearer {JWT_TOKEN}
Content-Type: application/json

{
  "skills": ["python", "machine learning", "data analysis"],
  "interests": ["artificial intelligence", "data science"]
}
```

### Career Recommendations

#### Get Career Recommendations

```http
POST /api/v1/recommend/careers
Content-Type: application/json

{
  "skills": ["python", "machine learning", "statistics"],
  "interests": ["data science", "artificial intelligence"],
  "experience_level": "intermediate",
  "academic_background": "Computer Science"
}
```

#### Get Career Details

```http
GET /api/v1/recommend/careers/{career_id}
```

#### List All Careers

```http
GET /api/v1/recommend/careers?category=Technology&limit=5
```

#### Get Available Skills

```http
GET /api/v1/recommend/skills
```

#### Get Career Categories

```http
GET /api/v1/recommend/categories
```

### Legacy Endpoints (Still Available)

#### Get Career Recommendations (Legacy)

```http
POST /api/v1/recommendations
Content-Type: application/json

{
  "skills": ["python", "machine learning", "data analysis"],
  "interests": ["artificial intelligence", "data science"],
  "academic_background": "computer science",
  "experience_level": "beginner"
}
```

## 🏗️ Project Structure

```
career-path-advisor/
├── src/
│   ├── app.py                 # Flask application factory
│   ├── config.py              # Configuration management
│   ├── wsgi.py                # WSGI entry point
│   ├── core/                  # Core ML/NLP functionality
│   │   ├── recommender.py     # Career recommendation engine
│   │   ├── vectorizers.py     # Text vectorization
│   │   ├── skill_extraction.py # Skills recognition
│   │   └── job_trends/        # Job market data
│   ├── api/                   # REST API endpoints
│   ├── models/                # Database models and CRUD
│   ├── templates/             # HTML templates
│   ├── static/                # CSS, JS, images
│   └── data/                  # Data files and seed data
├── docker/                    # Docker configuration
├── tests/                     # Test suite
└── scripts/                   # Utility scripts
```

## 🔧 Configuration

Key environment variables in `.env`:

- `FLASK_ENV`: Development/production mode
- `SECRET_KEY`: Flask secret key
- `DATABASE_URL`: Database connection string
- `JOB_TRENDS_API_KEY`: API key for job market data
- `LOG_LEVEL`: Logging level

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Flask community for the excellent web framework
- scikit-learn team for ML tools
- Bootstrap for the beautiful UI components
- All contributors and users of this project

## 📞 Support

For support and questions:

- Create an issue on GitHub
- Check the documentation in the `docs/` folder
- Review the test examples in `src/tests/`

---

**Built with ❤️ for students and job seekers worldwide**
