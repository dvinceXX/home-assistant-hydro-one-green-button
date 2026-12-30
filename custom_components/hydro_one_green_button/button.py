"""Maintenance buttons for Hydro One Green Button statistics."""
from __future__ import annotations

from collections.abc import Awaitable, Callable
import asyncio

from homeassistant.components import persistent_notification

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
        self._armed_until = 0.0

    async def async_press(self) -> None:
        """Require a second press to confirm this destructive operation."""
        now = asyncio.get_running_loop().time()
        notification_id = f"{DOMAIN}_{self._attr_unique_id}_confirmation"
        if now > self._armed_until:
            self._armed_until = now + 30
            operation = (
                "FULL RESET and reimport all XML files"
                if self._full_reset
                else "reset and rebuild the Hydro One statistics"
            )
            persistent_notification.async_create(
                self.hass,
                f"Press **{self.name}** again within 30 seconds to {operation}. "
                "No data has been changed yet.",
                title="Confirm Hydro One maintenance",
                notification_id=notification_id,
            )
            return

        self._armed_until = 0.0
        persistent_notification.async_dismiss(self.hass, notification_id)
        await self._reset_callback(self._full_reset)
