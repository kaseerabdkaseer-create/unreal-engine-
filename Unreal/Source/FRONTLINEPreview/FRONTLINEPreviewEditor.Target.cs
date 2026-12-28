using UnrealBuildTool;

public class FRONTLINEPreviewEditorTarget : TargetRules
{
    public FRONTLINEPreviewEditorTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Editor;
        BuildEnvironment = TargetBuildEnvironment.Unique;
        ExtraModuleNames.Add("FRONTLINEPreview");
    }
}
