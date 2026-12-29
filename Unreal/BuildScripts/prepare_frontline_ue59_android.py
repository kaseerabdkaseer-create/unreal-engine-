#!/usr/bin/env python3
"""Generate staged Dockerfiles for a resumable UE 5.9 Android Installed Build."""
from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EXCLUDED = ("Win64", "Win32", "WinArm64", "VS2015", "VS2017", "VS2019", "VS2022")
FORBIDDEN = ("Windows", "Mac", "MacOS", "IOS", "TVOS")

TOOLCHAIN_PATCH = r'''#!/usr/bin/env python3
from pathlib import Path
import sys
script = Path(sys.argv[1])
source = script.read_text(encoding="utf-8")
old = "tar -xvf $TOOLCHAIN_ARCHIVE -C $TOOLCHAIN_ROOT || exit 1"
new = 'tar --checkpoint=5000 --checkpoint-action=echo -xzf "$TOOLCHAIN_ARCHIVE" -C "$TOOLCHAIN_ROOT" || exit 1'
if source.count(old) != 1:
    raise SystemExit("Expected exactly one official Clang extraction command.")
script.write_text(source.replace(old, new, 1), encoding="utf-8")
print("CLANG_TOOLCHAIN_EXTRACTION=NON_VERBOSE")
print("CLANG_TOOLCHAIN_PROGRESS=CHECKPOINT_EVERY_5000_BLOCKS")
'''

