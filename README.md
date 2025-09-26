# 📚 AI-Powered Study Group Finder

An intelligent platform that connects students to form study groups based on their courses, learning styles, availability, and academic preferences using advanced AI matching algorithms.

## ✨ Features

- **🔐 User Authentication**: Secure signup and login system
- **👤 Profile Management**: Academic information, learning style preferences, and availability scheduling
- **📚 Course Management**: Add and enroll in courses
- **🤖 AI-Powered Matching**: Advanced clustering algorithms that match students based on:
  - Course enrollment
  - Learning styles (visual, auditory, reading, kinesthetic)
  - Availability schedules
  - Academic year and major
  - Compatibility scoring
- **⏰ Smart Scheduling**: Automatic suggestion of optimal meeting times
- **🎨 Modern UI**: Beautiful, responsive interface built with Streamlit

## 🛠️ Tech Stack

- **Backend**: FastAPI + SQLite + SQLAlchemy
- **Frontend**: Streamlit
- **AI/ML**: scikit-learn, numpy, pandas
- **Authentication**: JWT tokens with bcrypt password hashing
- **Database**: SQLite with SQLAlchemy ORM

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AI-Powered-Study-Group-Finder
   ```

2. **Create virtual environment**
   ```bash
   # Windows PowerShell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   
   # macOS/Linux
   python -m venv .venv
   source .venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

1. **Start the Backend API**
   ```bash
   # Windows PowerShell
   .\.venv\Scripts\python.exe -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   
   # macOS/Linux
   python -m uvicorn backend.main:app --reload --host 127.0.0.1 --port 8000
   ```

2. **Start the Frontend** (in a new terminal)
   ```bash
   # Windows PowerShell
   .\.venv\Scripts\streamlit.exe run frontend/app.py
   
   # macOS/Linux
   streamlit run frontend/app.py
   ```

3. **Access the Application**
   - Frontend: http://localhost:8501
   - Backend API: http://127.0.0.1:8000
   - API Documentation: http://127.0.0.1:8000/docs

### Quick Start Scripts (Windows)

For easier startup, you can use the provided batch files:

1. **Start Everything**: Double-click `start_all.bat` to start both backend and frontend
2. **Start Backend Only**: Double-click `start_backend.bat`
3. **Start Frontend Only**: Double-click `start_frontend.bat`

### Testing the Application

Run the test suite to verify everything is working:

```bash
python test_app.py
```

This will test all API endpoints and create a test user account.

## 📖 How to Use

### 1. Create an Account
- Click "Sign Up" in the sidebar
- Enter your email and password (minimum 6 characters)
- Click "Log In" after successful registration

### 2. Complete Your Profile
- Go to the "👤 Profile" tab
- Fill in your full name, major, and academic year
- Select your learning style preference
- Click "💾 Save Profile"

### 3. Manage Courses
- Go to the "📚 Courses" tab
- Add new courses by entering Course ID and Course Name
- Enroll in existing courses by entering the Course ID
- View your enrolled courses in the list below

### 4. Set Your Availability
- Go to the "⏰ Availability" tab
- Check the time slots when you're available for study group meetings
- The interface shows a 7-day, 24-hour grid
- Click "💾 Save Availability" when done

### 5. Find Study Groups
- Go to the "🔍 Find Groups" tab
- Click "🔍 Find Study Groups" to run the AI matching algorithm
- View suggested study groups with:
  - Group members and their contact information
  - Suggested meeting times based on group availability
  - Course information

## 🔧 API Endpoints

### Authentication
- `POST /api/users/` - Create new user account
- `POST /api/auth/login` - User login
- `GET /api/users/me` - Get current user info

### Courses
- `POST /api/courses/` - Create new course
- `GET /api/courses/` - List all courses
- `POST /api/courses/enroll` - Enroll in course
- `GET /api/courses/mine` - Get user's enrolled courses

### Preferences
- `POST /api/preferences/` - Save user preferences and availability

### Matching
- `POST /api/matching/run` - Run AI matching algorithm

### Health Check
- `GET /api/health` - API health status

## 🤖 AI Matching Algorithm

The matching system uses advanced machine learning techniques:

1. **Feature Engineering**: Creates comprehensive user profiles including:
   - Availability patterns (168-dimensional vector)
   - Learning style preferences (4 dimensions)
   - Academic year (5 dimensions)
   - Major information
   - Course-specific features

2. **Compatibility Scoring**: Calculates weighted similarity scores based on:
   - Availability overlap (50% weight)
   - Learning style compatibility (30% weight)
   - Academic year similarity (20% weight)

3. **Clustering**: Uses KMeans clustering with optimal cluster selection to form groups

4. **Time Optimization**: Analyzes group availability to suggest optimal meeting times

## 🗄️ Database Schema

- **Users**: User accounts with authentication
- **Courses**: Available courses
- **UserCourses**: Many-to-many relationship for course enrollment
- **Preferences**: User preferences and availability data

## 🔒 Security Features

- Password hashing with bcrypt
- JWT token-based authentication
- Input validation and sanitization
- SQL injection protection via SQLAlchemy ORM
- CORS middleware for secure cross-origin requests

## 🐛 Troubleshooting

### Common Issues

1. **"email-validator is not installed"**
   ```bash
   pip install email-validator
   ```

2. **Port already in use**
   - Change the port in the uvicorn command: `--port 8001`
   - Update the API_BASE in Streamlit if needed

3. **Database connection issues**
   - Ensure SQLite database file permissions
   - Check if the database file exists in the project root

4. **Frontend not connecting to backend**
   - Verify backend is running on http://127.0.0.1:8000
   - Check CORS settings in backend/main.py

### Getting Help

- Check the API documentation at http://127.0.0.1:8000/docs
- Review the console output for error messages
- Ensure all dependencies are installed correctly

## 🚀 Future Enhancements

- Real-time notifications for new study groups
- Chat functionality within study groups
- Integration with calendar systems
- Advanced matching criteria (GPA, study habits, etc.)
- Mobile app development
- Integration with university course catalogs

## 📄 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📞 Support

For support, please open an issue in the repository or contact the development team.
