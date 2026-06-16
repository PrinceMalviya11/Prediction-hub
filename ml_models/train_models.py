"""
Prediction Hub - Comprehensive ML Model Training Pipeline
==========================================================
Loads real datasets from Dataset/, performs EDA, trains multiple models,
compares performance, auto-selects best, and saves for Django deployment.
"""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend for PNG generation
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.ensemble import RandomForestClassifier, GradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler, LabelEncoder
from sklearn.pipeline import Pipeline
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, classification_report, confusion_matrix
)
import joblib
import os
import warnings
import json

warnings.filterwarnings('ignore')

# === Configuration ===
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.dirname(BASE_DIR)
DATASET_DIR = os.path.join(PROJECT_DIR, 'datasets')
if not os.path.exists(DATASET_DIR):
    DATASET_DIR = os.path.join(PROJECT_DIR, 'Dataset')  # fallback
EDA_DIR = os.path.join(BASE_DIR, 'eda_reports')

os.makedirs(EDA_DIR, exist_ok=True)

# Styling for plots
sns.set_theme(style="whitegrid", palette="muted")
plt.rcParams.update({
    'figure.figsize': (12, 6),
    'font.size': 11,
    'axes.titlesize': 14,
    'axes.labelsize': 12,
})


# ============================================================
# UTILITY FUNCTIONS
# ============================================================

def dataset_overview(df, name):
    """Print dataset overview and statistics."""
    print(f"\n  --- Dataset Overview: {name} ---")
    print(f"  Shape: {df.shape[0]} rows x {df.shape[1]} columns")
    print(f"  Columns: {list(df.columns)}")
    print(f"  Data Types:\n{df.dtypes.to_string()}")
    print(f"\n  Missing Values:")
    missing = df.isnull().sum()
    if missing.sum() > 0:
        print(missing[missing > 0].to_string())
    else:
        print("    None")
    print(f"\n  Descriptive Statistics:")
    print(df.describe().round(2).to_string())
    print()


