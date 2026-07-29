from __future__ import annotations

import smtplib
import subprocess
from dataclasses import dataclass
from email.message import EmailMessage
from pathlib import Path
from typing import Any

from urllib import parse, request


@dataclass(frozen=True)
class ToolResult:
    ok: bool
    output: str
    data: Any | None = None


class FileTool:
    def read(self, path: str | Path) -> ToolResult:
        target = Path(path)
        return ToolResult(True, target.read_text(encoding="utf-8"))

    def write(self, path: str | Path, content: str) -> ToolResult:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return ToolResult(True, f"Wrote {target}")


class CodeTool:
    def run(self, command: list[str], cwd: str | Path | None = None, timeout: int = 60) -> ToolResult:
        completed = subprocess.run(
            command,
            cwd=cwd,
            timeout=timeout,
            text=True,
            capture_output=True,
            check=False,
        )
        output = "\n".join(part for part in (completed.stdout, completed.stderr) if part)
        return ToolResult(completed.returncode == 0, output, {"returncode": completed.returncode})


class WebTool:
    def get(self, url: str, timeout: int = 20) -> ToolResult:
        with request.urlopen(url, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            status = response.status
        return ToolResult(200 <= status < 300, body, {"status_code": status})

    def search(self, query: str) -> ToolResult:
        url = "https://duckduckgo.com/html/"
        search_url = f"{url}?{parse.urlencode({'q': query})}"
        return self.get(search_url, timeout=20)


class ApiTool:
    def request(self, method: str, url: str, **kwargs: Any) -> ToolResult:
        timeout = kwargs.pop("timeout", 30)
        headers = kwargs.pop("headers", {})
        data = kwargs.pop("data", None)
        if kwargs:
            raise ValueError(f"Unsupported request options: {', '.join(kwargs)}")
        req = request.Request(url, data=data, headers=headers, method=method.upper())
        with request.urlopen(req, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            status = response.status
        return ToolResult(200 <= status < 300, body, {"status_code": status})


class EmailTool:
    def send_smtp(
        self,
        host: str,
        port: int,
        username: str,
        password: str,
        sender: str,
        recipient: str,
        subject: str,
        body: str,
        use_tls: bool = True,
    ) -> ToolResult:
        message = EmailMessage()
        message["From"] = sender
        message["To"] = recipient
        message["Subject"] = subject
        message.set_content(body)

        with smtplib.SMTP(host, port, timeout=30) as server:
            if use_tls:
                server.starttls()
            server.login(username, password)
            server.send_message(message)
        return ToolResult(True, f"Sent email to {recipient}")


class CalendarTool:
    def create_ics_event(self, title: str, starts_at: str, ends_at: str, path: str | Path) -> ToolResult:
        ics = "\n".join(
            [
                "BEGIN:VCALENDAR",
                "VERSION:2.0",
                "BEGIN:VEVENT",
                f"SUMMARY:{title}",
                f"DTSTART:{starts_at}",
                f"DTEND:{ends_at}",
                "END:VEVENT",
                "END:VCALENDAR",
                "",
            ]
        )
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(ics, encoding="utf-8")
        return ToolResult(True, f"Created calendar event at {target}")
