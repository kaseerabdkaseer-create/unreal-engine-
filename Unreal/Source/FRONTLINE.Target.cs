using UnrealBuildTool;
using System.Collections.Generic;

public class FRONTLINETarget : TargetRules
{
    public FRONTLINETarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        CppStandard = CppStandardVersion.Cpp20;
        Type = TargetType.Game;
        ExtraModuleNames.Add("FRONTLINE");
    }
}
