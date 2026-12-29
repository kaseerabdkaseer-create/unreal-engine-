using UnrealBuildTool;

public class FRONTLINEPreviewEditorTarget : TargetRules
{
    public FRONTLINEPreviewEditorTarget(TargetInfo Target) : base(Target)
    {
        DefaultBuildSettings = BuildSettingsVersion.V8;
        CppStandard = CppStandardVersion.Cpp20;
        IncludeOrderVersion = EngineIncludeOrderVersion.Unreal5_9;
        BuildEnvironment = TargetBuildEnvironment.Unique;
        Type = TargetType.Editor;
        ExtraModuleNames.Add("FRONTLINEPreview");
    }
}
