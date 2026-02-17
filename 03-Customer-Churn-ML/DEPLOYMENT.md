# Deployment Guide - Customer Churn ML API

## Option 1: Deploy to Render (Recommended - Free)

### Steps:
1. Push your code to GitHub

2. Go to [render.com](https://render.com) and sign up/login

3. Click "New +" → "Web Service"

4. Connect your GitHub repository

5. Configure:
   - **Name**: customer-churn-api
   - **Build Command**: `pip install -r requirements.txt && python src/model_training.py`
   - **Start Command**: `gunicorn -w 2 -b 0.0.0.0:$PORT src.api:app`
   - **Environment Variables**:
     - `PYTHON_VERSION`: 3.11

6. Click "Create Web Service"

7. Wait for deployment (5-10 minutes)

8. Your API will be live at: `https://customer-churn-api-XXXX.onrender.com`

### Testing Your API:

```bash
# Health check
curl https://customer-churn-api-XXXX.onrender.com/health

# Make prediction
curl -X POST https://customer-churn-api-XXXX.onrender.com/predict \
  -H "Content-Type: application/json" \
  -d '{
    "tenure": 12,
    "monthly_charges": 70.50,
    "total_charges": 846,
    "contract_type": "Month-to-month",
    "payment_method": "Electronic check",
    "internet_service": "Fiber optic",
    "tech_support": "No",
    "online_security": "No"
  }'
```

---

## Option 2: Deploy to Railway

1. Go to [railway.app](https://railway.app)
2. Sign up with GitHub
3. Click "New Project" → "Deploy from GitHub repo"
4. Select your repository
5. Add start command: `gunicorn -w 2 -b 0.0.0.0:$PORT src.api:app`
6. Deploy!

---

## Option 3: Deploy to Google Cloud Run

```bash
# Install Google Cloud SDK first
gcloud auth login

# Build and deploy
gcloud run deploy customer-churn-api \
  --source . \
  --region us-central1 \
  --allow-unauthenticated
```

---

## Create a Simple Web Interface

Create `index.html` in your repo root:

```html
<!DOCTYPE html>
<html>
<head>
    <title>Churn Prediction</title>
</head>
<body>
    <h1>Customer Churn Prediction</h1>
    <form id="churnForm">
        <label>Tenure (months): <input type="number" name="tenure" required></label><br>
        <label>Monthly Charges: <input type="number" name="monthly_charges" step="0.01" required></label><br>
        <label>Contract Type:
            <select name="contract_type">
                <option>Month-to-month</option>
                <option>One year</option>
                <option>Two year</option>
            </select>
        </label><br>
        <button type="submit">Predict</button>
    </form>
    <div id="result"></div>

    <script>
        document.getElementById('churnForm').onsubmit = async (e) => {
            e.preventDefault();
            const formData = new FormData(e.target);
            const data = Object.fromEntries(formData);

            const response = await fetch('YOUR_API_URL/predict', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify(data)
            });

            const result = await response.json();
            document.getElementById('result').innerHTML = JSON.stringify(result, null, 2);
        };
    </script>
</body>
</html>
```

---

## API Documentation Examples

Once deployed, document your API:

**Base URL**: `https://customer-churn-api-XXXX.onrender.com`

**Endpoints**:
- `GET /` - API documentation
- `GET /health` - Health check
- `POST /predict` - Single prediction
- `POST /predict-batch` - Batch predictions

---

## Add to Resume/Portfolio

```
Customer Churn Prediction API
- Deployed ML model as REST API serving 100+ requests/day
- 87.3% accuracy predicting customer churn
- Live demo: https://customer-churn-api-XXXX.onrender.com
```
