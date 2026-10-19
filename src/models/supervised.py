"""
Supervised classification models for SOC alert triage (CICIDS2017).
Wraps Random Forest and XGBoost training/tuning used in 03_supervised_models.ipynb.
"""
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import GridSearchCV
from xgboost import XGBClassifier


def train_random_forest(X_train, y_train, n_estimators=200, random_state=42, **kwargs):
    """Train a Random Forest with balanced class weights (handles imbalance directly)."""
    model = RandomForestClassifier(
        n_estimators=n_estimators,
        class_weight='balanced',
        n_jobs=-1,
        random_state=random_state,
        **kwargs
    )
    model.fit(X_train, y_train)
    return model


def train_xgboost(
    X_train,
    y_train,
    n_estimators=300,
    max_depth=6,
    learning_rate=0.1,
    random_state=42,
    **kwargs
):
    """Train XGBoost with scale_pos_weight derived from the training label ratio."""
    scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
    model = XGBClassifier(
        n_estimators=n_estimators,
        max_depth=max_depth,
        learning_rate=learning_rate,
        scale_pos_weight=scale_pos_weight,
        eval_metric='logloss',
        n_jobs=-1,
        random_state=random_state,
        **kwargs
    )
    model.fit(X_train, y_train)
    return model


def tune_xgboost(X_train, y_train, param_grid=None, cv=3, scoring='f1', random_state=42):
    """Light grid search over XGBoost hyperparameters, per the brief's 'tuning leger' scope."""
    if param_grid is None:
        param_grid = {
            'max_depth': [4, 6, 8],
            'n_estimators': [200, 300],
            'learning_rate': [0.05, 0.1],
        }
    scale_pos_weight = (y_train == 0).sum() / (y_train == 1).sum()
    grid = GridSearchCV(
        XGBClassifier(scale_pos_weight=scale_pos_weight, eval_metric='logloss',
                      n_jobs=-1, random_state=random_state),
        param_grid, scoring=scoring, cv=cv, n_jobs=-1, verbose=1
    )
    grid.fit(X_train, y_train)
    return grid
