# handheld-ports

A catalogue of ports for [PortMaster](https://portmaster.games).

| Port | Game | You need |
| --- | --- | --- |
| ffnyz | Def Jam: Fight for NY | your own Xbox disc of the game (USA) |
| sorz | Streets of Rage | your own ROM of the 1991 Mega Drive cartridge |

## Install

Copy [`030_handheld-ports.source.json`](030_handheld-ports.source.json) into PortMaster's `config`
folder (on ROCKNIX: `roms/ports/PortMaster/config`) and restart PortMaster. The ports then appear
in its list, and their updates under Manage Ports. Keep the file's name: PortMaster deletes the
source files whose name contains "portmaster".

## Releases

Every day, a workflow downloads the zip of each port of `ports.txt` from the latest release of its
repository, and publishes a new release of the catalogue when one has changed. The Actions tab
starts it by hand, and turns its schedule back on after GitHub pauses it (60 days without
activity). If a port's repository is private, add a secret `PORTS_TOKEN` that can read it.
[PORTING.md](PORTING.md) explains how to package a project and add it.

To release by hand: `python3 tools/collect_ports.py`, then
`gh release create TAG release/* --title TAG` with the tag that it prints.
