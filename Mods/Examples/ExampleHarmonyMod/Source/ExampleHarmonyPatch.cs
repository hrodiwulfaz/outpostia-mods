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
