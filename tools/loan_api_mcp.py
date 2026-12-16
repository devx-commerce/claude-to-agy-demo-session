"""Expose the internal Loan Origination API as an MCP server (Streamable HTTP).

Guardrail layer 1: write and destructive routes (POST/PUT/PATCH/DELETE) are never turned into tools.
Needs: pip install "fastmcp>=4,<5" pyyaml   (tested with fastmcp 4.2.7)
Start the API first (python -m api.server), then:  python tools/loan_api_mcp.py
MCP endpoint: http://127.0.0.1:8001/mcp
"""
import pathlib, yaml
from fastmcp import FastMCP
from fastmcp.server.providers.openapi import RouteMap, MCPType

spec = yaml.safe_load((pathlib.Path(__file__).resolve().parent.parent / "api" / "openapi.yaml").read_text())
mcp = FastMCP.from_openapi(
    openapi_spec=spec,
    name="loan-api",
    route_maps=[
        RouteMap(methods=["POST", "PUT", "PATCH", "DELETE"], mcp_type=MCPType.EXCLUDE),
        RouteMap(mcp_type=MCPType.TOOL),
    ],
)

if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8001)