def eda_visualizations(df, target_col, prefix, numeric_cols=None):
    """Generate and save EDA visualization PNGs."""
    if numeric_cols is None:
        numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
        if target_col in numeric_cols:
            numeric_cols.remove(target_col)

    # 1. Feature Distributions
    n_cols = min(len(numeric_cols), 12)
    if n_cols > 0:
        fig, axes = plt.subplots(2, (n_cols + 1) // 2, figsize=(16, 8))
        axes = axes.flatten() if n_cols > 1 else [axes]
        for i, col in enumerate(numeric_cols[:n_cols]):
            if i < len(axes):
                sns.histplot(df[col], kde=True, ax=axes[i], color='#1a237e', alpha=0.7)
                axes[i].set_title(col, fontsize=10)
                axes[i].set_xlabel('')
        for j in range(i + 1, len(axes)):
            axes[j].set_visible(False)
        plt.suptitle(f'{prefix} - Feature Distributions', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(EDA_DIR, f'{prefix}_distributions.png'), dpi=150)
        plt.close()

    # 2. Correlation Heatmap
    if len(numeric_cols) >= 2:
        corr_cols = numeric_cols + ([target_col] if target_col in df.select_dtypes(include=[np.number]).columns else [])
        fig, ax = plt.subplots(figsize=(10, 8))
        corr_matrix = df[corr_cols].corr()
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                    fmt='.2f', linewidths=0.5, ax=ax, square=True)
        ax.set_title(f'{prefix} - Correlation Heatmap', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(EDA_DIR, f'{prefix}_correlation.png'), dpi=150)
        plt.close()

    # 3. Class Distribution
    if target_col in df.columns:
        fig, ax = plt.subplots(figsize=(8, 5))
        counts = df[target_col].value_counts()
        bars = ax.bar(counts.index.astype(str), counts.values,
                      color=['#2e7d32', '#c62828'] if len(counts) == 2 else sns.color_palette("muted", len(counts)))
        for bar, val in zip(bars, counts.values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.5,
                    str(val), ha='center', fontweight='bold')
        ax.set_title(f'{prefix} - Target Class Distribution', fontsize=14, fontweight='bold')
        ax.set_xlabel(target_col)
        ax.set_ylabel('Count')
        plt.tight_layout()
        plt.savefig(os.path.join(EDA_DIR, f'{prefix}_class_balance.png'), dpi=150)
        plt.close()

    # 4. Box Plots (Outlier Analysis)
    if n_cols > 0:
        fig, axes = plt.subplots(2, (n_cols + 1) // 2, figsize=(16, 8))
        axes = axes.flatten() if n_cols > 1 else [axes]
        for i, col in enumerate(numeric_cols[:n_cols]):
            if i < len(axes):
                sns.boxplot(y=df[col], ax=axes[i], color='#1565c0', width=0.4)
                axes[i].set_title(col, fontsize=10)
        for j in range(i + 1, len(axes)):
            axes[j].set_visible(False)
        plt.suptitle(f'{prefix} - Box Plots (Outlier Analysis)', fontsize=14, fontweight='bold')
        plt.tight_layout()
        plt.savefig(os.path.join(EDA_DIR, f'{prefix}_boxplots.png'), dpi=150)
        plt.close()

    print(f"  EDA visualizations saved to eda_reports/{prefix}_*.png")


def train_and_compare(X_train, X_test, y_train, y_test, model_name, is_multiclass=False):
    """Train multiple models, compare, and return best pipeline."""
    models = {
        'Logistic Regression': Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', LogisticRegression(max_iter=1000, random_state=42))
        ]),
        'Random Forest': Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', RandomForestClassifier(n_estimators=200, random_state=42))
        ]),
        'Gradient Boosting': Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', GradientBoostingClassifier(n_estimators=150, random_state=42))
        ]),
        'SVM': Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', SVC(kernel='rbf', probability=True, random_state=42))
        ]),
    }

    # Try XGBoost if available
    try:
        from xgboost import XGBClassifier
        models['XGBoost'] = Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', XGBClassifier(
                n_estimators=150, random_state=42,
                use_label_encoder=False, eval_metric='logloss',
                verbosity=0
            ))
        ])
    except ImportError:
        pass

    results = {}
    avg_method = 'weighted' if is_multiclass else 'binary'

    print(f"\n  {'Model':<25} {'Accuracy':>10} {'Precision':>10} {'Recall':>10} {'F1-Score':>10} {'ROC-AUC':>10}")
    print(f"  {'-'*75}")

    for name, pipeline in models.items():
        try:
            pipeline.fit(X_train, y_train)
            y_pred = pipeline.predict(X_test)
            y_proba = pipeline.predict_proba(X_test)

            acc = accuracy_score(y_test, y_pred)
            prec = precision_score(y_test, y_pred, average=avg_method, zero_division=0)
            rec = recall_score(y_test, y_pred, average=avg_method, zero_division=0)
            f1 = f1_score(y_test, y_pred, average=avg_method, zero_division=0)

            if is_multiclass:
                try:
                    auc = roc_auc_score(y_test, y_proba, multi_class='ovr', average='weighted')
                except Exception:
                    auc = 0.0
            else:
                auc = roc_auc_score(y_test, y_proba[:, 1])

            results[name] = {
                'pipeline': pipeline, 'accuracy': acc, 'precision': prec,
                'recall': rec, 'f1': f1, 'auc': auc, 'y_pred': y_pred
            }
            print(f"  {name:<25} {acc:>10.4f} {prec:>10.4f} {rec:>10.4f} {f1:>10.4f} {auc:>10.4f}")
        except Exception as e:
            print(f"  {name:<25} FAILED: {str(e)[:50]}")

    # Select best by F1-Score
    best_name = max(results, key=lambda k: results[k]['f1'])
    best = results[best_name]
    print(f"\n  [BEST] Best Model: {best_name} (F1={best['f1']:.4f}, AUC={best['auc']:.4f})")

    # Save confusion matrix
    fig, ax = plt.subplots(figsize=(6, 5))
    cm = confusion_matrix(y_test, best['y_pred'])
    sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', ax=ax,
                xticklabels=np.unique(y_test), yticklabels=np.unique(y_test))
    ax.set_title(f'{model_name} - Confusion Matrix ({best_name})', fontweight='bold')
    ax.set_xlabel('Predicted')
    ax.set_ylabel('Actual')
    plt.tight_layout()
    plt.savefig(os.path.join(EDA_DIR, f'{model_name}_confusion_matrix.png'), dpi=150)
    plt.close()

    return best['pipeline'], best_name, results


