# Outpostia modding guide

How to make a mod for Outpostia, test it and publish it. You need the installed game and a text editor. Code mods
also need the .NET 10 SDK.

## Pages

| Page | What it covers |
| --- | --- |
| [Your first mod](first-mod.md) | From the starter template to a working mod in the game |
| [mod.json](mod-json.md) | Every field of the manifest |
| [Patching game data](patching.md) | Changing the game's JSON definitions, and adding your own |
| [Texts and translations](localization.md) | Your mod's title and description, new texts, new languages |
| [Code mods](code-mods.md) | C# mods with Harmony |
| [Publishing](publishing.md) | The `My workshop` tab, updates, and publishing from a script |
| [Troubleshooting](troubleshooting.md) | Where the logs are and what the usual mistakes look like |

## What a mod is

A mod is a folder with a `mod.json` file in it. Everything else is optional:

| In the folder | For |
| --- | --- |
| `mod.json` | The manifest: name, version, what the mod needs, its patches |
| `Localizations/` | Texts, one subfolder per language |
| `Patches/` | Patch files that change existing game data |
| Your own `*_props.json` files | New game data: items, recipes, creatures and so on |
| `lib/` | Compiled DLLs of a code mod |
| Images and other assets | Textures, the preview image |

A mod can be only JSON and images. Code is needed only when you want to change how the game behaves.

## Three folders you will use

**The game folder.** Where the game is installed. In Steam: right-click the game, `Manage`, `Browse local files`.
Its `Data` folder holds every JSON definition the game loads, as plain files you can open. Each folder in `Data`
has a `README.md` that explains its format. This guide links to those files instead of repeating them.

**Your local mods folder.** Where your own mods and manually installed mods live. Open it from the game: `Mods`,
`My workshop`, `Open local mods folder`. By default it is:

| System | Path |
| --- | --- |
| Windows | `%APPDATA%\Godot\app_userdata\Outpostia\mods` |
| Linux | `~/.local/share/godot/app_userdata/Outpostia/mods` |

**The logs folder.** `logs`, next to `mods` in the same user data folder. One file per game start.

## Where mods come from

The game loads mods from three places:

- built-in mods that ship with the game,
- mods from a store's workshop, such as the Steam Workshop,
- your local mods folder.

When the same mod exists in more than one place, your local copy wins, then the workshop copy, then the built-in
one. You can pick another copy in the mod's details on the `Installed` tab.

## Examples in this repository

| Folder | What it shows |
| --- | --- |
| `Mods/Examples/StarterTemplate` | An empty mod to start from |
| `Mods/Examples/ExampleJsonMod` | Every patch operation |
| `Mods/Examples/ExampleHarmonyMod` | A code mod with a Harmony patch |
| `Mods/Official/CottonHarvestMod` | A small real mod: a new item, a texture, a recipe and two patches |
