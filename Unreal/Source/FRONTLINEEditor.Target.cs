using UnrealBuildTool;
using System.Collections.Generic;

public class FRONTLINEEditorTarget : TargetRules
{
    public FRONTLINEEditorTarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V4;
        CppStandard = CppStandardVersion.Cpp20;
        Type = TargetType.Editor;
        BuildEnvironment = TargetBuildEnvironment.Unique;
        ExtraModuleNames.Add("FRONTLINE");
    }
}
