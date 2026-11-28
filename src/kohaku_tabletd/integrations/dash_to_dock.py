"""Dash to Dock (and Ubuntu Dock): show the dock in tablet mode, and
optionally keep it always visible. Built in; each part is off until enabled
under Integrations in the settings window."""

from ..integration import GnomeExtensionOverride, GSettingsOverride

UUIDS = ("dash-to-dock@micxgx.gmail.com", "ubuntu-dock@ubuntu.com")
SCHEMA = "org.gnome.shell.extensions.dash-to-dock"
SCHEMA_DIRS = tuple(f"{base}/gnome-shell/extensions/{uuid}/schemas"
                    for base in ("~/.local/share", "/usr/share") for uuid in UUIDS)


# [doc:d2d-integration]
class DashToDock(GnomeExtensionOverride):
    """While folded: switch the extension on if it is off. Its own hide
    behaviour (e.g. intelligent autohide) is left as configured."""

    id = "dash-to-dock"
    title = "Show Dash to Dock in tablet mode"
    description = ("Turns the dock on if it is off, keeping its own autohide settings; "
                   "unfolding restores your setup")
    category = "dock"
    schema_id = SCHEMA
    schema_dirs = SCHEMA_DIRS
    overrides = {}
    extension_uuids = UUIDS


# [doc:d2d-pin]
class DashToDockPin(GSettingsOverride):
    """While folded: set dock-fixed, which turns off intelligent autohide so
    the dock stays visible and reserves its space. Builds on DashToDock."""

    id = "dash-to-dock-pin"
    title = "Keep the dock always visible"
    description = ("Turns off intelligent autohide in tablet mode; the dock reserves its "
                   "space so windows don't cover it")
    category = "dock"
    requires = "dash-to-dock"
    schema_id = SCHEMA
    schema_dirs = SCHEMA_DIRS
    overrides = {"dock-fixed": True}


INTEGRATIONS = [DashToDock, DashToDockPin]