INSTALLED_BUILD_PATCH = r'''#!/usr/bin/env python3
from pathlib import Path
import sys
import xml.etree.ElementTree as ET

xml_path = Path(sys.argv[1])
xml = xml_path.read_text(encoding="utf-8")

architecture = '<Property Name="AndroidArchitectures" Value="arm64+x64"/>'
arm64_architecture = '<Property Name="AndroidArchitectures" Value="arm64"/>'
if xml.count(architecture) == 1:
    xml = xml.replace(architecture, arm64_architecture, 1)
elif xml.count(arm64_architecture) != 1:
    raise SystemExit("Expected the UE 5.9 AndroidArchitectures default or the already-patched ARM64 value.")

editor_marker = '<Agent Name="Editor Linux" Type="Linux_Licensee">'
if xml.count(editor_marker) != 1:
    raise SystemExit("Expected exactly one Linux Editor agent.")
editor_start = xml.index(editor_marker)
editor_end = xml.index("</Agent>", editor_start) + len("</Agent>")
editor_section = xml[editor_start:editor_end]

optional_editor_lines = (
    '<QueryTargets ProjectFile="Engine/Source/Programs/LiveLinkHub/LiveLinkHub.uproject" Tag="#UnrealEditor Linux" />',
    '<QueryTargets ProjectFile="Engine/Source/Programs/UnrealCanvasApp/UnrealCanvasApp.uproject" Tag="#UnrealEditor Linux"/>',
    '<Compile Target="UnrealEditor" Platform="Linux" Configuration="DebugGame" Tag="#UnrealEditor Linux" Arguments="-precompile -allmodules $(ExtraCompileArgs)"/>',
    '<Compile Target="LiveLinkHub" Configuration="Development" Platform="Linux" Tag="#UnrealEditor Linux" Arguments="-precompile $(ExtraCompileArgs)" />',
    '<Compile Target="UnrealCanvasApp" Configuration="Development" Platform="Linux" Tag="#UnrealEditor Linux" Arguments="-precompile $(ExtraCompileArgs)" Clean="false" />',
    '<Tag Files="Engine/Source/Programs/LiveLinkHub/Binaries/Linux/LiveLinkHub.target" With="#UnrealEditor Linux"/>',
    '<Tag Files="Engine/Source/Programs/UnrealCanvasApp/Binaries/Linux/UnrealCanvasApp.target" With="#UnrealEditor Linux"/>',
)
for line in optional_editor_lines:
    count = editor_section.count(line)
    if count == 1:
        editor_section = editor_section.replace(
            line, "<!-- Omitted from FRONTLINE Android-focused Installed Build. -->", 1
        )
    elif count != 0:
        raise SystemExit("Unexpected duplicate optional Linux editor entry: " + line[:100])

editor_dev_allmodules = '<Compile Target="UnrealEditor" Platform="Linux" Configuration="Development" Tag="#UnrealEditor Linux" Arguments="-precompile -allmodules $(ExtraCompileArgs)"/>'
editor_dev_minimal = '<Compile Target="UnrealEditor" Platform="Linux" Configuration="Development" Tag="#UnrealEditor Linux" Arguments="-precompile $(ExtraCompileArgs)"/>'
if editor_section.count(editor_dev_allmodules) == 1:
    editor_section = editor_section.replace(editor_dev_allmodules, editor_dev_minimal, 1)
elif editor_section.count(editor_dev_minimal) != 1:
    raise SystemExit("Expected exactly one Linux Development Editor compile entry (original or minimized).")
required_linux_editor = editor_dev_minimal
if editor_section.count(required_linux_editor) != 1:
    raise SystemExit("Required minimized Linux Development editor compile entry is missing or duplicated.")
if "-allmodules" in editor_section:
    raise SystemExit("The FRONTLINE Linux Editor agent still requests every engine module.")
if 'Configuration="DebugGame"' in editor_section or "LiveLinkHub.uproject" in editor_section or "UnrealCanvasApp.uproject" in editor_section:
    raise SystemExit("An excluded optional Linux editor target remains.")
xml = xml[:editor_start] + editor_section + xml[editor_end:]

start_marker = '<Agent Name="Installed Build Group Linux" Type="Linux_Licensee">'
if xml.count(start_marker) != 1:
    raise SystemExit("Expected exactly one Linux Installed Build agent.")
start = xml.index(start_marker)
end = xml.index("</Agent>", start) + len("</Agent>")
section = xml[start:end]

android_runtime = (
    '<Property Name="InstalledRequirements" Value="$(InstalledRequirements);#UnrealGame Android;'
    '#UnrealGame Android Unstripped;#UnrealGame Android Stripped" If="'
    + "'$(WithAndroid)' == true" + '"/>'
)
android_runtime_deferred = '<!-- Android game runtime binaries are built later by the APK workflow. -->'
if section.count(android_runtime) == 1:
    section = section.replace(android_runtime, android_runtime_deferred, 1)
elif section.count(android_runtime_deferred) != 1:
    raise SystemExit("Expected the Android runtime requirement or its already-deferred marker.")

do_marker = '<Do If="' + "'$(WithAndroid)' == true" + '">'
if section.count(do_marker) != 1:
    raise SystemExit("Expected exactly one Android Installed Build copy block in the Linux agent.")
do_start = section.index(do_marker)
do_end = section.index("</Do>", do_start) + len("</Do>")
android_copy_block = section[do_start:do_end]

runtime_tags = (
    '<Tag Files="#UnrealGame Android" Except="#UnrealGame Android Unstripped" With="#Installed Linux"/>',
    '<Tag Files="#UnrealGame Android Stripped" With="#Saved Output"/>',
)
for tag in runtime_tags:
    count = android_copy_block.count(tag)
    if count == 1:
        android_copy_block = android_copy_block.replace(tag, "", 1)
    elif count != 0:
        raise SystemExit("Unexpected duplicate Android runtime tag in Installed Build.")

required_copy_settings = (
    '<Property Name="Platforms" Value="$(Platforms)Android;"/>',
    '<Property Name="CopyInstalledFilter" Value="$(CopyInstalledFilter);$(CopyAndroidFilter)"/>',
    '<Property Name="CopyInstalledExceptions" Value="$(CopyInstalledExceptions);$(CopyAndroidExceptions)"/>',
)
for setting in required_copy_settings:
    if setting not in android_copy_block:
        raise SystemExit("Android target-platform support files would not be retained in the Installed Build.")

# Feature Packs are not needed to cook and package FRONTLINE.
feature_pack_line = '<Property Name="InstalledRequirements" Value="$(InstalledRequirements);Make Feature Packs LinuxNative"/>'
feature_pack_marker = "<!-- Feature Packs omitted from FRONTLINE Android-focused Installed Build. -->"
if section.count(feature_pack_line) == 1:
    section = section.replace(feature_pack_line, feature_pack_marker, 1)
elif section.count(feature_pack_marker) != 1:
    raise SystemExit("Expected the Linux Feature Packs requirement or its already-omitted marker.")

feature_pack_tag = '<Tag Files="#Build Tools LinuxNative;#Make Feature Packs LinuxNative;#Rules Assemblies" With="#Installed Linux"/>'
feature_pack_tag_minimal = '<Tag Files="#Build Tools LinuxNative;#Rules Assemblies" With="#Installed Linux"/>'
if section.count(feature_pack_tag) == 1:
    section = section.replace(feature_pack_tag, feature_pack_tag_minimal, 1)
elif section.count(feature_pack_tag_minimal) != 1:
    raise SystemExit("Expected the Linux Feature Packs tag or its already-minimal replacement.")
# Feature-pack removal changes the section length; recalculate Android block offsets.
do_start = section.index(do_marker)
do_end = section.index("</Do>", do_start) + len("</Do>")
android_copy_block = section[do_start:do_end]
for tag in runtime_tags:
    count = android_copy_block.count(tag)
    if count == 1:
        android_copy_block = android_copy_block.replace(tag, "", 1)
    elif count != 0:
        raise SystemExit("Unexpected duplicate Android runtime tag in Installed Build.")
section = section[:do_start] + android_copy_block + section[do_end:]
if "#UnrealGame Android" in section:
    raise SystemExit("Android runtime BuildGraph tags still exist in the Linux Installed Build agent.")
if "Make Feature Packs LinuxNative" in section:
    raise SystemExit("Optional Linux Feature Packs requirement remains enabled.")
xml = xml[:start] + section + xml[end:]
xml_path.write_text(xml, encoding="utf-8")
ET.parse(xml_path)
print("INSTALLED_BUILD_ANDROID_TARGET_PLATFORM=ENABLED")
print("INSTALLED_BUILD_ANDROID_RUNTIME_PRECOMPILE=DEFERRED_TO_APK_JOB")
print("INSTALLED_BUILD_ANDROID_SUPPORT_FILES=COPIED")
print("INSTALLED_BUILD_ANDROID_ARCHITECTURE=arm64")
print("FRONTLINE_INSTALLED_BUILD_LINUX_EDITOR=DEVELOPMENT_ONLY")
print("FRONTLINE_INSTALLED_BUILD_LINUX_OPTIONAL_APPS=OMITTED")
print("FRONTLINE_INSTALLED_BUILD_LINUX_FEATURE_PACKS=OMITTED")
print("FRONTLINE_INSTALLED_BUILD_LINUX_EDITOR_MODULE_SCOPE=TARGET_DEPENDENCIES_ONLY")
'''


