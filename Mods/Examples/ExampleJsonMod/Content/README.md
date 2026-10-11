# ExampleJsonMod

A comprehensive example mod demonstrating all JSON patching operations in Outpostia. Use this as a reference when creating your own mods.

## Quick Reference

**Purpose**: Educational example showing all 5 JSON patch operations with working examples

**Key Files**:
- `Patches/ExamplePropsPatchesFile.json` - 11 example patches targeting animal and conduit props
- `mod.json` - Minimal mod configuration
- `Localizations/en/mod.csv` - Translation strings

**Target Props**: `Entity_Character_Animal_Cat`, `Entity_Character_Animal_Dog`, `Tile_Map_Conduit_AbstractLinked`, plus an inline `^Layers_Map` prefix patch in `mod.json` that currently matches both `Layers_Map` and `Layers_MapGeneration`

## Overview

ExampleJsonMod contains 11 external patch examples plus one inline patch in `mod.json`, demonstrating Add, Replace, Remove, InsertBefore, and InsertAfter. Each external patch includes a `description` field explaining its purpose, and all patches target tracked game props.

**Important**: The examples are intentionally demonstrative. Copy only the specific patch pattern you need into a real mod and test it independently.

For general patching documentation, see the Modding System README.

## Architecture

The mod structure follows standard Outpostia mod conventions:

```
ExampleJsonMod/
├── mod.json                              # Minimal config (no dependencies/DLLs)
├── Patches/
│   └── ExamplePropsPatchesFile.json     # 11 example patches
├── Localizations/
│   └── en/
│       └── mod.csv                       # Localization keys
└── README.md                             # This file
```

## Core Concepts

This mod demonstrates patches against three props groups:

1. **Entity_Character_Animal_Cat** (`Data/Entities/Characters/Animals/Cat_props.json`) - Animal fields and butcher produce examples
   - Adds `exampleModField` inside the existing `animalComp`, appends leather produce, adjusts `cost`, changes `animalComp.fightBackChance`, and replaces raw meat amounts

2. **Entity_Character_Animal_Dog** (`Data/Entities/Characters/Animals/Dog_props.json`) - Remove examples
   - Removes `temperaturePowerConsumerComp` and selected butcher produce entries

3. **Tile_Map_Conduit_AbstractLinked** (`Data/Tiles/Map/Conduits/AbstractLinked_props.json`) - Nested connection-array examples
   - Nested structure: `$.visualComp.connectionComp.connections[...]` array
   - Each connection has: `name`, `layers` array, `in`/`out` booleans

### Example Patches Overview

This is the single operation/range map for the example mod:

| Location | Range | Operation | Demonstrates |
|---|---:|---|---|
| `Patches/ExamplePropsPatchesFile.json` | 1-3 | Add | Adding an object field and appending array or nested-array values |
| `Patches/ExamplePropsPatchesFile.json` | 4-6 | Replace | Replacing scalar, nested, and filter-selected values |
| `Patches/ExamplePropsPatchesFile.json` | 7-9 | Remove | Removing an object field, a filtered array element, and a nested string value |
| `Patches/ExamplePropsPatchesFile.json` | 10 | InsertBefore | Inserting a layer before a selected array item |
| `Patches/ExamplePropsPatchesFile.json` | 11 | InsertAfter | Inserting a layer after a selected array item |
| `mod.json` | Inline | Add | Applying one start-anchored, non-end-anchored `^Layers_Map` prefix pattern to both current matches, `Layers_Map` and `Layers_MapGeneration` |

## Usage

### Exploring the Examples

Use the single [Example Patches Overview](#example-patches-overview) map to choose an operation, then open the corresponding entry in `Patches/ExamplePropsPatchesFile.json`; every external patch includes a `description` explaining its exact target and effect. The inline manifest example remains separate in `mod.json`.

### Practical Example: Adding a Zone Layer to Linked Conduits

To add an existing map layer to a linked-conduit connection:

```json
{
  "description": "Add Layer_Map_Zones to linked conduit layers",
  "propertiesNamePattern": "^Tile_Map_Conduit_AbstractLinked$",
  "operation": "Add",
  "targetFieldQuery": "$.visualComp.connectionComp.connections[?(@.name == 'TileConnector_MultiConduit')].layers",
  "targetFieldValue": "Layer_Map_Zones"
}
```

Use the same query shape for InsertBefore/InsertAfter by adding `arrayElementQuery`:

```json
{
  "propertiesNamePattern": "^Tile_Map_Conduit_AbstractLinked$",
  "operation": "InsertBefore",
  "targetFieldQuery": "$.visualComp.connectionComp.connections[?(@.name == 'TileConnector_MultiConduit')].layers",
  "arrayElementQuery": "$[?(@ == 'Layer_Map_Conduit')]",
  "targetFieldValue": "Layer_Map_Ground"
}
```

### Testing Patches

When adapting these examples for your own mod:

1. Copy the relevant patch structure from `ExamplePropsPatchesFile.json`
2. Modify `propertiesNamePattern` to target your desired props
3. Adjust `targetFieldQuery` and `targetFieldValue` for your use case
4. Test incrementally - verify each patch works before adding more
5. Inspect runtime logs for reported parsing or insertion errors, and inspect the resulting props because an unmatched Add/Replace/Remove returns `false` without a per-patch warning

Use the debug console to inspect patched props:
```csharp
GameManager.PropsSystem.GetHierarchicalProps("Tile_Map_Conduit_AbstractLinked");
```

## FAQ

**Q: How do I verify my patches worked?**

A: Inspect the patched props and exercise the affected content. Runtime logs can report malformed sources and insertion failures, but an unmatched props pattern or target path for Add/Replace/Remove returns `false` without a per-patch warning.

## Related Documentation

- Modding System - Complete modding guide, Harmony patching, load order
- Props System - Props architecture, inheritance, composition
- Localization - Adding translated text to your mod
