# DocuMind - AI-Powered Document Processing SaaS

A comprehensive document processing platform with OCR, AI analysis, and intelligent chat capabilities using LangChain + Google Gemini.

## 🚀 Features

- **Smart OCR**: Advanced text extraction using Google Gemini Vision
- **AI-Powered Chat**: Document-based Q&A with LangChain + Gemini
- **Flashcard Generation**: Automated learning cards from documents
- **Vector Search**: Semantic document search and retrieval
- **Multi-format Support**: PDF, images, text files, and more
- **Modern UI**: Built with Next.js 15 and shadcn/ui
- **Authentication**: Google OAuth and custom credentials
- **Real-time Processing**: FastAPI backend with async processing

## 🏗️ Architecture

```
Frontend (Next.js 15)
    ↓
FastAPI Backend
    ↓
MongoDB + Vector Store
    ↓
Google Gemini AI + LangChain
```

## 📋 Prerequisites

- Node.js 18+ and npm/yarn
- Python 3.11+
- MongoDB (local or cloud)
- Google Cloud Console account (for OAuth & Gemini API)

## 🛠️ Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd document-processing-saas
```

### 2. Frontend Setup

```bash
# Install dependencies
npm install

# Copy environment template
cp .env.example .env.local

# Edit .env.local with your actual values
nano .env.local
```

### 3. Backend Setup

```bash
cd fastapi-backend

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env with your actual values
nano .env
```

## 🔧 Configuration

### Required Environment Variables

#### Frontend (.env.local)
```env
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=your-nextauth-secret-here
MONGODB_URI=your-mongodb-connection-string
GOOGLE_CLIENT_ID=your-google-client-id
GOOGLE_CLIENT_SECRET=your-google-client-secret
GEMINI_API_KEY=your-gemini-api-key
```

#### Backend (.env)
```env
MONGODB_URI=your-mongodb-connection-string
GEMINI_API_KEY=your-gemini-api-key
PINECONE_API_KEY=your-pinecone-api-key-optional
```

### Getting API Keys

1. **Google Gemini API**: [Google AI Studio](https://makersuite.google.com/app/apikey)
2. **Google OAuth**: [Google Cloud Console](https://console.cloud.google.com)
3. **MongoDB**: [MongoDB Atlas](https://cloud.mongodb.com)
4. **Pinecone** (Optional): [Pinecone](https://www.pinecone.io)

## 🚀 Running the Application

### Development Mode

1. **Start the Backend**:
```bash
cd fastapi-backend
python main.py
```

2. **Start the Frontend**:
```bash
npm run dev
```

3. **Access the Application**:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## 🧪 Testing

### Upload a Document
1. Visit http://localhost:3000
2. Sign in with Google or create an account
3. Go to Upload page
4. Upload a PDF, image, or text file
5. Wait for processing to complete

### Test AI Chat
1. After uploading documents
2. Go to Query/Chat page
3. Ask questions about your documents
4. Get AI-powered responses with sources

## 📁 Project Structure

```
document-processing-saas/
├── app/                    # Next.js frontend
│   ├── api/               # API routes
│   ├── auth/              # Authentication pages
│   └── dashboard/         # Main app pages
├── components/            # Reusable UI components
├── fastapi-backend/       # Python FastAPI backend
│   ├── app/
│   │   ├── routers/       # API endpoints
│   │   ├── services/      # Business logic
│   │   └── core/          # Database & config
│   └── main.py           # FastAPI app entry
├── lib/                   # Utilities and API clients
└── public/               # Static assets
```

## 🔒 Security

- Environment variables are NOT committed to version control
- API keys are stored securely in `.env` files
- OAuth authentication with Google
- Rate limiting on API endpoints
- File upload validation and sanitization

## 🚀 Deployment

### Frontend (Vercel)
1. Connect your GitHub repository to Vercel
2. Add environment variables in Vercel dashboard
3. Deploy automatically on push to main

### Backend (Railway/Render/DigitalOcean)
1. Create a new service
2. Connect your GitHub repository
3. Set environment variables
4. Deploy the FastAPI backend

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions:
- Create an issue in this repository
- Check the documentation
- Review the API docs at `/docs`

## 🔄 Roadmap

- [ ] Multi-language support
- [ ] Advanced document templates
- [ ] Collaborative features
- [ ] Mobile app
- [ ] Enhanced vector search
- [ ] Custom AI model training
