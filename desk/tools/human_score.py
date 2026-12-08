#!/usr/bin/env python3
"""Score how human a post sounds with the public 3-model detector from poseljacob/Inkling-2-Mini-tweet-v5 (MIT).

Runs in its own venv (torch is not in the desk's Python):
  ~/.local/share/x-desk-detector/venv/bin/python tools/human_score.py < texts.json > scores.json
stdin: a JSON list of strings. stdout: a JSON list of {"p_human", "modernbert", "roberta", "deberta"} (0..1, 1 = human).
Ensemble weights 0.40 ModernBERT, 0.35 DeBERTa-v3-large, 0.25 RoBERTa, as published. CPU only.

Caveat: trained on one author's matched human/AI startup tweets; validate on Rahil's own posts before trusting it
(desk/out/detector/EVAL.md). It is a hint for rewriting, never a gate on facts.
"""
import json, os, sys
from pathlib import Path

ROOT = Path(os.environ.get('XDESK_DETECTOR') or Path.home() / '.local/share/x-desk-detector') / 'models'
DET = ROOT / 'human_detector_v5'
WEIGHTS = {'modernbert': 0.40, 'deberta': 0.35, 'roberta': 0.25}


def load():
    import torch, torch.nn as nn
    from transformers import AutoConfig, AutoModel, AutoModelForSequenceClassification, AutoTokenizer
    torch.set_num_threads(max(1, (os.cpu_count() or 4) // 2))
    m = {}
    for k, d in (('modernbert', 'modernbert_base'), ('roberta', 'roberta_base')):
        m[k] = (AutoTokenizer.from_pretrained(DET / d), AutoModelForSequenceClassification.from_pretrained(DET / d).eval())

    class Deberta(nn.Module):           # mean-pooled DeBERTa with a 1-logit head (logit -> p_human)
        def __init__(self):
            super().__init__()
            cfg = AutoConfig.from_pretrained(ROOT / 'desklib')
            self.model = AutoModel.from_config(cfg); self.classifier = nn.Linear(cfg.hidden_size, 1)

        def forward(self, input_ids, attention_mask):
            h = self.model(input_ids=input_ids, attention_mask=attention_mask)[0]
            w = attention_mask.unsqueeze(-1).float()
            return self.classifier((h * w).sum(1) / w.sum(1).clamp(min=1e-9)).view(-1)

    db = Deberta()
    sd = torch.load(DET / 'deberta_v3_large/state_dict.pt', map_location='cpu', weights_only=True)
    missing, unexpected = db.load_state_dict(sd, strict=False)
    if [k for k in missing if not k.endswith('position_ids')] or unexpected:
        raise SystemExit(f'deberta weights did not load: missing {missing[:3]} unexpected {unexpected[:3]}')
    m['deberta'] = (AutoTokenizer.from_pretrained(DET / 'deberta_v3_large'), db.eval())
    return m


def score(texts, models=None):
    import torch
    models = models or load(); out = [dict() for _ in texts]
    with torch.no_grad():
        for k, (tok, model) in models.items():
            for i in range(0, len(texts), 16):
                enc = tok(texts[i:i + 16], padding=True, truncation=True, max_length=256, return_tensors='pt')
                if k == 'deberta': p = torch.sigmoid(model(enc['input_ids'], enc['attention_mask']))
                else: p = torch.softmax(model(**enc).logits, dim=-1)[:, 1]
                for j, v in enumerate(p.tolist()): out[i + j][k] = round(float(v), 4)
    for o in out: o['p_human'] = round(sum(WEIGHTS[k] * o[k] for k in WEIGHTS), 4)
    return out


if __name__ == '__main__':
    texts = json.load(sys.stdin)
    if not isinstance(texts, list) or not all(isinstance(t, str) for t in texts): raise SystemExit('stdin must be a JSON list of strings')
    json.dump(score(texts) if texts else [], sys.stdout)
