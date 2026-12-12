"""The compared models: B (observed motion), M1 (raw mass), M2 (mass calibration), M3 (four features); rule R descriptive.

Pure functions on rows carrying observed context and forecast features; labels are passed in. No file access.
Fitting objective (that of scikit-learn LogisticRegression, L2): 0.5*||w||^2 + C * sum(log-loss), intercept unpenalised, on
inputs standardised with training means and standard deviations. Solved by Newton's method (scikit-learn is not installed).
"""
import numpy as np

CAP_S, MIN_APPROACH_MPS, RADIUS_M, EPS, C = 10.0, 0.1, 3.0, 1e-6, 1.0
FITTED = ("B", "B2", "M2", "M3")


def time_to_zone(distance_m: float, approach_mps: float) -> float:
    """Capped time to the zone edge used by model B.

    inside the zone (distance <= 3 m): refused; such scenes are not in the population.
    stationary (|approach speed| <= 0.1) or moving away (approach speed < -0.1): the cap, 10 s.
    approaching (> 0.1 m/s): min((distance - 3) / approach speed, 10).
    The signed approach speed is a separate input, so stationary and moving-away vehicles remain distinct.
    """
    if not (np.isfinite(distance_m) and np.isfinite(approach_mps)):
        raise ValueError("non-finite observed context")
    if distance_m <= RADIUS_M:
        raise ValueError("focal vehicle inside the zone at the cutoff: outside the study population")
    if approach_mps <= MIN_APPROACH_MPS:
        return CAP_S
    return float(min((distance_m - RADIUS_M) / approach_mps, CAP_S))


def design(name: str, rows, eps: float = EPS, speed_key: str = "approach_speed_mps") -> np.ndarray:
    def one(r):
        if name in ("B", "B2"):
            d, v = r["focal_distance_m"], r[speed_key]
            t = time_to_zone(d, v)
            return [d, v, t] if name == "B" else [d, v]
        q = min(max(r["f1_entry_mass"], eps), 1.0 - eps)
        z = float(np.log(q / (1.0 - q)))
        return [z] if name == "M2" else [z, r["f2_entropy"], r["f3_variance_m2"], r["f4_max_confidence"]]
    return np.array([one(r) for r in rows], float)


def _sigmoid(z):
    return 0.5 * (1.0 + np.tanh(0.5 * z))


def fit_logistic(x, y, c: float = C, tol: float = 1e-10, max_iter: int = 200) -> dict:
    x, y = np.asarray(x, float), np.asarray(y, float)
    if set(np.unique(y)) != {0.0, 1.0}:
        raise ValueError("both classes are required to fit")
    mean, scale = x.mean(0), x.std(0)
    scale = np.where(scale > 0, scale, 1.0)
    a = np.column_stack([(x - mean) / scale, np.ones(len(x))])
    pen = np.r_[np.ones(x.shape[1]), 0.0]
    loss = lambda w: 0.5 * np.sum(pen * w * w) + c * np.sum(np.logaddexp(0.0, a @ w) - y * (a @ w))
    w = np.zeros(a.shape[1])
    for _ in range(max_iter):
        p = _sigmoid(a @ w)
        grad = pen * w + c * a.T @ (p - y)
        if np.max(np.abs(grad)) < tol * max(1.0, len(y)):
            break
        hess = np.diag(pen) + c * (a * (p * (1 - p))[:, None]).T @ a + 1e-12 * np.eye(len(w))
        step, t = np.linalg.solve(hess, grad), 1.0
        while loss(w - t * step) > loss(w) and t > 1e-8:  # backtracking keeps near-separated problems stable
            t *= 0.5
        w = w - t * step
    else:
        raise ArithmeticError("logistic fit did not converge")
    return {"mean": mean.tolist(), "scale": scale.tolist(), "coef": w[:-1].tolist(), "intercept": float(w[-1])}


def predict_logistic(model: dict, x) -> np.ndarray:
    z = (np.asarray(x, float) - model["mean"]) / model["scale"]
    return _sigmoid(z @ np.array(model["coef"]) + model["intercept"])


def fit_all(rows, y, eps: float = EPS) -> dict:
    models = {name: fit_logistic(design(name, rows, eps), y) for name in FITTED}
    return {"eps": eps, "prevalence": float(np.mean(y)), "n": len(rows), "models": models}


def predict_all(bundle: dict, rows) -> dict:
    out = {name: predict_logistic(m, design(name, rows, bundle["eps"])) for name, m in bundle["models"].items()}
    out["M1"] = np.array([r["f1_entry_mass"] for r in rows], float)
    out["prevalence"] = np.full(len(rows), bundle["prevalence"])
    out["R"] = np.array([float(r["t_zone_s"] is not None and r["t_zone_s"] <= 3.0) for r in rows])  # descriptive only
    return out


def grouped_cv(rows, y, folds, eps: float = EPS) -> dict:
    """Out-of-fold predictions with whole location cells held out. A training part lacking a class stops the run."""
    y, folds = np.asarray(y, float), np.asarray(folds)
    out = {}
    for k in sorted(set(folds.tolist())):
        tr, te = np.where(folds != k)[0], np.where(folds == k)[0]
        bundle = fit_all([rows[i] for i in tr], y[tr], eps)
        for name, p in predict_all(bundle, [rows[i] for i in te]).items():
            out.setdefault(name, np.full(len(y), np.nan))[te] = p
    return out
