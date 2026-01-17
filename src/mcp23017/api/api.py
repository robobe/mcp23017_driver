import os
from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import Dict, cast

from fastapi import FastAPI
import uvicorn
import yaml

from mcp23017 import GPIOPin, MCP23017


@dataclass
class AppState:
    driver: MCP23017
    presets: Dict[str, Dict[GPIOPin, bool]]


def _app_state() -> AppState:
    return cast(AppState, app.state)


_CONFIG_PATH = os.getenv("MCP23017_CONFIG", "config.yaml")


def _parse_address(value: object) -> int:
    if isinstance(value, int):
        return value
    if isinstance(value, str):
        return int(value, 16) if value.lower().startswith("0x") else int(value)
    raise ValueError("Invalid I2C address value.")


def _parse_pin(name: str) -> GPIOPin:
    try:
        return GPIOPin[name]
    except KeyError as exc:
        raise ValueError(f"Invalid GPIO name: {name}") from exc


def _build_dir_mask(bank_name: str, bank_cfg: dict) -> int:
    inputs = bank_cfg.get("inputs", []) or []
    outputs = bank_cfg.get("outputs", []) or []
    mask = 0
    seen = set()
    for pin_name in inputs:
        pin = _parse_pin(pin_name)
        if pin.bank != bank_name:
            raise ValueError(f"{pin_name} is not in bank {bank_name}.")
        mask |= pin.mask
        seen.add(pin_name)
    for pin_name in outputs:
        if pin_name in seen:
            raise ValueError(f"{pin_name} listed as both input and output.")
        pin = _parse_pin(pin_name)
        if pin.bank != bank_name:
            raise ValueError(f"{pin_name} is not in bank {bank_name}.")
    return mask


def _load_config(path: str) -> dict:
    with open(path, "r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


@asynccontextmanager
async def _lifespan(_: FastAPI):
    cfg = _load_config(_CONFIG_PATH)
    i2c_cfg = cfg.get("i2c", {})
    bus_number = int(i2c_cfg.get("bus", 1))
    address = _parse_address(i2c_cfg.get("address", "0x20"))
    driver = MCP23017(bus_number, address)

    banks = cfg.get("banks", {})
    gpioa_dir = _build_dir_mask("A", banks.get("A", {}))
    gpiob_dir = _build_dir_mask("B", banks.get("B", {}))
    driver.configure_bank_layout(gpioa_dir, gpiob_dir)

    presets_cfg = cfg.get("presets", {}) or {}
    presets: Dict[str, Dict[GPIOPin, bool]] = {}
    for preset_name, pins in presets_cfg.items():
        preset: Dict[GPIOPin, bool] = {}
        for pin_name, value in (pins or {}).items():
            preset[_parse_pin(pin_name)] = bool(value)
        presets[preset_name] = preset

    app_state = _app_state()
    app_state.driver = driver
    app_state.presets = presets
    try:
        yield
    finally:
        pass


app = FastAPI(title="MCP23017 GPIO API", lifespan=_lifespan)


@app.post("/gpio")
def set_gpio(name: str, value: bool) -> dict:
    """Set GPIO output level."""
    try:
        pin = _parse_pin(name)
    except ValueError as exc:
        return {"ok": False, "error": str(exc)}
    app_state = _app_state()
    app_state.driver.set_gpio(pin, value)
    return {"ok": True, "pin": name, "value": value}


@app.post("/presets/{name}")
def apply_preset(name: str) -> dict:
    """Apply a configured preset of GPIO states."""
    app_state = _app_state()
    preset = app_state.presets.get(name)
    if preset is None:
        return {"ok": False, "error": f"Unknown preset: {name}"}
    for pin, value in preset.items():
        app_state.driver.set_gpio(pin, value)
    return {"ok": True, "preset": name, "count": len(preset)}


def run() -> None:
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    run()