def write(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")


def generate_toolchain(context: Path, prereq_image: str) -> None:
    write(context / "patch-toolchain.py", TOOLCHAIN_PATCH)
    if not (context / "git-credential-helper-secrets.sh").is_file():
        raise SystemExit("Official Docker credential helper is missing from the build context.")
    dockerfile = f'''ARG PREREQUISITES_IMAGE
FROM ${{PREREQUISITES_IMAGE}} AS toolchain
ARG GIT_REPO="https://github.com/UnrealEngine/UnrealEngine.git"
ARG GIT_BRANCH="5.9"
ARG CHANGELIST="0"
ENV UNREAL_ENGINE_ROOT=/home/ue4/UnrealEngine
COPY --chown=ue4:ue4 git-credential-helper-secrets.sh /tmp/git-credential-helper-secrets.sh
ENV GIT_ASKPASS=/tmp/git-credential-helper-secrets.sh
RUN chmod +x /tmp/git-credential-helper-secrets.sh
RUN --mount=type=secret,id=username,uid=1000,required \\
    --mount=type=secret,id=password,uid=1000,required \\
    mkdir -p "$UNREAL_ENGINE_ROOT" && \\
    cd "$UNREAL_ENGINE_ROOT" && \\
    git init && \\
    git remote add origin "$GIT_REPO" && \\
    git fetch --progress --depth 1 origin "$GIT_BRANCH" && \\
    git checkout FETCH_HEAD
WORKDIR ${{UNREAL_ENGINE_ROOT}}
COPY patch-toolchain.py /tmp/patch-toolchain.py
RUN set -eu; \\
    python3 /tmp/patch-toolchain.py "$UNREAL_ENGINE_ROOT/Engine/Build/BatchFiles/Linux/SetupToolchain.sh"; \\
    "$UNREAL_ENGINE_ROOT/Engine/Build/BatchFiles/Linux/SetupToolchain.sh"; \\
    TOOLCHAIN_VERSION="$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["MainVersion"])' "$UNREAL_ENGINE_ROOT/Engine/Config/Linux/Linux_SDK.json")"; \\
    test -d "$UNREAL_ENGINE_ROOT/Engine/Extras/ThirdPartyNotUE/SDKs/HostLinux/Linux_x64/$TOOLCHAIN_VERSION"; \\
    find "$UNREAL_ENGINE_ROOT/.git/ue4-sdks" -maxdepth 1 -type f -name '*.tar.gz' -delete 2>/dev/null || true; \\
    echo "FRONTLINE_CLANG_TOOLCHAIN_STAGE=PASS"
'''
    write(context / "Dockerfile.frontline-toolchain", dockerfile)


def generate_dependencies(context: Path, toolchain_image: str, engine_build_xml: Path | None) -> None:
    helper = context / "patch-installedenginebuild.py"
    write(helper, INSTALLED_BUILD_PATCH)
    if engine_build_xml is not None:
        if not engine_build_xml.is_file():
            raise SystemExit(f"Missing official InstalledEngineBuild.xml: {engine_build_xml}")
        with tempfile.TemporaryDirectory(prefix="frontline-ue59-xml-smoke-") as temp:
            probe = Path(temp) / "InstalledEngineBuild.xml"
            shutil.copy2(engine_build_xml, probe)
            result = subprocess.run([sys.executable, str(helper), str(probe)], check=False)
            if result.returncode:
                raise SystemExit("InstalledEngineBuild.xml patch smoke test failed.")
            parsed = probe.read_text(encoding="utf-8")
            start_marker = '<Agent Name="Installed Build Group Linux" Type="Linux_Licensee">'
            start = parsed.index(start_marker)
            end = parsed.index("</Agent>", start)
            linux_agent = parsed[start:end]
            editor_start = parsed.index('<Agent Name="Editor Linux" Type="Linux_Licensee">')
            editor_end = parsed.index("</Agent>", editor_start)
            linux_editor = parsed[editor_start:editor_end]
            if (
                '<Property Name="AndroidArchitectures" Value="arm64"/>' not in parsed
                or "#UnrealGame Android" in linux_agent
                or "Make Feature Packs LinuxNative" in linux_agent
                or 'Configuration="DebugGame"' in linux_editor
                or "-allmodules" in linux_editor
                or 'Configuration="Development"' not in linux_editor
            ):
                raise SystemExit("InstalledEngineBuild.xml patch smoke test did not produce the minimized Android-focused result.")
    if set(EXCLUDED) & set(FORBIDDEN):
        raise SystemExit("Unsafe generic platform dependency exclusion detected.")
    excludes = " ".join(f"-exclude={item}" for item in EXCLUDED)
    dockerfile = f'''ARG TOOLCHAIN_IMAGE
FROM ${{TOOLCHAIN_IMAGE}} AS toolchain
FROM toolchain AS source
WORKDIR ${{UNREAL_ENGINE_ROOT}}
RUN --mount=type=cache,target=/home/ue4/gitdeps,uid=1000,gid=1000 \\
    set -eu; \\
    echo "=== Disk before Epic dependencies ==="; df -h /; \\
    sudo apt-get update; \\
    ./Setup.sh -no-cache {excludes}; \\
    echo "=== Disk after Epic dependencies ==="; df -h /; \\
    sudo rm -rf /var/lib/apt/lists/*; \\
    echo "FRONTLINE_UE_DEPENDENCIES_STAGE=PASS"
ARG CHANGELIST="0"
COPY set-changelist.py /tmp/set-changelist.py
RUN python3 /tmp/set-changelist.py "$UNREAL_ENGINE_ROOT/Engine/Build/Build.version" "$CHANGELIST" && \\
    echo "FRONTLINE_ENGINE_BUILD_VERSION=PATCHED"
COPY patch-installedenginebuild.py /tmp/patch-installedenginebuild.py
RUN python3 /tmp/patch-installedenginebuild.py "$UNREAL_ENGINE_ROOT/Engine/Build/InstalledEngineBuild.xml" && \\
    test -s "$UNREAL_ENGINE_ROOT/Engine/Build/InstalledEngineBuild.xml" && \\
    echo "FRONTLINE_ANDROID_INSTALLED_BUILD_PATCH=PASS"
'''
    write(context / "Dockerfile.frontline-dependencies", dockerfile)


def generate_buildtools(context: Path, source_image: str) -> None:
    official = context / "Dockerfile"
    if not official.is_file():
        raise SystemExit(f"Missing official Dockerfile: {official}")
    original = official.read_text(encoding="utf-8")
    builder_marker = "FROM source as builder\n"
    buildgraph_marker = "# Create an Installed Build of the Engine\n"
    if original.count(builder_marker) != 1 or original.count(buildgraph_marker) != 1:
        raise SystemExit("Official UE 5.9 builder-stage markers changed; refusing to generate build-tools overlay.")
    builder_start = original.index(builder_marker)
    prefix_start = builder_start + len(builder_marker)
    buildgraph_start = original.index(buildgraph_marker, prefix_start)
    prefix = original[prefix_start:buildgraph_start]
    if "BuildUBT.sh" not in prefix or prefix.count("rm -rf \"$UNREAL_ENGINE_ROOT/.git\"") != 1:
        raise SystemExit("Official pre-BuildGraph toolchain preparation block changed.")
    dockerfile = (
        f"FROM {source_image} AS source\n"
        "FROM source AS builder\n"
        + prefix
        + 'RUN echo "FRONTLINE_UBT_TOOLING_STAGE=PASS"\n'
    )
    if "BuildUBT.sh" not in dockerfile or "NuGetAudit=false" not in dockerfile:
        raise SystemExit("Generated UBT preparation image is missing required official steps.")
    write(context / "Dockerfile.frontline-buildtools", dockerfile)



def generate_buildgraph_audit(context: Path, source_image: str) -> None:
    """Generate a BuildKit-native, artifact-only BuildGraph inspection target."""
    official = context / "Dockerfile"
    if not official.is_file():
        raise SystemExit(f"Missing official Dockerfile: {official}")
    if not source_image or "\n" in source_image or "\r" in source_image:
        raise SystemExit("A single-line pinned source image reference is required.")

    original = official.read_text(encoding="utf-8")
    builder_marker = "FROM source as builder\n"
    buildgraph_marker = "# Create an Installed Build of the Engine\n"
    if original.count(builder_marker) != 1 or original.count(buildgraph_marker) != 1:
        raise SystemExit("Official UE 5.9 builder-stage markers changed; refusing to generate the BuildGraph audit target.")
    builder_start = original.index(builder_marker)
    prefix_start = builder_start + len(builder_marker)
    buildgraph_start = original.index(buildgraph_marker, prefix_start)
    prefix = original[prefix_start:buildgraph_start]
    if "BuildUBT.sh" not in prefix or prefix.count('rm -rf "$UNREAL_ENGINE_ROOT/.git"') != 1:
        raise SystemExit("Official pre-BuildGraph toolchain preparation block changed.")

    audit_script_path = Path(__file__).with_name("inspect_frontline_ue59_buildgraph.sh")
    if not audit_script_path.is_file():
        raise SystemExit(f"BuildGraph audit script is missing: {audit_script_path}")
    audit_script = audit_script_path.read_text(encoding="utf-8")
    required_script_tokens = ("RunUAT.sh BuildGraph", "-ListOnly", "-ShowDeps", "-Preprocess=", "-Export=", '"${extra_args[@]}"')
    missing_script_tokens = [token for token in required_script_tokens if token not in audit_script]
    if missing_script_tokens or "-Clean" in audit_script or r"\${extra_args[@]}" in audit_script:
        raise SystemExit("BuildGraph audit script is incomplete or contains a forbidden clean operation.")
    write(context / "inspect_frontline_ue59_buildgraph.sh", audit_script)

    buildgraph_args = (
        "-set:WithAndroid=true "
        "-set:WithWin64=false "
        "-set:WithMac=false "
        "-set:WithIOS=false "
        "-set:WithTVOS=false "
        "-set:WithLinux=false "
        "-set:WithLinuxArm64=false "
        "-set:WithClient=false "
        "-set:WithServer=false "
        "-set:WithDDC=false "
        "-set:GameConfigurations=Development "
        "-set:ExtraCompileArgs=-MaxParallelActions=1"
    )
    dockerfile = (
        f"FROM {source_image} AS source\n"
        "FROM source AS builder\n"
        + prefix
        + 'RUN echo "FRONTLINE_UBT_TOOLING_STAGE=PASS"\n'
        + "FROM builder AS buildgraph-audit\n"
        + f'ENV BUILDGRAPH_ARGS="{buildgraph_args}"\n'
        + "ENV FORCE_ANDROID_SDK_ENABLED=1\n"
        + "ENV FRONTLINE_BUILDGRAPH_AUDIT_DIR=/tmp/frontline-buildgraph-audit\n"
        + "COPY inspect_frontline_ue59_buildgraph.sh /tmp/inspect_frontline_ue59_buildgraph.sh\n"
        + "RUN /bin/bash /tmp/inspect_frontline_ue59_buildgraph.sh\n"
        + "FROM scratch AS audit-export\n"
        + "COPY --from=buildgraph-audit /tmp/frontline-buildgraph-audit/InstalledEngineBuild.graph.json /\n"
        + "COPY --from=buildgraph-audit /tmp/frontline-buildgraph-audit/InstalledEngineBuild.preprocessed.xml /\n"
        + "COPY --from=buildgraph-audit /tmp/frontline-buildgraph-audit/buildgraph-list-only.raw.log /\n"
    )
    for required in (
        f"FROM {source_image} AS source",
        "FROM source AS builder",
        "BuildUBT.sh",
        "FROM builder AS buildgraph-audit",
        'ENV BUILDGRAPH_ARGS="',
        "RUN /bin/bash /tmp/inspect_frontline_ue59_buildgraph.sh",
        "FROM scratch AS audit-export",
        "InstalledEngineBuild.graph.json",
        "InstalledEngineBuild.preprocessed.xml",
    ):
        if required not in dockerfile:
            raise SystemExit(f"Generated BuildGraph audit Dockerfile is missing required content: {required}")
    write(context / "Dockerfile.frontline-buildgraph-audit", dockerfile)
    print("FRONTLINE_BUILDGRAPH_AUDIT_MODE=BUILDKIT_LIST_ONLY")
    print("FRONTLINE_BUILDGRAPH_AUDIT_ENGINE_COMPILE=NOT_REQUESTED")

def generate_engine(context: Path, builder_image: str, prereq_image: str) -> None:
    official = context / "Dockerfile"
    if not official.is_file():
        raise SystemExit(f"Missing official Dockerfile: {official}")
    original = official.read_text(encoding="utf-8")
    builder_marker = "FROM source as builder\n"
    buildgraph_marker = "# Create an Installed Build of the Engine\n"
    minimal_marker = "FROM prerequisites as minimal\n"
    if (original.count(builder_marker) != 1 or
        original.count(buildgraph_marker) != 1 or
        original.count(minimal_marker) != 1):
        raise SystemExit("Official UE 5.9 Dockerfile stage markers changed; refusing to generate overlay.")
    builder_start = original.index(builder_marker)
    buildgraph_start = original.index(buildgraph_marker, builder_start)
    minimal_start = original.index(minimal_marker, buildgraph_start)
    buildgraph = original[buildgraph_start:minimal_start]
    minimal = original[minimal_start + len(minimal_marker):]

    build_arg = 'ARG BUILDGRAPH_ARGS=""'
    if buildgraph.count(build_arg) != 1:
        raise SystemExit("Expected exactly one BUILDGRAPH_ARGS declaration in official BuildGraph block.")
    buildgraph = buildgraph.replace(build_arg, build_arg + "\nENV FORCE_ANDROID_SDK_ENABLED=1", 1)

    selector = "Build.sh UnrealVersionSelector Linux Shipping -AllCores -NoUBA"
    if buildgraph.count(selector) != 1:
        raise SystemExit("Expected exactly one UnrealVersionSelector build command.")
    buildgraph = buildgraph.replace(selector, "Build.sh UnrealVersionSelector Linux Shipping -MaxParallelActions=1 -NoUBA", 1)

    # The upstream Dockerfile re-enables DDC/server after BUILDGRAPH_ARGS are expanded.
    # Override those costly optional components in the actual final BuildGraph command.
    ddc_flag = "-set:WithDDC=true"
    server_flag = "-set:WithServer=true"
    if buildgraph.count(ddc_flag) != 1 or buildgraph.count(server_flag) != 2:
        raise SystemExit("Unexpected upstream DDC/server BuildGraph options; refusing an unsafe override.")
    buildgraph = buildgraph.replace(ddc_flag, "-set:WithDDC=false")
    buildgraph = buildgraph.replace(server_flag, "-set:WithServer=false")
    if "-set:WithDDC=true" in buildgraph or "-set:WithServer=true" in buildgraph:
        raise SystemExit("Unwanted DDC/server BuildGraph options remain enabled.")

    write(context / "patch-installedenginebuild.py", INSTALLED_BUILD_PATCH)
    dockerfile = (
        f"FROM {builder_image} AS builder\n"
        + "COPY patch-installedenginebuild.py /tmp/patch-installedenginebuild.py\n"
        + 'RUN python3 /tmp/patch-installedenginebuild.py "$UNREAL_ENGINE_ROOT/Engine/Build/InstalledEngineBuild.xml"\n'
        + "RUN echo 'FRONTLINE_PRE_BUILDGRAPH_DISK_SNAPSHOT' && df -h / && df -i /\n"
        + buildgraph
        + f"FROM {prereq_image} AS minimal\n"
        + "ENV FORCE_ANDROID_SDK_ENABLED=1\n"
        + minimal
    )
    for required in (
        "FROM " + builder_image + " AS builder",
        "COPY patch-installedenginebuild.py /tmp/patch-installedenginebuild.py",
        'RUN python3 /tmp/patch-installedenginebuild.py "$UNREAL_ENGINE_ROOT/Engine/Build/InstalledEngineBuild.xml"',
        "COPY --from=builder",
        "FORCE_ANDROID_SDK_ENABLED=1",
    ):
        if required not in dockerfile:
            raise SystemExit(f"Generated engine Dockerfile is missing required content: {required}")
    if "UnrealVersionSelector Linux Shipping -AllCores" in dockerfile:
        raise SystemExit("Unbounded UnrealVersionSelector parallelism remains enabled.")
    if "-set:WithDDC=true" in dockerfile or "-set:WithServer=true" in dockerfile:
        raise SystemExit("Unwanted DDC/server BuildGraph options remain enabled.")
    if "-set:WithDDC=false" not in dockerfile or "-set:WithServer=false" not in dockerfile:
        raise SystemExit("Expected DDC/server BuildGraph reductions are missing.")
    write(context / "Dockerfile.frontline-engine", dockerfile)
    print("FRONTLINE_INSTALLED_BUILD_DDC=DISABLED")
    print("FRONTLINE_INSTALLED_BUILD_SERVER=DISABLED")

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("toolchain", "dependencies", "build-tools", "buildgraph-audit", "engine"), required=True)
    parser.add_argument("--context", type=Path, required=True)
    parser.add_argument("--prerequisites-image")
    parser.add_argument("--toolchain-image")
    parser.add_argument("--source-image")
    parser.add_argument("--builder-image")
    parser.add_argument("--engine-build-xml", type=Path)
    args = parser.parse_args()
    context = args.context.resolve()
    if not context.is_dir():
        raise SystemExit(f"Build context does not exist: {context}")
    if args.mode == "toolchain":
        if not args.prerequisites_image:
            parser.error("--prerequisites-image is required for toolchain mode")
        generate_toolchain(context, args.prerequisites_image)
    elif args.mode == "dependencies":
        if not args.toolchain_image:
            parser.error("--toolchain-image is required for dependencies mode")
        generate_dependencies(context, args.toolchain_image, args.engine_build_xml)
    elif args.mode == "build-tools":
        if not args.source_image:
            parser.error("--source-image is required for build-tools mode")
        generate_buildtools(context, args.source_image)
    elif args.mode == "buildgraph-audit":
        if not args.source_image:
            parser.error("--source-image is required for buildgraph-audit mode")
        generate_buildgraph_audit(context, args.source_image)
    else:
        if not args.builder_image or not args.prerequisites_image:
            parser.error("--builder-image and --prerequisites-image are required for engine mode")
        generate_engine(context, args.builder_image, args.prerequisites_image)
    print(f"FRONTLINE_UE59_DOCKERFILE_GENERATION=PASS ({args.mode})")


if __name__ == "__main__":
    main()
