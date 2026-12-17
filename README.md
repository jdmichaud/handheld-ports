# handheld-ports

A catalogue of ports for [PortMaster](https://portmaster.games), the launcher of games on Linux
handhelds. PortMaster lists its ports beside its own, installs them, and offers their updates.

| Port | Game | What you need |
| --- | --- | --- |
| ffnyz | Def Jam: Fight for NY | your own Xbox disc of the game (USA) |

## Adding the catalogue to PortMaster

Copy [`030_handheld-ports.source.json`](030_handheld-ports.source.json) into PortMaster's `config`
folder, beside its own `020_portmaster.source.json`. On ROCKNIX, that folder is
`roms/ports/PortMaster/config`. Keep the file's name: when PortMaster upgrades its settings, it
deletes the source files of that folder whose name holds "portmaster".

Then start PortMaster. The ports of the catalogue are listed with the others, and an update of an
installed port shows under Manage Ports, where Reinstall installs it. If PortMaster says that it
is unable to find a source for a port, quit it and start it again.

## Releases

The workflow `.github/workflows/release.yml` makes the releases, every day and whenever it is
started from the Actions tab. It downloads the zip of every port of `ports.txt` from the latest
release of the port's repository. When a zip is new, changed or gone since the catalogue's latest
release, it publishes a new release, named after the time, with every zip and their `ports.json`
(`tools/collect_ports.py` and `tools/make_ports_json.py`). Each zip's address in `ports.json`
names its own release, so a PortMaster that still holds an older list downloads the zip that the
list describes.

To add a port, add a line to `ports.txt`: the repository whose releases hold the port's zip, and
the zip's name. If one of those repositories is private, add to this repository a secret
`PORTS_TOKEN`, a token that can read its releases.

GitHub turns off the daily run of a public repository after 60 days without activity; the Actions
tab turns it on again.

To gather a release by hand, run `python3 tools/collect_ports.py`: it leaves the zips and
`ports.json` in `release`, and prints the tag to publish them under, for example with
`gh release create TAG release/* --title TAG`.
