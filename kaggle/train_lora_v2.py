"""Train a FRESH LoRA on verified NCM data (Kaggle/Colab GPU). Does not continue from the old adapter."""
import os, json, torch
from datasets import Dataset
from unsloth import FastLanguageModel, is_bfloat16_supported
from unsloth.chat_templates import train_on_responses_only
from trl import SFTTrainer
from transformers import TrainingArguments, DataCollatorForSeq2Seq

# Edit these paths for where the files live on Kaggle:
DATA_FILES = ["ncm_verified.jsonl", "cyberdeck_verified_dataset.jsonl"]
OUTPUT_LORA = "titan_engine_lora_v2"
BASE_MODEL = "Qwen/Qwen2.5-Coder-7B-Instruct"
MAX_SEQ_LENGTH = 2048
EPOCHS, LR = 2, 1e-4

def main():
    model, tok = FastLanguageModel.from_pretrained(model_name=BASE_MODEL, max_seq_length=MAX_SEQ_LENGTH, dtype=None, load_in_4bit=True)
    model = FastLanguageModel.get_peft_model(model, r=16, target_modules=["q_proj", "k_proj", "v_proj", "o_proj"],
        lora_alpha=32, lora_dropout=0, bias="none", use_gradient_checkpointing="unsloth", use_rslora=True, random_state=3407)

    rows, seen, dropped_long, dupes = [], set(), 0, 0
    for path in DATA_FILES:
        if not os.path.exists(path):
            print("skip (missing):", path); continue
        for line in open(path, encoding="utf-8"):
            if not line.strip(): continue
            m = json.loads(line)["messages"]
            key = (m[-2]["content"], m[-1]["content"])
            if key in seen: dupes += 1; continue
            text = tok.apply_chat_template(m, tokenize=False, add_generation_prompt=False)
            if len(tok(text)["input_ids"]) > MAX_SEQ_LENGTH: dropped_long += 1; continue
            seen.add(key); rows.append({"text": text})
    print("examples: %d  (dropped %d too long, %d duplicates)" % (len(rows), dropped_long, dupes))

    trainer = SFTTrainer(model=model, tokenizer=tok, train_dataset=Dataset.from_list(rows), dataset_text_field="text",
        max_seq_length=MAX_SEQ_LENGTH, data_collator=DataCollatorForSeq2Seq(tokenizer=tok), dataset_num_proc=2, packing=False,
        args=TrainingArguments(output_dir="/tmp/lora_ckpt", per_device_train_batch_size=1, gradient_accumulation_steps=4,
            num_train_epochs=EPOCHS, learning_rate=LR, lr_scheduler_type="cosine", warmup_steps=3,
            fp16=not is_bfloat16_supported(), bf16=is_bfloat16_supported(), logging_steps=5, optim="adamw_8bit",
            save_strategy="no", report_to="none"))
    trainer = train_on_responses_only(trainer, instruction_part="<|im_start|>user\n", response_part="<|im_start|>assistant\n")
    trainer.train()
    model.save_pretrained(OUTPUT_LORA); tok.save_pretrained(OUTPUT_LORA)
    print("saved", OUTPUT_LORA)

if __name__ == "__main__":
    main()
