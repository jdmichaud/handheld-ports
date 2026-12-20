# Adding a port to handheld-ports

This guide is for an AI assistant, or a person, asked to make a PortMaster package of a project
and list it in this catalogue. It covers what the program must do to run on the handhelds, what
the package holds, how the project publishes it, and how the catalogue picks it up. It comes from
the first port, ffnyz, whose files are in its repository's `packaging/portmaster` folder.

## How the pieces fit

The project's own repository builds the package, a zip, and attaches it to each of its GitHub
releases. This repository's `ports.txt` names the project's repository and the zip. Every day, and
whenever it is started from the Actions tab, the workflow here downloads the zip of the latest
release of each listed repository. When one has changed, it publishes a new release of the
catalogue with every zip and a `ports.json` that describes them. PortMaster reads that
`ports.json` through `030_handheld-ports.source.json`, lists the ports, installs them and offers
their updates.

Adding a project therefore takes three things: a step in the project that builds the zip, a
workflow in the project that publishes it, and one line in `ports.txt`.

## Ground rules

- Don't push, tag, publish a release or change a repository's settings. The user does these: say
  exactly what to run.
- The handhelds are the user's. Ask before running anything on one. When the user runs the steps
  on a device, give one step at a time and choose the next from what it shows.
- Never put a game's copyrighted data in the zip. A port that needs the player's own files says
  where they go.
- Ship the licence of every component in the zip.
- This repository is public: no personal paths, addresses or names in its files.

## Can the project run there?

A typical handheld has a 64-bit ARM processor (Cortex-A53 or A55), 1 or 2 GB of memory shared with
the GPU, a Mali GPU with OpenGL ES 2 or 3, a 640x480 screen (others are 720x720, 1280x720 and
more), gamepad buttons and no keyboard or mouse. The systems are custom firmwares such as ROCKNIX,
ArkOS, AmberELEC, muOS and Knulli. Most draw without a window system, through KMS/DRM. ROCKNIX
draws through Wayland (sway) and forces `SDL_VIDEODRIVER=wayland`; some of its images use Mesa's
Panfrost driver and others Mali's own driver.

Tell the user before writing anything if the project needs desktop OpenGL, a mouse, much more
memory than that, or a library that these systems lack.

## The program

1. **Processor.** Build for `aarch64-linux-gnu` with the generic ARMv8.0-A processor, never
   `-march=native`.
2. **glibc.** Link against glibc 2.28 or older. A program built on a current distribution needs
   that distribution's glibc and fails on older systems with "version `GLIBC_2.xx' not found".
   Zig does this with a target such as `aarch64-linux-gnu.2.28`, for its own code and for C
   through `zig cc`. Otherwise, build in a Debian 10 container, whose glibc is 2.28. Check the
   result with `objdump -T PROGRAM | grep -o 'GLIBC_[0-9.]*' | sort -uV | tail -1`.
3. **Libraries.** `readelf -d PROGRAM | grep NEEDED` should list only glibc's own libraries
   (libc, libm, libdl, libpthread, ld-linux). Any other library must either exist on every system
   or be shipped in the port's folder and found through `LD_LIBRARY_PATH`. PortMaster's own
   catalogue prefers ports that use the system's SDL. ffnyz builds SDL into its program instead,
   which avoids mismatched versions but leaves the next point to you.
4. **Libraries loaded at run time.** SDL opens the video and sound libraries at run time and
   requires the functions of the versions its build names. ffnyz's SDL was first built for
   libxkbcommon 1.13 and so required a function from 1.10. ROCKNIX's libxkbcommon is older, so
   SDL had no video: the screen stayed black and the port went back to the menu. SDL is now built
   for libxkbcommon 1.7, and ffnyz's packaging refuses a program that names that function.
5. **Kernel.** Anbernic's own firmware for the H700 runs Linux 4.9 and a Mali driver without KMS.
   ffnyz needs Linux 4.11 (for `statx`) and doesn't run there; the custom firmwares are newer.
6. **Screen.** Run full screen at the size SDL reports. Never assume 640x480, but keep text
   readable at that size.
7. **Input.** Read the gamepad through SDL's game controller API, with the mapping PortMaster
   gives in `SDL_GAMECONTROLLERCONFIG`. A program that reads only the keyboard gets keys from
   gptokeyb and a `.gptk` file that maps buttons to keys. gptokeyb also ends the program when
   Select and Start are held together, so save as the game goes.
8. **Files.** Write only inside the port's folder: point `XDG_DATA_HOME` and `XDG_CONFIG_HOME`
   at a folder there. That folder may be on a FAT or exFAT card, which holds no links and no
   permissions.
9. **Logs.** Write messages to standard output or standard error. The launch script copies them
   into `log.txt` in the port's folder, which is the first thing to read when a port fails.

## The package

