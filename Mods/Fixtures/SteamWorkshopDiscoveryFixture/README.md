# Steam Workshop end-to-end fixture

This private package validates Steam subscription, download, source discovery, JSON property patches,
code-mod loading, its hard `Mod_Harmony` requirement, explicit `loadAfter` ordering, initializer execution,
provider metadata, and preview resolution. It must remain hidden from customers, must not be selected in
the game's release manifest, and must not be added to its default active mods.

The JSON patch changes the cat cost to the test sentinel `54321`. Its DLL patches
`ModSystem.CompleteActiveModsInitialization()` and exposes the resulting state through
`SteamWorkshopEndToEndFixtureState.InitializationPatchExecuted`; automated validation reads the state
directly rather than parsing logs.

It has its own private Workshop item. Build it with `Tools/package.py` (select `Mods/Official/0Harmony`
too, because packaging requires every dependency to be selected) and publish its output folder through the game's
`publish-mod` CLI command, as described in the repository README. `Mod_Harmony` is built into the game, so the item
has no required items; the private Harmony item is unused. The game links the package to its item by
the `ModName` label. The preview is an unchanged copy of the game's square logo; it was not generated for this
fixture.
