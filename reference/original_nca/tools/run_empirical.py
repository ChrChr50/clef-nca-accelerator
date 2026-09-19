#!/usr/bin/env python3
"""Evaluate shipped checkpoints under named, reproducible perturbation conditions."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from reference.original_nca.core import CanonicalNCA, load_tfjs_weights  # noqa: E402
from reference.original_nca.experiment import run_episode  # noqa: E402


def summarize(values: list[int]) -> dict[str, float | int]:
    data = np.asarray(values, dtype=np.float64)
    return {
        "n": int(data.size),
        "mean_steps": float(data.mean()),
        "sample_std_steps": float(data.std(ddof=1)) if data.size > 1 else 0.0,
        "min_steps": int(data.min()),
        "max_steps": int(data.max()),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--upstream", type=Path, required=True)
    parser.add_argument("--model", choices=("model1", "model2", "model3"), default="model1")
    parser.add_argument("--episodes", type=int, default=10)
    parser.add_argument("--max-steps", type=int, default=10_001)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    base = args.upstream / "demo" / "models" / args.model
    nca = CanonicalNCA(load_tfjs_weights(base / "model.json", base / "group1-shard1of1.bin"))
    conditions = {
        "baseline": {},
        "noisy_update": {"noisy_updates": True},
        "damage_after_input": {"damage_after_input_probability": 0.5},
        "noisy_damage_after_input": {
            "noisy_updates": True,
            "damage_after_input_probability": 0.5,
        },
        "uniform_damage": {"continuous_damage_probability": 1.0 / 220.0},
        "noisy_uniform_damage": {
            "noisy_updates": True,
            "continuous_damage_probability": 1.0 / 220.0,
        },
        "delete_cart_position": {"deleted_inputs": (0, 1)},
    }
    for input_index in range(8):
        conditions[f"delete_input_{input_index}_with_noise_and_damage"] = {
            "deleted_inputs": (input_index,),
            "noisy_updates": True,
            "damage_after_input_probability": 0.5,
        }
    report = {
        "schema_version": 1,
        "model": args.model,
        "seeds": list(range(args.episodes)),
        "conditions": {},
        "qualification": "clean-room empirical attempt; not historical bitwise replay",
    }
    for name, options in conditions.items():
        results = [
            run_episode(nca, seed, max_steps=args.max_steps, **options)
            for seed in range(args.episodes)
        ]
        report["conditions"][name] = summarize([item.steps for item in results])
    report["evaluation_cap_steps"] = args.max_steps
    rendered = json.dumps(report, indent=2, sort_keys=True) + "\n"
    if args.output:
        args.output.write_text(rendered, encoding="utf-8")
    else:
        print(rendered, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
