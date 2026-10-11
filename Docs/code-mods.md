# Code mods

A code mod ships compiled C# in DLL files. Use one when JSON cannot do what you want: changing how the game
behaves, not only its data.

A code mod runs with the same rights as the game. Players should install code mods only from authors they trust,
and you should say in your description what yours does.

## What you need

- The .NET 10 SDK.
- The installed game. Your project compiles against the game's `Outpostia.dll`, which is in the
  `data_Outpostia_*` folder inside the game folder.
- `Mods/Examples/ExampleHarmonyMod` from this repository as a starting point.

## The parts of a code mod

```
ExampleHarmonyMod/
  Content/                  what players get
    mod.json
    Localizations/en/mod.csv
  Source/                   your project, not shipped
    ExampleHarmonyMod.csproj
    ExampleHarmonyModInitializer.cs
    ExampleHarmonyPatch.cs
```

The packaged mod has a `lib` folder with your DLL next to `mod.json`. The game loads every DLL in `lib`, in file
name order, unless `dllFiles` in `mod.json` says otherwise. See [mod.json](mod-json.md).

## The entry point

The game creates every class in your DLLs that implements `IModInitializer` and calls `Initialize` once, when the
mod starts:

```csharp
using HarmonyLib;
using Outpostia.Data.Framework.Interfaces;
using Outpostia.Data.Modding;

namespace OutpostiaMods.ExampleHarmonyMod;

public class ExampleHarmonyModInitializer : IModInitializer
{
    protected const string HarmonyId = "Mod_ExampleHarmonyMod";

    public Harmony Harmony { get; protected set; } = new(HarmonyId);

    public virtual void Initialize(Mod mod)
    {
        Harmony.PatchAll();
    }
}
```

`mod` is your own mod: its `Name`, its `ModVersion`, its folder (`Directory`) and its data folder
(`DataDirectory`).

Keep constructors empty of effects. The game creates your classes while it still decides which mods can start, so
a constructor must not change anything outside its own object. Do the work in `Initialize`.

## Harmony

