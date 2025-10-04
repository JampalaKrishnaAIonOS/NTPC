# NTPC AI Dashboard

A professional React-based dashboard for NTPC India, featuring AI-powered data analysis with an integrated conversational chatbot. The dashboard provides advanced analytics for power plant operations, coal consumption, and energy generation insights.

## Features

### 🎨 Professional NTPC-Themed UI
- **NTPC Branding**: Custom color scheme and industrial design elements
- **Coal Mining & Power Plant Visuals**: Themed backgrounds and imagery
- **Floating AI Elements**: Animated technical icons and energy-themed graphics
- **Responsive Design**: Desktop-first with mobile optimization

### 🤖 Integrated AI Chatbot
- **Conversational AI**: Handles general greetings and questions without SQL generation
- **Smart Query Classification**: Automatically detects conversational vs data queries
- **Floating Chat Interface**: Half-screen expansion on click
- **File Upload Support**: Excel/CSV data processing with DuckDB optimization
- **Natural Language Queries**: Convert data questions to SQL automatically
- **Real-time Analysis**: AI-powered insights and visualizations
- **Fast Performance**: Optimized DuckDB integration for quick responses

### 📊 Advanced Analytics
- **Real-time Dashboard**: Power generation, coal consumption, plant efficiency
- **Interactive Visualizations**: Dynamic charts and graphs
- **AI Insights**: Automated recommendations and alerts
- **Data Processing**: DuckDB integration for fast querying

## Technology Stack

- **Frontend**: React 18 + TypeScript
- **Styling**: Tailwind CSS + Framer Motion
- **Backend**: Python + Streamlit (existing)
- **Database**: DuckDB
- **AI**: Google Gemini 2.5 Flash
- **Charts**: Recharts + Custom Visualizations

## Project Structure

```
ntpc-ai-dashboard/
├── public/
│   └── index.html
├── src/
│   ├── components/
│   │   ├── Header.tsx
│   │   ├── HeroSection.tsx
│   │   ├── DashboardGrid.tsx
│   │   ├── FloatingChatbot.tsx
│   │   └── BackgroundElements.tsx
│   ├── services/
│   │   └── api.ts
│   ├── hooks/
│   │   └── useChatbot.ts
│   ├── App.tsx
│   ├── index.tsx
│   └── index.css
├── package.json
├── tailwind.config.js
└── tsconfig.json
```

## Installation & Setup

### Prerequisites
- Node.js 16+ 
- npm or yarn
- Python 3.8+ (for backend)

### Frontend Setup

1. **Install Dependencies**
   ```bash
   npm install
   ```

2. **Start Development Server**
   ```bash
   npm start
   ```

3. **Build for Production**
   ```bash
   npm run build
   ```

### Backend Setup

1. **Navigate to Backend Directory**
   ```bash
   cd ../bot  # or wherever your Python backend is located
   ```

2. **Install Python Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Start Backend Server**
   ```bash
   streamlit run app.py --server.port 8501
   ```

## Configuration

### Environment Variables
Create a `.env` file in the root directory:

```env
REACT_APP_API_URL=http://localhost:8501
```

### API Integration
The React frontend communicates with the Python backend through REST API endpoints:

- `POST /upload` - File upload
- `POST /query` - Data analysis queries
- `POST /chat` - Chatbot messages
- `GET /health` - Health check

## Usage

### 1. Dashboard Overview
- View real-time power generation statistics
- Monitor plant status and efficiency metrics
- Access AI-powered insights and recommendations

### 2. Data Analysis
- Upload Excel/CSV files through the floating chatbot
- Ask natural language questions about your data
- Generate SQL queries automatically
- Create visualizations and reports

### 3. AI Chatbot
- Click the floating chat button to open the interface
- Upload data files for analysis
- Ask questions in natural language
- Receive AI-generated insights and visualizations

## Key Features

### 🎯 NTPC Branding
- **Color Scheme**: NTPC Orange (#FF6B35) + NTPC Blue (#1E3A8A)
- **Industrial Theme**: Coal mining and power plant imagery
- **Professional Layout**: Enterprise-ready dashboard design

### 🚀 AI Integration
- **Smart Query Classification**: Automatically detects conversational vs data queries
- **Conversational Responses**: Handles greetings, help requests, and general questions
- **Data Analysis**: Only generates SQL for data-related queries
- **5-Step Workflow**: Schema → SQL → Execute → Analyze → Visualize
- **Minimal Payload**: Only column names sent to LLM initially
- **Targeted Queries**: Fetch only relevant data from DuckDB
- **Smart Visualizations**: Generate charts from query results
- **Optimized Performance**: DuckDB integration for fast data processing

### 🔧 Recent Improvements
- **Conversational Bot**: Now handles "Hi", "Hello", "How are you?" without SQL errors
- **Query Classification**: Intelligent detection of general vs data queries
- **Performance Optimization**: Faster DuckDB setup and data processing
- **Better Error Handling**: Clearer error messages and user guidance
- **Context-Aware Responses**: Different responses based on file upload status

### 📱 Responsive Design
- **Desktop-First**: Optimized for large screens
- **Mobile Support**: Responsive layout for all devices
- **Touch-Friendly**: Optimized for touch interactions

## Development

### Available Scripts
- `npm start` - Start development server
- `npm build` - Build for production
- `npm test` - Run tests
- `npm run eject` - Eject from Create React App

### Code Structure
- **Components**: Reusable UI components with TypeScript
- **Services**: API integration and data management
- **Hooks**: Custom React hooks for state management
- **Styling**: Tailwind CSS with custom NTPC theme

## Deployment

### Frontend Deployment
1. Build the project: `npm run build`
2. Deploy the `build` folder to your hosting service
3. Configure environment variables for production API URL

### Backend Deployment
1. Deploy the Python backend to your server
2. Update the `REACT_APP_API_URL` environment variable
3. Ensure CORS is configured for cross-origin requests

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is proprietary software for NTPC India. All rights reserved.

## Support

For technical support or questions, please contact the development team or refer to the documentation.
