# Frontend - Dataset Assistant

Modern React + TypeScript frontend for the Research Dataset Assistant.

## 🎨 Design System

Based on the reference HTML templates:
- **Colors**: Primary (#132a53), Secondary (#3cc9b5), Accent (#ffb547)
- **Font**: Space Grotesk
- **Icons**: Material Symbols + Lucide React
- **Framework**: Tailwind CSS
- **Dark Mode**: Supported

## 🚀 Quick Start

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` if your backend runs on a different port (default: http://localhost:8000).

### 3. Start Development Server

```bash
npm run dev
```

Frontend will be available at: http://localhost:3000

## 📦 Features

### Pages Implemented

1. **Dashboard** (`/dashboard`)
   - Trending datasets overview
   - Analytics charts (downloads, domains)
   - Quick stats cards
   - Top datasets grid

2. **Dataset Catalog** (`/catalog`)
   - Search datasets (keyword + semantic AI search)
   - Filter by domain, source, quality
   - Grid view with dataset cards
   - Pagination support

3. **Dataset Details** (`/catalog/:id`)
   - Full dataset information
   - Stats (downloads, stars, scores)
   - Similar datasets recommendations
   - External links

4. **Data Ingestion** (`/ingest`)
   - Upload new datasets
   - Multi-source support (URL, PDF, CSV, JSON)
   - Progress tracking
   - Step-by-step wizard

5. **Cleaner Agent** (`/ingest/:jobId/clean`)
   - AI-powered cleaning interface
   - Real-time progress updates
   - Cleaning operations overview
   - Auto-navigation to QA

6. **QA Review** (`/ingest/:jobId/qa`)
   - Quality assurance dashboard
   - Automated checks display
   - Quality score visualization
   - Export options (CSV, JSON)

7. **Chat Assistant** (`/chat`)
   - RAG-powered chat interface
   - Groq AI (Llama 3.1 70B)
   - Source attribution
   - Streaming-like UI

## 🛠️ Tech Stack

- **React 18** - UI library
- **TypeScript** - Type safety
- **Vite** - Build tool (fast dev server)
- **React Router** - Navigation
- **TanStack Query** - Data fetching & caching
- **Axios** - HTTP client
- **Tailwind CSS** - Styling
- **Recharts** - Charts/graphs
- **Lucide React** - Icons
- **date-fns** - Date formatting

## 📁 Project Structure

```
frontend/
├── src/
│   ├── api/
│   │   └── client.ts          # API client & types
│   ├── components/
│   │   ├── Layout.tsx          # Main layout with navbar
│   │   └── common.tsx          # Reusable components
│   ├── pages/
│   │   ├── Dashboard.tsx       # Analytics dashboard
│   │   ├── DatasetCatalog.tsx  # Browse datasets
│   │   ├── DatasetDetails.tsx  # Dataset info page
│   │   ├── DataIngestion.tsx   # Upload wizard
│   │   ├── CleanerAgent.tsx    # Cleaning interface
│   │   ├── QAReview.tsx        # Quality checks
│   │   └── Chat.tsx            # AI chat
│   ├── App.tsx                 # Routes configuration
│   ├── main.tsx                # Entry point
│   └── index.css               # Global styles
├── public/                     # Static assets
├── index.html                  # HTML template
├── package.json                # Dependencies
├── tailwind.config.js          # Tailwind configuration
├── tsconfig.json               # TypeScript config
└── vite.config.ts              # Vite configuration
```

## 🎯 API Integration

The frontend connects to your FastAPI backend via the `/api` proxy:

- **Development**: Vite proxy forwards `/api/*` to `http://localhost:8000`
- **Production**: Configure `VITE_API_BASE_URL` environment variable

### API Client (`src/api/client.ts`)

Pre-configured methods:
```typescript
datasetAPI.getTrendingDatasets(limit, days)
datasetAPI.searchDatasets(query, source, domain)
datasetAPI.semanticSearch(query, n_results)
datasetAPI.ingestDataset(name, url, type)
datasetAPI.cleanDataset(jobId)
datasetAPI.runQA(jobId)
datasetAPI.chat(message)
// ... and more
```

## 🎨 Customization

### Colors

Edit `tailwind.config.js`:
```javascript
colors: {
  primary: '#132a53',      // Main brand color
  secondary: '#3cc9b5',    // Accent color
  accent: '#ffb547',       // Highlight color
}
```

### Components

Reusable components in `src/components/common.tsx`:
- `StatCard` - Metric display
- `DatasetCard` - Dataset preview
- `LoadingSpinner` - Loading state
- `EmptyState` - No data state
- `Alert` - Notifications

## 🚀 Build for Production

```bash
npm run build
```

Output in `dist/` directory. Serve with any static file server:

```bash
npm run preview  # Test production build
```

## 🐳 Docker Deployment

Add to your `docker-compose.yml`:

```yaml
frontend:
  build:
    context: ./frontend
    dockerfile: Dockerfile
  ports:
    - "3000:80"
  environment:
    - VITE_API_BASE_URL=http://api:8000
  depends_on:
    - api
```

Create `frontend/Dockerfile`:
```dockerfile
FROM node:20-alpine as build
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=build /app/dist /usr/share/nginx/html
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## 📝 Development Tips

### Hot Reload
Vite provides instant hot module replacement (HMR). Changes reflect immediately without full page reload.

### Type Safety
TypeScript is configured with strict mode. All API types are defined in `src/api/client.ts`.

### State Management
Uses TanStack Query for server state. Local state managed with React hooks.

### Debugging
- React DevTools extension
- TanStack Query DevTools (add to `main.tsx` if needed)
- Browser console for API logs

## 🎯 Next Steps

1. **Authentication**: Add user login/signup
2. **Advanced Filters**: More dataset filtering options
3. **Favorites**: Save favorite datasets
4. **Export History**: Track downloaded datasets
5. **Dark Mode Toggle**: Add UI control (already CSS-ready)
6. **Real-time Updates**: WebSocket for job progress
7. **Notifications**: Toast messages for actions

## 📚 Resources

- React: https://react.dev
- Vite: https://vitejs.dev
- Tailwind CSS: https://tailwindcss.com
- TanStack Query: https://tanstack.com/query
- Lucide Icons: https://lucide.dev

---

**Built with ❤️ using React + TypeScript + Tailwind CSS**
