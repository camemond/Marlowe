"""Run a Marlowe bpy script with the Blender app (Windows desktop, 15 Dec 2026).

The scripts in blender/ were written for the `bpy` pip package (`python3 -I script.py args`), where sys.argv is
[script, args...]. Blender's own command line puts its flags first, so this wrapper strips everything up to `--`
and runs the script as __main__ with the argv it expects:

    blender -b --factory-startup --python blender/run_bpy.py -- blender/export3d.py out.glb
"""
import sys, runpy, os
i = sys.argv.index("--")
args = sys.argv[i + 1:]
sys.argv = [os.path.abspath(args[0])] + args[1:]
sys.path.insert(0, os.path.dirname(sys.argv[0]))
runpy.run_path(sys.argv[0], run_name="__main__")