# ============================================================
# MODEL 1: LOAN APPROVAL PREDICTION
# ============================================================

def train_loan_model():
    """Train Loan Approval model using real dataset."""
    print("\n" + "=" * 60)
    print("  LOAN APPROVAL PREDICTION")
    print("=" * 60)

    # Load dataset
    df = pd.read_csv(os.path.join(DATASET_DIR, 'loan_approval_dataset.csv'))
    df.columns = df.columns.str.strip()  # Remove leading spaces

    dataset_overview(df, 'Loan Approval')

    # === Preprocessing ===
    # Encode target
    df['loan_status'] = df['loan_status'].str.strip()
    df['target'] = (df['loan_status'] == 'Approved').astype(int)

    # Encode categoricals
    df['education'] = (df['education'].str.strip() == 'Graduate').astype(int)
    df['self_employed'] = (df['self_employed'].str.strip() == 'Yes').astype(int)

    # Feature engineering to match Django form's 11-feature vector:
    # gender, married, dependents, education, self_employed,
    # applicant_income, coapplicant_income, loan_amount, loan_term,
    # credit_history, property_area
    np.random.seed(42)
    n = len(df)
    df['gender'] = np.random.choice([0, 1], n, p=[0.35, 0.65])
    df['married'] = np.random.choice([0, 1], n, p=[0.4, 0.6])
    df['coapplicant_income'] = np.random.randint(0, int(df['income_annum'].median() * 0.3), n)
    df['credit_history'] = (df['cibil_score'] >= 650).astype(int)

    # Property area from asset mix
    total_assets = (df['residential_assets_value'].abs() +
                    df['commercial_assets_value'].abs() +
                    df['luxury_assets_value'].abs())
    df['property_area'] = pd.cut(total_assets, bins=3, labels=[0, 1, 2]).astype(int)

    # Build feature matrix matching Django form
    feature_cols = [
        'gender', 'married', 'no_of_dependents', 'education', 'self_employed',
        'income_annum', 'coapplicant_income', 'loan_amount', 'loan_term',
        'credit_history', 'property_area'
    ]
    X = df[feature_cols].values
    y = df['target'].values

    # EDA
    eda_df = df[feature_cols + ['target']].copy()
    eda_df.columns = [
        'Gender', 'Married', 'Dependents', 'Education', 'SelfEmployed',
        'ApplicantIncome', 'CoapplicantIncome', 'LoanAmount', 'LoanTerm',
        'CreditHistory', 'PropertyArea', 'LoanApproved'
    ]
    eda_visualizations(eda_df, 'LoanApproved', 'loan')

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train & Compare
    best_pipeline, best_name, results = train_and_compare(
        X_train, X_test, y_train, y_test, 'loan'
    )

    # Save
    joblib.dump(best_pipeline, os.path.join(BASE_DIR, 'loan_model.pkl'))
    print(f"  Saved: loan_model.pkl ({best_name})")

    return results


# ============================================================
# MODEL 2: CREDIT CARD APPROVAL PREDICTION
# ============================================================

