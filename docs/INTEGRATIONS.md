# Integrations

Integrations adjust docks, launchers or the desktop while the device is
**folded into tablet mode** (hinge position, not the manual zoom toggle), and
undo it when it is unfolded. Each one is a switch under **Integrations** in
the Tablet Mode settings window, off until you turn it on.

The daemon saves what an integration changed, so your own settings come back
when you unfold, log out, or after a crash or reboot in tablet mode.

## Included

All included integrations come with the default install and are off until
you switch them on. If the program they target isn't installed, the switch
says so and stays inactive.

| Integration | What it does |
|---|---|
| Show Dash to Dock in tablet mode (also Ubuntu Dock) | Switches the extension on while folded if it is off, so you can have a dock in tablet mode only. Its own hide behaviour, e.g. intelligent autohide, stays as configured in Dash to Dock. Needs the extension installed, e.g. `sudo dnf install gnome-shell-extension-dash-to-dock`. |
| Keep the dock always visible | Optional, on top of the one above: sets `dock-fixed` while folded, which turns off intelligent autohide and reserves the dock's space so maximized and tiled windows stop at its edge. |

## Writing one

An integration is a Python module with an `INTEGRATIONS` list of
`Integration` subclasses. Put it in either place:

- `~/.local/share/kohaku-tabletd/integrations/<name>.py` for a local one
- `src/kohaku_tabletd/integrations/<name>.py` to contribute it; it then
  ships with the default install like the others

Then `systemctl --user restart kohaku-tabletd`. Broken plugins are skipped and
logged (`journalctl --user -u kohaku-tabletd`).

### GSettings-based (most docks and launchers)

```python
from kohaku_tabletd.integration import GSettingsOverride


class BigIcons(GSettingsOverride):
    id = "my-dock-big-icons"            # stable, stored in your config
    title = "Bigger dock icons"
    description = "Larger icons are easier to tap"
    category = "dock"                   # dock, launcher or desktop
    schema_id = "org.gnome.shell.extensions.dash-to-dock"
    # only needed when the schema ships inside an extension:
    schema_dirs = ("~/.local/share/gnome-shell/extensions/dash-to-dock@micxgx.gmail.com/schemas",)
    overrides = {"dash-max-icon-size": 64}


INTEGRATIONS = [BigIcons]
```

The helper saves the current values when tablet mode starts and restores them
afterwards; it reports "not installed" if the schema can't be found.

### GNOME Shell extensions

For an extension that should run only in tablet mode, use
`GnomeExtensionOverride`: same as above plus `extension_uuids`. It switches the
extension on while folded if it was off, and off again afterwards.

```python
from kohaku_tabletd.integration import GnomeExtensionOverride


class TabletPanel(GnomeExtensionOverride):
    id = "my-panel"
    title = "Show my panel in tablet mode"
    category = "desktop"
    schema_id = "org.gnome.shell.extensions.my-panel"
    overrides = {"autohide": False}
    extension_uuids = ("my-panel@example.com",)


INTEGRATIONS = [TabletPanel]
```

### Building on another integration

Set `requires = "<other id>"` to make a switch that only takes effect while
that integration is enabled too (e.g. an extra tweak for a dock). The
settings window shows it as "Needs …" otherwise.

### Anything else

Subclass `Integration` and implement:

- `available()` → `(ok, reason)`; `reason` is shown in the settings window
- `enter()` → applies the change and returns what is needed to undo it
  (JSON-serialisable; it is saved to disk)
- `leave(saved)` → undoes it with that data

Both run inside the daemon: keep them quick and raise an exception on failure.
That works for other desktops too, e.g. calling a panel's D-Bus API or a
command-line tool.
