#!/usr/bin/env bash
# Source from any shell; keep caches on the ordinary AutoDL instance data disk.
export SQL_EXP_ROOT=/root/autodl-tmp/sql-exp-qwen15b
export HF_HOME=/root/autodl-tmp/cache/huggingface
export MODELSCOPE_CACHE=/root/autodl-tmp/cache/modelscope
export PIP_CACHE_DIR=/root/autodl-tmp/cache/pip
export TOKENIZERS_PARALLELISM=false
export CUDA_VISIBLE_DEVICES=0