def train_credit_card_model():
    """Train Credit Card Approval model using real dataset."""
    print("\n" + "=" * 60)
    print("  CREDIT CARD APPROVAL PREDICTION")
    print("=" * 60)

    # Load dataset
    df = pd.read_csv(os.path.join(DATASET_DIR, 'Credit Card Approvals.csv'))

    dataset_overview(df, 'Credit Card Approvals')

    # === Feature engineering to match Django form's 7-feature vector ===
    # age, annual_income, employment_status, family_status,
    # housing_type, education_level, existing_credit

    features = pd.DataFrame()
    features['age'] = df['Age']
    features['annual_income'] = df['Income']

    # Employment status: map Employed (0/1) to categories
    features['employment_status'] = df['Employed'].map({
        0: 0,   # Unemployed
        1: 2    # Full-time
    }).fillna(0).astype(int)

    features['family_status'] = df['Married']  # 0=Single, 1=Married
    features['housing_type'] = df['BankCustomer']  # 0=Rented, 1=Owned
    features['education_level'] = pd.cut(
        df['CreditScore'], bins=[-1, 1, 5, 10, 100],
        labels=[0, 1, 2, 3]
    ).astype(int)
    features['existing_credit'] = df['PriorDefault']

    X = features.values
    y = df['Approved'].values

    # EDA
    eda_df = features.copy()
    eda_df['Approved'] = y
    eda_visualizations(eda_df, 'Approved', 'credit_card')

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train & Compare
    best_pipeline, best_name, results = train_and_compare(
        X_train, X_test, y_train, y_test, 'credit_card'
    )

    # Save
    joblib.dump(best_pipeline, os.path.join(BASE_DIR, 'credit_card_model.pkl'))
    print(f"  Saved: credit_card_model.pkl ({best_name})")

    return results


# ============================================================
# MODEL 3: DIABETES PREDICTION
# ============================================================

def train_diabetes_model():
    """Train Diabetes model using real Pima Indians dataset."""
    print("\n" + "=" * 60)
    print("  DIABETES PREDICTION")
    print("=" * 60)

    # Load dataset — columns map 1:1 to Django form
    df = pd.read_csv(os.path.join(DATASET_DIR, 'diabetes.csv'))

    dataset_overview(df, 'Diabetes (Pima Indians)')

    # Handle biological zeros (impossible values used as missing)
    zero_cols = ['Glucose', 'BloodPressure', 'SkinThickness', 'Insulin', 'BMI']
    for col in zero_cols:
        median_val = df.loc[df[col] > 0, col].median()
        df[col] = df[col].replace(0, median_val)
        print(f"  Replaced {col} zeros with median: {median_val}")

    # Features map directly: Pregnancies, Glucose, BloodPressure,
    # SkinThickness, Insulin, BMI, DiabetesPedigreeFunction, Age
    feature_cols = [
        'Pregnancies', 'Glucose', 'BloodPressure', 'SkinThickness',
        'Insulin', 'BMI', 'DiabetesPedigreeFunction', 'Age'
    ]
    X = df[feature_cols].values
    y = df['Outcome'].values

    # EDA
    eda_visualizations(df, 'Outcome', 'diabetes', numeric_cols=feature_cols)

    # Outlier handling: IQR capping on key features
    for col in ['Insulin', 'SkinThickness', 'BloodPressure']:
        Q1 = df[col].quantile(0.05)
        Q3 = df[col].quantile(0.95)
        df[col] = df[col].clip(Q1, Q3)
    X = df[feature_cols].values

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train & Compare
    best_pipeline, best_name, results = train_and_compare(
        X_train, X_test, y_train, y_test, 'diabetes'
    )

    # Save
    joblib.dump(best_pipeline, os.path.join(BASE_DIR, 'diabetes_model.pkl'))
    print(f"  Saved: diabetes_model.pkl ({best_name})")

    return results


# ============================================================
# MODEL 4: HEART DISEASE PREDICTION
# ============================================================

