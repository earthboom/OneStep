"""Build a bounded C# source set with an installed Windows .NET SDK and local packs."""
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

import check_evidence as evidence


def assembly_name(path):
    if not re.fullmatch(r"[\w-]+(?:\.[\w-]+)*", path.stem):
        raise ValueError(f"Use a simple SDK assembly name: {path.name}")
    return path.stem


def compile_sdk(tool, output, sources, probe, framework, timeout, record, references=(), inspect=False):
    executable = output.suffix.lower() == ".exe"
    symbol = "ONESTEP_INSPECT" if inspect else ("ONESTEP_HOST" if executable else "")
    name = assembly_name(output)
    # Keep project discovery, compile globs and restore separate from the supplied tree.
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp)
        (project / "local").mkdir()
        for index, source in enumerate([*sources, probe]):
            shutil.copyfile(source, project / f"source{index}.cs")
        if record.get("coverage"):
            record["sdk_sources"] = {name: str(project / f"source{i}.cs")
                                     for i, name in enumerate(record["recipe"][1:])}
        items = []
        for reference in references:
            lib = assembly_name(reference)
            shutil.copyfile(reference, project / "local" / (lib + ".dll"))
            items.append(f'<Reference Include="{lib}"><HintPath>local/{lib}.dll</HintPath></Reference>')
        xml = f"""<Project Sdk="Microsoft.NET.Sdk">
  <PropertyGroup>
    <TargetFramework>{framework}</TargetFramework>
    <OutputType>{"Exe" if executable else "Library"}</OutputType>
    <AssemblyName>{name}</AssemblyName>
    <DefineConstants>$(DefineConstants);{symbol}</DefineConstants>
    <Optimize>false</Optimize>
    <GenerateAssemblyInfo>false</GenerateAssemblyInfo>
    <RestoreSources>$(MSBuildProjectDirectory)/local</RestoreSources>
    <NuGetAudit>false</NuGetAudit>
  </PropertyGroup>
  <ItemGroup>{''.join(items)}</ItemGroup>
</Project>
"""
        (project / "check.csproj").write_text(xml, encoding="utf-8")
        args = ["build", "check.csproj", "--nologo", "-v:q", "-o", "out",
                "-p:ImportDirectoryBuildProps=false", "-p:ImportDirectoryBuildTargets=false"]
        record.update(project=xml, args=args)
        proc = subprocess.run([str(tool), *args], cwd=project, stdin=subprocess.DEVNULL,
                              capture_output=True, timeout=timeout)
        if not proc.returncode:
            files = [output]
            if record.get("coverage"):
                files.append(output.with_suffix(".pdb"))
            if executable:
                files.extend(Path(n) for n in evidence.sdk_files(output))
            for dest in files:
                with (project / "out" / dest.name).open("rb") as src, dest.open("xb") as dest_file:
                    shutil.copyfileobj(src, dest_file)
        return proc
