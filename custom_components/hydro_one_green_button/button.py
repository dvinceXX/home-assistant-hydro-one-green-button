"""Maintenance buttons for Hydro One Green Button statistics."""
from __future__ import annotations

from collections.abc import Awaitable, Callable

from homeassistant.components.button import ButtonEntity
from homeassistant.config_entries import ConfigEntry
from homeassistant.helpers.device_registry import DeviceInfo
from homeassistant.helpers.entity import EntityCategory
from homeassistant.helpers.entity_platform import AddEntitiesCallback
from homeassistant.helpers.update_coordinator import DataUpdateCoordinator
from homeassistant.core import HomeAssistant

from .const import DOMAIN


ResetCallback = Callable[[bool], Awaitable[None]]


def _device_info() -> DeviceInfo:
    """Return the shared Hydro One device information."""
    return DeviceInfo(
        identifiers={(DOMAIN, "hydro_one_account")},
        name="Hydro One Green Button",
        manufacturer="Hydro One",
        model="Green Button XML import",
    )


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
    async_add_entities: AddEntitiesCallback,
) -> None:
    """Set up Hydro One maintenance buttons."""
    coordinator: DataUpdateCoordinator = entry.runtime_data
    reset_callback: ResetCallback = coordinator.async_reset_statistics
    async_add_entities(
        [
            HydroOneResetButton(reset_callback, full_reset=False),
            HydroOneResetButton(reset_callback, full_reset=True),
        ]
    )


class HydroOneResetButton(ButtonEntity):
    """Button that rebuilds Hydro One historical statistics."""

    _attr_has_entity_name = True
    _attr_entity_category = EntityCategory.CONFIG
    _attr_device_info = _device_info()

    def __init__(self, reset_callback: ResetCallback, full_reset: bool) -> None:
        """Initialize the maintenance button."""
        self._reset_callback = reset_callback
        self._full_reset = full_reset
        self._attr_unique_id = (
            "full_reset_reimport" if full_reset else "reset_statistics"
        )
        self._attr_translation_key = (
            "full_reset_reimport" if full_reset else "reset_statistics"
        )
        self._attr_icon = (
            "mdi:database-refresh" if full_reset else "mdi:chart-box-refresh-outline"
        )

    async def async_press(self) -> None:
        """Run the selected maintenance operation."""
        await self._reset_callback(self._full_reset)