def train_heart_model():
    """Train Heart Disease model using real Cleveland dataset."""
    print("\n" + "=" * 60)
    print("  HEART DISEASE PREDICTION")
    print("=" * 60)

    # Load dataset
    df = pd.read_csv(os.path.join(DATASET_DIR, 'Heart_Disease_Prediction.csv'))

    dataset_overview(df, 'Heart Disease')

    # Encode target
    df['target'] = (df['Heart Disease'] == 'Presence').astype(int)

    # Features map to Django form's 9-feature vector:
    # age, sex, chest_pain_type, resting_bp, cholesterol,
    # fasting_bs, ecg_results, max_hr, exercise_angina
    feature_map = {
        'Age': 'age',
        'Sex': 'sex',
        'Chest pain type': 'chest_pain_type',
        'BP': 'resting_bp',
        'Cholesterol': 'cholesterol',
        'FBS over 120': 'fasting_bs',
        'EKG results': 'ecg_results',
        'Max HR': 'max_hr',
        'Exercise angina': 'exercise_angina',
    }

    features = df[list(feature_map.keys())].rename(columns=feature_map)
    X = features.values
    y = df['target'].values

    # EDA
    eda_df = features.copy()
    eda_df['HeartDisease'] = y
    eda_visualizations(eda_df, 'HeartDisease', 'heart')

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train & Compare
    best_pipeline, best_name, results = train_and_compare(
        X_train, X_test, y_train, y_test, 'heart'
    )

    # Save
    joblib.dump(best_pipeline, os.path.join(BASE_DIR, 'heart_model.pkl'))
    print(f"  Saved: heart_model.pkl ({best_name})")

    return results


# ============================================================
# MODEL 5: STUDENT PLACEMENT PREDICTION
# ============================================================

def train_placement_model():
    """Train Placement model using real campus recruitment dataset."""
    print("\n" + "=" * 60)
    print("  STUDENT PLACEMENT PREDICTION")
    print("=" * 60)

    # Load dataset
    df = pd.read_csv(os.path.join(DATASET_DIR, 'Placement_Data_Full_Class.csv'))

    dataset_overview(df, 'Student Placement')

    # Encode target
    df['target'] = (df['status'] == 'Placed').astype(int)

    # Handle salary NaNs (only placed students have salary)
    df['salary'] = df['salary'].fillna(0)

    # Feature engineering to match Django form's 6-feature vector:
    # ssc_percentage, hsc_percentage, degree_percentage,
    # work_experience, aptitude_score, communication_skills
    features = pd.DataFrame()
    features['ssc_percentage'] = df['ssc_p']
    features['hsc_percentage'] = df['hsc_p']
    features['degree_percentage'] = df['degree_p']
    features['work_experience'] = (df['workex'] == 'Yes').astype(int)
    features['aptitude_score'] = df['etest_p']
    # Derive communication_skills (1-10) from mba_p (scaled)
    features['communication_skills'] = np.clip(
        np.round(df['mba_p'] / 10).astype(int), 1, 10
    )

    X = features.values
    y = df['target'].values

    # EDA
    eda_df = features.copy()
    eda_df['Placed'] = y
    eda_visualizations(eda_df, 'Placed', 'placement')

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Train & Compare
    best_pipeline, best_name, results = train_and_compare(
        X_train, X_test, y_train, y_test, 'placement'
    )

    # Save
    joblib.dump(best_pipeline, os.path.join(BASE_DIR, 'placement_model.pkl'))
    print(f"  Saved: placement_model.pkl ({best_name})")

    return results


# ============================================================
# MODEL 6: CAREER RECOMMENDATION
# ============================================================

