"""Tests for db_schema.core.AssemblyLibrary / Assembly XML models.

Regression coverage for a real-world DesignBuilder export where the
``<AssemblyLibrary>`` element is present but empty (no ``<Assembly>``
children) - e.g. ``<AssemblyLibrary assemblyHandle="0"></AssemblyLibrary>``.
Confirmed via db-testing's cross-repo integration tests against real
anonymised dsbXML exports ("GK Initial energy calcsA.xml" and
"trombe wall templateA.xml").
"""

import pytest

core = pytest.importorskip("db_schema.core", reason="db_schema.core failed to import")

AssemblyLibrary = core.AssemblyLibrary
Assembly = core.Assembly


class TestAssemblyLibraryParsing:
    def test_empty_assembly_library_defaults_to_empty_list(self):
        """A real DesignBuilder export can have an AssemblyLibrary with only
        the assemblyHandle attribute set and no Assembly children at all."""
        lib = AssemblyLibrary.from_xml(
            b'<AssemblyLibrary assemblyHandle="0"></AssemblyLibrary>'
        )
        assert lib.assemblyHandle == 0
        assert lib.assembly == []

    def test_self_closing_empty_assembly_library(self):
        lib = AssemblyLibrary.from_xml(b'<AssemblyLibrary assemblyHandle="0"/>')
        assert lib.assembly == []

    def test_round_trip_empty_assembly_library(self):
        lib = AssemblyLibrary.from_xml(
            b'<AssemblyLibrary assemblyHandle="0"></AssemblyLibrary>'
        )
        again = AssemblyLibrary.from_xml(lib.to_xml())
        assert again == lib

    def test_assembly_library_with_assembly_children_still_parses(self):
        xml = (
            b'<AssemblyLibrary assemblyHandle="1">'
            b'<Assembly assemblyHandle="1" componentBlockHandle="2" reference="ref">'
            b"<HandlePoint><Point3D>0;0;0</Point3D></HandlePoint>"
            b"<ComponentBlocks></ComponentBlocks>"
            b"</Assembly>"
            b"</AssemblyLibrary>"
        )
        lib = AssemblyLibrary.from_xml(xml)
        assert lib.assemblyHandle == 1
        assert len(lib.assembly) == 1
        assert lib.assembly[0].reference == "ref"
