from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import yaml
import os

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

load_dotenv()

# Layer 1: Defaults
config = {
    "port": 8000,
    "workers": 1,
    "debug": False,
    "log_level": "info",
    "api_key": "default-secret-000"
}

# Layer 2: YAML
with open("config.development.yaml", "r") as f:
    yaml_config = yaml.safe_load(f)
    if yaml_config:
        config.update(yaml_config)

# Layer 3: .env
if os.getenv("APP_PORT"):
    config["port"] = os.getenv("APP_PORT")

if os.getenv("NUM_WORKERS"):
    config["workers"] = os.getenv("NUM_WORKERS")

if os.getenv("APP_API_KEY"):
    config["api_key"] = os.getenv("APP_API_KEY")

# Layer 4: OS Environment
if "APP_PORT" in os.environ:
    config["port"] = os.environ["APP_PORT"]

if "APP_WORKERS" in os.environ:
    config["workers"] = os.environ["APP_WORKERS"]

if "APP_API_KEY" in os.environ:
    config["api_key"] = os.environ["APP_API_KEY"]


def convert(key, value):
    if key in ["port", "workers"]:
        return int(value)

    if key == "debug":
        return str(value).lower() in ["true", "1", "yes", "on"]

    return str(value)


@app.get("/effective-config")
def effective_config(set: list[str] = Query(default=[])):
    result = {}

    for k, v in config.items():
        result[k] = convert(k, v)

    for item in set:
        if "=" in item:
            key, value = item.split("=", 1)
            result[key] = convert(key, value)

    result["api_key"] = "****"

    return result