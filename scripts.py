"""
Helper scripts for Poe the Poet tasks.
These functions work cross-platform (Windows, Linux, macOS).
"""
import os
import sys
import subprocess
from pathlib import Path
import glob


def generate_pg():
    """Generate shaclrules/_PG.py from profileguard.ttl"""
    print("Generating _PG.py from profileguard.ttl...")
    
    # Find the rdflib defined_namespace_creator.py
    # Works on both Windows and Unix
    venv_lib = Path(".venv") / "Lib" if sys.platform == "win32" else Path(".venv") / "lib"
    
    # Find python version directory
    python_dirs = list(venv_lib.glob("python3.*"))
    if not python_dirs:
        print("Error: Could not find Python site-packages directory")
        sys.exit(1)
    
    creator_script = python_dirs[0] / "site-packages" / "rdflib" / "tools" / "defined_namespace_creator.py"
    
    if not creator_script.exists():
        print(f"Error: Could not find defined_namespace_creator.py at {creator_script}")
        sys.exit(1)
    
    # Change to shaclrules directory and run the script
    original_dir = os.getcwd()
    os.chdir("shaclrules")
    
    try:
        result = subprocess.run([
            sys.executable,
            str(creator_script),
            "profileguard.ttl",
            "http://data.europa.eu/semic/ns/profileguard#",
            "PG"
        ], check=True)
        print("✓ Successfully generated _PG.py")
    except subprocess.CalledProcessError as e:
        print(f"✗ Error generating _PG.py: {e}")
        sys.exit(1)
    finally:
        os.chdir(original_dir)


def run_pguard():
    """Run pguard to generate dcat-ap-rules.ttl"""
    print("Generating dcat-ap-rules.ttl...")
    
    # pguard is a Python script without extension
    pguard_script = Path("pguard")
    
    if not pguard_script.exists():
        print("Error: Could not find pguard script")
        sys.exit(1)
    
    try:
        # Run pguard as a Python script
        result = subprocess.run([
            sys.executable,
            str(pguard_script),
            "dcat-ap-SHACL.ttl",
            "--self-check",
            "--output",
            "dcat-ap-rules.ttl"
        ], check=True)
        print("✓ Successfully generated dcat-ap-rules.ttl")
    except subprocess.CalledProcessError as e:
        print(f"✗ Error running pguard: {e}")
        sys.exit(1)


def clean_files():
    """Clean generated files (cross-platform)"""
    print("Cleaning generated files...")
    
    files_to_remove = [
        "dcat-ap-rules.ttl",
        "shaclrules/_PG.py",
    ]
    
    for file_path in files_to_remove:
        path = Path(file_path)
        if path.exists():
            path.unlink()
            print(f"✓ Removed {file_path}")
        else:
            print(f"  {file_path} (not found)")
    
    print("✓ Cleanup complete")