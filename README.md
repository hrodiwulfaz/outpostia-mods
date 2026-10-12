# Outpostia mods

Official mods, examples and a starter template for Outpostia, with the tool that packages them. Each package has a
`Content/mod.json` and, when it contains code, one project under `Source/`.

Everything in this repository is under the MIT License (`LICENSE`), except:
- the Outpostia name and logo and all art (images, textures, audio): all rights reserved;
- the third-party libraries that the Harmony package redistributes: they keep their own licenses, listed in
  `Mods/Official/0Harmony/Content/THIRD-PARTY-NOTICES.md`.

## Modding guide

New to modding Outpostia? Start with the [guide](Docs/README.md): a first mod step by step, every `mod.json` field,
patches, texts and translations, code mods, publishing and troubleshooting.

## Packages

| Directory | Purpose |
| --- | --- |
| `Mods/Examples/StarterTemplate` | Empty mod to start your own from |
| `Mods/Examples/ExampleJsonMod` | JSON patch examples |
| `Mods/Examples/ExampleHarmonyMod` | Harmony postfix logging after active mods initialize |
| `Mods/Official/0Harmony` | Harmony runtime and its dependencies |
| `Mods/Official/CottonHarvestMod` | Cotton and cloth content mod |
| `Mods/Fixtures/` | Test packages of the game's own Workshop tests |

## Start a mod

`Mods/Examples/StarterTemplate` is an empty mod: a `mod.json` and one text file. Copy its `Content` folder into the
`mods` folder of the game's user data directory under a folder name of your own. Then change `name` in `mod.json`
and the two keys in `Localizations/en/mod.csv` to your own, for example `Mod_<Author>_<Mod>`. Do this first: the
game refuses to publish a mod that still has the template's name, and a published mod never changes its `name`.
[Your first mod](Docs/first-mod.md) goes through this step by step.

`StarterTemplate.zip` in the top folder is the same template, packed for the game's `Install local mod`,
`From archive…`.

## Build packages

The package command takes an explicit list and requires a new output directory:

```powershell
python Tools/package.py Mods/Examples/StarterTemplate --output artifacts/template --zip
python Tools/package.py Mods/Official/0Harmony Mods/Examples/ExampleHarmonyMod --output artifacts/harmony-example --game-dir "<Outpostia install>"
```

Each output subdirectory is a complete runtime mod. Copy it to the game's user `mods` directory to install it.
`--zip` also writes `<Package>.zip` next to it, with `mod.json` at the archive root, for the game's local install
from an archive. Building never deploys into the game or changes `Content/`. To rebuild, choose a new output
directory or remove the previous generated package yourself.

A package without code needs nothing else. A code mod is compiled against the game's `Outpostia.dll` and needs the
.NET 10 SDK. Tell the tool where the game is in one of three ways:

| Option | Environment variable | Points at |
| --- | --- | --- |
| `--game-dir` | `OUTPOSTIA_GAME_DIR` | An installed game; the DLL is in its `data_Outpostia_*` folder |
| `--game-project` | `OUTPOSTIA_PROJECT_DIR` | A game source checkout, built in Debug |
| `--game-build` | | The folder that holds `Outpostia.dll`; overrides the other two |

The example project accepts the same three as `-p:OutpostiaGameDir=`, `-p:OutpostiaProjectDir=` and
`-p:OutpostiaBuildDir=`, or the two environment variables, so `dotnet build` works on it directly.

Code projects are published in Release mode. Only published DLLs and runtime content enter packages. Development
files are excluded exactly as the game excludes them from Workshop uploads
(`ConfigModding.PublishingDevelopmentFileExclusions`): hidden entries, Godot import and translation artifacts,
debug symbols, sources, project files and `*.deps.json`, matched case-insensitively, with a matching
directory excluding everything beneath it. Every selected package's dependencies must also be selected.

For source-only iteration, run `dotnet build OutpostiaMods.sln`. For a distributable mod, use
`Tools/package.py`. `dotnet publish` by itself produces compiler output rather than a mod package.

The Harmony example omits `dllFiles` so the game discovers `lib/*.dll`. An explicit empty
`dllFiles` list loads no DLLs. The official Harmony runtime DLLs are tracked dependencies;
compiled example DLLs belong only in ignored build/package output.

## Publish to the Workshop

[Publishing](Docs/publishing.md) describes publishing from inside the game. This section is the same thing from a
script.

