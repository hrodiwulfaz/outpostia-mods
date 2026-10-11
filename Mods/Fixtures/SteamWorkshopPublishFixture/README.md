# Steam Workshop publish fixture

This private, JSON-only package has its own Workshop item, the target of the game's live Steam tests. The
in-game publishing scenario (`SteamWorkshopEndToEndTests.TestInGamePublishingUpdatesThePrivatePublishFixture`) installs
it as a local copy, links it to its item through the `ModName` label, and updates that item through the game's
publisher. The provider-group download scenario downloads it together with its only requirement,
`Mod_SteamWorkshopDiscoveryFixture`, the discovery fixture's private item. The publishing scenario installs
a local copy of that fixture, so the required item comes from a copy in use that is linked to the author's own item;
it checks the target before publishing and refuses every create and every update of another item, so the scenarios
never write the discovery fixture or Harmony.

It has no code and no property patches, so its upload hash stays stable across game rebuilds. The item must stay
private and must never be deleted: the live tests only update it and never create items. It must remain hidden
from customers, must not be selected in the game's release manifest, and must not be added to its default active
mods.

Update it through the game's `publish-mod` CLI command, as described in the repository README. The preview is an
unchanged copy of the discovery fixture's preview.
