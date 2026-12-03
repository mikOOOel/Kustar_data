import csv
from pathlib import Path

import joblib
import numpy as np
from sklearn.metrics import mean_absolute_error
from sklearn.model_selection import GroupShuffleSplit
from sklearn.neural_network import MLPRegressor


FOLDER = Path(__file__).resolve().parent
DATA = FOLDER / "selfplay_positions.csv"
MODEL = FOLDER / "checkers_model.joblib"


def load_data():
    features = []
    results = []
    game_ids = []

    with DATA.open(encoding="utf-8", newline="") as file:
        for row in csv.DictReader(file):
            board = [int(row[f"cell_{i}"]) / 2 for i in range(64)]
            player = int(row["player"])

            features.append(board + [player])
            results.append(int(row["result"]))
            game_ids.append(int(row["game_id"]))

    return np.array(features), np.array(results), np.array(game_ids)


def main():
    X, y, groups = load_data()

    splitter = GroupShuffleSplit(
        n_splits=1, test_size=0.2, random_state=42
    )
    train_ids, test_ids = next(splitter.split(X, y, groups))

    model = MLPRegressor(
        hidden_layer_sizes=(32, 16),
        max_iter=200,
        random_state=42,
    )
    model.fit(X[train_ids], y[train_ids])

    predictions = model.predict(X[test_ids])
    error = mean_absolute_error(y[test_ids], predictions)
    predicted_winners = np.where(predictions >= 0, 1, -1)
    accuracy = np.mean(predicted_winners == y[test_ids])

    print("Партий для обучения:", len(set(groups[train_ids])))
    print("Партий для проверки:", len(set(groups[test_ids])))
    print(f"Средняя ошибка: {error:.3f}")
    print(f"Угадано победителей: {accuracy:.1%}")

    joblib.dump(model, MODEL)
    print("Модель сохранена:", MODEL)


if __name__ == "__main__":
    main()