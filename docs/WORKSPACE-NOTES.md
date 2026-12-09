# Workspace notes (internal)

Preserved from the repository's original README when the project was
prepared for public distribution on 2026-12-09. These notes describe the
multi-engineer workflow, not the product. See README.md for the product.

## Workspace ownership

- Forge: /home/reason/Projects/ForgeProjects/ShapeOfDreams-XWaylandFocus
- Neutral exchange: /home/reason/Projects/AgentHandoff/ShapeOfDreams-XWaylandFocus.git
- Durable GitHub mirror: https://github.com/Reason7322/ShapeOfDreams-XWaylandFocus

Use the handoff remote for agent-to-agent transfer.
Use the github remote for durable off-machine checkpoints.
Every meaningful checkpoint must push and verify the same branch/SHA on both remotes.
Do not merge into main merely to checkpoint.
Do not copy working directories between agents.
