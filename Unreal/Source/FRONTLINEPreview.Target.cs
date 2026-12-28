using UnrealBuildTool;

public class FRONTLINEPreviewTarget : TargetRules
{
    public FRONTLINEPreviewTarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V8;
        CppStandard = CppStandardVersion.Cpp20;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        Type = TargetType.Game;
        ExtraModuleNames.Add("FRONTLINEPreview");
    }
}