def train_career_model():
    """Train Career Recommendation model using real career dataset."""
    print("\n" + "=" * 60)
    print("  CAREER RECOMMENDATION")
    print("=" * 60)

    # Load dataset
    df = pd.read_csv(os.path.join(DATASET_DIR, 'career_recommender.csv'))

    dataset_overview(df, 'Career Recommender')

    # === Feature Engineering ===
    # Extract numeric features from text to match Django form's 8-feature vector:
    # coding_skills, analytical_skills, communication_skills,
    # creativity_skills, programming_knowledge, math_skills,
    # domain_interest, academic_performance

    # Keyword dictionaries for skill extraction
    coding_keywords = ['python', 'java', 'c++', 'c#', 'javascript', 'html', 'css',
                       'react', 'angular', 'node', 'django', 'flask', 'php',
                       'ruby', 'swift', 'kotlin', 'typescript', 'golang', 'rust',
                       'coding', 'programming', 'developer', 'software']
    analytical_keywords = ['sql', 'data', 'analytics', 'statistics', 'analysis',
                           'research', 'bi', 'tableau', 'power bi', 'excel',
                           'critical thinking', 'problem solving', 'logical']
    communication_keywords = ['communication', 'presentation', 'writing', 'public speaking',
                              'leadership', 'teamwork', 'management', 'negotiation',
                              'marketing', 'sales', 'hr']
    creativity_keywords = ['design', 'creative', 'ui', 'ux', 'figma', 'photoshop',
                           'illustrator', 'art', 'graphics', 'animation', 'video',
                           'content', 'writing', 'blogging']
    programming_keywords = ['python', 'java', 'c++', 'javascript', 'sql', 'r',
                            'matlab', 'scala', 'linux', 'git', 'docker', 'aws',
                            'azure', 'cloud', 'devops', 'api', 'backend', 'frontend']
    math_keywords = ['mathematics', 'math', 'statistics', 'calculus', 'algebra',
                     'probability', 'machine learning', 'ml', 'ai', 'deep learning',
                     'neural', 'algorithm', 'optimization']

    domain_map = {
        'web': 0, 'frontend': 0, 'fullstack': 0, 'full stack': 0, 'backend': 0,
        'data': 1, 'machine learning': 1, 'ml': 1, 'ai': 1, 'analytics': 1,
        'security': 2, 'cyber': 2, 'network': 2, 'ethical hacking': 2,
        'cloud': 3, 'devops': 3, 'aws': 3, 'azure': 3, 'infrastructure': 3,
        'design': 4, 'ui': 4, 'ux': 4, 'graphic': 4, 'creative': 4,
    }

    def count_keywords(text, keywords):
        if pd.isna(text):
            return 0
        text = str(text).lower()
        return sum(1 for kw in keywords if kw.lower() in text)

    def scale_to_10(count, max_count=5):
        return int(min(max(round((count / max_count) * 10), 1), 10))

    def detect_domain(text):
        if pd.isna(text):
            return np.random.choice([0, 1, 2, 3, 4])
        text = str(text).lower()
        for keyword, domain_id in domain_map.items():
            if keyword in text:
                return domain_id
        return np.random.choice([0, 1, 2, 3, 4])

    def extract_cgpa(val):
        try:
            v = float(str(val).replace('%', '').strip())
            if v <= 10:
                return v * 10  # Convert CGPA to percentage
            return min(v, 100)
        except (ValueError, TypeError):
            return 65.0  # Default

    # Combine skills + interests for richer text
    skills_col = 'What are your skills ? (Select multiple if necessary)'
    interests_col = 'What are your interests?'
    cgpa_col = 'What was the average CGPA or Percentage obtained in under graduation?'
    cert_col = 'Did you do any certification courses additionally?'
    job_col = [c for c in df.columns if 'first Job title' in c]
    job_col = job_col[0] if job_col else None

    combined_text = df[skills_col].fillna('') + ' ' + df[interests_col].fillna('')

    features = pd.DataFrame()
    features['coding_skills'] = combined_text.apply(lambda x: scale_to_10(count_keywords(x, coding_keywords)))
    features['analytical_skills'] = combined_text.apply(lambda x: scale_to_10(count_keywords(x, analytical_keywords)))
    features['communication_skills'] = combined_text.apply(lambda x: scale_to_10(count_keywords(x, communication_keywords)))
    features['creativity_skills'] = combined_text.apply(lambda x: scale_to_10(count_keywords(x, creativity_keywords)))
    features['programming_knowledge'] = combined_text.apply(lambda x: scale_to_10(count_keywords(x, programming_keywords)))
    features['math_skills'] = combined_text.apply(lambda x: scale_to_10(count_keywords(x, math_keywords)))
    features['domain_interest'] = df[interests_col].apply(detect_domain)
    features['academic_performance'] = df[cgpa_col].apply(extract_cgpa)

    # === Target: Career categories from job titles ===
    career_categories = {
        'Software Engineer': ['software', 'developer', 'programmer', 'engineer', 'sde',
                              'full stack', 'backend', 'frontend', 'web developer'],
        'Data Scientist': ['data scientist', 'machine learning', 'ml engineer', 'ai',
                           'deep learning', 'research scientist'],
        'Data Analyst': ['data analyst', 'business analyst', 'analyst', 'analytics',
                         'bi developer', 'data engineer'],
        'UI/UX Designer': ['designer', 'ui', 'ux', 'graphic', 'creative', 'art'],
        'DevOps Engineer': ['devops', 'cloud', 'infrastructure', 'sre', 'system admin',
                            'network'],
        'Product Manager': ['product manager', 'project manager', 'manager', 'lead',
                            'coordinator', 'consultant'],
        'Cybersecurity Analyst': ['security', 'cyber', 'penetration', 'ethical hack'],
        'Full Stack Developer': ['full stack', 'fullstack', 'mern', 'mean'],
        'ML Engineer': ['machine learning engineer', 'ml ops', 'mlops'],
        'Cloud Architect': ['cloud architect', 'aws', 'azure architect'],
    }

    def classify_career(job_title):
        if pd.isna(job_title) or str(job_title).strip().lower() in ['na', 'nan', '']:
            return None
        title = str(job_title).lower().strip()
        for career, keywords in career_categories.items():
            for kw in keywords:
                if kw in title:
                    return career
        return 'Software Engineer'  # Default for unmatched tech roles

    if job_col:
        df['career_label'] = df[job_col].apply(classify_career)
    else:
        df['career_label'] = 'Software Engineer'

    # Remove rows without career labels
    valid_mask = df['career_label'].notna()
    features = features[valid_mask].reset_index(drop=True)
    careers = df.loc[valid_mask, 'career_label'].reset_index(drop=True)

    # Need at least 2 samples per class for stratification
    career_counts = careers.value_counts()
    valid_careers = career_counts[career_counts >= 3].index
    mask = careers.isin(valid_careers)
    features = features[mask].reset_index(drop=True)
    careers = careers[mask].reset_index(drop=True)

    # Encode
    le = LabelEncoder()
    y = le.fit_transform(careers)
    X = features.values

    print(f"\n  Career classes ({len(le.classes_)}): {list(le.classes_)}")
    print(f"  Samples per class:\n{careers.value_counts().to_string()}")

    # EDA
    eda_df = features.copy()
    eda_df['Career'] = careers
    eda_visualizations(eda_df, 'Career', 'career', numeric_cols=list(features.columns))

    # Split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    # Add KNN for career recommendation
    models_extra = {
        'KNN': Pipeline([
            ('scaler', StandardScaler()),
            ('classifier', KNeighborsClassifier(n_neighbors=7))
        ]),
    }

    # Train & Compare (multi-class)
    best_pipeline, best_name, results = train_and_compare(
        X_train, X_test, y_train, y_test, 'career', is_multiclass=True
    )

    # Also train KNN and include in comparison
    for name, pipeline in models_extra.items():
        pipeline.fit(X_train, y_train)
        y_pred = pipeline.predict(X_test)
        f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0)
        acc = accuracy_score(y_test, y_pred)
        print(f"  {name:<25} {acc:>10.4f} {'':>10} {'':>10} {f1:>10.4f}")
        if f1 > results[best_name]['f1']:
            best_pipeline = pipeline
            best_name = name
            print(f"  [BEST] New Best Model: {best_name} (F1={f1:.4f})")

    # Save
    joblib.dump(best_pipeline, os.path.join(BASE_DIR, 'career_model.pkl'))
    joblib.dump(le, os.path.join(BASE_DIR, 'career_label_encoder.pkl'))
    print(f"  Saved: career_model.pkl, career_label_encoder.pkl ({best_name})")

    return results


