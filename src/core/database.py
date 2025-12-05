import psycopg2
import os
import json
import logging
from src.core.config import Config

logger = logging.getLogger("Database")

class Database:
    def __init__(self):
        self.config = Config()
        self.conn = None
        self.connect()

    def connect(self):
        try:
            if self.config.POSTGRES_URL:
                 self.conn = psycopg2.connect(self.config.POSTGRES_URL)
                 self.ensure_schema()
        except Exception as e:
            logger.error(f"Database connection failed: {e}")

    def ensure_schema(self):
        # Basic schema for storing logs and research
        commands = [
            """
            CREATE TABLE IF NOT EXISTS system_logs (
                id SERIAL PRIMARY KEY,
                phase VARCHAR(50),
                agent VARCHAR(50),
                message TEXT,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """,
            """
            CREATE TABLE IF NOT EXISTS research_data (
                id SERIAL PRIMARY KEY,
                query TEXT,
                data JSONB,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        ]
        if self.conn:
            with self.conn.cursor() as cur:
                for cmd in commands:
                    cur.execute(cmd)
            self.conn.commit()

    def log_event(self, phase, agent, message):
        if self.conn:
            try:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO system_logs (phase, agent, message) VALUES (%s, %s, %s)",
                        (phase, agent, message)
                    )
                self.conn.commit()
            except Exception as e:
                logger.error(f"Failed to log event: {e}")

    def save_research(self, query, data):
        if self.conn:
            try:
                with self.conn.cursor() as cur:
                    cur.execute(
                        "INSERT INTO research_data (query, data) VALUES (%s, %s)",
                        (query, json.dumps(data))
                    )
                self.conn.commit()
            except Exception as e:
                logger.error(f"Failed to save research: {e}")
