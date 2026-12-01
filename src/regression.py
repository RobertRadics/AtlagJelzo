from __future__ import annotations
from typing import Any, Dict
import numpy as np
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from .preprocessing import PreparedData

def _metrics(y_true, y_pred) -> Dict[str, float]:
    return {'r2': float(r2_score(y_true, y_pred)), 'mae': float(mean_absolute_error(y_true, y_pred)), 'rmse': float(np.sqrt(mean_squared_error(y_true, y_pred)))}

def _make_models() -> Dict[str, Any]:
    return {'LinearRegression': LinearRegression(), 'Ridge': Ridge(alpha=1.0), 'RandomForest': RandomForestRegressor(n_estimators=200, random_state=42, max_depth=10, n_jobs=-1), 'GradientBoosting': GradientBoostingRegressor(n_estimators=200, learning_rate=0.08, max_depth=3, random_state=42)}

def train_and_evaluate(data: PreparedData) -> Dict[str, Dict[str, Any]]:
    results: Dict[str, Dict[str, Any]] = {}
    best_name = None
    best_r2 = -np.inf
    X_train_t = data.preprocessor.transform(data.X_train)
    X_test_t = data.preprocessor.transform(data.X_test)
    for name, model in _make_models().items():
        model.fit(X_train_t, data.y_train)
        pred = model.predict(X_test_t)
        metrics = _metrics(data.y_test, pred)
        feature_importance = None
        if hasattr(model, 'feature_importances_'):
            feature_importance = dict(zip(data.feature_names, model.feature_importances_.tolist()))
        elif hasattr(model, 'coef_'):
            coefs = np.asarray(model.coef_).ravel()
            feature_importance = dict(zip(data.feature_names, coefs.tolist()))
        results[name] = {'metrics': metrics, 'predictions': pred, 'model': model, 'feature_importance': feature_importance}
        if metrics['r2'] > best_r2:
            best_r2 = metrics['r2']
            best_name = name
    results['_best'] = {'name': best_name, 'r2': best_r2}
    return results
