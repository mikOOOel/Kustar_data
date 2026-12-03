import unittest

from checkers import Checkers
from podskazka_hod import evaluate, suggest_move


def empty_game():
    game = Checkers()
    game.board = [[0] * 8 for _ in range(8)]
    game.current_player = 1
    game.continue_from = None
    game.pending_captures = set()
    game.position_counts = {}
    game.is_draw = False
    return game


class CheckersTests(unittest.TestCase):
    def test_initial_position(self):
        game = Checkers()
        self.assertEqual(sum(cell == 1 for row in game.board for cell in row), 12)
        self.assertEqual(sum(cell == -1 for row in game.board for cell in row), 12)
        self.assertEqual(len(game.get_legal_moves()), 7)
        self.assertEqual(game.current_player, 1)

    def test_simple_move_and_turn(self):
        game = Checkers()
        self.assertTrue(game.make_move(5, 0, 4, 1))
        self.assertEqual(game.board[5][0], 0)
        self.assertEqual(game.board[4][1], 1)
        self.assertEqual(game.current_player, -1)

    def test_invalid_move_does_not_change_position(self):
        game = Checkers()
        before = game.get_state()
        self.assertFalse(game.make_move(5, 0, 3, 2))
        self.assertEqual(game.get_state(), before)

    def test_capture_is_mandatory(self):
        game = empty_game()
        game.board[5][2] = 1
        game.board[4][3] = -1
        game.board[5][6] = 1
        self.assertEqual(game.get_legal_moves(), [(5, 2, 3, 4)])
        self.assertFalse(game.make_move(5, 6, 4, 5))

    def test_man_captures_man_then_king(self):
        game = empty_game()
        game.board[6][1] = 1
        game.board[5][2] = -1
        game.board[3][2] = -2

        self.assertTrue(game.make_move(6, 1, 4, 3))
        self.assertEqual(game.current_player, 1)
        self.assertEqual(game.continue_from, (4, 3))
        self.assertEqual(game.get_legal_moves(), [(4, 3, 2, 1)])
        self.assertIn((5, 2), game.pending_captures)

        self.assertTrue(game.make_move(4, 3, 2, 1))
        self.assertEqual(game.board[2][1], 1)
        self.assertEqual(game.board[5][2], 0)
        self.assertEqual(game.board[3][2], 0)
        self.assertEqual(game.current_player, -1)
        self.assertIsNone(game.continue_from)

    def test_king_moves_along_diagonal(self):
        game = empty_game()
        game.board[5][0] = 2
        game.board[2][3] = 1
        self.assertFalse(game.make_move(5, 0, 1, 4))
        self.assertTrue(game.make_move(5, 0, 3, 2))
        self.assertEqual(game.board[3][2], 2)

    def test_king_can_capture_from_distance(self):
        game = empty_game()
        game.board[5][0] = 2
        game.board[3][2] = -1
        self.assertIn((5, 0, 2, 3), game.get_legal_moves())
        self.assertTrue(game.make_move(5, 0, 2, 3))
        self.assertEqual(game.board[3][2], 0)
        self.assertEqual(game.board[2][3], 2)

    def test_promotion(self):
        game = empty_game()
        game.board[1][2] = 1
        game.board[7][0] = -1
        self.assertTrue(game.make_move(1, 2, 0, 1))
        self.assertEqual(game.board[0][1], 2)

    def test_winner_when_opponent_has_no_moves(self):
        game = empty_game()
        game.board[5][0] = 1
        self.assertTrue(game.make_move(5, 0, 4, 1))
        self.assertEqual(game.get_result(), 1)

    def test_threefold_position_is_draw(self):
        game = Checkers()
        game.record_position()
        game.record_position()
        self.assertEqual(game.get_result(), 0)

    def test_clone_is_independent(self):
        original = Checkers()
        copy = original.clone()
        self.assertTrue(copy.make_move(5, 0, 4, 1))
        self.assertEqual(original.board[5][0], 1)
        self.assertEqual(original.current_player, 1)


class AdvisorTests(unittest.TestCase):
    def test_evaluate_pieces(self):
        game = empty_game()
        game.board[5][0] = 1
        game.board[2][1] = -2
        self.assertEqual(evaluate(game), -194)

    def test_suggests_forced_capture(self):
        game = empty_game()
        game.board[6][1] = 1
        game.board[5][2] = -1
        game.board[3][2] = -2

        self.assertEqual(suggest_move(game), (6, 1, 4, 3))
        game.make_move(6, 1, 4, 3)
        self.assertEqual(suggest_move(game), (4, 3, 2, 1))

    def test_suggestion_does_not_change_game(self):
        game = Checkers()
        before = game.get_state()
        suggest_move(game)
        self.assertEqual(game.get_state(), before)


if __name__ == "__main__":
    unittest.main()