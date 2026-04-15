# Smart Chef: AI Recipe Recommendation System 🍳

A modern, full-stack web application that uses Google's Gemini AI to recommend the perfect recipes from a custom XML database based on your available ingredients.

## ✨ Features

- **Intelligent Matching**: Filters a custom XML database of 15+ recipes to find potential matches for your ingredients.
- **AI Chef "Brain"**: Uses Gemini 2.5 Flash to analyze matches and provide:
  - The **Best Match** (Meilleur Choix).
  - The **Missing Link** (ingredients you need to complete the dish perfectly).
  - A **Chef's Tip** (creative culinary advice).
- **Premium UI**: Dark-themed, glassmorphism design built with React, featuring smooth animations and a responsive layout.
- **FastAPI Infrastructure**: High-performance Python backend managing data and AI logic.

## 🛠️ Tech Stack

- **Frontend**: React (Vite), Vanilla CSS (Glassmorphism).
- **Backend**: FastAPI (Python), Uvicorn.
- **AI Platform**: Google Gemini API (`google-genai`).
- **Database**: XML (`catalogue_culinaire` schema).

## 🚀 Getting Started

### Prerequisites

- **Python 3.9+**
- **Node.js (LTS)**
- **Gemini API Key** (from [Google AI Studio](https://aistudio.google.com/app/apikey))

### Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/QAJJOUR-Farid/Recipe_Recommendation_System.git
   cd Recipe_Recommendation_System
   ```

2. **Setup Backend**:
   ```bash
   cd backend
   pip install -r requirements.txt
   set GEMINI_API_KEY=your_api_key_here
   ```

3. **Setup Frontend**:
   ```bash
   cd ../frontend
   npm install
   ```

### Running the App

1. **Start Backend Server**:
   ```bash
   # From the backend directory
   python -m uvicorn api:app --reload
   ```

2. **Start Frontend Server**:
   ```bash
   # From the frontend directory
   npm run dev
   ```

3. Open your browser to `http://localhost:5173`.

## 📜 License

Distributed under the MIT License.
