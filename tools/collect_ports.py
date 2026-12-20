#!/usr/bin/env python3
"""Gathers the next release of this catalogue, if a port has changed.

Downloads the zip of every port of ports.txt from the latest release of its repository, and
compares them with the zips that the catalogue's current ports.json lists. When a zip is new,
changed or gone, the tool writes the release's ports.json beside the zips (make_ports_json.py),
under a new tag. The workflow .github/workflows/release.yml then publishes the folder.

A token in GITHUB_TOKEN, when set, is sent to GitHub: it raises GitHub's limit on requests and
gives access to the releases of private repositories. When the environment has a GITHUB_OUTPUT
file, as in GitHub Actions, the tool writes `changed` (true or false) and `tag` into it. In GitHub
Actions, an error also shows on the run's page.

Usage: collect_ports.py [--list ports.txt] [--output release]
"""

import argparse
import datetime
import hashlib
import json
import os
import pathlib
import sys
import urllib.error
import urllib.request

import make_ports_json

API = "https://api.github.com"


def fail(message):
    """Stops the tool with `message`, which GitHub Actions shows on the run's page too."""
    if os.environ.get("GITHUB_ACTIONS") == "true":
        print(f"::error::{message}", flush=True)
    sys.exit(message)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Stops at a redirection, which `get` follows without the token: the storage that GitHub
    redirects a download to refuses a request that carries one."""

    def redirect_request(self, request, fp, code, message, headers, new_url):
        return None


def get(url, accept="application/vnd.github+json"):
    """The body at `url` of GitHub's API, with the token if there is one; None if it is absent."""
    headers = {"Accept": accept, "X-GitHub-Api-Version": "2022-11-28"}
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    opener = urllib.request.build_opener(NoRedirect)
    try:
        with opener.open(urllib.request.Request(url, headers=headers)) as response:
            return response.read()
    except urllib.error.HTTPError as error:
        if error.code in (301, 302, 303, 307, 308):
            with urllib.request.urlopen(error.headers["Location"]) as response:
                return response.read()
        if error.code == 404:
            return None
        fail(f"{url}: GitHub answered {error.code} {error.reason}")


def latest_asset(repository, name):
    """The file `name` of the latest release of `repository` (owner/name), or None. GitHub
    answers that a private repository is not found when the token cannot read it."""
    release = get(f"{API}/repos/{repository}/releases/latest")
    if release is None:
        return None
    for asset in json.loads(release)["assets"]:
        if asset["name"] == name:
            return get(asset["url"], accept="application/octet-stream")
    return None


def read_list(path):
    """The (repository, zip) pairs of the list `path`: one port a line, blank lines and lines
    that start with # aside."""
    ports = []
    for number, line in enumerate(pathlib.Path(path).read_text().splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        fields = line.split()
        if len(fields) != 2 or not fields[1].endswith(".zip"):
            fail(f"{path}:{number}: expected a repository and a zip: owner/name port.zip")
        ports.append((fields[0], fields[1]))
    return ports


def catalogue_repository():
    """This catalogue's repository, owner/name: GitHub Actions names it, else make_ports_json."""
    return os.environ.get("GITHUB_REPOSITORY") or make_ports_json.REPOSITORY.split("github.com/")[1]


def set_output(**values):
    """Writes `values` into GitHub Actions' outputs of the step, when there is a file for them."""
    path = os.environ.get("GITHUB_OUTPUT")
    if path:
        with open(path, "a") as output:
            for key, value in values.items():
                output.write(f"{key}={value}\n")


def main():
    parser = argparse.ArgumentParser(description="Gather the next release of this catalogue.")
    parser.add_argument("--list", default="ports.txt", help="the list of ports (ports.txt)")
    parser.add_argument("--output", default="release", help="the release's folder (release)")
    args = parser.parse_args()

    ports = read_list(args.list)
    if not ports:
        print(f"{args.list} lists no port")
        set_output(changed="false")
        return
    folder = pathlib.Path(args.output)
    folder.mkdir(parents=True, exist_ok=True)
    zips = []
    for repository, name in ports:
        data = latest_asset(repository, name)
        if data is None:
            fail(
                f"{repository}: no {name} in its latest release, or no release at all;"
                " if the repository is private, PORTS_TOKEN must be able to read it"
            )
        path = folder / name
        path.write_bytes(data)
        zips.append(path)
        print(f"{repository}: {name}, {len(data)} bytes")

    current = latest_asset(catalogue_repository(), "ports.json")
    listed = {}
    if current is not None:
        for name, port in json.loads(current)["ports"].items():
            listed[name] = port["source"]["md5"]
    fetched = {path.name: hashlib.md5(path.read_bytes()).hexdigest() for path in zips}
    if fetched == listed:
        print("no port has changed since the latest release")
        set_output(changed="false")
        return

    tag = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d_%H%M")
    text = json.dumps(make_ports_json.ports_json(tag, zips), indent=4) + "\n"
    (folder / "ports.json").write_text(text)
    for name in sorted(set(fetched) | set(listed)):
        if name not in listed:
            print(f"{name}: new")
        elif name not in fetched:
            print(f"{name}: gone")
        elif fetched[name] != listed[name]:
            print(f"{name}: changed")
    print(f"release {tag} gathered in {folder}")
    set_output(changed="true", tag=tag)


if __name__ == "__main__":
    main()
