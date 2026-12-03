import joblib
import numpy as np
from sklearn.model_selection import GroupShuffleSplit

from checkers import Checkers
from podskazka_hod import evaluate
from train_neural import MODEL, load_data


X, y, groups = load_data()

splitter = GroupShuffleSplit(
    n_splits=1, test_size=0.2, random_state=42
)
_, test_ids = next(splitter.split(X, y, groups))

model = joblib.load(MODEL)
neural_scores = model.predict(X[test_ids])

manual_scores = []
for index in test_ids:
    game = Checkers()
    game.board = (X[index, :64] * 2).astype(int).reshape(8, 8).tolist()
    manual_scores.append(evaluate(game))

neural_winners = np.where(neural_scores >= 0, 1, -1)
manual_winners = np.where(np.array(manual_scores) >= 0, 1, -1)

neural_accuracy = np.mean(neural_winners == y[test_ids])
manual_accuracy = np.mean(manual_winners == y[test_ids])

print(f"Проверочных партий: {len(set(groups[test_ids]))}")
print(f"Позиций: {len(test_ids)}")
print(f"Нейросеть: {neural_accuracy:.1%}")
print(f"Ручная оценка: {manual_accuracy:.1%}")