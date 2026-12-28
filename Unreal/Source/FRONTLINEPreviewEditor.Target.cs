using UnrealBuildTool;

public class FRONTLINEPreviewEditorTarget : TargetRules
{
    public FRONTLINEPreviewEditorTarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V4;
        CppStandard = CppStandardVersion.Cpp20;
        Type = TargetType.Editor;
        ExtraModuleNames.Add("FRONTLINEPreview");
    }
}
