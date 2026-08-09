import os
from dataclasses import dataclass
from pathlib import Path

import boto3

SSM_PREFIX = os.environ.get("SSM_PARAM_PREFIX", "/template/")

def _load_secrets() -> dict[str, str]:
    ssm = boto3.client("ssm")
    paginator = ssm.get_paginator("get_parameters_by_path")
    out: dict[str, str] = {}
    for page in paginator.paginate(Path=SSM_PREFIX, Recursive=True, WithDecryption=True):
        for p in page["Parameters"]:
            out[p["Name"].removeprefix(SSM_PREFIX)] = p["Value"]
    return out


secrets = _load_secrets()

@dataclass
class Paths:
    BASE_DIR: Path = Path(__file__).resolve().parent.parent


@dataclass
class OpenRouterConfig:
    OPENROUTER_BASE_URL: str = "https://openrouter.ai/api/v1"
    OPENROUTER_MODEL: str = "google/gemini-2.5-pro"
    OPENROUTER_API_KEY: str = secrets["openrouter-api-key"]