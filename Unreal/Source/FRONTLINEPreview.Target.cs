using UnrealBuildTool;

public class FRONTLINEPreviewTarget : TargetRules
{
    public FRONTLINEPreviewTarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V4;
        CppStandard = CppStandardVersion.Cpp20;
        Type = TargetType.Game;
        ExtraModuleNames.Add("FRONTLINEPreview");
    }
}
