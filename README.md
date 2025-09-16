A FastAPI-based REST API for managing notes in a Flutter mobile application. This API provides secure note management with Firebase Authentication and Firestore database integration.

Features:

- Secure Authentication**: Firebase Authentication integration with JWT token verification
- CRUD Operations**: Complete Create, Read, Update, Delete operations for notes
- User Isolation**: Each user can only access their own notes
- Input Validation**: Pydantic models for request/response validation
- Health Check: Built-in health check endpoint for monitoring
- FastAPI: Modern, fast web framework with automatic API documentation

Project Structure:

flutter-note-app-api/
├── main.py                                          # Main FastAPI application
├── requirements.txt                                 # Python dependencies
├── README.md                                       # Project documentation
├── flutter-note-app-*-firebase-adminsdk-*.json # Firebase service account key

Prerequisites:

- Python 3.8 or higher
- Firebase project with Authentication and Firestore enabled
- Firebase service account key file

Firebase Setup:

### 1. Create Firebase Project

1. Go to [Firebase Console](https://console.firebase.google.com/)
2. Create a new project or select an existing one
3. Enable the following services:
   - Authentication (with Email/Password provider)
   - Firestore Database

### 2. Generate Service Account Key

1. In Firebase Console, go to Project Settings → Service Accounts
2. Click Generate New Private Key
3. Download the JSON file
4. Place it in your project root directory

### 3. Firestore Security Rules

Configure your Firestore security rules to allow authenticated users to access their notes:

```javascript
rules_version = '2';
service cloud.firestore {
  match /databases/{database}/documents {
    match /notes/{noteId} {
      allow read, write, delete: if request.auth != null && request.auth.uid == resource.data.owner_uid;
      allow create: if request.auth != null && request.auth.uid == request.resource.data.owner_uid;
    }
  }
}
```

Installation:

1. Clone the repository

2. Create a virtual environment:
   python -m venv .venv
   source .venv/bin/activate

3. Install dependencies:
   pip install -r requirements.txt

Configuration:

Environment Variables

Set the following environment variable to point to your Firebase service account key:

**export GOOGLE_APPLICATION_CREDENTIALS="path/to/your/firebase-adminsdk.json"**

Firebase Service Account

The API expects a Firebase service account JSON file.

API Endpoints:

All endpoints (except `/health`) require authentication via Firebase ID token in the Authorization header:

**Authorization: Bearer <firebase-id-token>**

1. Health Check
2. List Notes
3. Create Note
4. Update Note
5. Delete Note

Running the Application:

1. **Start the development server**:
   ```bash
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Access the API**:
   - API: http://localhost:8000
   - Interactive API docs: http://localhost:8000/docs