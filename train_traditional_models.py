import numpy as np
import time
import pickle
from sklearn.svm import LinearSVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.preprocessing import label_binarize

def load_data():
    print("Loading extracted features...")
    X_train = np.load('features_train.npy')
    y_train = np.load('labels_train.npy')
    X_valid = np.load('features_valid.npy')
    y_valid = np.load('labels_valid.npy')
    return X_train, y_train, X_valid, y_valid

def evaluate_model(model_name, y_true, y_pred, y_prob=None):
    acc = accuracy_score(y_true, y_pred)
    prec = precision_score(y_true, y_pred, average='weighted', zero_division=0)
    rec = recall_score(y_true, y_pred, average='weighted', zero_division=0)
    f1 = f1_score(y_true, y_pred, average='weighted', zero_division=0)
    
    auc = None
    if y_prob is not None:
        # Binarize labels for multi-class AUC
        classes = np.unique(y_true)
        y_true_bin = label_binarize(y_true, classes=classes)
        # Handle case where some classes might be missing in predictions/probs
        if y_prob.shape[1] == len(classes):
            auc = roc_auc_score(y_true_bin, y_prob, average='weighted', multi_class='ovr')
            
    print(f"--- {model_name} Results ---")
    print(f"Accuracy:  {acc:.4f}")
    print(f"Precision: {prec:.4f}")
    print(f"Recall:    {rec:.4f}")
    print(f"F1 Score:  {f1:.4f}")
    if auc is not None:
        print(f"AUC-ROC:   {auc:.4f}")
    print("-------------------------")
    
    return {
        'model': model_name,
        'accuracy': acc,
        'precision': prec,
        'recall': rec,
        'f1': f1,
        'auc': auc
    }

def train_and_evaluate():
    X_train, y_train, X_valid, y_valid = load_data()
    print(f"Training data shape: {X_train.shape}")
    print(f"Validation data shape: {X_valid.shape}")
    
    models = {
        'Linear SVM': LinearSVC(max_iter=1000, dual=False), # Fast SVM
        'KNN': KNeighborsClassifier(n_neighbors=5, n_jobs=-1),
        'Decision Tree': DecisionTreeClassifier(random_state=42),
        'Random Forest': RandomForestClassifier(n_estimators=100, n_jobs=-1, random_state=42)
    }
    
    results = []
    
    for name, model in models.items():
        print(f"\nTraining {name}...")
        start_time = time.time()
        model.fit(X_train, y_train)
        print(f"Training completed in {time.time() - start_time:.2f} seconds.")
        
        print(f"Evaluating {name}...")
        y_pred = model.predict(X_valid)
        
        y_prob = None
        if hasattr(model, "predict_proba"):
            y_prob = model.predict_proba(X_valid)
        elif hasattr(model, "decision_function"):
            y_prob_raw = model.decision_function(X_valid)
            # Softmax to get probs
            y_prob = np.exp(y_prob_raw) / np.sum(np.exp(y_prob_raw), axis=1, keepdims=True)
            
        res = evaluate_model(name, y_valid, y_pred, y_prob)
        results.append(res)
        
        # Save model
        filename = f"{name.replace(' ', '_').lower()}.pkl"
        with open(filename, 'wb') as f:
            pickle.dump(model, f)
        print(f"Saved {name} to {filename}")
        
    # Save results summary
    with open('traditional_models_results.pkl', 'wb') as f:
        pickle.dump(results, f)

if __name__ == '__main__':
    train_and_evaluate()
