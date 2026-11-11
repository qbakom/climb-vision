"""Ladder rung 4: permutation-invariant set encoders (DeepSet, Set Transformer) in PyTorch.

Each hold of a route is a token: learned hold embedding + role embedding (start/middle/top) +
projection of continuous features (wall x/y and, optionally, hold attributes from the board map).
Heads: softmax classification (cross-entropy) or CORAL-style cumulative logits for ordinal
regression (Cao, Mirjalili, Raschka 2020): logit_k = s(x) + b_k, P(y > k) = sigmoid(logit_k).
"""

from __future__ import annotations

import copy
import os
from dataclasses import asdict, dataclass

import numpy as np
import torch
from torch import nn

from climbvision.board import Board
from climbvision.features import token_arrays
from climbvision.models.base import GradeModel, cumulative_to_class_proba
from climbvision.route import Route


@dataclass
class SetNetConfig:
    arch: str = "deepset"  # deepset | settransformer
    head: str = "ce"  # ce | coral
    d: int = 128
    heads: int = 4
    layers: int = 2
    dropout: float = 0.1
    lr: float = 2e-3
    weight_decay: float = 1e-4
    batch_size: int = 256
    max_epochs: int = 60
    patience: int = 8
    holdout_frac: float = 0.1
    attributes: bool = False
    hold_embedding: bool = True  # False = the model sees only coordinates (+ attributes), not hold identity
    n_seeds: int = 3


class SetNet(nn.Module):
    def __init__(self, n_holds: int, n_cont: int, n_classes: int, cfg: SetNetConfig):
        super().__init__()
        d = cfg.d
        self.cfg = cfg
        self.hold_emb = nn.Embedding(n_holds + 1, d, padding_idx=0)
        self.role_emb = nn.Embedding(3, d)
        self.cont_proj = nn.Linear(n_cont, d)
        if cfg.arch == "deepset":
            self.phi = nn.Sequential(
                nn.LayerNorm(d), nn.Linear(d, d), nn.GELU(), nn.Dropout(cfg.dropout), nn.Linear(d, d), nn.GELU()
            )
            pooled = 2 * d
        elif cfg.arch == "settransformer":
            layer = nn.TransformerEncoderLayer(
                d_model=d, nhead=cfg.heads, dim_feedforward=2 * d, dropout=cfg.dropout,
                batch_first=True, norm_first=True,
            )
            self.enc = nn.TransformerEncoder(layer, num_layers=cfg.layers, enable_nested_tensor=False)
            self.seed_vec = nn.Parameter(torch.randn(1, 1, d) * 0.02)
            self.pma = nn.MultiheadAttention(d, cfg.heads, dropout=cfg.dropout, batch_first=True)
            pooled = d
        else:
            raise ValueError(cfg.arch)
        self.rho = nn.Sequential(nn.Linear(pooled, d), nn.GELU(), nn.Dropout(cfg.dropout))
        if cfg.head == "ce":
            self.out = nn.Linear(d, n_classes)
        else:
            self.out = nn.Linear(d, 1, bias=False)
            self.thresholds = nn.Parameter(torch.zeros(n_classes - 1))

    def forward(self, hold_idx, role_idx, cont, mask):
        h = self.role_emb(role_idx) + self.cont_proj(cont)
        if self.cfg.hold_embedding:
            h = h + self.hold_emb(hold_idx)
        if self.cfg.arch == "deepset":
            h = self.phi(h)
            m = mask.unsqueeze(-1).float()
            mean = (h * m).sum(1) / m.sum(1).clamp(min=1.0)
            mx = h.masked_fill(~mask.unsqueeze(-1), -1e4).max(1).values
            z = torch.cat([mean, mx], dim=1)
        else:
            h = self.enc(h, src_key_padding_mask=~mask)
            q = self.seed_vec.expand(h.size(0), -1, -1)
            z, _ = self.pma(q, h, h, key_padding_mask=~mask)
            z = z.squeeze(1)
        z = self.rho(z)
        if self.cfg.head == "ce":
            return self.out(z)
        return self.out(z) + self.thresholds  # (n, K-1) cumulative logits


def _device() -> torch.device:
    return torch.device(os.environ.get("CLIMBVISION_DEVICE", "cpu"))


