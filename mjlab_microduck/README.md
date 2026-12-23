# Microduck training environment

Reinforcement learning environment for the Microduck walking policy, built on [MjLab](https://github.com/mujocolab/mjlab). An NVIDIA GPU is required.

Install [uv](https://docs.astral.sh/uv/), then run these from this directory:

```bash
uv sync

# Watch the included trained policy
uv run play Mjlab-Velocity-Microduck --checkpoint-file src/mjlab_microduck/agents/velocity.pt

# Train your own
uv run train Mjlab-Velocity-Microduck --env.scene.num-envs 4096

# Export a checkpoint to ONNX
uv run python src/mjlab_microduck/scripts/export_onnx.py --checkpoint <path-to-checkpoint>
```

Checkpoints are written under `logs/rsl_rl/`. Copy the exported model to `../microduck/src/agents/walk.onnx`, then run `make sync` in `../microduck/`.

The environment settings are in `src/mjlab_microduck/tasks/microduck_velocity_env_cfg.py`.

## License

Apache-2.0, Copyright (c) 2026 Marc Duclusaud. See [LICENSE](LICENSE).
