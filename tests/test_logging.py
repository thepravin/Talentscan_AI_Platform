import json
import logging

from app.core.logging import setup_logging


def test_logs_are_json_one_per_line(capsys):
    logger = setup_logging("INFO")
    logger.info("hello logging")

    captured = capsys.readouterr()
    lines = [line for line in captured.out.strip().splitlines() if line.strip()]

    assert len(lines) == 1
    obj = json.loads(lines[0])
    assert obj["level"] == "INFO"
    assert obj["severity"] == "INFO"
    assert obj["logger"] == "app"
    assert obj["message"] == "hello logging"
    assert "timestamp" in obj


def test_log_level_filters_messages(capsys):
    logger = setup_logging("WARNING")
    logger.debug("should be hidden")
    logger.info("should be hidden")
    logger.warning("should show")
    logger.error("should show")

    captured = capsys.readouterr()
    lines = [line for line in captured.out.strip().splitlines() if line.strip()]
    levels = [json.loads(line)["level"] for line in lines]

    assert levels == ["WARNING", "ERROR"]


def test_debug_shows_when_level_is_debug(capsys):
    logger = setup_logging("DEBUG")
    logger.debug("debug visible")

    captured = capsys.readouterr()
    obj = json.loads(captured.out.strip().splitlines()[0])
    assert obj["level"] == "DEBUG"
    assert obj["message"] == "debug visible"


def test_exception_is_included_as_string(capsys):
    logger = setup_logging("INFO")
    try:
        raise ValueError("bad value")
    except ValueError:
        logger.exception("failed")

    captured = capsys.readouterr()
    obj = json.loads(captured.out.strip().splitlines()[0])
    assert obj["level"] == "ERROR"
    assert "ValueError: bad value" in obj["exc_info"]


def test_sql_logged_once_as_json_when_debugging(capsys):
    setup_logging("DEBUG")
    logging.getLogger("sqlalchemy.engine.Engine").info("SELECT 1")

    captured = capsys.readouterr()
    lines = [line for line in captured.out.strip().splitlines() if line.strip()]

    assert len(lines) == 1
    obj = json.loads(lines[0])
    assert obj["logger"] == "sqlalchemy.engine.Engine"
    assert obj["message"] == "SELECT 1"


def test_sql_hidden_when_not_debugging(capsys):
    setup_logging("INFO")
    logging.getLogger("sqlalchemy.engine.Engine").info("SELECT 1")

    captured = capsys.readouterr()
    assert captured.out.strip() == ""
