from src.boardgamecalculator.scoring import score_round


def test_wrong_prediction_gets_actual():
    assert score_round([4, 5, 2, 0], [5, 4, 2, 1]) == [5, 4, 22, 1]


def test_correct_prediction_with_others_correct_gets_20_plus_bid():
    assert score_round([5, 4, 2, 0], [5, 4, 2, 1]) == [25, 24, 22, 1]


def test_sole_correct_gets_extra_30():
    assert score_round([5, 3, 2, 0], [5, 4, 3, 1]) == [55, 4, 3, 1]


def test_zero_prediction_is_valid_and_gets_sole_bonus():
    assert score_round([0, 2, 3, 4], [0, 1, 2, 3]) == [50, 1, 2, 3]
