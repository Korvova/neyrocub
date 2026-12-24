"""Печатный куб: фаза точки набирается целым числом слоёв принтера. Сколько ступенек на полную волну хватает готовому кубу (4 пластинки, без доучивания)?
Плюс неточность высоты каждой точки (в долях волны)."""
import sys, json, numpy as np, torch
from concurrent.futures import ProcessPoolExecutor
import kub_sdvig as sd
from kub_sdvig import *
def f(a):
    lv, er = a; torch.set_num_threads(1); torch.manual_seed(1); z = np.load("kub_zadacha_0.npz"); c = sd.Sd(4, 1, 1); c.A = torch.tensor(z["a"]); c.g = torch.tensor(float(z["g"])); ph = torch.tensor(z["ugly"].astype(np.float32)) / np.pi   # доля волны
    if lv: ph = torch.round(ph * lv) / lv
    c.TH = (ph + er * torch.randn(ph.shape)) * np.pi
    with torch.no_grad(): return {"ступенек на волну": lv or "плавно", "неточность, доля волны": er, "верно": exam(c, 60, random.Random(77))}
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    with ProcessPoolExecutor(8) as ex: R = list(ex.map(f, [(0, 0), (8, 0), (6, 0), (4, 0), (3, 0), (2, 0), (6, .03), (6, .06), (4, .03), (4, .06)]))
    for r in R: print(r)
    json.dump(R, open("itog_stupenki.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
