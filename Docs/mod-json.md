# mod.json

Every mod has a `mod.json` file in its top folder. This page lists every field.

```json
{
  "name": "Mod_YourName_Example",
  "description": "ModDescription_YourName_Example",
  "minGameVersion": "0.2.9",
  "modVersion": "1.0",
  "previewImage": "mods://Mod_YourName_Example/preview.png",
  "tags": ["gameplay", "quality_of_life"],
  "dependencies": ["Mod_Harmony", { "name": "Mod_BetterSomething", "minVersion": "3.2", "maxVersion": "3" }],
  "replaces": [{ "name": "Mod_OldExample", "version": "2.0" }],
  "incompatibleWith": [{ "name": "Mod_ConflictingExample", "maxVersion": "1.4" }],
  "loadAfter": [],
  "loadBefore": [],
  "propertyPatches": [],
  "propertyPatchFiles": ["Patches/Animals.json"]
}
```

Only `name` is required. A field that is written wrongly makes the whole mod invalid; the game then shows the mod
with an error on the `Installed` tab and does not load it.

## Identity

| Field | Meaning |
| --- | --- |
| `name` | The mod's identity. Saves, other mods and the game's settings refer to the mod by it |
| `description` | The key of the description text in your localization files |
| `modVersion` | Your mod's own version |
| `minGameVersion` | The game version your mod's data is written for |

**`name`**

- Start it with `Mod_` and include your author name, for example `Mod_YourName_CheapCats`. Names are not unique
  across authors, so a plain name like `Mod_Cats` will clash sooner or later.
- It must not be empty, `.` or `..`, must not start or end with a space, and must not contain `/` or `\`.
- It is also the key of the mod's title in your localization files.
- It never changes after you publish. A mod with a new name is a different mod: saves and other mods that refer
  to the old name no longer find it.

**`modVersion`** is one to four numbers separated by dots: `"3"`, `"3.2"`, `"1.4.0.1"`. A missing part counts as
zero, so `"3"` is the same version as `"3.0"`. Any other text leaves the mod without a version, and a mod without
a version cannot satisfy a requirement that names versions.

**`minGameVersion`** tells the game which format your data is in. When the game's data format changes in a later
release, the game converts your definitions and patches on load, starting from this version. Set it to the game
version you made the mod with. If you leave it out, the game treats your data as older than every release and
runs every conversion on every start. It does not stop a mod from loading; when it is newer than the running
game, the mod list warns `Made for a newer game version`.

## Presentation

| Field | Meaning |
| --- | --- |
| `previewImage` | An image inside your mod, written as `mods://<name>/<path>` |
| `tags` | Categories players can filter by |

**`previewImage`** must point inside your own mod. A missing or broken preview does not stop the mod from
loading; it just has no picture. On Steam a preview may be at most 1 MB.

**`tags`** takes values from this list, each at most once:

`animals`, `audio`, `balance`, `world_generation`, `building`, `characters`, `combat`, `events`, `factions`,
`fixes`, `framework`, `gameplay`, `graphics`, `interface`, `items`, `overhaul`, `quality_of_life`, `quests`,
`scenario`, `translation`, `vehicles`

An unknown or repeated tag is reported in the mod's details and blocks publishing.

## Other mods

| Field | Meaning |
| --- | --- |
| `dependencies` | Mods that must be installed and enabled for yours to load |
| `replaces` | Mods that yours stands in for |
| `incompatibleWith` | Mods that must not run together with yours |
| `loadAfter` | Mods that load before yours, when both are enabled |
| `loadBefore` | Mods that load after yours, when both are enabled |

Each entry of `dependencies`, `replaces` and `incompatibleWith` is either a mod name or an object. `loadAfter`
and `loadBefore` take names only.

**`dependencies`**

```json
"dependencies": [
  "Mod_Harmony",
  { "name": "Mod_BetterSomething", "minVersion": "3.2", "maxVersion": "3" }
]
```

- Your mod loads only when every dependency is installed, usable and enabled. Otherwise the game tells the player
  at start and offers to enable what is missing.
- A dependency always loads before the mod that needs it.
- `minVersion` and `maxVersion` are both optional and both inclusive. A shorter `maxVersion` covers everything it
  starts: `"1.4"` covers `1.4.0` to `1.4.x`, and `"3"` covers every `3.x`.

**`replaces`**

```json
"replaces": [{ "name": "Mod_OldExample", "version": "2.0" }]
```

Use it for a fork or a revival of somebody else's mod. Take your own `name` and declare what you replace:

- The original and its replacement are never active together. Enabling one offers to switch.
- Other mods that depend on the original accept your mod instead. If they ask for versions, your `version` says
  which version of the original you stand in for; without `version` you satisfy only requirements that name no
  versions.
- Replacing does not chain: if A replaces B and B replaces C, A does not count as C.

**`incompatibleWith`**

```json
"incompatibleWith": [{ "name": "Mod_ConflictingExample", "maxVersion": "1.4" }]
```

Of two enabled incompatible mods the one later in the load order is not loaded. Versions are optional, as for
`dependencies`.

**`loadAfter`, `loadBefore`** only order mods that are both enabled. A name that is missing or disabled is
ignored. Use them for mods you do not require, or to override the order a dependency gives. Mods with no rule
between them keep the order the player set.

## Content

| Field | Meaning |
| --- | --- |
| `propertyPatches` | Patches written directly in `mod.json` |
| `propertyPatchFiles` | Paths of patch files inside your mod |
| `dllFiles` | The DLLs of a code mod |

Patches are explained in [Patching game data](patching.md). Within one mod the patches in `mod.json` run first,
then the patch files in the order listed.

**`dllFiles`**

- Left out: the game loads every DLL in the mod's `lib` folder, in file name order.
- `[]`: the game loads no DLL.
- A list: the game loads exactly those files, in that order.

A mod without code needs neither `dllFiles` nor a `lib` folder. See [Code mods](code-mods.md).