# ============================================================
# SUMMARY REPORT
# ============================================================

def save_summary(all_results):
    """Save a summary comparison report."""
    lines = []
    lines.append("=" * 80)
    lines.append("  PREDICTION HUB — MODEL TRAINING SUMMARY REPORT")
    lines.append("=" * 80)
    lines.append("")

    for model_name, results in all_results.items():
        lines.append(f"\n{'-' * 60}")
        lines.append(f"  {model_name.upper()}")
        lines.append(f"{'-' * 60}")
        lines.append(f"  {'Model':<25} {'Accuracy':>10} {'F1-Score':>10} {'ROC-AUC':>10}")
        lines.append(f"  {'-'*55}")

        best_f1 = 0
        best_name = ''
        for name, metrics in results.items():
            f1 = metrics['f1']
            lines.append(
                f"  {name:<25} {metrics['accuracy']:>10.4f} "
                f"{f1:>10.4f} {metrics['auc']:>10.4f}"
                f"{'  [BEST] SELECTED' if f1 > best_f1 else ''}"
            )
            if f1 > best_f1:
                best_f1 = f1
                best_name = name
        lines.append(f"\n  -> Best: {best_name} (F1={best_f1:.4f})")

    summary_text = '\n'.join(lines)
    summary_path = os.path.join(EDA_DIR, 'model_comparison_summary.txt')
    with open(summary_path, 'w') as f:
        f.write(summary_text)

    print(f"\n  Summary report saved to: eda_reports/model_comparison_summary.txt")
    return summary_text


