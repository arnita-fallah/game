import logging


class game_log:
    @staticmethod
    def start():
        try:
            logging.basicConfig(
                filename="game.log",
                encoding="utf-8",
                level=logging.INFO,
                format="%(asctime)s %(levelname)s [%(filename)s:%(lineno)d] %(message)s",
            )
            logging.info("Quiz launched")
        except OSError:
            logging.basicConfig(handlers=[logging.NullHandler()], level=logging.INFO)

    @staticmethod
    def get():
        return logging.getLogger(__name__)
