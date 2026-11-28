"""Run-scoped stdio MCP tools. Stdout is reserved for protocol traffic."""

import argparse
import inspect
from mcp.server.fastmcp import FastMCP
from ..services.tools import BusinessTools


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--allow-python", action="store_true")
    args = parser.parse_args()
    services = BusinessTools(args.root, args.run_id, args.allow_python)
    server = FastMCP("data-analysis")
    for name, method in services.functions.items():

        def make_wrapper(tool_name, function):
            def wrapper(**kwargs):
                return services.dispatch(tool_name, kwargs)

            wrapper.__name__ = tool_name
            wrapper.__doc__ = function.__doc__
            wrapper.__signature__ = inspect.signature(function)
            wrapper.__annotations__ = function.__annotations__
            return wrapper

        server.add_tool(make_wrapper(name, method), name=name)
    server.run(transport="stdio")


if __name__ == "__main__":
    main()
