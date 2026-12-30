"""Run with python -m key.mcp_server from the kit root, using the MCP Python SDK v1."""
from mcp.server.fastmcp import FastMCP
from key.assistant import answer
mcp=FastMCP("RetailIQ lab")
@mcp.tool()
def get_plan() -> dict:
    """Get the fixed demo croissant plan for store A on 2026-11-23."""
    return answer("How many croissants should I bake tomorrow?")
@mcp.tool()
def waste_leaders() -> dict:
    """Report store A waste leaders for the seven days through 2026-11-22."""
    return answer("Highest waste last week")
if __name__=="__main__":
    mcp.run(transport="stdio")
