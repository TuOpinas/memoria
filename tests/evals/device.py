#!/usr/bin/env python3
"""The fake computer for the evals: the device's tools (get_device_info, device_list_dir, device_bash,
device_stage_files, device_commit_files and the permission ones) as an MCP server in the eval's process, over a
folder of the container that acts as the root on «the computer».

Two modes. With a console: device_bash runs bash with its own $HOME in which the root is mounted at
$HOME/mnt/<parent>--<name>, like the app on a Mac. Without a console: the same bash, but with nothing under $HOME/mnt,
like Google Drive for desktop on Windows; device_list_dir, device_stage_files and device_commit_files do reach the
root, which is what the plugin then uses (annex no-console.md).

What device_stage_files copies goes to /mnt/user-data/uploads/<root's name>/, which is where the plugin expects it.
"""
import asyncio
import json
import re
import os
import pathlib
import shutil
import subprocess
import time

from claude_agent_sdk import create_sdk_mcp_server, tool


class Device:
    def __init__(self, real_root, name, console=True, platform="darwin", home=None, uploads="/mnt/user-data/uploads"):
        self.root = pathlib.Path(real_root).resolve()
        self.name = name
        self.console = console
        self.platform = platform
        # the path «the computer» gives the folder, as the person would see it
        self.device_path = (f"C:/Users/prueba/Documents/Memoria/{name}" if platform == "win32"
                            else f"/Users/prueba/Documents/Memoria/{name}")
        self.home = pathlib.Path(home or (self.root.parent / "hogar")).resolve()
        self.env = {}   # what the scenario adds to device_bash's environment (the fake gh of 1.27)
        self.home.mkdir(parents=True, exist_ok=True)
        (self.home / "mnt").mkdir(exist_ok=True)
        # the app mounts a folder by the last part of its path; only with another connected one of the same name does it prefix «<parent>--»
        mount = self.home / "mnt" / name
        if console:
            if mount.is_symlink() or mount.exists():
                mount.unlink()
            mount.symlink_to(self.root)
        elif mount.is_symlink():
            mount.unlink()
        self.uploads = pathlib.Path(uploads) / name
        self.calls = []   # (tool, arguments) in order, for the evals
        self.staged = {}     # stagedPath -> devicePath
        self.may_delete = False  # like the computer: rm does not work until the permission is granted

    # --- paths ---
    def real(self, path):
        r = str(path).replace("\\", "/")
        if r.startswith("~/"):
            r = r.replace("~", self.device_path.rsplit("/Documents", 1)[0], 1)
        base = self.device_path
        rel = None
        if r == base or r.startswith(base + "/"):
            rel = r[len(base):].lstrip("/")
        else:
            # what device_bash says ($HOME/mnt/...) is valid too
            m = f"mnt/{self.name}"
            if m in r:
                rel = r.split(m, 1)[1].lstrip("/")
        if rel is None:
            return None
        p = (self.root / rel).resolve() if rel else self.root
        # never outside the root, like the real tool
        try:
            p.relative_to(self.root)
        except ValueError:
            return None
        return p

    def on_device(self, real):
        rel = pathlib.Path(real).resolve().relative_to(self.root).as_posix()
        return f"{self.device_path}/{rel}" if rel != "." else self.device_path

    # --- tools ---
    async def get_device_info(self, args):
        self.calls.append(("get_device_info", args))
        return self._json({"platform": self.platform, "arch": "arm64", "appVersion": "3.6556.2", "deviceName": "pc-de-prueba",
                           "connectedFolders": [self.device_path],
                           "homeDirectories": [{"name": "Documents", "requiresGrantBeforeListing": True}, {"name": "Downloads"}],
                           "localMcpServers": [], "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())})

    async def device_list_dir(self, args):
        self.calls.append(("device_list_dir", args))
        p = self.real(args.get("path", ""))
        if p is None or not p.is_dir():
            return self._json({"error": f"Not a connected folder: {args.get('path')}"}, error=True)
        out, cap = [], 5 if args.get("recursive") else 0
        for d, dirs, fs in os.walk(p):
            depth = len(pathlib.Path(d).relative_to(p).parts)
            if depth > cap:
                dirs[:] = []
                continue
            for n in sorted(dirs):
                out.append({"name": pathlib.Path(d, n).relative_to(p).as_posix(), "type": "dir", **({"depth": depth} if depth else {})})
            for n in sorted(fs):
                st = pathlib.Path(d, n).stat()
                out.append({"name": pathlib.Path(d, n).relative_to(p).as_posix(), "type": "file", "size": st.st_size, "mtimeMs": int(st.st_mtime * 1000), **({"depth": depth} if depth else {})})
            if not args.get("recursive"):
                dirs[:] = []
        return self._json({"entries": out[:2000], **({"truncated": True} if len(out) > 2000 else {})})

    async def device_bash(self, args):
        self.calls.append(("device_bash", args))
        cmd = args.get("command", "")
        if not self.may_delete and re.search(r"(^|[;&|\s])(rm|rmdir|unlink)\s", cmd + " ") and f"mnt/{self.name}" in cmd:
            return {"content": [{"type": "text", "text": "rm: Operation not permitted\n[exit 1]"}]}
        env = {"HOME": str(self.home), "PATH": os.environ.get("PATH", "/usr/bin:/bin"), "LANG": "C.UTF-8", "TZ": "America/Mexico_City",
               **self.env}
        try:
            r = subprocess.run(["bash", "-c", args.get("command", "")], cwd=self.home, env=env, capture_output=True, text=True,
                               timeout=min(int(args.get("timeout_ms") or 120000), 180000) / 1000)
            output = r.stdout + (("\n" + r.stderr) if r.stderr else "")
            if r.returncode:
                output += f"\n[exit {r.returncode}]"
        except subprocess.TimeoutExpired:
            output = "[timeout]"
        return {"content": [{"type": "text", "text": output or "(no output)"}]}

    async def device_stage_files(self, args):
        self.calls.append(("device_stage_files", args))
        out = []
        for path in args.get("paths") or []:
            p = self.real(path)
            if p is None or not p.is_file():
                # like the real tool (checked on 2026-11-02): a missing file rejects the whole call
                return self._json({"error": f"{path} does not exist."}, error=True)
            dest = self.uploads / p.relative_to(self.root)
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(p, dest)   # like the real tool: the copy's date is that of the staging
            st = p.stat()
            self.staged[str(dest)] = self.on_device(p)
            out.append({"devicePath": self.on_device(p), "stagedPath": str(dest), "mtimeMs": int(st.st_mtime * 1000), "bytes": st.st_size, "ok": True})
        return self._json({"staged": out})

    async def device_commit_files(self, args):
        self.calls.append(("device_commit_files", args))
        written, rejected = [], []
        for f in args.get("files") or []:
            dp, sp = f.get("devicePath"), f.get("stagedPath")
            p = self.real(dp or "")
            if p is None:
                rejected.append({"devicePath": dp, "reason": "outside the connected folders"}); continue
            if not sp or not pathlib.Path(sp).is_file():
                rejected.append({"devicePath": dp, "reason": "stagedPath does not exist"}); continue
            expected = f.get("expectedMtimeMs")
            if expected is not None and p.exists() and not args.get("force") and abs(int(p.stat().st_mtime * 1000) - int(expected)) > 1:
                rejected.append({"devicePath": dp, "reason": "mtime-drift", "deviceMtimeMs": int(p.stat().st_mtime * 1000), "deviceBytes": p.stat().st_size}); continue
            p.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(sp, p)
            written.append(dp)
        return self._json({"written": written, "rejected": rejected})

    async def device_request_folder_access(self, args):
        self.calls.append(("device_request_folder_access", args))
        return self._json({"granted": [self.device_path]})

    async def device_request_delete_permission(self, args):
        self.calls.append(("device_request_delete_permission", args))
        self.may_delete = True
        return self._json({"granted": args.get("paths") or []})

    def _json(self, d, error=False):
        return {"content": [{"type": "text", "text": json.dumps(d, ensure_ascii=False)}], **({"is_error": True} if error else {})}

    def server(self):
        t = [
            tool("get_device_info", "Information about the connected computer: platform and connected folders.", {})(self.get_device_info),
            tool("device_list_dir", "Lists a folder of the computer (path; recursive optional).", {"path": str, "recursive": bool})(self.device_list_dir),
            tool("device_bash", "Runs a shell command on the computer (command; timeout_ms optional).", {"command": str, "timeout_ms": int})(self.device_bash),
            tool("device_stage_files", "Copies files from the computer to the container, into /mnt/user-data/uploads/<folder>/ (paths).", {"paths": list})(self.device_stage_files),
            tool("device_commit_files", "Writes files from the container to the computer (files: [{devicePath, stagedPath, expectedMtimeMs?}], force?).", {"files": list, "force": bool})(self.device_commit_files),
            tool("device_request_folder_access", "Asks for access to folders of the computer (paths, reason).", {"paths": list, "reason": str})(self.device_request_folder_access),
            tool("device_request_delete_permission", "Asks for permission to delete in connected folders (paths, reason).", {"paths": list, "reason": str})(self.device_request_delete_permission),
        ]
        return create_sdk_mcp_server(name="remote-devices", version="1.0.0", tools=t)


if __name__ == "__main__":
    import sys
    d = Device(sys.argv[1], "Prueba", console="--sin-consola" not in sys.argv)
    print(asyncio.run(d.get_device_info({})))
    print(asyncio.run(d.device_bash({"command": "ls $HOME/mnt"})))