```
<Title>.sh                  the launch script, which the system's menu lists
<port>/port.json            the description that PortMaster reads
<port>/README.md            how to install and play, for the player
<port>/gameinfo.xml         the entry in EmulationStation's list
<port>/<program>            the program, and any library it ships
<port>/licenses/<name>.txt  one licence file per component
<port>/gamedata/README.txt  only for a port that needs the player's files: what goes there
```

The zip is `<port>.zip`, and `port.json`'s `name` must be the same: the catalogue refuses a zip
whose description names another. `<port>` is short, lowercase letters and digits, and keeps the
same name in every release; pick one that PortMaster's own catalogue doesn't use. The launch
script and the program keep their executable bit in the zip. When PortMaster installs a port, it
extracts the zip over the existing files, so the player's files in the port's folder survive an
update. When it uninstalls one, it deletes the entries of `items`.

ffnyz's `port.json` is a good model:

```json
{
    "version": 4,
    "name": "ffnyz.zip",
    "items": ["Def Jam Fight for NY.sh", "ffnyz"],
    "items_opt": null,
    "attr": {
        "title": "Def Jam: Fight for NY",
        "porter": ["the ffnyz authors"],
        "desc": "What the port is, in a sentence or two.",
        "desc_md": null,
        "inst": "What the player must copy, and where.",
        "inst_md": null,
        "genres": ["action"],
        "image": {"screenshot": null, "covers": [], "thumbnail": null, "video": null},
        "rtr": false,
        "exp": false,
        "runtime": [],
        "reqs": ["power"],
        "arch": ["aarch64"],
        "min_glibc": "2.28"
    }
}
```

- `items` lists the zip's top-level entries.
- `genres` takes PortMaster's words: action, adventure, arcade, casino/card, fps, other,
  platformer, puzzle, racing, rhythm, rpg, simulation, sports, strategy, visual novel.
- `image` stays empty, because the catalogue publishes no pictures yet.
- `rtr` ("ready to run") is true when the port needs no files from the player.
- `exp` marks an experimental port.
- `reqs` lists what the device needs, in PortMaster's words, such as `power` for a demanding
  port or `2gb`. Leave it empty when unsure.
- `min_glibc` is the newest `GLIBC_` version that the program asks for (point 2 above).

`gameinfo.xml` is EmulationStation's entry:

```xml
<?xml version="1.0" encoding="utf-8"?>
<gameList>
  <game>
    <path>./<Title>.sh</path>
    <name><Title></name>
    <desc>The same sentence as port.json's desc.</desc>
    <genre>The genre</genre>
  </game>
</gameList>
```

## The launch script

This is ffnyz's script without what is particular to that game. Replace `PORT` with the port's
folder and `PROGRAM` with the program's file name. The script needs bash and Unix line endings.

```bash
#!/bin/bash
# Starts <Title> from PortMaster.

# PortMaster's folder, found as every port finds it.
XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}
if [ -d "/opt/system/Tools/PortMaster/" ]; then
  controlfolder="/opt/system/Tools/PortMaster"
elif [ -d "/opt/tools/PortMaster/" ]; then
  controlfolder="/opt/tools/PortMaster"
elif [ -d "$XDG_DATA_HOME/PortMaster/" ]; then
  controlfolder="$XDG_DATA_HOME/PortMaster"
else
  controlfolder="/roms/ports/PortMaster"
fi
source "$controlfolder/control.txt"
[ -f "$controlfolder/mod_$CFW_NAME.txt" ] && source "$controlfolder/mod_$CFW_NAME.txt"
get_controls

GAMEDIR="/$directory/ports/PORT"
cd "$GAMEDIR" || exit 1
> "$GAMEDIR/log.txt" && exec > >(tee "$GAMEDIR/log.txt") 2>&1
mkdir -p "$GAMEDIR/conf"

# Stops gptokeyb when the script ends, however it ends. Where PortMaster starts gptokeyb through
# sudo, $! is sudo's PID and sudo passes on no signal, so gptokeyb is stopped by its own PID.
gptokeyb_pid=""
cleanup() {
  if [ -n "$gptokeyb_pid" ]; then
    $ESUDO kill $(pgrep -P "$gptokeyb_pid" 2> /dev/null) "$gptokeyb_pid" 2> /dev/null
  fi
}
trap cleanup EXIT

export SDL_GAMECONTROLLERCONFIG="$sdl_controllerconfig"
$GPTOKEYB "PROGRAM" &
gptokeyb_pid=$!

# PortMaster's own steps around a game, in the versions that have them.
if type pm_platform_helper > /dev/null 2>&1; then
  pm_platform_helper "$GAMEDIR/PROGRAM"
fi
XDG_DATA_HOME="$GAMEDIR/conf" XDG_CONFIG_HOME="$GAMEDIR/conf" ./PROGRAM
status=$?
if type pm_finish > /dev/null 2>&1; then
  pm_finish
fi
exit $status
```

