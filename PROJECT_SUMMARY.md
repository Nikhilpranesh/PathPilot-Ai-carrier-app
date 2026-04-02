.# PathPilot - Career Guidance Platform

## Project Overview

PathPilot is an intelligent career recommendation system that helps students and job seekers discover their ideal career path by analyzing their skills, interests, academic background, and experience level. The platform combines machine learning algorithms with real-time job market data to provide personalized career recommendations and learning resources.

## Key Features

### 1. Personalized Career Recommendations
- AI-powered matching algorithm analyzes user profiles
- Considers skills, interests, academic background, and experience
- Provides ranked list of suitable career options

### 2. Skills Gap Analysis
- Identifies current skills vs. required skills for target careers
- Highlights areas for improvement and development
- Generates personalized learning roadmaps

### 3. Learning Resource Integration
- Curated collection of free and paid learning resources
- Direct links to courses, tutorials, and educational materials
- Skill-specific recommendations for bridging gaps

### 4. Real-Time Job Market Trends
- Integrates with job market data providers
- Shows current demand, salary ranges, and growth projections
- Helps users make informed career decisions

### 5. Modern Web Interface
- Responsive design works on all devices
- Intuitive user experience with guided workflows
- Beautiful UI with Bootstrap and custom styling

### 6. RESTful API
- Programmatic access to all platform features
- Easy integration with other systems and applications
- Well-documented endpoints with examples

## Technology Stack

### Backend
- **Framework**: Flask (Python)
- **Database**: MongoDB (NoSQL)
- **ML/NLP**: scikit-learn, spaCy, NLTK
- **Authentication**: JWT, bcrypt
- **Validation**: Pydantic, Marshmallow

### Frontend
- **Templates**: Jinja2
- **Styling**: Bootstrap 5
- **JavaScript**: Vanilla JS with custom components
- **Icons**: Font Awesome

### Infrastructure
- **Deployment**: Docker containerization
- **Web Server**: Gunicorn (production)
- **Development**: Built-in Flask server
- **Testing**: pytest suite

## Architecture

The application follows a modular architecture with clear separation of concerns:

```
PathPilot/
├── src/
│   ├── app.py              # Flask app factory
│   ├── config.py           # Configuration management
│   ├── wsgi.py             # WSGI entry point
│   ├── core/               # Core logic and ML components
│   │   ├── recommender.py  # Main recommendation engine
│   │   ├── vectorizers.py  # Text vectorization (TF-IDF)
│   │   └── job_trends/     # Job market data providers
│   ├── api/                # REST API endpoints
│   ├── auth/               # User authentication logic
│   ├── web/                # Web frontend routes
│   ├── templates/          # Jinja2 HTML templates
│   ├── static/             # CSS, JS assets
│   └── data/               # Seed data and JSON resources
└── scripts/                # Utility and setup scripts
```

## Core Components

### 1. Career Recommender Engine
The heart of PathPilot uses machine learning to match users with careers:
- TF-IDF vectorization for text analysis
- Cosine similarity for matching algorithms
- Weighted scoring based on multiple factors
- Continuous learning from user feedback

### 2. Job Market Trends Integration
Real-time data integration provides market insights:
- Multiple data provider support (Adzuna, mock provider)
- Demand scoring and growth projections
- Salary range information
- Location-based job market data

### 3. User Profile Management
Comprehensive user profile system:
- Secure authentication with JWT
- Profile storage and management
- Assessment history tracking
- Personalized dashboard

### 4. Learning Resource Engine
Intelligent resource recommendation system:
- Skill-based resource matching
- Curated collection of educational content
- Multiple resource types (courses, tutorials, books)
- Provider diversity and quality scoring

## API Endpoints

### Authentication
- `POST /api/v1/users/signup` - User registration
- `POST /api/v1/users/login` - User authentication
- `GET /api/v1/users/profile` - Get user profile
- `PUT /api/v1/users/profile` - Update user profile

### Career Recommendations
- `POST /api/v1/recommend/careers` - Get career recommendations
- `GET /api/v1/recommend/careers/{id}` - Get career details
- `GET /api/v1/recommend/careers` - List all careers
- `GET /api/v1/recommend/skills` - Get available skills
- `GET /api/v1/recommend/categories` - Get career categories

## Deployment Options

### Docker Deployment
```bash
docker build -t pathpilot .
docker run -p 8000:8000 pathpilot
```

### Direct Installation
```bash
pip install -r requirements.txt
python src/scripts/seed_mongodb.py
python src/app.py
```

### Development Mode
```bash
python -m flask run --debug
```

## Configuration

Key environment variables:
- `FLASK_ENV` - Development/production mode
- `SECRET_KEY` - Flask secret key for security
- `MONGODB_URI` - Database connection string
- `JOB_TRENDS_API_KEY` - API key for job market data

## Future Enhancements

### Short-term Goals
1. Enhanced recommendation algorithms with deep learning
2. Improved user feedback integration
3. Mobile app development
4. Additional job market data providers

### Long-term Vision
1. AI-powered career coaching features
2. Integration with LinkedIn and other professional networks
3. Corporate recruitment platform integration
4. Global job market expansion

## Contributing

We welcome contributions from the community:
1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For support and questions:
- Create an issue on GitHub
- Contact the development team
- Check the documentation in the `docs/` folder