Packages are built with `Tools/package.py` and published through the game's own `publish-mod` CLI command,
the same publish method as the game's My workshop tab. There is no second uploader in this repository: the game
checks the package, writes its tags, the `ModName` and `Replaces` labels, the developer metadata, and the required
items it derives from the installed copies that satisfy each dependency (built-in mods such as `Mod_Harmony` need
none), and uploads through the running Steam desktop client. The desktop client must be logged in as the account that
owns the item. The game links a package to its Workshop item by the `ModName` label, so no item IDs are stored here.

Build the package, write the command's arguments into a JSON file, then publish the output folder. The arguments are
one JSON object: `folder` (required), `changeNote`, and `visibility` (`public`, `friends`, `unlisted`, or `private`;
a new item defaults to private and an update keeps its visibility when it is left out). Use a file, because quoting
JSON is unreliable in Windows shells, and write paths with forward slashes.

Use absolute paths for the arguments file and for `folder`. A relative `@` path and a relative `folder` start from
the game's working directory, not from the folder of your shell or of the arguments file: an exported game uses the
folder of its executable.

`publish.json` (here this repository is in `C:/work/outpostia-mods`):

```json
{
  "folder": "C:/work/outpostia-mods/artifacts/my-mod/MyMod",
  "changeNote": "Describe the change"
}
```

```powershell
& "<Outpostia install>\Outpostia.exe" -- --outpostia-run publish-mod "@C:/work/outpostia-mods/publish.json" --outpostia-headless
```

`--outpostia-headless` tells the game that nobody is there to answer: it shows no dialog and never restarts itself.
Leave it out when you run the command by hand and want to see the game's startup dialogs.

The command prints the readiness checklist, each upload stage, and the result, then the game exits:

| Exit code | Meaning |
|---|---|
| `0` | Published |
| `1` | The game failed outside the command, or it was closed before the command finished |
| `2` | Command line wrong: unknown command or argument, missing `folder`, arguments that cannot be read as one JSON object, extra command input, no `mod.json` in the folder, unknown visibility |
| `3` | A mod failed while the game started, or the game would have had to restart. Any other failed start is `1` |
| `10` | Checklist errors or incomplete Steam checks |
| `11` | Steam unavailable, Steam rejected the upload, or Steam did not answer in time |

The last line the command system prints is fixed and not translated, for scripts:
`outpostia-result: {"command":"publish-mod","exitCode":0,"result":{"itemId":"123"}}`. `result.itemId` is there
whenever an item exists, also after a failure that left a created item; `result.legalAgreementUrl` is there when Steam
asks for its Workshop agreement. The game log shares standard output, so read the last line that starts with
`outpostia-result: `. `& "<Outpostia install>\Outpostia.exe" -- --outpostia-run help` lists every command with its
arguments.

## For maintainers

Official describes ownership, not automatic inclusion. The game repository's `Tools/Release/mods.json` pins this
repository to a full commit SHA and selects packages for both Steam and portable releases. Examples and fixtures
are not bundled.

From the game checkout, run `python Tools/Release/sync_bundled_mods.py` to bring its pinned bundled mods up to
date. During coordinated uncommitted work, pass `--source <mods-checkout>`. Release packaging always uses the
pinned commit.

From a game source checkout, the `publish-mod` command runs through the Godot editor binary. Godot's `--path`
changes the working directory to the game project folder, so relative paths start there:

```powershell
python Tools/package.py Mods/Official/0Harmony Mods/Fixtures/SteamWorkshopDiscoveryFixture --output artifacts/discovery
& $env:GODOT_BIN --path $env:OUTPOSTIA_PROJECT_DIR -- --outpostia-run publish-mod "@C:/work/outpostia-mods/publish.json" --outpostia-headless
```

The Harmony runtime and the two fixtures under `Mods/Fixtures/` are private Workshop items; developer access also
depends on Steamworks Workshop visibility and item permissions. Publish the same runtime packages used by release
gathering, retaining the same mod identities. Installing a Workshop copy must not load a second instance of an
already bundled mod.

`StarterTemplate.zip` is built from `Mods/Examples/StarterTemplate` with `Tools/package.py --zip`. Build it again
and replace the committed file whenever the template changes; a test fails while the two differ.

Set `OUTPOSTIA_PROJECT_DIR` to the game checkout so the exclusion parity and fixture byte-identity tests run instead
of being skipped:

```powershell
$env:OUTPOSTIA_PROJECT_DIR = "<game checkout>"
python -m unittest discover -s Tools/tests -v
dotnet build OutpostiaMods.sln
```
