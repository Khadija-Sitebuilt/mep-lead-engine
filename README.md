# MEP Lead Engine + React Frontend

## 1) Install backend dependencies

```bash
pip install -r requirements.txt
```

## 2) Run backend API

```bash
uvicorn main:app --reload --port 8000
```

## 3) Install frontend dependencies

```bash
cd frontend
npm install
```

## 4) Run frontend in dev mode

```bash
npm run dev
```

The frontend runs on `http://localhost:5173` and proxies `/api` to `http://127.0.0.1:8000`.

## 5) Production integration (single app)

Build the frontend:

```bash
cd frontend
npm run build
```

Then run backend again:

```bash
uvicorn main:app --host 0.0.0.0 --port 8000
```

Now FastAPI serves both API and built React app from one server.
