import csv
import random
from collections import Counter
from pathlib import Path

from checkers import Checkers
from podskazka_hod import suggest_move


GAMES = 200
MAX_STEPS = 300


def play_game(rng):
    game = Checkers()
    positions = []

    for _ in range(MAX_STEPS):
        if game.continue_from is None:
            board = [cell for row in game.board for cell in row]
            positions.append((board, game.current_player))

        legal = game.get_legal_moves()

        if rng.random() < 0.35:
            move = rng.choice(legal)
        else:
            move = suggest_move(game, depth=1)

        game.make_move(*move)
        result = game.get_result()

        if result is not None:
            return result, positions

    return None, []


def main():
    rng = random.Random(42)
    results = Counter()
    output = Path(__file__).with_name("selfplay_positions.csv")

    with output.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow(
            ["game_id"] + [f"cell_{i}" for i in range(64)] + ["player", "result"]
        )

        for game_id in range(GAMES):
            result, positions = play_game(rng)
            results[result] += 1

            if result is not None:
                for board, player in positions:
                    writer.writerow([game_id] + board + [player, result])

                    rotated_board = [-piece for piece in reversed(board)]
                    writer.writerow([game_id] + rotated_board + [-player, -result])

            print(f"Партия {game_id + 1}: результат {result}")

    print("Итоги:", dict(results))
    print("Данные сохранены в:", output)


if __name__ == "__main__":
    main()