class SetNetModel(GradeModel):
    def __init__(self, n_classes: int, cfg: SetNetConfig | None = None, seed: int = 0):
        super().__init__(n_classes)
        self.cfg = cfg or SetNetConfig()
        self.seed = seed
        self.ordinal = self.cfg.head == "coral"
        ident = "" if self.cfg.hold_embedding else "[no-id]"
        self.name = f"{self.cfg.arch}{ident}{'+attr' if self.cfg.attributes else ''}-{self.cfg.head}"
        self.nets_: list[SetNet] = []
        self.history_: list[dict] = []

    # ----------------------------------------------------------------------------------
    def _tensors(self, routes, board, max_len):
        hi, ri, ct, mk = token_arrays(routes, board, with_attributes=self.cfg.attributes, max_len=max_len)
        return [torch.from_numpy(a) for a in (hi, ri, ct, mk)]

    def _loss(self, out, y):
        if self.cfg.head == "ce":
            return nn.functional.cross_entropy(out, y)
        k = torch.arange(self.n_classes - 1, device=out.device)
        target = (y.unsqueeze(1) > k.unsqueeze(0)).float()
        return nn.functional.binary_cross_entropy_with_logits(out, target)

    def _proba(self, net, tensors, batch=2048):
        net.eval()
        outs = []
        dev = _device()
        with torch.no_grad():
            for s in range(0, len(tensors[0]), batch):
                o = net(*(t[s : s + batch].to(dev) for t in tensors))
                if self.cfg.head == "ce":
                    outs.append(torch.softmax(o, dim=1).cpu().numpy())
                else:
                    outs.append(cumulative_to_class_proba(torch.sigmoid(o).cpu().numpy()))
        return np.concatenate(outs)

    def fit(self, routes: list[Route], y: np.ndarray, board: Board):
        torch.set_num_threads(max(1, min(8, os.cpu_count() or 1)))
        dev = _device()
        self.max_len_ = max(len(r.holds()) for r in routes)
        X = self._tensors(routes, board, self.max_len_)
        y_t = torch.from_numpy(np.array(y, dtype=np.int64))  # copy: writable
        n = len(routes)
        rng = np.random.default_rng(12345)  # same internal holdout for every seed
        perm = rng.permutation(n)
        n_hold = max(1, int(n * self.cfg.holdout_frac))
        hold_idx, train_idx = perm[:n_hold], perm[n_hold:]
        self.nets_, self.history_ = [], []
        n_cont = X[2].shape[-1]
        for s in range(self.cfg.n_seeds):
            seed = self.seed * 1000 + s
            torch.manual_seed(seed)
            g = np.random.default_rng(seed)
            net = SetNet(len(board), n_cont, self.n_classes, self.cfg).to(dev)
            if self.cfg.head == "coral":
                with torch.no_grad():  # initialise thresholds at the training prior
                    cum = np.array([(y[train_idx] > k).mean() for k in range(self.n_classes - 1)])
                    cum = np.clip(cum, 1e-4, 1 - 1e-4)
                    net.thresholds.copy_(torch.from_numpy(np.log(cum / (1 - cum))).float())
            opt = torch.optim.AdamW(net.parameters(), lr=self.cfg.lr, weight_decay=self.cfg.weight_decay)
            sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=self.cfg.max_epochs)
            best, best_state, bad, hist = np.inf, None, 0, []
            Xh = [t[hold_idx].to(dev) for t in X]
            yh = y_t[hold_idx].to(dev)
            for epoch in range(self.cfg.max_epochs):
                net.train()
                order = train_idx[g.permutation(len(train_idx))]
                tot = 0.0
                for b in range(0, len(order), self.cfg.batch_size):
                    idx = order[b : b + self.cfg.batch_size]
                    out = net(*(t[idx].to(dev) for t in X))
                    loss = self._loss(out, y_t[idx].to(dev))
                    opt.zero_grad()
                    loss.backward()
                    nn.utils.clip_grad_norm_(net.parameters(), 1.0)
                    opt.step()
                    tot += loss.item() * len(idx)
                sched.step()
                net.eval()
                with torch.no_grad():
                    hl = self._loss(net(*Xh), yh).item()
                hist.append({"epoch": epoch, "train_loss": tot / len(train_idx), "holdout_loss": hl})
                if hl < best - 1e-4:
                    best, best_state, bad = hl, copy.deepcopy(net.state_dict()), 0
                else:
                    bad += 1
                    if bad >= self.cfg.patience:
                        break
            net.load_state_dict(best_state)
            self.nets_.append(net.cpu() if dev.type != "cpu" else net)
            self.history_.append({"seed": seed, "best_holdout_loss": best, "epochs": len(hist), "curve": hist})
        return self

    def predict_proba(self, routes: list[Route], board: Board) -> np.ndarray:
        X = self._tensors(routes, board, max(self.max_len_, max(len(r.holds()) for r in routes)))
        dev = _device()
        ps = []
        for net in self.nets_:
            net.to(dev)
            ps.append(self._proba(net, X))
            net.cpu()
        return np.mean(ps, axis=0)

    def describe(self):
        return {"name": self.name, "ordinal": self.ordinal, "config": asdict(self.cfg),
                "seeds": [h["seed"] for h in self.history_], "epochs": [h["epochs"] for h in self.history_]}

    # ----------------------------------------------------------------------------------
    def save(self, path_prefix: str, board_ids: list[str], class_names: list[str]) -> None:
        torch.save(
            {
                "config": asdict(self.cfg),
                "n_classes": self.n_classes,
                "max_len": self.max_len_,
                "board_ids": board_ids,
                "class_names": class_names,
                "state_dicts": [net.state_dict() for net in self.nets_],
                "n_cont": self.nets_[0].cont_proj.in_features,
            },
            path_prefix + ".pt",
        )

    @classmethod
    def load(cls, path: str) -> tuple["SetNetModel", dict]:
        blob = torch.load(path, map_location="cpu", weights_only=True)
        cfg = SetNetConfig(**blob["config"])
        m = cls(blob["n_classes"], cfg)
        m.max_len_ = blob["max_len"]
        for sd in blob["state_dicts"]:
            net = SetNet(len(blob["board_ids"]), blob["n_cont"], blob["n_classes"], cfg)
            net.load_state_dict(sd)
            net.eval()
            m.nets_.append(net)
        return m, blob
