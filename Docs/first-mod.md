# Your first mod

This page takes you from the empty starter template to a mod that changes one value in the game.

## 1. Get the starter template

Download [`StarterTemplate.zip`](../StarterTemplate.zip?raw=true). It is in the top folder of this repository.

In the game open `Mods`, then the `Get mods` tab, then `Install local mod`, `From archive…`, and pick the ZIP.
The game copies it into your local mods folder.

You can also copy by hand: put the `Content` folder of `Mods/Examples/StarterTemplate` into your local mods
folder under a folder name of your own.

## 2. Rename it first

Open your local mods folder (`Mods`, `My workshop`, `Open local mods folder`) and open the template's `mod.json`
in a text editor:

```json
{
  "name": "Mod_StarterTemplate",
  "description": "ModDescription_StarterTemplate",
  "minGameVersion": "0.2.9",
  "modVersion": "1.0",
  "dllFiles": [],
  "dependencies": [],
  "propertyPatches": []
}
```

Change `name` and `description` to your own. Put your author name into `name`, so that it does not clash with
somebody else's mod:

```json
  "name": "Mod_YourName_CheapCats",
  "description": "ModDescription_YourName_CheapCats",
```

Do this before anything else, for two reasons:

- The game refuses to publish a mod that still has the template's name.
- A published mod never changes its `name`. The name is how the game, saves and other mods know your mod.

The folder may have any name. The game identifies a mod by `name` in `mod.json`, not by its folder.

## 3. Give it a title

Open `Localizations/en/mod.csv` in the same folder. It has one line for the title and one for the description.
The first value on each line must be exactly the `name` and the `description` from `mod.json`:

```csv
Mod_YourName_CheapCats,Cheap cats
ModDescription_YourName_CheapCats,Makes cats cheaper.
```

## 4. Change something

Game data is JSON. Every definition has a `name`. A mod changes a definition with a patch: it says which
definition, which field, and what to do.

Open the game folder and look at `Data/Entities/Characters/Animals/Cat_props.json`. Near the top it has:

```json
  "name": "Entity_Character_Animal_Cat",
  "cost": 1000,
```

Add a patch to your `mod.json` that replaces that value:

```json
  "propertyPatches": [
    {
      "propertiesNamePattern": "^Entity_Character_Animal_Cat$",
      "operation": "Replace",
      "targetFieldQuery": "$.cost",
      "targetFieldValue": 100
    }
  ]
```

- `propertiesNamePattern` picks the definition by its `name`. It is a regular expression; `^` and `$` make it
  match the whole name and nothing else.
- `targetFieldQuery` points at the field inside that definition.
- `operation` and `targetFieldValue` say what to do with it.

[Patching game data](patching.md) explains all of this.

## 5. Enable it

Start the game and open `Mods`. On the `Installed` tab tick your mod, then press `Apply and restart`. The game
restarts with the mod loaded.

Mods are loaded when the game starts. After you change a file of your mod, restart the game to see the change.

## 6. Check it

Open `Mods` again. Your mod is on the `Installed` tab with its title, enabled, and without a warning or error
icon. If it has one, select the mod: its details say what is wrong. [Troubleshooting](troubleshooting.md) lists
the usual causes.

A patch that matches nothing gives no warning, so also check the result in the game.

## Next

- More patch operations and your own definitions: [Patching game data](patching.md)
- A preview image, tags and requirements: [mod.json](mod-json.md)
- Sharing it: [Publishing](publishing.md)
