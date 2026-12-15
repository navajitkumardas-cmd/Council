# Project skills

Vendored copies of third-party agent skills. Claude Code loads these automatically in any session on this repo.

| Skill | Source | Commit | Licence |
|---|---|---|---|
| blender-character-rigging | github.com/el4cteo/blender-skills | ab56338 (2026-12-12) | MIT (`LICENSE-el4cteo-blender-skills.txt`) |
| blender-stylized-npr | github.com/el4cteo/blender-skills | ab56338 (2026-12-12) | MIT (same) |

**Vetted on 2026-12-15 before install.**
- The skills only edit Blender scene data and save to the output path they are given.
- No network access and no credential reads.
- The rigging tool turns on Blender's built-in Rigify add-on for that run only.

**Note:** both SKILL.md files call `skills/blender-core/scripts/run_in_blender.py`, which is not vendored. In this project Blender runs as the `bpy` Python module, so import the scripts directly. For example:

    sys.path.insert(0, ".claude/skills/blender-stylized-npr/scripts")
    import toon_setup

**Updating:** re-vet before you copy a newer version over these files.
