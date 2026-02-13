import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score, GridSearchCV
from sklearn.ensemble import (
    RandomForestClassifier, 
    GradientBoostingClassifier,
    AdaBoostClassifier,
    VotingClassifier
)
from sklearn.tree import DecisionTreeClassifier
from sklearn.svm import SVC
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, 
    classification_report, 
    confusion_matrix,
    roc_auc_score,
    precision_recall_fscore_support
)
import joblib
import os
from feature_extractor import get_feature_vector
import warnings
warnings.filterwarnings('ignore')

# Paths (adjust based on your structure)
# Base directory of this script (ml folder)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PHISHING_CSV = os.path.join(BASE_DIR, 'phishing_urls.csv')
LEGIT_CSV = os.path.join(BASE_DIR, 'legitimate_urls.csv')

MODEL_PATH = os.path.join(BASE_DIR, 'phishing_model.pkl')
SCALER_PATH = os.path.join(BASE_DIR, 'scaler.pkl')


def load_data():
    """
    Loads data from CSVs, labels them, and combines.
    """
    if not os.path.exists(PHISHING_CSV) or not os.path.exists(LEGIT_CSV):
        print(f"ERROR: Data files not found!")
        print(f"Looking for: {PHISHING_CSV} and {LEGIT_CSV}")
        return None
    
    print("Loading datasets...")
    
    try:
        # Try reading with different encodings
        try:
            phish_df = pd.read_csv(PHISHING_CSV, encoding='utf-8')
        except:
            phish_df = pd.read_csv(PHISHING_CSV, encoding='latin-1')
        
        try:
            legit_df = pd.read_csv(LEGIT_CSV, encoding='utf-8')
        except:
            legit_df = pd.read_csv(LEGIT_CSV, encoding='latin-1')
        
        print(f"Loaded {len(phish_df)} phishing URLs")
        print(f"Loaded {len(legit_df)} legitimate URLs")
        
    except Exception as e:
        print(f"Error reading CSVs: {e}")
        return None
    
    # Get URL column (usually first column or named 'url', 'URL', 'Domain', etc.)
    phish_url_col = phish_df.columns[0]
    legit_url_col = legit_df.columns[0]
    
    # Rename to standard 'url'
    phish_df = phish_df.rename(columns={phish_url_col: 'url'})
    legit_df = legit_df.rename(columns={legit_url_col: 'url'})
    
    # Keep only url column
    phish_df = phish_df[['url']].copy()
    legit_df = legit_df[['url']].copy()
    
    # Remove duplicates and NaN
    phish_df = phish_df.drop_duplicates().dropna()
    legit_df = legit_df.drop_duplicates().dropna()
    
    print(f"After cleaning - Phishing: {len(phish_df)}, Legitimate: {len(legit_df)}")
    
    # Add labels
    phish_df['label'] = 1  # Phishing
    legit_df['label'] = 0  # Legitimate
    
    # Combine
    data = pd.concat([phish_df, legit_df], ignore_index=True)
    
    # Shuffle
    data = data.sample(frac=1, random_state=42).reset_index(drop=True)
    
    print(f"Total dataset size: {len(data)}")
    print(f"Class distribution:\n{data['label'].value_counts()}")
    
    return data

def extract_features_for_data(data, max_samples=None):
    """
    Applies feature extraction to the dataset with progress tracking.
    """
    print("\n" + "="*80)
    print("EXTRACTING FEATURES FROM URLS")
    print("="*80)
    
    if max_samples:
        data = data.head(max_samples)
        print(f"Using {max_samples} samples for faster training")
    
    features = []
    labels = []
    failed_urls = []
    
    total = len(data)
    
    for index, row in data.iterrows():
        if index % 1000 == 0:
            print(f"Progress: {index}/{total} ({100*index/total:.1f}%)")
        
        try:
            url = str(row['url']).strip()
            if not url:
                continue
                
            vec = get_feature_vector(url)
            features.append(vec)
            labels.append(row['label'])
            
        except Exception as e:
            failed_urls.append(url)
            if len(failed_urls) <= 5:  # Show first few errors
                print(f"  Error extracting features from: {url[:50]}... - {e}")
    
    print(f"\nFeature extraction complete!")
    print(f"Successful: {len(features)}")
    print(f"Failed: {len(failed_urls)}")
    
    return np.array(features), np.array(labels)

