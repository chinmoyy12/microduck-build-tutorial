# Microduck training environment

Reinforcement learning environment for the Microduck walking policy, built on [MjLab](https://github.com/mujocolab/mjlab). An NVIDIA GPU is required.

Install [uv](https://docs.astral.sh/uv/), then run these from this directory:

```bash
uv sync

# Train a policy
uv run train Mjlab-Velocity-Microduck --env.scene.num-envs 4096

# Watch it
uv run play Mjlab-Velocity-Microduck --checkpoint-file <path-to-checkpoint>

# Export a checkpoint to ONNX
uv run python src/mjlab_microduck/scripts/export_onnx.py --checkpoint <path-to-checkpoint>
```

`src/mjlab_microduck/agents/velocity.pt` came with the original project, but it belongs to the Microban humanoid (18 motors) and does not load for the duck (14 motors). The duck's trained policy is only available as `../microduck/src/agents/walk.onnx`; test it with `make sim-test` in `../microduck/`.

Checkpoints are written under `logs/rsl_rl/`. Copy the exported model to `../microduck/src/agents/walk.onnx`, then run `make sim-test` and `make sync` in `../microduck/`.

The environment settings are in `src/mjlab_microduck/tasks/microduck_velocity_env_cfg.py`.

## License

Apache-2.0, Copyright (c) 2026 Marc Duclusaud. See [LICENSE](LICENSE).
