import pandas as pd
import numpy as np
from sqlalchemy import create_engine, text

# Initialize our connection driver to the SQLite file we built in Lesson 3
database_file_path = "./db/test.db"
engine = create_engine(f'sqlite:///{database_file_path}')

def get_hospitalized_increase_for_state_on_date(state_abbr: str, specific_date: str):
    """Retrieves the daily increase in hospitalizations for a specific state on a specific date."""
    try:
        query = text(f"""
            SELECT date, hospitalizedIncrease
            FROM all_states_history
            WHERE state = '{state_abbr}' AND date = '{specific_date}';
        """)
        with engine.connect() as connection:
            result = pd.read_sql_query(query, connection)
        if not result.empty:
            return result.to_dict('records')[0]
        return {"error": "No records found for that date."}
    except Exception as e:
        return {"error": str(e)}

def get_positive_cases_for_state_on_date(state_abbr: str, specific_date: str):
    """Retrieves the daily increase in positive cases for a specific state on a specific date."""
    try:
        query = text(f"""
            SELECT date, state, positiveIncrease AS positive_cases
            FROM all_states_history
            WHERE state = '{state_abbr}' AND date = '{specific_date}';
        """)
        with engine.connect() as connection:
            result = pd.read_sql_query(query, connection)
        if not result.empty:
            return result.to_dict('records')[0]
        return {"error": "No records found for that date."}
    except Exception as e:
        return {"error": str(e)}