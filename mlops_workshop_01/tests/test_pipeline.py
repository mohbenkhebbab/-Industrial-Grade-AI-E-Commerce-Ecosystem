"""
tests/test_pipeline.py
Unit tests for the MLOps Iris pipeline (main.py).
"""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import main as pipeline  # noqa: E402


@pytest.fixture(scope="module")
def preprocessed_data():
    """Run preprocess once and share across tests."""
    return pipeline.preprocess()


@pytest.fixture(scope="module")
def trained_model(preprocessed_data):
    """Train a model once and share across tests."""
    X_train, _, y_train, _, _, _, _ = preprocessed_data
    return pipeline.train(X_train, y_train, log_mlflow=False)


@pytest.fixture(scope="module")
def saved_model(preprocessed_data, trained_model, tmp_path_factory):
    """Save model and scaler to a temp dir and patch module-level paths."""
    import joblib

    tmpdir = str(tmp_path_factory.mktemp("models"))
    model_path = os.path.join(tmpdir, "iris_model.pkl")
    scaler_path = os.path.join(tmpdir, "scaler.pkl")

    _, _, _, _, scaler, _, _ = preprocessed_data
    joblib.dump(trained_model, model_path)
    joblib.dump(scaler, scaler_path)

    original_model = pipeline.MODEL_PATH
    original_scaler = pipeline.SCALER_PATH
    pipeline.MODEL_PATH = model_path
    pipeline.SCALER_PATH = scaler_path

    yield model_path, scaler_path

    pipeline.MODEL_PATH = original_model
    pipeline.SCALER_PATH = original_scaler


class TestPreprocess:
    def test_returns_correct_number_of_outputs(self, preprocessed_data):
        assert len(preprocessed_data) == 7, "preprocess() must return 7 items"

    def test_train_test_shapes(self, preprocessed_data):
        X_train, X_test, y_train, y_test, _, _, _ = preprocessed_data
        assert X_train.shape[1] == 4, "Iris has 4 features"
        assert X_test.shape[1] == 4
        assert len(X_train) == len(y_train)
        assert len(X_test) == len(y_test)

    def test_split_ratio(self, preprocessed_data):
        X_train, X_test, _, _, _, _, _ = preprocessed_data
        total = len(X_train) + len(X_test)
        assert total == 150, f"Iris has 150 samples, got {total}"
        assert len(X_test) == 30, f"20% of 150 = 30, got {len(X_test)}"

    def test_features_are_scaled(self, preprocessed_data):
        """After StandardScaler, train features should have ~mean=0 and ~std=1."""
        X_train, _, _, _, _, _, _ = preprocessed_data
        means = X_train.mean(axis=0)
        stds = X_train.std(axis=0)
        np.testing.assert_allclose(
            means,
            np.zeros(4),
            atol=1e-6,
            err_msg="Features should have mean near 0 after scaling",
        )
        np.testing.assert_allclose(
            stds,
            np.ones(4),
            atol=1e-6,
            err_msg="Features should have std near 1 after scaling",
        )

    def test_no_nan_values(self, preprocessed_data):
        X_train, X_test, y_train, y_test, _, _, _ = preprocessed_data
        assert not np.isnan(X_train).any(), "NaN in X_train"
        assert not np.isnan(X_test).any(), "NaN in X_test"

    def test_labels_are_valid(self, preprocessed_data):
        _, _, y_train, y_test, _, _, _ = preprocessed_data
        valid_classes = {0, 1, 2}
        assert set(y_train).issubset(valid_classes)
        assert set(y_test).issubset(valid_classes)

    def test_stratified_split(self, preprocessed_data):
        """Each class should appear in both train and test sets."""
        _, _, y_train, y_test, _, _, _ = preprocessed_data
        for cls in [0, 1, 2]:
            assert cls in y_train, f"Class {cls} missing from train"
            assert cls in y_test, f"Class {cls} missing from test"

    def test_feature_names_returned(self, preprocessed_data):
        _, _, _, _, _, feature_names, _ = preprocessed_data
        assert len(feature_names) == 4
        assert all(isinstance(name, str) for name in feature_names)

    def test_target_names_returned(self, preprocessed_data):
        _, _, _, _, _, _, target_names = preprocessed_data
        assert set(target_names) == {"setosa", "versicolor", "virginica"}


