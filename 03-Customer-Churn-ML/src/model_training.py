"""
Customer Churn Model Training
Trains and evaluates multiple classification models
"""

import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, GridSearchCV, cross_val_score
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.metrics import classification_report, confusion_matrix, roc_curve
import joblib
from pathlib import Path
import matplotlib.pyplot as plt
import seaborn as sns

# Create output directories
Path('models').mkdir(exist_ok=True)
Path('outputs').mkdir(exist_ok=True)


def generate_sample_data(n_samples=5000):
    """Generate synthetic customer churn data"""
    np.random.seed(42)

    data = {
        'customer_id': [f'CUST-{i:05d}' for i in range(n_samples)],
        'tenure': np.random.randint(1, 72, n_samples),
        'monthly_charges': np.random.uniform(20, 120, n_samples),
        'contract_type': np.random.choice(['Month-to-month', 'One year', 'Two year'], n_samples, p=[0.5, 0.3, 0.2]),
        'payment_method': np.random.choice(['Electronic check', 'Mailed check', 'Bank transfer', 'Credit card'], n_samples),
        'internet_service': np.random.choice(['DSL', 'Fiber optic', 'No'], n_samples, p=[0.3, 0.5, 0.2]),
        'tech_support': np.random.choice(['Yes', 'No'], n_samples),
        'online_security': np.random.choice(['Yes', 'No'], n_samples)
    }

    df = pd.DataFrame(data)
    df['total_charges'] = df['tenure'] * df['monthly_charges']

    # Generate churn labels (correlated with features)
    churn_prob = (
        (df['contract_type'] == 'Month-to-month').astype(int) * 0.4 +
        (df['tenure'] < 12).astype(int) * 0.3 +
        (df['monthly_charges'] > 80).astype(int) * 0.2 +
        (df['tech_support'] == 'No').astype(int) * 0.1
    )
    df['churn'] = (np.random.random(n_samples) < churn_prob).astype(int)

    return df


def preprocess_data(df):
    """Preprocess and encode features"""
    df = df.copy()

    # Encode categorical variables
    categorical_cols = ['contract_type', 'payment_method', 'internet_service', 'tech_support', 'online_security']

    for col in categorical_cols:
        df = pd.get_dummies(df, columns=[col], prefix=col, drop_first=True)

    # Drop customer_id
    df = df.drop('customer_id', axis=1)

    return df


def train_models(X_train, X_test, y_train, y_test):
    """Train multiple models and compare performance"""
    models = {
        'Logistic Regression': LogisticRegression(random_state=42, max_iter=1000),
        'Random Forest': RandomForestClassifier(n_estimators=100, random_state=42),
        'XGBoost': XGBClassifier(n_estimators=100, random_state=42, eval_metric='logloss')
    }

    results = {}

    for name, model in models.items():
        print(f"\nTraining {name}...")

        # Train model
        model.fit(X_train, y_train)

        # Predictions
        y_pred = model.predict(X_test)
        y_pred_proba = model.predict_proba(X_test)[:, 1]

        # Metrics
        results[name] = {
            'model': model,
            'accuracy': accuracy_score(y_test, y_pred),
            'precision': precision_score(y_test, y_pred),
            'recall': recall_score(y_test, y_pred),
            'f1_score': f1_score(y_test, y_pred),
            'roc_auc': roc_auc_score(y_test, y_pred_proba),
            'y_pred': y_pred,
            'y_pred_proba': y_pred_proba
        }

        print(f"{name} - Accuracy: {results[name]['accuracy']:.4f}, ROC-AUC: {results[name]['roc_auc']:.4f}")

    return results


def plot_model_comparison(results):
    """Plot model performance comparison"""
    metrics = ['accuracy', 'precision', 'recall', 'f1_score', 'roc_auc']
    model_names = list(results.keys())

    data = {metric: [results[model][metric] for model in model_names] for metric in metrics}

    df_results = pd.DataFrame(data, index=model_names)

    plt.figure(figsize=(12, 6))
    df_results.plot(kind='bar', figsize=(12, 6))
    plt.title('Model Performance Comparison', fontsize=14, fontweight='bold')
    plt.ylabel('Score')
    plt.xlabel('Model')
    plt.legend(title='Metrics')
    plt.xticks(rotation=45)
    plt.tight_layout()
    plt.savefig('outputs/model_comparison.png', dpi=300)
    print("\nSaved model comparison plot: outputs/model_comparison.png")


def main():
    """Main training pipeline"""
    print("=" * 70)
    print("CUSTOMER CHURN PREDICTION - MODEL TRAINING")
    print("=" * 70)

    # Generate data
    print("\nGenerating sample data...")
    df = generate_sample_data(n_samples=5000)
    print(f"Generated {len(df):,} customer records")
    print(f"Churn rate: {df['churn'].mean():.2%}")

    # Save raw data
    df.to_csv('data/raw/customer_data.csv', index=False)

    # Preprocess
    print("\nPreprocessing data...")
    df_processed = preprocess_data(df)

    # Split features and target
    X = df_processed.drop('churn', axis=1)
    y = df_processed['churn']

    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    print(f"Training set: {len(X_train):,} samples")
    print(f"Test set: {len(X_test):,} samples")

    # Train models
    print("\nTraining models...")
    results = train_models(X_train, X_test, y_train, y_test)

    # Find best model
    best_model_name = max(results, key=lambda x: results[x]['roc_auc'])
    best_model = results[best_model_name]['model']

    print(f"\n✓ Best Model: {best_model_name} (ROC-AUC: {results[best_model_name]['roc_auc']:.4f})")

    # Save best model
    joblib.dump(best_model, 'models/churn_model.pkl')
    print(f"✓ Saved model: models/churn_model.pkl")

    # Save feature names
    joblib.dump(X_train.columns.tolist(), 'models/feature_names.pkl')

    # Plot comparison
    plot_model_comparison(results)

    print("\n" + "=" * 70)
    print("TRAINING COMPLETE!")
    print("=" * 70)


if __name__ == "__main__":
    main()
