"""Disk-backed LangGraph checkpointer with an explicit lifetime."""

import sqlite3
from pathlib import Path
from langgraph.checkpoint.sqlite import SqliteSaver


def open_checkpoint(root):
    path = Path(root) / "checkpoints.sqlite"
    connection = sqlite3.connect(path, check_same_thread=False)
    return connection, SqliteSaver(connection)
