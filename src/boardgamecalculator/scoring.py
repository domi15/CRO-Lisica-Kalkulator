"""Scoring rules for the four-player board game."""

def score_round(predictions, actuals):
    """
    Return the points awarded to each player for one round.

    Correct prediction: 20 + predicted points.
    Incorrect prediction: actual points.
    Sole correct predictor: an additional 30 points.

    A prediction of zero is valid and receives the same bonuses.
    """
    if len(predictions) != 4 or len(actuals) != 4:
        raise ValueError("Exactly four predictions and four actual scores are required.")

    for value in list(predictions) + list(actuals):
        if not isinstance(value, int) or not 0 <= value <= 8:
            raise ValueError("Every prediction and actual score must be an integer from 0 to 8.")

    correct_count = sum(
        prediction == actual
        for prediction, actual in zip(predictions, actuals)
    )

    scores = []
    for prediction, actual in zip(predictions, actuals):
        if prediction == actual:
            points = 20 + prediction
            if correct_count == 1:
                points += 30
        else:
            points = actual
        scores.append(points)

    return scores
