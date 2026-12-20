import logging

def setup_logger():
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s")

    # Убираем спам от apscheduler
    logging.getLogger("apscheduler").setLevel(logging.WARNING)
