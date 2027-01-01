using UnrealBuildTool;
using System.Collections.Generic;

public class FRONTLINEEditorTarget : TargetRules
{
    public FRONTLINEEditorTarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V8;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        CppStandard = CppStandardVersion.Cpp20;
        Type = TargetType.Editor;
        ExtraModuleNames.Add("FRONTLINE");
    }
}
