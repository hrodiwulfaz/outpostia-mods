using System.Diagnostics.CodeAnalysis;
using HarmonyLib;
using Outpostia.Data.Framework.Interfaces;
using Outpostia.Data.Modding;

namespace Outpostia.SteamWorkshopEndToEndFixture;

[DynamicallyAccessedMembers(DynamicallyAccessedMemberTypes.PublicConstructors)]
public class SteamWorkshopEndToEndFixtureInitializer : IModInitializer
{
    public virtual void Initialize(Mod mod)
    {
        new Harmony(SteamWorkshopEndToEndFixtureState.HarmonyId).PatchAll();
    }
}

public static class SteamWorkshopEndToEndFixtureState
{
    public const string HarmonyId = "Outpostia.SteamWorkshopEndToEndFixture";

    public static bool InitializationPatchExecuted { get; private set; }

    public static void RecordInitialization()
    {
        InitializationPatchExecuted = true;
    }

    public static void Reset()
    {
        new Harmony(HarmonyId).UnpatchAll(HarmonyId);
        InitializationPatchExecuted = false;
    }
}

[HarmonyPatch(typeof(ModSystem), nameof(ModSystem.CompleteActiveModsInitialization))]
public static class SteamWorkshopEndToEndFixturePatch
{
    [HarmonyPostfix]
    public static void RecordInitialization()
    {
        SteamWorkshopEndToEndFixtureState.RecordInitialization();
    }
}
