using UnrealBuildTool;
using System.Collections.Generic;

public class FRONTLINETarget : TargetRules
{
    public FRONTLINETarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V4;
        CppStandard = CppStandardVersion.Cpp20;
        Type = TargetType.Game;
        ExtraModuleNames.Add("FRONTLINE");
    }
}
