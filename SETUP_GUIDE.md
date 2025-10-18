# Flask React Assessment - Project Setup Guide

## Quick Start Commands

### 1. Create Project Directory
```bash
mkdir flask-react-assessment
cd flask-react-assessment
```

### 2. Setup Backend
```bash
mkdir -p backend/app/{models,routes} backend/tests
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install Flask and dependencies
pip install flask flask-sqlalchemy flask-cors pytest pytest-cov

# Create requirements.txt
pip freeze > requirements.txt
```

### 3. Setup Frontend
```bash
cd ../
npx create-react-app frontend
cd frontend
npm install axios
```

## File Structure to Create

### Backend Files
- `backend/run.py` - Flask application entry point
- `backend/app/__init__.py` - Flask app factory
- `backend/app/database.py` - Database configuration
- `backend/app/models/task.py` - Task model
- `backend/app/models/comment.py` - Comment model
- `backend/app/routes/tasks.py` - Task CRUD endpoints
- `backend/app/routes/comments.py` - Comment CRUD endpoints
- `backend/tests/test_tasks.py` - Task API tests
- `backend/tests/test_comments.py` - Comment API tests

### Frontend Files
- `frontend/src/services/api.js` - API service layer
- `frontend/src/components/TaskList.js` - Task management
- `frontend/src/components/CommentList.js` - Comment management
- Update `frontend/src/App.js` - Main application

## Key Implementation Points

### Backend API Design
1. **RESTful endpoints** following proper HTTP methods
2. **Error handling** with appropriate status codes
3. **Input validation** for all endpoints
4. **Database relationships** between tasks and comments
5. **Comprehensive tests** covering all CRUD operations

### Frontend Implementation
1. **Component-based architecture** with React
2. **State management** for UI updates
3. **API integration** with proper error handling
4. **Responsive design** for better UX
5. **Real-time updates** after CRUD operations

## Testing Strategy
- Unit tests for all API endpoints
- Integration tests for database operations
- Frontend component testing
- End-to-end workflow testing

This structure provides a solid foundation for the assessment requirements!
