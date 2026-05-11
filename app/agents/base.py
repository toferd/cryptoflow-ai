import time
import asyncio
from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class AgentStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class AgentLog:
    timestamp: float
    agent: str
    message: str
    level: str = "INFO"

    def to_dict(self) -> dict:
        return {
            "timestamp": self.timestamp,
            "time_str": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(self.timestamp)),
            "agent": self.agent,
            "message": self.message,
            "level": self.level,
        }


@dataclass
class AgentResult:
    agent: str
    status: AgentStatus
    data: Any = None
    error: str | None = None
    duration_ms: float = 0
    logs: list[AgentLog] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "agent": self.agent,
            "status": self.status.value,
            "data": self.data,
            "error": self.error,
            "duration_ms": round(self.duration_ms, 1),
            "logs": [log.to_dict() for log in self.logs],
        }


class BaseAgent:
    name: str = "BaseAgent"

    def __init__(self):
        self.logs: list[AgentLog] = []
        self.status = AgentStatus.IDLE
        self._start_time = 0.0

    def log(self, message: str, level: str = "INFO"):
        entry = AgentLog(timestamp=time.time(), agent=self.name, message=message, level=level)
        self.logs.append(entry)
        _global_logs.append(entry)

    async def execute(self, **kwargs) -> AgentResult:
        self.logs = []
        self.status = AgentStatus.RUNNING
        self._start_time = time.time()
        self.log(f"{self.name} started")
        try:
            data = await self.run(**kwargs)
            duration = (time.time() - self._start_time) * 1000
            self.status = AgentStatus.COMPLETED
            self.log(f"{self.name} completed in {duration:.0f}ms")
            return AgentResult(
                agent=self.name, status=AgentStatus.COMPLETED,
                data=data, duration_ms=duration, logs=list(self.logs),
            )
        except Exception as e:
            duration = (time.time() - self._start_time) * 1000
            self.status = AgentStatus.ERROR
            self.log(f"{self.name} error: {e}", level="ERROR")
            return AgentResult(
                agent=self.name, status=AgentStatus.ERROR,
                error=str(e), duration_ms=duration, logs=list(self.logs),
            )

    async def run(self, **kwargs) -> Any:
        raise NotImplementedError


_global_logs: list[AgentLog] = []
_usage_stats = {
    "total_tasks": 0,
    "successful_tasks": 0,
    "failed_tasks": 0,
    "total_tokens": 0,
    "total_api_calls": 0,
    "agent_calls": {},
    "start_time": time.time(),
}


def get_global_logs(limit: int = 100) -> list[dict]:
    return [log.to_dict() for log in _global_logs[-limit:]]


def get_usage_stats() -> dict:
    uptime = time.time() - _usage_stats["start_time"]
    total = _usage_stats["total_tasks"] or 1
    return {
        **_usage_stats,
        "uptime_seconds": round(uptime),
        "success_rate": round(_usage_stats["successful_tasks"] / total * 100, 1),
        "avg_response_time": round(uptime / total, 2) if _usage_stats["total_tasks"] > 0 else 0,
    }


def record_task(success: bool, agent: str, api_calls: int = 1, tokens: int = 0):
    _usage_stats["total_tasks"] += 1
    if success:
        _usage_stats["successful_tasks"] += 1
    else:
        _usage_stats["failed_tasks"] += 1
    _usage_stats["total_api_calls"] += api_calls
    _usage_stats["total_tokens"] += tokens
    _usage_stats["agent_calls"][agent] = _usage_stats["agent_calls"].get(agent, 0) + 1
