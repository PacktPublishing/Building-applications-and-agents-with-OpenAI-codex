import asyncio
from pathlib import Path
from unittest.mock import AsyncMock

import pytest

from sql_analyzer import eval as evaluation
from sql_analyzer.db import connect, initialize_database
from sql_analyzer.schemas import AnalysisAnswer


def test_eval_uses_existing_database_for_local_and_agent_checks(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    db_path = initialize_database(tmp_path / "custom #1.db")
    with connect(db_path) as conn:
        conn.execute("UPDATE products SET name = 'Custom product' WHERE product_id = 1")
    original_db = db_path.read_bytes()

    answer = AnalysisAnswer(
        question="Which products generated the most revenue?",
        sql="SELECT name FROM products",
        columns=["name"],
        rows=[["Custom product"]],
        explanation="Custom sample result.",
        caveats=[],
    )
    ask = AsyncMock(return_value=answer)
    monkeypatch.setattr(evaluation, "ask", ask)
    monkeypatch.setenv("OPENAI_API_KEY", "test-key")
    fallback = tmp_path / "unused.db"
    monkeypatch.setenv("SQL_ANALYZER_DB_PATH", str(fallback))

    assert asyncio.run(evaluation.async_main(["--db-path", str(db_path)])) == 0
    assert db_path.read_bytes() == original_db
    assert not fallback.exists()
    assert ask.await_count == 3
    assert all(call.kwargs["db_path"] == db_path.resolve() for call in ask.await_args_list)


def test_eval_does_not_create_missing_database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    db_path = tmp_path / "missing.db"
    monkeypatch.setenv("SQL_ANALYZER_DB_PATH", str(db_path))

    with pytest.raises(SystemExit) as exc_info:
        asyncio.run(evaluation.async_main([]))

    assert exc_info.value.code == 1
    assert str(db_path.resolve()) in capsys.readouterr().err
    assert not db_path.exists()
