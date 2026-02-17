# Deployment Guide - Sales Analytics Dashboard

## Option 1: Deploy to Render (Recommended - Free)

### Steps:
1. Push your code to GitHub
2. Go to [render.com](https://render.com) and sign up/login
3. Click "New +" → "Web Service"
4. Connect your GitHub repository
5. Configure:
   - **Name**: sales-analytics-dashboard
   - **Build Command**: `pip install -r requirements.txt && python src/data_generator.py && python src/data_processor.py`
   - **Start Command**: `python src/dashboard.py`
   - **Environment Variables**: (optional)
     - `PYTHON_VERSION`: 3.11

6. Click "Create Web Service"
7. Wait 5-10 minutes for deployment
8. Your dashboard will be live at: `https://sales-analytics-dashboard-XXXX.onrender.com`

**Note**: Render free tier may spin down after inactivity. First load might take 30-60 seconds.

---

## Option 2: Deploy to Railway

### Steps:
1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Railway will auto-detect Python and deploy
6. Your app will be live!

---

## Option 3: Deploy to Streamlit Cloud (Alternative)

If you want to convert to Streamlit (easier deployment):

1. Create `streamlit_app.py`:
```python
import streamlit as st
import pandas as pd
import plotly.express as px

st.title("Sales Analytics Dashboard")
# Add your dashboard code here
```

2. Push to GitHub
3. Go to [streamlit.io/cloud](https://streamlit.io/cloud)
4. Click "New app" → Select your repo
5. Deploy!

---

## Environment Variables (if needed)

For production deployment, you may want to add:
```
PORT=8050
HOST=0.0.0.0
DEBUG=False
```

---

## Troubleshooting

**Issue**: Dashboard not loading
- **Solution**: Check Render logs, ensure data files are generated

**Issue**: Port binding error
- **Solution**: Use `app.run_server(host='0.0.0.0', port=int(os.environ.get('PORT', 8050)))`

**Issue**: Data not persisting
- **Solution**: Use Render Disk or connect to cloud database

---

## Post-Deployment

After deployment, update your:
- Resume with live link
- LinkedIn projects section
- GitHub README
- Portfolio website

**Example**: "Built interactive sales dashboard deployed at [live-link] serving real-time analytics"
