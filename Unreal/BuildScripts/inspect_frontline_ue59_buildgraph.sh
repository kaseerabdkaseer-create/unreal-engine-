#!/usr/bin/env bash
set -euo pipefail

: "${BUILDGRAPH_ARGS:?BUILDGRAPH_ARGS must be supplied by the audit workflow}"

UE_ROOT="${UNREAL_ENGINE_ROOT:-/home/ue4/UnrealEngine}"
AUDIT_DIR="${FRONTLINE_BUILDGRAPH_AUDIT_DIR:-/tmp/frontline-buildgraph-audit}"
mkdir -p "$AUDIT_DIR"

cd "$UE_ROOT"
test -x Engine/Build/BatchFiles/RunUAT.sh
test -s Engine/Build/InstalledEngineBuild.xml
test -s Engine/Build/Build.version

BUILD_ID_OVERRIDE="$(python3 -c 'import json; d=json.load(open("Engine/Build/Build.version")); print("UE_%s.%s" % (d["MajorVersion"], d["MinorVersion"]))')"
read -r -a extra_args <<< "$BUILDGRAPH_ARGS"

echo "FRONTLINE_BUILDGRAPH_AUDIT_ENGINE_ROOT=$UE_ROOT"
echo "FRONTLINE_BUILDGRAPH_AUDIT_BUILD_ID=$BUILD_ID_OVERRIDE"
echo "FRONTLINE_BUILDGRAPH_AUDIT_MODE=LIST_ONLY"
echo "FRONTLINE_BUILDGRAPH_AUDIT_ENGINE_COMPILE=NOT_REQUESTED"

./Engine/Build/BatchFiles/RunUAT.sh BuildGraph \
  -target="Make Installed Build Linux" \
  -script=Engine/Build/InstalledEngineBuild.xml \
  -set:HostPlatformOnly=true \
  -set:WithClient=true \
  -set:WithDDC=false \
  -set:WithServer=false \
  -set:BuildIdOverride="$BUILD_ID_OVERRIDE" \
  -NoP4 \
  -set:WithLinuxArm64=false \
  -set:WithClient=true \
  "${extra_args[@]}" \
  -ListOnly \
  -ShowDeps \
  -Preprocess="$AUDIT_DIR/InstalledEngineBuild.preprocessed.xml" \
  -Export="$AUDIT_DIR/InstalledEngineBuild.graph.json" \
  2>&1 | tee "$AUDIT_DIR/buildgraph-list-only.raw.log"

test -s "$AUDIT_DIR/InstalledEngineBuild.graph.json"
test -s "$AUDIT_DIR/InstalledEngineBuild.preprocessed.xml"
echo "FRONTLINE_BUILDGRAPH_LIST_ONLY=PASS"
