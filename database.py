"""
SQLite database operations for tracking poker equity practice games.
"""
import sqlite3
from datetime import datetime
from typing import Optional, List, Tuple


def get_db_connection():
    """Create and return a database connection."""
    return sqlite3.connect('poker_equity.db')


def create_tables():
    """Create the games table if it doesn't exist."""
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS games (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                num_players INTEGER NOT NULL,
                avg_error REAL NOT NULL,
                rounds_completed INTEGER NOT NULL
            )
        ''')
        conn.commit()
    finally:
        conn.close()


def save_game(num_players: int, avg_error: float, rounds_completed: int = 10) -> int:
    """
    Save a completed game to the database.
    
    Args:
        num_players: Number of players in the game
        avg_error: Average absolute error across all rounds
        rounds_completed: Number of rounds completed (should be 10)
    
    Returns:
        The ID of the inserted game record
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        timestamp = datetime.now().isoformat()
        cursor.execute('''
            INSERT INTO games (timestamp, num_players, avg_error, rounds_completed)
            VALUES (?, ?, ?, ?)
        ''', (timestamp, num_players, avg_error, rounds_completed))
        conn.commit()
        return cursor.lastrowid
    finally:
        conn.close()


def get_game_history(limit: Optional[int] = None) -> List[Tuple]:
    """
    Retrieve game history from the database.
    
    Args:
        limit: Maximum number of games to retrieve (None for all)
    
    Returns:
        List of tuples containing (id, timestamp, num_players, avg_error, rounds_completed)
    """
    conn = get_db_connection()
    try:
        cursor = conn.cursor()
        if limit:
            cursor.execute('''
                SELECT id, timestamp, num_players, avg_error, rounds_completed
                FROM games
                ORDER BY timestamp DESC
                LIMIT ?
            ''', (limit,))
        else:
            cursor.execute('''
                SELECT id, timestamp, num_players, avg_error, rounds_completed
                FROM games
                ORDER BY timestamp DESC
            ''')
        return cursor.fetchall()
    finally:
        conn.close()


# Initialize database on import
create_tables()

