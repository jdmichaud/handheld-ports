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

## Making a release

Each release holds the zip of every port and the `ports.json` that lists them. PortMaster always
reads the `ports.json` of the latest release.

1. Put the zip of every port into a folder `release` (it is not committed). For ffnyz, the zip is
   `zig-out/portmaster/ffnyz.zip` from
   `zig build portmaster -Dtarget=aarch64-linux-gnu -Doptimize=ReleaseFast`.
2. Write the release's `ports.json`, naming the tag that the release will have:
   ```sh
   python3 tools/make_ports_json.py --tag 2026-12-18 --output release/ports.json release/*.zip
   ```
3. Publish the release with every file of the folder, for example with GitHub's `gh`:
   ```sh
   gh release create 2026-12-18 release/*.zip release/ports.json --title 2026-12-18
   ```

A new zip has another md5, which PortMaster shows as an update of the installed port.
