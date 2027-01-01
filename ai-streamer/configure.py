"""Write conf.yaml for Open-LLM-VTuber. setup.py runs this inside the app's own environment."""

import argparse
import shutil
from pathlib import Path

from ruamel.yaml import YAML

HERE = Path(__file__).resolve().parent


def merge(base, extra):
    for key, value in extra.items():
        if isinstance(value, dict) and isinstance(base.get(key), dict):
            merge(base[key], value)
        else:
            base[key] = value


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--app", type=Path, required=True)
    p.add_argument("--voice", required=True, help="voice folder, relative to the app")
    p.add_argument("--character", required=True)
    p.add_argument("--model", required=True)
    p.add_argument("--your-name", required=True)
    a = p.parse_args()

    yaml = YAML()
    yaml.preserve_quotes = True
    yaml.width = 4096
    rules = (HERE / "rules.txt").read_text(encoding="utf-8")

    # Each character goes in the app's folder too, so you can switch from its settings page.
    chosen = None
    for src in sorted((HERE / "characters").glob("*.yaml")):
        data = yaml.load(src.read_text(encoding="utf-8"))
        data["character_config"]["persona_prompt"] += rules
        with open(a.app / "characters" / f"miso_{src.name}", "w", encoding="utf-8") as f:
            yaml.dump(data, f)
        if src.stem == a.character:
            chosen = data["character_config"]
    if chosen is None:
        raise SystemExit(f"No character called {a.character} in {HERE / 'characters'}")

    conf = yaml.load((a.app / "config_templates/conf.default.yaml").read_text(encoding="utf-8"))
    conf["system_config"]["enable_proxy"] = True  # the door twitch_chat.py comes in by
    char = conf["character_config"]
    voice = a.app / a.voice
    char["tts_config"]["tts_model"] = "sherpa_onnx_tts"
    merge(char["tts_config"]["sherpa_onnx_tts"], {
        "vits_model": f"{a.voice}/{next(voice.glob('*.onnx')).name}",
        "vits_tokens": f"{a.voice}/tokens.txt",
        "vits_data_dir": f"{a.voice}/espeak-ng-data",
        "vits_lexicon": "", "vits_dict_dir": "", "tts_rule_fsts": "",
        "num_threads": 2,
    })
    merge(char, chosen)
    char["human_name"] = a.your_name
    agent = char["agent_config"]
    # Off: otherwise strangers in chat could make her run web searches on your computer.
    agent["agent_settings"]["basic_memory_agent"]["use_mcpp"] = False
    agent["llm_configs"]["ollama_llm"]["model"] = a.model

    out = a.app / "conf.yaml"
    if out.exists():
        shutil.copy2(out, a.app / "conf.yaml.previous")
    with open(out, "w", encoding="utf-8") as f:
        yaml.dump(conf, f)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
