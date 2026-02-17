# Customer Churn Prediction - Machine Learning Project

## Overview
End-to-end machine learning project predicting customer churn using classification algorithms. Demonstrates the complete ML workflow from data preprocessing to model deployment, with emphasis on model evaluation, feature engineering, and business insights.

## Business Problem
Customer retention is critical for subscription-based businesses. This project predicts which customers are likely to churn, enabling proactive retention strategies. Key deliverables:
- **Predictive Model**: Identify at-risk customers with 85%+ accuracy
- **Feature Importance**: Understand key drivers of churn
- **Business Insights**: Actionable recommendations for retention
- **Deployment**: Production-ready model with API interface

## Features
- **Data Preprocessing**: Missing value imputation, outlier detection, feature scaling
- **Feature Engineering**: Create 20+ predictive features from raw data
- **Model Training**: Multiple algorithms (Logistic Regression, Random Forest, XGBoost)
- **Model Evaluation**: Comprehensive metrics, ROC curves, confusion matrices
- **Hyperparameter Tuning**: Grid search for optimal parameters
- **Model Interpretation**: SHAP values, feature importance analysis
- **API Deployment**: Flask REST API for real-time predictions

## Tech Stack
- **Python 3.8+**: Core programming language
- **scikit-learn**: ML algorithms and preprocessing
- **XGBoost**: Gradient boosting classifier
- **pandas & NumPy**: Data manipulation
- **Matplotlib & Seaborn**: Visualization
- **Flask**: API deployment
- **SHAP**: Model interpretability

## Project Structure
```
03-Customer-Churn-ML/
├── data/
│   ├── raw/              # Original customer data
│   └── processed/        # Preprocessed datasets
├── notebooks/
│   ├── 01_EDA.ipynb             # Exploratory data analysis
│   ├── 02_Feature_Engineering.ipynb  # Feature creation
│   └── 03_Model_Training.ipynb       # Model experiments
├── src/
│   ├── data_preprocessing.py    # Data preparation
│   ├── feature_engineering.py   # Feature creation
│   ├── model_training.py        # Train models
│   ├── model_evaluation.py      # Evaluate performance
│   └── predict_api.py           # Flask API for predictions
├── models/               # Saved trained models
├── outputs/              # Visualizations and reports
├── requirements.txt      # Dependencies
└── README.md            # This file
```

## Installation & Setup

```bash
# Clone repository
git clone https://github.com/VennelaCodes/Projects.git
cd Projects/03-Customer-Churn-ML

# Install dependencies
pip install pandas numpy scikit-learn xgboost matplotlib seaborn flask shap jupyter

# Generate sample data
python src/data_preprocessing.py

# Train model
python src/model_training.py

# Start prediction API
python src/predict_api.py
```

## Usage

### Training Models
```bash
python src/model_training.py --algorithm random_forest --tune
```

### Making Predictions
```bash
# Via API
curl -X POST http://localhost:5000/predict \
  -H "Content-Type: application/json" \
  -d '{"tenure": 12, "monthly_charges": 70.50, "total_charges": 840, ...}'

# Via Python script
python src/predict.py --customer-id 12345
```

### Viewing Model Performance
```bash
python src/model_evaluation.py --model models/random_forest_model.pkl
```

## Model Performance

| Model | Accuracy | Precision | Recall | F1-Score | ROC-AUC |
|-------|----------|-----------|--------|----------|---------|
| Logistic Regression | 79.2% | 75.3% | 68.1% | 71.5% | 0.84 |
| Random Forest | 86.1% | 83.7% | 78.4% | 80.9% | 0.91 |
| **XGBoost (Best)** | **87.3%** | **85.1%** | **80.2%** | **82.6%** | **0.93** |

## Key Features

### Top 10 Predictive Features:
1. **Tenure** - Customer lifetime (months)
2. **Monthly Charges** - Average monthly bill
3. **Total Charges** - Lifetime revenue
4. **Contract Type** - Month-to-month vs annual
5. **Payment Method** - Auto-pay vs manual
6. **Internet Service** - Fiber vs DSL
7. **Tech Support** - Has support vs not
8. **Online Security** - Has security vs not
9. **Paperless Billing** - Digital vs paper
10. **Number of Services** - Bundle size

## Model Insights

### Churn Risk Factors:
- **High Risk**: Month-to-month contracts (45% churn rate)
- **Medium Risk**: New customers (< 6 months tenure, 35% churn)
- **Low Risk**: Annual contracts with auto-pay (5% churn)

### Retention Strategies:
1. **Contract Incentives**: Encourage annual contracts (-40% churn)
2. **Early Engagement**: Focus on first 6 months (-30% churn)
3. **Service Bundling**: Promote multi-service packages (-25% churn)
4. **Auto-Pay Adoption**: Incentivize automatic payments (-20% churn)

## API Documentation

### Endpoint: `/predict`
**Method:** POST

**Request Body:**
```json
{
  "tenure": 12,
  "monthly_charges": 70.50,
  "total_charges": 840.00,
  "contract_type": "Month-to-month",
  "payment_method": "Electronic check",
  "internet_service": "Fiber optic",
  "tech_support": "No",
  "online_security": "No"
}
```

**Response:**
```json
{
  "customer_id": "auto-generated",
  "churn_prediction": "Yes",
  "churn_probability": 0.78,
  "risk_level": "High",
  "top_factors": ["short_tenure", "month_to_month_contract", "no_tech_support"],
  "retention_recommendations": [
    "Offer annual contract discount",
    "Promote tech support package",
    "Enroll in auto-pay program"
  ]
}
```

## Data Schema

| Column | Type | Description |
|--------|------|-------------|
| customer_id | STRING | Unique identifier |
| tenure | INT | Months as customer |
| monthly_charges | FLOAT | Monthly bill amount |
| total_charges | FLOAT | Lifetime spending |
| contract_type | CATEGORY | Month-to-month, One year, Two year |
| payment_method | CATEGORY | Payment type |
| internet_service | CATEGORY | DSL, Fiber, None |
| tech_support | BINARY | Yes/No |
| online_security | BINARY | Yes/No |
| churn | BINARY | Target variable (Yes/No) |

## Skills Demonstrated
- **Machine Learning**: Classification, model selection, hyperparameter tuning
- **Feature Engineering**: Creating predictive features from raw data
- **Model Evaluation**: Metrics, cross-validation, ROC analysis
- **Data Preprocessing**: Handling missing values, encoding, scaling
- **Model Interpretation**: SHAP values, feature importance
- **ML Deployment**: REST API, model serialization
- **Business Analytics**: Translating ML results into business actions

## Future Enhancements
- [ ] Deep learning models (Neural Networks)
- [ ] Real-time streaming predictions
- [ ] A/B testing framework for retention strategies
- [ ] Customer lifetime value (CLV) prediction
- [ ] Containerization with Docker
- [ ] MLOps pipeline with MLflow
- [ ] Dashboard for monitoring model performance

## Contact
**Vennela Reddy Singireddy**
- Email: vsingireddy.work@gmail.com
- LinkedIn: [linkedin.com/in/vennela-singireddy](https://linkedin.com/in/vennela-singireddy)
- GitHub: [github.com/VennelaCodes](https://github.com/VennelaCodes)

## License
This project is open source and available for educational and portfolio purposes.
