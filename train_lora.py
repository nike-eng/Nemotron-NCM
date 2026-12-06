import os
import json
import torch
from datasets import Dataset
from unsloth import FastLanguageModel, is_bfloat16_supported
from unsloth.chat_templates import train_on_responses_only
from trl import SFTTrainer
from transformers import TrainingArguments, DataCollatorForSeq2Seq

DATASET_PATH = "/kaggle/working/AI_Cyberdeck/cyberdeck_verified_dataset.jsonl"
OUTPUT_LORA = "/kaggle/working/AI_Cyberdeck/titan_engine_lora"
BASE_MODEL = "Qwen/Qwen2.5-Coder-7B-Instruct"
MAX_SEQ_LENGTH = 2048

def train_cartridge_lora():
    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError("Dataset missing!")

    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        rows = [json.loads(line) for line in f if line.strip()]
    print(f"Loaded {len(rows)} compiler-verified training examples.")

    model_source = OUTPUT_LORA if os.path.exists(os.path.join(OUTPUT_LORA, "adapter_config.json")) else BASE_MODEL
    print(f"Loading model from: {model_source}")

    model, tokenizer = FastLanguageModel.from_pretrained(
        model_name=model_source,
        max_seq_length=MAX_SEQ_LENGTH,
        dtype=None,
        load_in_4bit=True,
    )

    if model_source == BASE_MODEL:
        model = FastLanguageModel.get_peft_model(
            model,
            r=16,
            target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
            lora_alpha=32,
            lora_dropout=0,
            bias="none",
            use_gradient_checkpointing="unsloth",
            use_rslora=True,
            random_state=3407,
        )

    def format_chat(example):
        text = tokenizer.apply_chat_template(
            example["messages"],
            tokenize=False,
            add_generation_prompt=False
        )
        return {"text": text}

    ds = Dataset.from_list(rows).map(format_chat, remove_columns=["messages"])

    trainer = SFTTrainer(
        model=model,
        tokenizer=tokenizer,
        train_dataset=ds,
        dataset_text_field="text",
        max_seq_length=MAX_SEQ_LENGTH,
        data_collator=DataCollatorForSeq2Seq(tokenizer=tokenizer),
        dataset_num_proc=2,
        packing=False,
        args=TrainingArguments(
            output_dir="/tmp/lora_checkpoints",
            per_device_train_batch_size=1,
            gradient_accumulation_steps=4,
            num_train_epochs=4,
            learning_rate=5e-5,
            lr_scheduler_type="cosine",
            warmup_steps=3,
            fp16=not is_bfloat16_supported(),
            bf16=is_bfloat16_supported(),
            logging_steps=2,
            optim="adamw_8bit",
            save_strategy="no",
            report_to="none",
        ),
    )

    trainer = train_on_responses_only(
        trainer,
        instruction_part="<|im_start|>user\n",
        response_part="<|im_start|>assistant\n",
    )

    trainer.train()

    model.save_pretrained(OUTPUT_LORA)
    tokenizer.save_pretrained(OUTPUT_LORA)
    print(f"Balanced Unsloth LoRA Cartridge saved to {OUTPUT_LORA}!")

if __name__ == "__main__":
    train_cartridge_lora()
