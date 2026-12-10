import logging
from pathlib import Path


logger = logging.getLogger(__name__)


def start():
    logging.basicConfig(
        filename=Path(__file__).with_name("game.log"),
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    logger.info("Quiz launched")


def match_started(name1, name2, rounds):
    logger.info("Match started: %r vs %r (%d rounds)", name1, name2, rounds)


def round_started(round_number, question_text):
    logger.info("Round %d started: %r", round_number, question_text)


def round_finished(match, results):
    for player, result in results.items():
        choice, elapsed = match.answer_of(player)
        logger.info(
            "Round %d | player=%r | choice=%r | status=%s | time=%.2fs | score=+%d | total=%d",
            match.rounds,
            player,
            choice,
            result.status,
            elapsed,
            result.score,
            match.score_of(player),
        )


def match_finished(name1, score1, name2, score2, winner):
    logger.info("Final scores: %r=%d, %r=%d", name1, score1, name2, score2)
    if winner is None:
        logger.info("Match finished: draw")
    else:
        logger.info("Match finished: winner=%r", winner)


def leaderboard_updated():
    logger.info("Leaderboard updated")