`control.txt` gives these:
- `$directory`: the folder of the roms, without its leading slash;
- `$ESUDO`: `sudo` where the script needs it, empty elsewhere;
- `$GPTOKEYB`: the command that starts gptokeyb;
- `$sdl_controllerconfig`: the gamepad's mapping;
- `$CFW_NAME`: the system's name;
- `get_controls`: the function that sets the gamepad's variables.

`pm_message`, `pm_platform_helper` and `pm_finish` exist only in recent versions of PortMaster,
hence the `type` checks. A keyboard-only program gives gptokeyb its mapping with
`$GPTOKEYB "PROGRAM" -c "$GAMEDIR/PORT.gptk" &`.

SDL's KMS/DRM driver opens `libgbm.so.1`, which some systems provide only as `libgbm.so`.
ffnyz's script creates a link with the expected name in a temporary folder, because the card may
not hold links, and adds that folder to `LD_LIBRARY_PATH`. Copy that block if the program uses
SDL on KMS/DRM.

## Building the zip

Make the zip with one command of the project, the same locally and in CI. ffnyz uses
`zig build portmaster -Dtarget=aarch64-linux-gnu -Doptimize=ReleaseFast`, which writes
`zig-out/portmaster/ffnyz.zip`. Its tool fills `arch` and `min_glibc` from the target and checks
the program. Another project can use a script that stages the files in a folder and zips them;
the `zip` command keeps the executable bits.

Before any test on a device:
- `unzip -l <port>.zip` shows the layout above.
- Run `python3 tools/make_ports_json.py --tag test --output <temporary file> <port>.zip` from this
  repository. It checks that the zip holds one `port.json` whose name is the zip's.
- The glibc and library checks of "The program" pass.

## Testing on a handheld

Ask the user which handheld to use, then go one step at a time:

1. Copy the zip into PortMaster's `autoinstall` folder and start PortMaster, which installs it.
   On ROCKNIX that folder is `roms/ports/PortMaster/autoinstall`. PortMaster starts from the
   Tools system, and ROCKNIX installs PortMaster itself the first time it starts.
2. Copy the player's files, if the port needs them. On ROCKNIX, `/storage/roms` is a separate
   mount, so moving a large file into it copies it and takes a while.
3. In EmulationStation, the port appears under Ports, after "Update gamelists" if that system was
   empty and therefore hidden.
4. Start it. If it goes back to the menu, read `ports/<port>/log.txt`. A black screen followed by
   the menu usually means that SDL found no video driver. A "GLIBC_2.xx not found" means the
   program needs a newer glibc, and "cannot open shared object file" a missing library.

Test on ROCKNIX and, if the user has one, on a system that draws through KMS/DRM.

## Publishing from the project

Add this workflow to the project as `.github/workflows/portmaster.yml`, with the toolchain's setup
and the build command. On a version tag such as `v1.2.0`, it publishes the zip as that tag's
release. A tag with a suffix, such as `v1.2.0-rc.1`, makes a prerelease, which GitHub never counts
as the latest release, so the catalogue skips it.

```yaml
name: PortMaster release

on:
  push:
    tags: ["v*"]

permissions:
  contents: write

jobs:
  release:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v7
      # Set up the toolchain here.
      - name: Build the PortMaster package
        run: BUILD COMMAND THAT WRITES dist/PORT.zip
      - name: Publish the release
        run: |
          prerelease=""
          case "$TAG" in *-*) prerelease="--prerelease" ;; esac
          gh release create "$TAG" dist/PORT.zip --title "$TAG" --verify-tag $prerelease
        env:
          GH_TOKEN: ${{ github.token }}
          TAG: ${{ github.ref_name }}
```

If the project already publishes releases with other files, attach the zip in its existing
workflow instead (`gh release upload "$TAG" dist/PORT.zip`).

If the project's repository is private, the catalogue reads it with the `PORTS_TOKEN` secret of
this repository. That is a fine-grained token with "Contents: Read-only" on the private
repositories it lists, so the user must add the new repository to the token's list, in GitHub's
Settings, Developer settings, Personal access tokens.

## Listing it in this catalogue

1. Add a line to `ports.txt`: `owner/repository <port>.zip`.
2. Add a row to the table in `README.md`: the port, the game, and what the player needs.
3. Once the project has a release with the zip, run `python3 tools/collect_ports.py --output
   <temporary folder>`. For a private repository, set `GITHUB_TOKEN` to a token that can read it.
   It downloads every listed zip and says which ones are new or changed.
4. Commit, following Conventional Commits.

## Handing over

Tell the user, in order:
- the commits made in each repository;
- the version tag to create and push in the project, for example `git tag -a v1.0.0 -m "<port>
  1.0.0"` and `git push origin master v1.0.0`;
- the project's release run to check in its Actions tab;
- the token to update, if the repository is private;
- to push this repository and start its Release workflow from the Actions tab, or wait for the
  daily run.