class TestTrain:
    def test_returns_fitted_model(self, trained_model):
        from sklearn.ensemble import RandomForestClassifier

        assert isinstance(trained_model, RandomForestClassifier)

    def test_model_has_classes(self, trained_model):
        assert hasattr(trained_model, "classes_"), "Model should expose classes_ after fit"
        assert list(trained_model.classes_) == [0, 1, 2]

    def test_model_can_predict(self, preprocessed_data, trained_model):
        _, X_test, _, _, _, _, _ = preprocessed_data
        preds = trained_model.predict(X_test)
        assert len(preds) == len(X_test)
        assert all(pred in [0, 1, 2] for pred in preds)

    def test_model_can_predict_proba(self, preprocessed_data, trained_model):
        _, X_test, _, _, _, _, _ = preprocessed_data
        probas = trained_model.predict_proba(X_test)
        assert probas.shape == (len(X_test), 3)
        np.testing.assert_allclose(probas.sum(axis=1), np.ones(len(X_test)), atol=1e-6)

    def test_n_estimators(self, trained_model):
        assert trained_model.n_estimators == pipeline.N_ESTIMATORS

    def test_max_depth(self, trained_model):
        assert trained_model.max_depth == pipeline.MAX_DEPTH


class TestEvaluate:
    def test_returns_accuracy_and_report(self, preprocessed_data, trained_model):
        _, X_test, _, y_test, _, _, target_names = preprocessed_data
        result = pipeline.evaluate(
            trained_model,
            X_test,
            y_test,
            target_names,
            log_mlflow=False,
        )
        assert len(result) == 2, "evaluate() must return (accuracy, report)"

    def test_accuracy_is_float_in_range(self, preprocessed_data, trained_model):
        _, X_test, _, y_test, _, _, target_names = preprocessed_data
        accuracy, _ = pipeline.evaluate(
            trained_model,
            X_test,
            y_test,
            target_names,
            log_mlflow=False,
        )
        assert isinstance(accuracy, float)
        assert 0.0 <= accuracy <= 1.0

    def test_accuracy_above_threshold(self, preprocessed_data, trained_model):
        """Iris is an easy dataset, so accuracy should stay above 90%."""
        _, X_test, _, y_test, _, _, target_names = preprocessed_data
        accuracy, _ = pipeline.evaluate(
            trained_model,
            X_test,
            y_test,
            target_names,
            log_mlflow=False,
        )
        assert accuracy > 0.90, f"Expected accuracy > 0.90, got {accuracy:.4f}"

    def test_report_is_string(self, preprocessed_data, trained_model):
        _, X_test, _, y_test, _, _, target_names = preprocessed_data
        _, report = pipeline.evaluate(
            trained_model,
            X_test,
            y_test,
            target_names,
            log_mlflow=False,
        )
        assert isinstance(report, str)
        assert "precision" in report

    def test_report_contains_all_classes(self, preprocessed_data, trained_model):
        _, X_test, _, y_test, _, _, target_names = preprocessed_data
        _, report = pipeline.evaluate(
            trained_model,
            X_test,
            y_test,
            target_names,
            log_mlflow=False,
        )
        for label in ["setosa", "versicolor", "virginica"]:
            assert label in report, f"{label!r} missing from classification report"


