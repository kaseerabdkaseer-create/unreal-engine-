using UnrealBuildTool;

public class FRONTLINEPreviewTarget : TargetRules
{
    public FRONTLINEPreviewTarget(TargetInfo Target) : base(Target)
    {
        Type = TargetType.Game;
        ExtraModuleNames.Add("FRONTLINEPreview");
    }
}
