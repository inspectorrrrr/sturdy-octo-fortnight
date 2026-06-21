import logging
import json
from datetime import datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Optional


class RequestLogger:
    def __init__(self):
        self.log_dir = Path("data/logs")
        self.log_dir.mkdir(parents=True, exist_ok=True)

        self.logger = logging.getLogger("api_requests")
        self.logger.setLevel(logging.INFO)

        if not self.logger.handlers:
            file_handler = RotatingFileHandler(
                self.log_dir / "requests.log",
                maxBytes=5 * 1024 * 1024,
                backupCount=5,
                encoding="utf-8",
            )
            file_handler.setLevel(logging.INFO)

            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)

            formatter = logging.Formatter(
                "%(asctime)s - %(levelname)s - %(message)s",
                datefmt="%Y-%m-%d %H:%M:%S",
            )
            file_handler.setFormatter(formatter)
            console_handler.setFormatter(formatter)

            self.logger.addHandler(file_handler)
            self.logger.addHandler(console_handler)

    def log_request(
        self,
        method: str,
        path: str,
        status_code: int,
        client_ip: str,
        response_time: float,
        error: Optional[str] = None,
    ):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "method": method,
            "path": path,
            "status_code": status_code,
            "client_ip": client_ip,
            "response_time_ms": round(response_time * 1000, 2),
            "error": error,
        }
        self.logger.info(json.dumps(log_entry))

    def log_error(self, message: str, details: Optional[dict] = None):
        log_entry = {
            "timestamp": datetime.utcnow().isoformat(),
            "level": "ERROR",
            "message": message,
            "details": details,
        }
        self.logger.error(json.dumps(log_entry))


request_logger = RequestLogger()
