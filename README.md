# Explainer video skill

Turns a voiceover and script into a vertical 3D explainer video.

## Use it in the cloud (laptop off)
1. Publish this folder to GitHub as a **private** repository.
2. Open claude.ai/code, connect GitHub and choose the repository.
3. In the environment's network settings choose the limited level, keep package managers allowed, and add this allowed domain: `download.blender.org`
4. First message: `Use the explainer-video skill. Set up this machine and run the speed test.`
5. After that: attach a voiceover, paste the script and say `Make an explainer video from this.`

If the voiceover cannot be attached, put it in `inbox/` on GitHub (Add file > Upload files).

## Use it on your own computer
Open this folder in Claude Code. Set `EV_BLENDER` to the Blender 4.5 program file and `EV_PY` to a Python with numpy and scipy. The MPFB add-on must be installed in Blender.

## Contents and licences
People models, clothes and hair: MakeHuman system assets (CC0). `vendor/mpfb`: MPFB add-on, by its authors, under its own licence. Keep the repository private.
