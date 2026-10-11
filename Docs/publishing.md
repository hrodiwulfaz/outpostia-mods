# Publishing

You publish from inside the game, on the `My workshop` tab of the `Mods` screen. The game checks the mod, uploads
it and keeps the workshop item linked to your local copy.

This page describes the Steam Workshop. Steam must be running when the game starts.

## Before you publish

- **Your own name.** `name` in `mod.json` is yours and includes your author name. The game refuses the names of
  the starter template and of the examples in this repository. A published mod never changes its `name`.
- **A title** in `Localizations/en/mod.csv`. Without one the game does not publish. See
  [Texts and translations](localization.md).
- **A description** in the same file and **a preview image** set as `previewImage` in `mod.json`. The game
  publishes without them but warns you. A preview may be at most 1 MB.
- **Tags** from the list in [mod.json](mod-json.md).
- **A version** in `modVersion`.
- **Every mod yours requires is installed** on your machine. The game will not publish a mod whose requirement
  you do not have, because you cannot have tested with it.

## The My workshop tab

The tab lists every mod in your local mods folder and every workshop item you own.

| Status | Meaning |
| --- | --- |
| `Not published` | A local mod with no workshop item |
| `Published` | The workshop item matches your local copy |
| `Changed` | Your local copy differs from what is on the workshop. Its details say `Unpublished changes` |
| `Steam only` | Your item exists on the workshop but you have no local copy |
| `Not linked` | Your item was not published by the game and belongs to no local mod |
| `Duplicate` | Two of your items claim the same mod name |

Select a mod to see its checklist. Errors block publishing; warnings and information do not. When nothing is
left, the checklist starts with `Ready to publish`.

## Publish

Press `Publish...`. The dialog asks for:

- **Title** and **Description**: filled in from your English texts.
- **Visibility**: `Private`, `Friends only`, `Unlisted` or `Public`. A new item starts as `Private`.

Tags, the preview and the required mods are not in the dialog. They come from `mod.json`.

The first time you publish, Steam may ask you to accept the Workshop agreement. Until you do, the item stays
hidden; the game shows a line with a link.

Do not close the game while it uploads. The game asks before it exits during an upload.

## What gets uploaded

Everything in your mod's folder, except development files: files and folders whose name starts with a dot,
`*.import`, `*.uid`, `*.translation`, `*.meta`, `*.pdb`, `*.cs`, `*.csproj`, `*.sln`, `*.py` and `*.deps.json`.
A readme in your mod's folder is uploaded with it. Links inside the folder are refused.

## Required mods

Players who subscribe to your mod should get what it needs. The game turns your `dependencies` into the
workshop's required items. For each one it looks at the copy your game uses:

| The copy of the required mod that your game uses | Result |
| --- | --- |
| Built into the game, such as `Mod_Harmony` | Nothing to add: every player has it |
| The copy you subscribed to on Steam | Added as a required item |
| A local copy of a mod you published yourself | Added as a required item |
| Any other local copy | A warning: players will not get it automatically. Subscribe to it on Steam to link it |
| None, it is not installed | An error: install it first |

## Update

Change your local copy, raise `modVersion`, and start the game. The mod shows `Changed`. Press `Update...`, write
a change note and confirm.

An update keeps the item's visibility. It sends the title and the description only when you change them in the
dialog, so edits you made on the item's Steam page stay.

## Testing the workshop copy

After you publish and subscribe to your own item, you have two copies: your local one and Steam's. The local copy
loads by default.

To test what players get, select the mod on the `Installed` tab, pick the Steam copy in its details with
`Use this copy`, then `Apply and restart`. `My workshop` then says that the Steam copy is loaded and offers
`Use local copy` to switch back.

If you lose your local files, a `Steam only` row offers `Copy to local mods`.

## Updating without breaking players

- **Never change `name`.** A different name is a different mod.
- **Raise `modVersion` with every update.** Other mods may require a version of yours.
- **Keep `minGameVersion` at the game version your data is written for.** Raise it only after you have checked
  your mod against that game version.
- **Be careful with what saves contain.** A save records the mods it was made with, and the game compares them
  when the save is loaded. Before you remove or rename a definition, load a save that was made with the previous
  version of your mod.
- **A code mod can convert old data** with its own migrations. See [Code mods](code-mods.md).
- **A fork takes a new name** and lists the original in `replaces`. See [mod.json](mod-json.md).

## Two mods with one name

Names are not unique on the workshop. If another author's item already uses your name, the checklist warns you
before the first publish. Pick a name that includes your author name.

## Publishing from a script

The game has a command that does the same as the dialog. It is meant for build scripts.

Write the arguments into a JSON file. Use a file, because quoting JSON is unreliable in Windows shells, and write
paths with forward slashes:

```json
{
  "folder": "C:/work/my-mod",
  "changeNote": "Describe the change",
  "visibility": "private"
}
```

| Argument | Meaning |
| --- | --- |
| `folder` | Required. The mod folder to publish |
| `changeNote` | The change note of an update. A new item has none |
| `visibility` | `public`, `friends`, `unlisted` or `private`. Without it a new item is private and an update keeps its visibility |

Use absolute paths for the arguments file and for `folder`. A relative path starts from the game's folder, not
from the folder of your shell.

```powershell
& "<game folder>\Outpostia.exe" -- --outpostia-run publish-mod "@C:/work/publish.json" --outpostia-headless
```

`--outpostia-headless` tells the game that nobody is there to answer: it shows no dialog and never restarts
itself. Leave it out when you run the command by hand and want to see the game's dialogs.

The command prints the checklist, each upload stage and the result, then the game exits.

| Exit code | Meaning |
| --- | --- |
| `0` | Published |
| `1` | The game failed outside the command, or it was closed before the command finished |
| `2` | The command line is wrong: unknown command or argument, missing `folder`, arguments that are not one JSON object, no `mod.json` in the folder, unknown visibility |
| `3` | A mod failed while the game started, or the game would have had to restart |
| `10` | Checklist errors, or the Steam checks could not be completed |
| `11` | Steam is unavailable, Steam rejected the upload, or Steam did not answer in time |

The last line the command prints is fixed and not translated:

```
outpostia-result: {"command":"publish-mod","exitCode":0,"result":{"itemId":"123"}}
```

`result.itemId` is there whenever an item exists, also after a failure that left a created item.
`result.legalAgreementUrl` is there when Steam asks for its Workshop agreement. The game's log shares the same
output, so read the last line that starts with `outpostia-result: `.

`--outpostia-run help` lists every command with its arguments.
