from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
HEADER_ROOT = ROOT / "Unreal" / "Source" / "FRONTLINE"


class UnrealHeaderToolVisibilityTests(unittest.TestCase):
    def test_private_blueprint_properties_allow_private_access(self):
        violations = []

        for header in sorted(HEADER_ROOT.glob("*.h")):
            lines = header.read_text(encoding="utf-8").splitlines()
            scope = "private"
            index = 0

            while index < len(lines):
                line = lines[index]
                scope_match = re.match(r"^\s*(public|protected|private)\s*:", line)
                if scope_match:
                    scope = scope_match.group(1)
                    index += 1
                    continue

                if scope == "private" and re.search(r"\bUPROPERTY\s*\(", line):
                    block = [line]
                    depth = line.count("(") - line.count(")")
                    while depth > 0 and index + 1 < len(lines):
                        index += 1
                        block.append(lines[index])
                        depth += lines[index].count("(") - lines[index].count(")")

                    declaration = "\n".join(block)
                    exposes_to_blueprint = (
                        "BlueprintReadOnly" in declaration
                        or "BlueprintReadWrite" in declaration
                    )
                    allows_private_access = re.search(
                        r"AllowPrivateAccess\s*=\s*[\"']true[\"']",
                        declaration,
                    )

                    if exposes_to_blueprint and not allows_private_access:
                        violations.append(f"{header.relative_to(ROOT)}:{index + 1}")

                index += 1

        self.assertEqual(
            violations,
            [],
            "Private UPROPERTY declarations exposed to Blueprint must include "
            "meta=(AllowPrivateAccess=\"true\") to satisfy UnrealHeaderTool.",
        )


if __name__ == "__main__":
    unittest.main()
