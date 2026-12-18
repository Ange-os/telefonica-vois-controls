from __future__ import annotations

import json
from typing import Any, Awaitable, Callable

ToolFn = Callable[..., Awaitable[dict[str, Any]]]


class Tool:
    def __init__(
        self,
        name: str,
        description: str,
        parameters: dict[str, Any],
        fn: ToolFn,
        requires_auth: bool = False,
        interna: bool = False,
    ) -> None:
        self.name = name
        self.description = description
        self.parameters = parameters
        self.fn = fn
        self.requires_auth = requires_auth
        # interna: no se ofrece al modelo; solo se ejecuta desde acciones explícitas del usuario
        self.interna = interna

    def openai_schema(self) -> dict[str, Any]:
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool | None:
        return self._tools.get(name)

    def schemas(self) -> list[dict[str, Any]]:
        return [t.openai_schema() for t in self._tools.values() if not t.interna]

    def list_names(self) -> list[str]:
        return list(self._tools.keys())

    async def execute(self, name: str, arguments: dict[str, Any], *, token: str | None) -> dict[str, Any]:
        tool = self.get(name)
        if tool is None:
            return {"ok": False, "error": f"Tool desconocida: {name}"}
        if tool.requires_auth and not token:
            return {
                "ok": False,
                "error": "auth_required",
                "message": "Necesitás iniciar sesión para esta acción.",
                "suggest_form": True,
            }
        try:
            return await tool.fn(token=token, **arguments)
        except TypeError:
            # tools that don't accept unexpected kwargs
            filtered = {k: v for k, v in arguments.items()}
            return await tool.fn(token=token, **filtered)
        except Exception as exc:  # noqa: BLE001
            return {"ok": False, "error": str(exc)}


def parse_tool_args(raw: str | dict[str, Any] | None) -> dict[str, Any]:
    if raw is None:
        return {}
    if isinstance(raw, dict):
        return raw
    try:
        data = json.loads(raw)
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        return {}
