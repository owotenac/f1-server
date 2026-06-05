from typing import Any

from mcp.server.fastmcp import FastMCP
import logging
import session_result
import races

logging.basicConfig(level=logging.INFO)

# Initialize FastMCP server
mcp = FastMCP("f1")

USER_AGENT = "f1-app/1.0"

def main():
    # Initialize and run the server
    mcp.run(transport="stdio")



@mcp.tool()
def get_last_results() -> dict[str, Any]:
    """Get the last F1 Grand Prix results."""
    return session_result.getLastResults()


@mcp.tool()
def get_next_gp() -> dict[str, Any]:
    """Get the next F1 Grand Prix."""
    return session_result.getNextGP()
    


@mcp.tool()
def get_session_result(meeting_key: int, session_key: int) -> dict[str, Any]:
    """Get the result of a specific session 
    Args:
        meeting_key (int): meeting_key from get_races
        session_key (int): session_key coming from get_sessions
    """
    return session_result.get_session_result(meeting_key, session_key)


@mcp.tool()
def get_races(year: int) -> list[dict]:
    """Get the races of a specific year.
    Args:
        year (int): year of the races
    """
    return races.getRaces(year)

@mcp.tool()
def get_sessions(meeting_key: int) -> list[dict]:
    """Get all sessions for a specific meeting.
    Args:
        meeting_key (int): meeting_key from get_races
    """
    return sessions.getSessions(meeting_key)  # retourne session_key + session_name

if __name__ == "__main__":
    main()