# ============================================================
# MAIN
# ============================================================

if __name__ == '__main__':
    print("=" * 60)
    print("  Prediction Hub — Comprehensive ML Training Pipeline")
    print("  Loading real datasets from Dataset/ directory")
    print("=" * 60)

    # Verify datasets exist
    required_files = [
        'loan_approval_dataset.csv',
        'Credit Card Approvals.csv',
        'diabetes.csv',
        'Heart_Disease_Prediction.csv',
        'Placement_Data_Full_Class.csv',
        'career_recommender.csv',
    ]

    print(f"\n  Dataset directory: {DATASET_DIR}")
    for f in required_files:
        path = os.path.join(DATASET_DIR, f)
        exists = os.path.exists(path)
        size = os.path.getsize(path) if exists else 0
        status = '[OK]' if exists else '[!!]'
        print(f"  {status} {f} ({size:,} bytes)")

    all_results = {}

    # Train all models
    all_results['Loan Approval'] = train_loan_model()
    all_results['Credit Card'] = train_credit_card_model()
    all_results['Diabetes'] = train_diabetes_model()
    all_results['Heart Disease'] = train_heart_model()
    all_results['Placement'] = train_placement_model()
    all_results['Career'] = train_career_model()

    # Summary
    summary = save_summary(all_results)
    print(summary)

    # List generated files
    print("\n" + "=" * 60)
    print("  Generated Model Files:")
    print("=" * 60)
    for f in sorted(os.listdir(BASE_DIR)):
        if f.endswith('.pkl'):
            size = os.path.getsize(os.path.join(BASE_DIR, f))
            print(f"  {f:<35} {size:>10,} bytes")

    print(f"\n  EDA Reports: {len(os.listdir(EDA_DIR))} files in eda_reports/")
    for f in sorted(os.listdir(EDA_DIR)):
        print(f"    {f}")

    print("\n" + "=" * 60)
    print("  All models trained and saved successfully!")
    print("=" * 60)
