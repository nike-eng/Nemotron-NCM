import contextlib
import torch
from cloud_brain import ask_free_cloud_coder, _clean_code

class TitanSmartRouter:
    def __init__(self, deck=None, local_char_limit: int = 12000):
        self.deck = deck
        self.local_char_limit = local_char_limit

    def _ensure_local_deck(self):
        if self.deck is None:
            from cyberdeck_os import CyberdeckOS
            self.deck = CyberdeckOS()
        return self.deck

    def _generate_local(self, system_prompt: str, user_prompt: str, language: str, max_new_tokens: int = 1400) -> str:
        deck = self._ensure_local_deck()
        use_rust_lora = language.lower() == "rust"

        adapter_ctx = (
            contextlib.nullcontext()
            if use_rust_lora
            else deck.model.disable_adapter()
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ]

        text = deck.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = deck.tokenizer([text], return_tensors="pt").to("cuda:0")

        with torch.no_grad(), adapter_ctx:
            generated_ids = deck.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=0.1,
                do_sample=True,
                pad_token_id=deck.tokenizer.eos_token_id,
            )

        output_ids = generated_ids[inputs.input_ids.shape:]
        raw = deck.tokenizer.decode(output_ids, skip_special_tokens=True).strip()
        return _clean_code({"content": raw}) or raw

    def generate(
        self,
        system_prompt: str,
        user_prompt: str,
        language: str = "rust",
        is_multi_file: bool = False,
        is_compiler_fix: bool = False,
        force_local: bool = False,
        force_cloud: bool = False,
    ) -> str:
        lang = language.lower().strip()

        if force_local:
            return self._generate_local(system_prompt, user_prompt, language=lang)
        if force_cloud:
            return ask_free_cloud_coder(system_prompt, user_prompt)

        needs_heavy_architect = (
            is_multi_file
            or len(user_prompt) > self.local_char_limit
            or lang in {"cpp", "c++", "c++20", "wgsl", "gdscript", "godot", "lua", "polyglot"}
        )

        if needs_heavy_architect and not is_compiler_fix:
            try:
                return ask_free_cloud_coder(system_prompt, user_prompt)
            except Exception:
                return self._generate_local(system_prompt, user_prompt, language=lang)

        try:
            return self._generate_local(system_prompt, user_prompt, language=lang)
        except Exception:
            return ask_free_cloud_coder(system_prompt, user_prompt)
