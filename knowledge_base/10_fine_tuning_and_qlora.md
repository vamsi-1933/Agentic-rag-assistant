# Fine-Tuning and QLoRA

## When to fine-tune
Fine-tune when behavior, output format, or domain knowledge must be consistent across requests. Fine-tuning changes behavior, not just knowledge.

## LoRA
Low-Rank Adaptation freezes the base model weights and trains small low-rank adapter matrices. Only a small fraction of parameters are trained.

## QLoRA
QLoRA loads the base model in 4-bit quantization and trains LoRA adapters. This allows fine-tuning a 7B model on a single 16GB GPU.

## Dataset format
Use instruction-input-output pairs or chat format with system, user, and assistant roles.

## Evaluation
Compare the fine-tuned model against the base model and a frontier API model on accuracy, format validity, cost, and latency.