def train_and_evaluate(use_scaling=True, use_grid_search=False):
    """
    Main training pipeline with multiple models and evaluation
    """
    print("\n" + "="*80)
    print("PHISHING DETECTION MODEL TRAINING")
    print("="*80)
    
    # Load data
    data = load_data()
    if data is None:
        return
    
    # For faster testing, you can limit samples (remove this for full training)
    # data = data.sample(n=10000, random_state=42)  # Uncomment for quick testing
    
    # Extract features
    X, y = extract_features_for_data(data)
    
    if len(X) == 0:
        print("ERROR: No features extracted!")
        return
    
    print(f"\nFeature matrix shape: {X.shape}")
    print(f"Number of features: {X.shape[1]}")
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )
    
    print(f"Training set: {len(X_train)} samples")
    print(f"Test set: {len(X_test)} samples")
    
    # Optional: Feature scaling
    scaler = None
    if use_scaling:
        print("\nApplying feature scaling...")
        scaler = StandardScaler()
        X_train = scaler.fit_transform(X_train)
        X_test = scaler.transform(X_test)
        joblib.dump(scaler, SCALER_PATH)
        print(f"Scaler saved to {SCALER_PATH}")
    
    # Define models
    models = {
        "Random Forest": RandomForestClassifier(
            n_estimators=200,
            max_depth=20,
            min_samples_split=5,
            min_samples_leaf=2,
            random_state=42,
            n_jobs=-1
        ),
        "Gradient Boosting": GradientBoostingClassifier(
            n_estimators=150,
            learning_rate=0.1,
            max_depth=7,
            random_state=42
        ),
        "AdaBoost": AdaBoostClassifier(
            n_estimators=100,
            learning_rate=1.0,
            random_state=42
        )
    }
    
    # If grid search enabled (WARNING: This is slow!)
    if use_grid_search:
        print("\nPerforming Grid Search (this will take a while)...")
        param_grid = {
            'n_estimators': [100, 200],
            'max_depth': [10, 20],
            'min_samples_split': [2, 5]
        }
        
        grid = GridSearchCV(
            RandomForestClassifier(random_state=42),
            param_grid,
            cv=3,
            scoring='accuracy',
            n_jobs=-1,
            verbose=1
        )
        
        grid.fit(X_train, y_train)
        print(f"Best parameters: {grid.best_params_}")
        models["Random Forest (Tuned)"] = grid.best_estimator_
    
    # Train and evaluate each model
    best_model = None
    best_acc = 0
    best_name = ""
    results = {}
    
    print("\n" + "="*80)
    print("TRAINING AND EVALUATING MODELS")
    print("="*80)
    
    for name, model in models.items():
        print(f"\n{'='*80}")
        print(f"Training: {name}")
        print('='*80)
        
        # Train
        model.fit(X_train, y_train)
        
        # Predict
        y_pred_train = model.predict(X_train)
        y_pred_test = model.predict(X_test)
        
        # Metrics
        train_acc = accuracy_score(y_train, y_pred_train)
        test_acc = accuracy_score(y_test, y_pred_test)
        
        # Cross-validation
        cv_scores = cross_val_score(model, X_train, y_train, cv=5, scoring='accuracy')
        
        print(f"\n📊 RESULTS FOR {name}:")
        print(f"  Training Accuracy:   {train_acc:.4f}")
        print(f"  Test Accuracy:       {test_acc:.4f}")
        print(f"  CV Accuracy:         {cv_scores.mean():.4f} (+/- {cv_scores.std():.4f})")
        
        # Detailed metrics
        precision, recall, f1, _ = precision_recall_fscore_support(
            y_test, y_pred_test, average='binary'
        )
        
        print(f"\n  Precision:           {precision:.4f}")
        print(f"  Recall:              {recall:.4f}")
        print(f"  F1-Score:            {f1:.4f}")
        
        # ROC AUC if probability predictions available
        if hasattr(model, 'predict_proba'):
            y_proba = model.predict_proba(X_test)[:, 1]
            auc = roc_auc_score(y_test, y_proba)
            print(f"  ROC AUC:             {auc:.4f}")
        
        # Confusion Matrix
        cm = confusion_matrix(y_test, y_pred_test)
        print(f"\n  Confusion Matrix:")
        print(f"    [[TN={cm[0,0]:5d}  FP={cm[0,1]:5d}]]")
        print(f"    [[FN={cm[1,0]:5d}  TP={cm[1,1]:5d}]]")
        
        # Classification Report
        print(f"\n  Classification Report:")
        print(classification_report(y_test, y_pred_test, target_names=['Legitimate', 'Phishing']))
        
        # Store results
        results[name] = {
            'test_accuracy': test_acc,
            'cv_accuracy': cv_scores.mean(),
            'f1': f1,
            'precision': precision,
            'recall': recall
        }
        
        # Track best model
        if test_acc > best_acc:
            best_acc = test_acc
            best_model = model
            best_name = name
    
    # Summary
    print("\n" + "="*80)
    print("SUMMARY - MODEL COMPARISON")
    print("="*80)
    
    for name, metrics in results.items():
        print(f"\n{name}:")
        for metric, value in metrics.items():
            print(f"  {metric:20s}: {value:.4f}")
    
    print("\n" + "="*80)
    print(f"🏆 BEST MODEL: {best_name}")
    print(f"   Test Accuracy: {best_acc:.4f}")
    print("="*80)
    
    # Save best model
    joblib.dump(best_model, MODEL_PATH)
    print(f"\n✅ Model saved to: {MODEL_PATH}")
    
    # Feature importance (if available)
    if hasattr(best_model, 'feature_importances_'):
        print("\n" + "="*80)
        print("TOP 10 MOST IMPORTANT FEATURES")
        print("="*80)
        
        feature_names = [
            "url_length", "hostname_length", "path_length", "query_length", "tld_length",
            "num_dots", "num_hyphens", "num_underscores", "num_slashes",
            "num_at", "num_qmark", "num_ampersand", "num_percent", "num_equals", "num_digits",
            "has_ip", "is_https", "has_port",
            "subdomain_count", "suspicious_tld", "known_safe_domain",
            "suspicious_keywords", "has_double_slash", "has_repeated_chars", "mixed_case_domain",
            "url_entropy", "hostname_entropy", "path_entropy",
            "digit_ratio", "special_char_ratio", "digit_letter_ratio",
            "num_query_params", "longest_query_value",
            "path_depth", "longest_path_segment",
            "has_misleading_char", "excessive_subdomains", "is_shortened"
        ]
        
        importances = best_model.feature_importances_
        indices = np.argsort(importances)[::-1][:10]
        
        for i, idx in enumerate(indices, 1):
            print(f"{i:2d}. {feature_names[idx]:25s} : {importances[idx]:.4f}")
    
    print("\n✅ Training complete!")
    return best_model

if __name__ == "__main__":
    # Run training
    # Set use_grid_search=True for hyperparameter tuning (slower but better results)
    train_and_evaluate(use_scaling=True, use_grid_search=False)