[Harmony](https://harmony.pardeike.net/articles/intro.html) changes methods of the game while it runs. The game
ships Harmony as the built-in mod `Mod_Harmony`. Require it and load after it:

```json
{
  "name": "Mod_YourName_Example",
  "description": "ModDescription_YourName_Example",
  "minGameVersion": "0.2.9",
  "modVersion": "1.0",
  "dependencies": ["Mod_Harmony"],
  "loadAfter": ["Mod_Harmony"]
}
```

A patch is a class with Harmony's attributes. `Harmony.PatchAll()` in your initializer finds it:

```csharp
using HarmonyLib;
using Outpostia.Data.Framework;
using Outpostia.Data.Modding;

namespace OutpostiaMods.ExampleHarmonyMod;

[HarmonyPatch(typeof(ModSystem), nameof(ModSystem.CompleteActiveModsInitialization))]
public static class ExampleHarmonyPatch
{
    [HarmonyPostfix]
    public static void LogHarmonyEnabled()
    {
        Logger.Debug("ExampleHarmonyMod: Harmony enabled");
    }
}
```

`ModSystem.CompleteActiveModsInitialization` runs after every enabled mod has started. It is a safe place for a
patch that needs all mods to be there.

Name a public member with `nameof`, as above. For members that are not public, the game has generated name
constants in `Outpostia.Generated`, one class per type, such as `CalendarSystemMembers.ProcessDateCallbacks`. Use
them instead of typing a name as text: a renamed member then breaks your build, not your players' game.

On Linux, Harmony needs `libunwind` on the player's system (`sudo apt install libunwind8` on Debian and Ubuntu).

## Build

The example project finds `Outpostia.dll` in an installed game. Tell it where the game is:

```powershell
$env:OUTPOSTIA_GAME_DIR = "<game folder>"
dotnet build Mods/Examples/ExampleHarmonyMod/Source/ExampleHarmonyMod.csproj
```

or pass it on the command line with `-p:OutpostiaGameDir="<game folder>"`.

To get a mod folder you can install, use the package tool of this repository. It compiles the project and puts
the DLL into `lib`:

```powershell
python Tools/package.py Mods/Official/0Harmony Mods/Examples/ExampleHarmonyMod --output artifacts/example --game-dir "<game folder>"
```

Every mod your mod depends on must be named on the same command line, which is why the Harmony package is there.
Copy the `ExampleHarmonyMod` folder from the output into your local mods folder. Harmony itself is already in the
game.

Source files, project files and debug symbols are left out when you publish.

## Files your mod writes

Never write into your mod's own folder. The game checks that folder's content, saves and multiplayer compare it,
and a workshop update can replace it.

Write to `mod.DataDirectory` instead. The game does not create it; create it when you first need it:

```csharp
ResourcesUtils.CreateDirectory(mod.DataDirectory);
```

The folder belongs to your mod's `name`. It stays when the mod is disabled or removed.

## Changes need a restart

A loaded DLL cannot be unloaded. Enabling, disabling or updating a code mod always takes effect after the game
restarts.

## When a code mod fails

- A DLL that cannot be loaded, or a class that cannot be created, takes the mod and the mods that depend on it
  out of that start. The mod shows an error on the `Installed` tab.
- When `Initialize` fails, the game starts again without the mod and the mods that depend on it.

[Troubleshooting](troubleshooting.md) says where the log is.

## Migrations

When you change the format of your own data, a migration converts what players already have. Put a class into
your DLL that implements one of these:

| Interface | Converts |
| --- | --- |
| `ISaveMigration` | Saved games |
| `ISettingsMigration` | Settings |
| `IModPropsMigration` | Definitions and patches of mods |

Each has a `TargetVersion` and an optional `MinVersion`. By default these are game versions: the migration
converts data written for an older game. Add the marker interface `IModVersionMigration` and they are versions of
your own mod instead. An `IModPropsMigration` by mod version converts only the mods that depend on yours.

```csharp
public class TurretSaveMigrationToV2 : ISaveMigration, IModVersionMigration
{
    public int? Order => null;
    public Version? MinVersion => null;
    public Version TargetVersion => Version.Parse("2.0"); // a version of this mod

    public void Process(Save save, Dictionary<string, object?> saveData) { /* 1.x data to 2.0 data */ }
    public void PostProcess(Save save) { }
}
```

A migration by mod version runs when the data comes from a version below `TargetVersion` and your mod is now at
`TargetVersion` or above. Your mod must declare `modVersion` for this.

A mod that replaces another one (`replaces` in `mod.json`) can convert the original's saved data the same way:
for a save without your mod, the version of the original counts. Number your versions above the original's.

`Data/Migrations/README.md` in the game folder is the full reference.

## Your own commands

A mod can add a command that the game runs from the command line and then exits. Implement `ICliCommand`:

```csharp
public class CountCommand : ICliCommand
{
    public string Name => "count";

    public IReadOnlyList<CliCommandArgument> Arguments =>
        [new CliCommandArgument("folder", true, "ModText_YourName_Example_FolderArgument")];

    public Task<CliCommandResult> Run(Dictionary<string, object?> arguments, TextWriter output,
        CancellationToken cancellationToken)
    {
        if (arguments["folder"] is not string folder)
            return Task.FromResult(CliCommandResult.Reject(output, "folder must be text"));

        output.WriteLine($"Counting in {folder}");
        return Task.FromResult(new CliCommandResult(CliCommandExitCodes.Success));
    }
}
```

- It runs as `<mod name>:<command name>`: `--outpostia-run Mod_YourName_Example:count`.
- The game checks the argument names and the required ones before it calls `Run`. Your command checks the
  values. `CliCommandResult.Reject` prints the error line in the game's format and ends with exit code 2.
- Exit codes 10 to 255 are yours. 0 is success; 1 to 3 belong to the game.
- `--outpostia-run help` lists your command with its arguments.

[Publishing](publishing.md) shows how a command is started and how its result line is read.

## Replacing a whole game system

The game is built from systems, one per area: `TimeSystem`, `WeatherSystem` and so on. A mod can put its own
class in the place of one:

```csharp
public virtual void Initialize(Mod mod)
{
    GameManager.Instance.RegisterGameSystemReplacement<WeatherSystem>(() => new MyWeatherSystem());
}
```

`MyWeatherSystem` derives from the system it replaces. The game calls your function after all mods have started
and puts the result in the system's place. The first mod that registers a replacement for a system wins; a later
one is refused and the call returns `false`.

Prefer a Harmony patch or an override of one method when that is enough. Two mods that patch the same system can
work together; two mods that replace it cannot.
