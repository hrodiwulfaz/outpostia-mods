# Troubleshooting

## Where to look

**The `Installed` tab.** A mod with a problem has a warning or error icon. Select it: its details say what is
wrong in a full sentence.

**The log.** The `logs` folder is next to your local mods folder, in the game's user data folder:

| System | Path |
| --- | --- |
| Windows | `%APPDATA%\Godot\app_userdata\Outpostia\logs` |
| Linux | `~/.local/share/godot/app_userdata/Outpostia/logs` |

Each game start writes one file. Open the newest and search for your mod's `name`.

## The mod is missing from the list, or listed as invalid

| Cause | Fix |
| --- | --- |
| `mod.json` lies directly in the mods folder | Put the mod into its own folder inside the mods folder |
| The mod's folder is inside another mod's folder | Move it out. A mod cannot contain another mod |
| `mod.json` is not valid JSON | Check commas, quotes and brackets. The log names the file |
| `name` is missing or not allowed | See the rules for `name` in [mod.json](mod-json.md) |

## The mod is listed with an error

Select it and read its details. Usual causes:

- a field of `mod.json` has the wrong shape, for example a version that is not numbers and dots,
- a `targetFieldQuery` or `arrayElementQuery` that cannot be read as JSONPath,
- a patch without `propertiesNamePattern` or `targetFieldQuery`, or with an unknown `operation`,
- a DLL that cannot be loaded.

## The mod is enabled but did not load

At start the game lists such mods under `Mods not loaded` and says why:

| Reason | What to do |
| --- | --- |
| A required mod is not installed | Install it. For workshop mods the dialog offers `Find on Steam` |
| A required mod is disabled | The dialog offers `Enable and restart` |
| A required mod has the wrong version | Install a version inside the range the mod asks for |
| It is replaced by another enabled mod | Only one of an original and its replacement runs |
| It is incompatible with another enabled mod | Disable one of them |

## A patch does nothing

`Add`, `Replace` and `Remove` give no warning when they match nothing. Go through this list:

1. `propertiesNamePattern` matches the `name` inside the JSON, not the file name.
2. Upper and lower case matter, in the pattern and in field names.
3. Without `^` and `$` a pattern matches anywhere in a name: `Layer` also matches `Tile_Map_Layer_Wall`.
4. The query must fit the definition as it is in the game's `Data` folder now. Open the file and follow the path
   by hand.
5. An array operation does not work on an object, and the other way round.
6. Another mod that loads after yours may change the same field. See "Order" in [Patching game data](patching.md).
7. You changed the file but did not restart the game.

### See what each patch did

When the list does not help, the game can write to the log what every patch of every enabled mod did. Create the
file `config.json` in the game's user data folder, the one that holds `logs`. If the file is already there, add
the two entries to its `configs` list.

```json
{
  "enabled": true,
  "configs": [
    {
      "class": "Outpostia.Data.Config.Configs.ConfigDebug",
      "fields": { "Enabled": true }
    },
    {
      "class": "Outpostia.Data.Config.Configs.ConfigDebug+Logging",
      "fields": { "PropertyPatches": true }
    }
  ]
}
```

Restart the game, open the newest log and search for `property patch`. Every patch has a line like this one,
which names the mod, the name pattern, the operation and the query:

```
Mod_CottonHarvestMod: property patch '^Recipes_Crafting_Tailoring' (Add at '$.recipes') changed 1 definition(s): 'Recipes_Crafting_Tailoring'.
```

| The line ends with | Meaning |
| --- | --- |
| `changed 2 definition(s): 'A', 'B'.` | The patch changed these definitions |
| `matched 1 definition(s) without changing anything: 'C'.` | The name pattern fits `C`, but `C` stayed as it was |
| `matched no definition.` | The name pattern fits no definition |

A definition stays as it was when the query found nothing in it, when it already had that value, or when the
patch failed on it. One patch can have the first and the second line together.

`Enabled` is the game's main debug switch. It also starts the game's debug console, which can be reached only
from your own computer. Take the two entries out again when you are done.

## A patch was switched off

A name pattern or a query that takes more than 10 seconds on one definition is switched off until the game is
restarted, and the mod gets a warning. This happens with regular expressions that try a very large number of
combinations, such as nested repeats like `(a+)+`. Make the expression simpler.

## My text shows as a key

When the game shows `Mod_YourName_Example` instead of a title:

- The key in the CSV must be exactly the `name` from `mod.json`, with the same upper and lower case.
- For a mod that is not enabled, the title and the description must be in `Localizations/en/mod.csv`, with the
  file name in lower case.
- A line with a broken quote can make the game skip the whole file. Check that every `"` inside a text is
  doubled.

## The game asks about a mod at start

**`A mod did not finish loading`.** The last start ended while that mod was loading, for example because the game
crashed. `Start without it` disables the mod and the mods that depend on it. `Try again` loads everything as
before.

**A mod failed during startup.** When the code of a mod fails while it starts, the game starts again without that
mod and the mods that depend on it.

In both cases the log of the failed start says what happened.

## A changed mod is not updated in the game

- Mods are loaded when the game starts. Restart after every change.
- When you have a local copy and a workshop copy of the same mod, check which one is loaded: select the mod on
  the `Installed` tab and look at its copies. The local copy loads unless you chose another one.

## Publishing is blocked

The checklist on the `My workshop` tab names the reason. See [Publishing](publishing.md).

| Message | Meaning |
| --- | --- |
| `Steam unavailable. Start Steam, then restart.` | Steam was not running when the game started |
| `... is a reserved template or example name` | Change `name` in `mod.json` |
| `Required mod ... isn't installed` | Install the mod yours depends on |
| `Two of your Steam items use the name ...` | Remove one of the two items on Steam |
| `Add a translated title to this mod's own English localization.` | Add a line for your `name` to `Localizations/en/mod.csv` |
| `The preview image is too large` | Use an image of at most 1 MB |
| `The mod has invalid, duplicate, or too many tags` | Check `tags` against the list in [mod.json](mod-json.md) |
