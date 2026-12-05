#!/usr/bin/env python3
"""The fake board for the evals (1.24.8): the tools of the claude-artifacts connector that the opening uses
(list_artifacts, db_query, db_get, read_file and db_write) as an MCP server in the eval's process, with the
`cambios` queue the scenario brings (`tablero: <.json file of scenarios/>`).

The file is {"organizacion": "...", "cambios": [{"id": "...", "data": {...}}, ...], "meta": {"permisos": {...}}}.
`read_file` says the files do not exist: no proposals and no page to start from. What is written with db_write is
noted in `written` for the checks, and applied to the queue.
"""
import json

from claude_agent_sdk import create_sdk_mcp_server, tool

SLUG = "00000000-0000-4000-8000-000000000001"


class FakeBoard:
    def __init__(self, data):
        self.org = data.get("organizacion", "Organización de prueba")
        self.cambios = {c["id"]: dict(c["data"]) for c in data.get("cambios", [])}
        self.versions = {k: 1 for k in self.cambios}
        self.meta = data.get("meta", {})
        self.written = []
        self.docs = {}      # the other collections written (cierres…), by collection and id, to reject a repeated set

    def _json(self, d, error=False):
        return {"content": [{"type": "text", "text": json.dumps(d, ensure_ascii=False)}], **({"is_error": True} if error else {})}

    async def list_artifacts(self, args):
        return self._json({"artifacts": [{"slug": SLUG, "title": f"Tablero {self.org}", "version": "1-a", "rel": "mine"}]})

    def _matches(self, d, where):
        if isinstance(where, dict):
            where = [{"field": k, "op": "==", "value": v} for k, v in where.items()]
        for w in where or []:
            v = d.get(w.get("field"))
            if w.get("op") in ("==", "eq") and v != w.get("value"):
                return False
        return True

    async def db_query(self, args):
        if args.get("collection") != "cambios":
            return self._json({"docs": [], "nextCursor": ""})
        docs = [{"id": k, "data": d, "version": self.versions[k]} for k, d in self.cambios.items() if self._matches(d, args.get("where"))]
        return self._json({"count": len(docs), "nextCursor": "", "docs": docs})

    async def db_get(self, args):
        col, _, i = (args.get("path") or "").partition("/")
        if col == "meta" and i in self.meta:
            return self._json({"exists": True, "version": 1, "data": self.meta[i]})
        if col == "cambios" and i in self.cambios:
            return self._json({"exists": True, "version": self.versions[i], "data": self.cambios[i]})
        return self._json({"exists": False})

    async def read_file(self, args):
        return self._json({"error": "not_found: the file does not exist in this artifact"}, error=True)

    async def db_write(self, args):
        # like the real connector (1.25.1): a set, merge or delete on a document that already exists, without ifVersion, is rejected whole
        for op in args.get("ops") or []:
            col, _, i = (op.get("path") or "").partition("/")
            exists = i in self.cambios if col == "cambios" else i in self.docs.get(col, {})
            if op.get("op") in ("set", "merge", "update", "delete") and exists and "ifVersion" not in op:
                return self._json({"error": f"conflict: {op.get('path')} already exists; pass ifVersion"}, error=True)
        for op in args.get("ops") or []:
            self.written.append(op)
            col, _, i = (op.get("path") or "").partition("/")
            if op.get("op") == "delete":
                self.docs.get(col, {}).pop(i, None)
            else:
                self.docs.setdefault(col, {})[i] = op.get("data") or {}
            if col != "cambios":
                continue
            if op.get("op") == "delete":
                self.cambios.pop(i, None)
            else:
                self.cambios.setdefault(i, {}).update(op.get("data") or {})
                self.versions[i] = self.versions.get(i, 0) + 1
        return self._json({"ok": True})

    def server(self):
        def schema(required, **props):
            return {"type": "object", "properties": {k: {"type": v} for k, v in props.items()}, "required": required}
        t = [
            tool("list_artifacts", "Lists the account's artifacts.", schema([], limit="integer"))(self.list_artifacts),
            tool("db_query", "Queries a collection of an artifact's database (slug, collection, where, limit).", schema(["slug", "collection"], slug="string", collection="string", where="array", limit="integer"))(self.db_query),
            tool("db_get", "Reads a document of an artifact's database (slug, path).", schema(["slug", "path"], slug="string", path="string"))(self.db_get),
            tool("read_file", "Reads files of an artifact (slug, path or paths).", schema(["slug"], slug="string", path="string", paths="array"))(self.read_file),
            tool("db_write", "Writes documents in an artifact's database (slug, ops).", schema(["slug", "ops"], slug="string", ops="array"))(self.db_write),
        ]
        return create_sdk_mcp_server(name="claude-artifacts", version="1.0.0", tools=t)
