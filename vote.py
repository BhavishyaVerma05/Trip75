"""Voting: tally + simple chart data."""
import database as db

def tally(group_id: int) -> list:
    """Return [(destination, votes), ...] sorted descending."""
    return sorted(db.votes_of(group_id), key=lambda r: r["n"], reverse=True)

def cast(group_id: int, user_id: int, dest: str):
    db.cast_vote(group_id, user_id, dest)