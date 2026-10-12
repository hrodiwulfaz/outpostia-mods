# Patching game data

The game's content is JSON: items, creatures, recipes, tiles and the rest. A mod changes existing definitions
with patches and adds new ones with its own files.

## Finding what to change

Open the game folder. Its `Data` folder holds every definition as a plain file, in files named `*_props.json`.
Each definition has a `name`, and that name is how everything refers to it.

Each folder in `Data` has a `README.md` that explains what its fields mean, for example
`Data/Entities/README.md` or `Data/Recipes/README.md`.

## A patch

```json
{
  "propertiesNamePattern": "^Entity_Character_Animal_Cat$",
  "operation": "Replace",
  "targetFieldQuery": "$.cost",
  "targetFieldValue": 100
}
```

| Field | Meaning |
| --- | --- |
| `propertiesNamePattern` | A regular expression matched against the `name` of each definition |
| `operation` | `Add`, `Replace`, `Remove`, `InsertBefore` or `InsertAfter` |
| `targetFieldQuery` | A JSONPath to the field inside the matched definition |
| `targetFieldValue` | The value to add or replace. `Remove` needs none |
| `arrayElementQuery` | For `InsertBefore` and `InsertAfter`: a JSONPath, run on the target array, that finds the element to insert next to |

A patch never creates or deletes a definition. It only changes fields of definitions that exist.

## Where patches go

Directly in `mod.json`:

```json
"propertyPatches": [
  { "propertiesNamePattern": "...", "operation": "...", "targetFieldQuery": "..." }
]
```

Or in separate files that `mod.json` lists:

```json
"propertyPatchFiles": ["Patches/Animals.json", "Patches/Recipes.json"]
```

Each patch file has the same list inside:

```json
{
  "propertyPatches": [
    { "propertiesNamePattern": "...", "operation": "...", "targetFieldQuery": "..." }
  ]
}
```

A patch file needs no `name`. Do not call a patch file `*_props.json` or `*_properties.json`: files with those
names are loaded as definitions.

## The name pattern

`propertiesNamePattern` matches the `name` inside the JSON, not the file name. It is a regular expression, so it
matches anywhere in the name unless you anchor it:

| Pattern | Matches |
| --- | --- |
| `^Entity_Character_Animal_Cat$` | That one definition |
| `^Entity_Character_Animal_` | Every definition whose name starts that way |
| `Layer` | Every name that contains `Layer`, also `Tile_Map_Layer_Wall` |

One patch with a wide pattern changes many definitions at once.

## JSONPath

`targetFieldQuery` is a JSONPath. `$` is the matched definition.

| Query | Points at |
| --- | --- |
| `$` | The definition itself. Works with `Add` only |
| `$.cost` | A field |
| `$.animalComp.fightBackChance` | A field inside an object |
| `$.layers[0]` | The first element of an array |
| `$.layers[*]` | Every element of an array |
| `$..hiddenBelowCamera` | Every field with that name, at any depth |
| `$.layers[?(@.name == 'Layer_Map_Wall')]` | The elements of an array whose `name` has that value |
| `$.layers[?(@ == 'Layer_Map_UI')]` | The elements of an array of plain values that equal that value |

In a filter `@` is the element being tested. Filters support `==`, `!=`, `>`, `<` and the like. Field names are
case-sensitive.

## Operations

**`Add`** adds to the target. If the target is an object, the fields of the value are added to it. If the target
is an array, the value is appended.

```json
{
  "propertiesNamePattern": "^Entity_Character_Animal_Cat$",
  "operation": "Add",
  "targetFieldQuery": "$.produceComp.produce.ProduceType_Butcher",
  "targetFieldValue": { "name": "Entity_Item_Resource_Animal_Leather", "amount": 1 }
}
```

**`Replace`** replaces the target's value. The target can be a single value, an object or a whole array.

```json
{
  "propertiesNamePattern": "^Entity_Character_Animal_Cat$",
  "operation": "Replace",
  "targetFieldQuery": "$.produceComp.produce.ProduceType_Butcher[?(@.name == 'Entity_Item_Resource_Animal_Meat_RawMeat')].amount",
  "targetFieldValue": 10
}
```

**`Remove`** removes a field from an object or an element from an array.

```json
{
  "propertiesNamePattern": "^Entity_Character_Animal_Dog$",
  "operation": "Remove",
  "targetFieldQuery": "$.produceComp.produce.ProduceType_Butcher[?(@.name == 'Entity_Item_Resource_Waste_BioWaste')]"
}
```

**`InsertBefore`** and **`InsertAfter`** put a new element next to an existing one in an array.
`targetFieldQuery` points at the array and `arrayElementQuery` finds the neighbour inside it.

`Mods/Examples/ExampleJsonMod` in this repository has a working patch for every operation.

## Order

- Enabled mods are patched in load order. Inside one mod the patches in `mod.json` come first, then the patch
  files in the order `mod.json` lists them, and each file's patches from top to bottom.
- A later patch sees the result of the earlier ones.
- When two mods `Replace` the same field, the later mod wins. `Add` merges instead: arrays grow and objects get
  the new fields.
- To make sure your mod is patched after another one, list that mod in `dependencies`, or in `loadAfter` when
  you do not require it. See [mod.json](mod-json.md).

## Adding your own definitions

A patch cannot add a new definition. For new content put your own `*_props.json` files into your mod, in any
folder:

```
MyMod/
  mod.json
  Entities/
    Cotton_props.json
    Cotton_texture.png
  Localizations/en/mod.csv
```

Every definition needs a `name` that nothing else uses. Start from a definition of the game that is close to what
you want, copy it, and give it a new name. The `README.md` of the matching folder in the game's `Data` explains
the fields.

Refer to files of your own mod as `mods://<your mod name>/<path>`, for example
`mods://Mod_YourName_Cotton/Entities/Cotton_texture.png`.

`Mods/Official/CottonHarvestMod` in this repository is a complete small example: one new item with its texture
and text, one patch that makes a plant drop it, and one patch that adds a recipe.

## Limits

- A name pattern, and a regular expression inside a query, may take at most 10 seconds on one definition. One
  that takes longer is switched off until the game is restarted, and the mod gets a warning on the `Installed`
  tab.
- A patch that fails on one definition leaves that definition as it was and is still tried on the others.
- A query that cannot be read at all makes the whole mod invalid.

## When a patch does nothing

`Add`, `Replace` and `Remove` give no warning when the name pattern or the query matches nothing. Check these
first:

- Does the pattern match the `name` inside the JSON, with the right upper and lower case?
- Does the query fit the definition as it is in the game's `Data` folder now?
- Is the target an object where you expect an array, or the other way round?
- Does another mod change the same field after yours?

[Troubleshooting](troubleshooting.md#see-what-each-patch-did) has more, and shows how to make the game list in
its log what every patch did.