class TestPredict:
    SETOSA = [5.1, 3.5, 1.4, 0.2]
    VERSICOLOR = [6.0, 2.9, 4.5, 1.5]
    VIRGINICA = [6.7, 3.1, 5.6, 2.4]

    def test_returns_dict_with_required_keys(self, saved_model):
        result = pipeline.predict(self.SETOSA)
        assert isinstance(result, dict)
        assert "species" in result
        assert "confidence" in result
        assert "probabilities" in result

    def test_species_is_valid_class(self, saved_model):
        for features in [self.SETOSA, self.VERSICOLOR, self.VIRGINICA]:
            result = pipeline.predict(features)
            assert result["species"] in pipeline.CLASSES

    def test_confidence_in_range(self, saved_model):
        result = pipeline.predict(self.SETOSA)
        assert 0.0 <= result["confidence"] <= 1.0

    def test_probabilities_sum_to_one(self, saved_model):
        result = pipeline.predict(self.SETOSA)
        total = sum(result["probabilities"].values())
        assert abs(total - 1.0) < 1e-6, f"Probabilities should sum to 1, got {total}"

    def test_probabilities_keys_are_class_names(self, saved_model):
        result = pipeline.predict(self.SETOSA)
        assert set(result["probabilities"].keys()) == set(pipeline.CLASSES)

    def test_known_setosa_prediction(self, saved_model):
        result = pipeline.predict(self.SETOSA)
        assert result["species"] == "setosa", f"Expected 'setosa', got {result['species']!r}"

    def test_known_virginica_prediction(self, saved_model):
        result = pipeline.predict(self.VIRGINICA)
        assert result["species"] == "virginica", (
            f"Expected 'virginica', got {result['species']!r}"
        )

    def test_predict_with_list_input(self, saved_model):
        result = pipeline.predict([5.1, 3.5, 1.4, 0.2])
        assert result["species"] in pipeline.CLASSES

    def test_predict_with_numpy_input(self, saved_model):
        result = pipeline.predict(np.array([5.1, 3.5, 1.4, 0.2]))
        assert result["species"] in pipeline.CLASSES

    def test_missing_model_raises_error(self, tmp_path):
        original = pipeline.MODEL_PATH
        pipeline.MODEL_PATH = str(tmp_path / "nonexistent.pkl")
        with pytest.raises(FileNotFoundError):
            pipeline.predict(self.SETOSA)
        pipeline.MODEL_PATH = original

    def test_wrong_feature_count_raises(self, saved_model):
        with pytest.raises(Exception):
            pipeline.predict([5.1, 3.5])


class TestIntegration:
    def test_full_pipeline_accuracy(self):
        """End-to-end accuracy should remain above 90%."""
        X_tr, X_te, y_tr, y_te, _, _, target_names = pipeline.preprocess()
        model = pipeline.train(X_tr, y_tr, log_mlflow=False)
        accuracy, _ = pipeline.evaluate(
            model,
            X_te,
            y_te,
            target_names,
            log_mlflow=False,
        )
        assert accuracy > 0.90, f"Pipeline accuracy {accuracy:.4f} below threshold"

    def test_pipeline_is_deterministic(self):
        """Running the pipeline twice with the same seed should match."""

        def run_once():
            X_tr, X_te, y_tr, y_te, _, _, target_names = pipeline.preprocess()
            model = pipeline.train(X_tr, y_tr, log_mlflow=False)
            accuracy, _ = pipeline.evaluate(
                model,
                X_te,
                y_te,
                target_names,
                log_mlflow=False,
            )
            return accuracy

        assert run_once() == run_once(), "Pipeline should be deterministic"

    def test_train_split_no_data_leakage(self):
        """Scaler must be fit on train data, not independently on test data."""
        from sklearn.preprocessing import StandardScaler

        _, X_te, _, _, scaler, _, _ = pipeline.preprocess()
        test_scaler = StandardScaler().fit(X_te)
        assert not np.allclose(scaler.mean_, test_scaler.mean_, atol=0.01), (
            "Scaler appears to have been fit on the same data as test set"
        )
