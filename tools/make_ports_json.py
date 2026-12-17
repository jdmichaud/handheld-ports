#!/usr/bin/env python3
"""Writes the ports.json of a release of this catalogue.

PortMaster reads ports.json from the catalogue's latest release, the address in
030_handheld-ports.source.json. For each port's zip, ports.json gives the port's description, read
from the port.json inside the zip, with the zip's address in the release TAG, its md5 and its size.
Each zip's address names its own release rather than the latest one, so that a PortMaster still
holding an older ports.json downloads the zip whose md5 it expects.

Usage: make_ports_json.py --tag TAG [--output FILE] ZIP...
"""

import argparse
import hashlib
import json
import pathlib
import sys
import zipfile

REPOSITORY = "https://github.com/jdmichaud/handheld-ports"


def port_description(path, archive):
    """The port.json inside the zip, at its top or in the port's folder, as PortMaster finds it."""
    names = [
        name
        for name in archive.namelist()
        if name == "port.json" or (name.count("/") == 1 and name.endswith("/port.json"))
    ]
    if len(names) != 1:
        sys.exit(
            f"{path}: needs one port.json, at the top or in the port's folder; found {len(names)}"
        )
    description = json.loads(archive.read(names[0]))
    if description.get("name") != path.name:
        sys.exit(f"{path}: its port.json names {description.get('name')!r}, not the zip's name")
    return description


def ports_json(tag, paths):
    """The catalogue's ports.json for the zips `paths` of the release `tag`."""
    ports = {}
    for path in sorted(paths, key=lambda path: path.name):
        if path.name in ports:
            sys.exit(f"{path}: another zip of the release has the same name")
        data = path.read_bytes()
        with zipfile.ZipFile(path) as archive:
            description = port_description(path, archive)
        description["source"] = {
            "url": f"{REPOSITORY}/releases/download/{tag}/{path.name}",
            "md5": hashlib.md5(data).hexdigest(),
            "size": len(data),
        }
        ports[path.name] = description
    return {"ports": ports, "utils": {}}


def main():
    parser = argparse.ArgumentParser(
        description="Write the ports.json of a release of this catalogue."
    )
    parser.add_argument("--tag", required=True, help="the release's tag, such as 2026-12-18")
    parser.add_argument("--output", default="ports.json", help="the file to write (ports.json)")
    parser.add_argument(
        "zips", nargs="+", type=pathlib.Path, help="the zip of every port of the release"
    )
    args = parser.parse_args()
    for path in args.zips:
        if not path.is_file():
            sys.exit(f"{path}: no such file")
    text = json.dumps(ports_json(args.tag, args.zips), indent=4) + "\n"
    pathlib.Path(args.output).write_text(text)


if __name__ == "__main__":
    main()
