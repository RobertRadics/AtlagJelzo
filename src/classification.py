from __future__ import annotations
from typing import Any, Dict
import numpy as np
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score, precision_score, recall_score, roc_auc_score
from .preprocessing import PreparedData

def _metrics(y_true, y_pred, y_proba) -> Dict[str, float]:
    out = {'accuracy': float(accuracy_score(y_true, y_pred)), 'precision': float(precision_score(y_true, y_pred, zero_division=0)), 'recall': float(recall_score(y_true, y_pred, zero_division=0)), 'f1': float(f1_score(y_true, y_pred, zero_division=0))}
    if y_proba is not None and len(np.unique(y_true)) > 1:
        out['roc_auc'] = float(roc_auc_score(y_true, y_proba))
    else:
        out['roc_auc'] = float('nan')
    return out

def _make_models() -> Dict[str, Any]:
    return {'LogisticRegression': LogisticRegression(max_iter=2000, random_state=42, class_weight='balanced'), 'RandomForest': RandomForestClassifier(n_estimators=250, random_state=42, max_depth=8, min_samples_leaf=3, class_weight='balanced_subsample', n_jobs=-1), 'GradientBoosting': GradientBoostingClassifier(n_estimators=250, learning_rate=0.06, max_depth=3, random_state=42)}

def train_and_evaluate(data: PreparedData) -> Dict[str, Dict[str, Any]]:
    results: Dict[str, Dict[str, Any]] = {}
    best_name = None
    best_f1 = -np.inf
    X_train_t = data.preprocessor.transform(data.X_train)
    X_test_t = data.preprocessor.transform(data.X_test)
    for name, model in _make_models().items():
        model.fit(X_train_t, data.y_train)
        pred = model.predict(X_test_t)
        proba = None
        if hasattr(model, 'predict_proba'):
            proba = model.predict_proba(X_test_t)[:, 1]
        metrics = _metrics(data.y_test, pred, proba)
        feature_importance = None
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(data.feature_names, model.feature_importances_.tolist()))
        elif hasattr(model, 'coef_'):
            coefs = np.asarray(model.coef_).ravel()
            feature_importance = dict(zip(data.feature_names, coefs.tolist()))
        results[name] = {'metrics': metrics, 'predictions': pred, 'probabilities': proba, 'model': model, 'feature_importance': feature_importance}
        if metrics['f1'] > best_f1:
            best_f1 = metrics['f1']
            best_name = name
    results['_best'] = {'name': best_name, 'f1': best_f1}
    return results
