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
