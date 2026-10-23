"""EV1 — grades pré-registradas (EV1_PROTOCOL.md §5). Mesma grade compartilhada de guarda
nas três famílias; um fator próprio de 2 níveis por família; 144 configurações cada."""
import itertools

THETA_ON = (0.50, 0.55, 0.60, 0.65, 0.70, 0.75)
AMAX = (2, 3, 4)
GAP = (1, 2)            # unidades de 10 quadros
ENDP = (1, 2)           # unidades de 10 quadros
FAMILY_FACTOR = {
    "S": ("esc", (0.10, 0.20)),          # escalonamento da guarda (único parâmetro livre restante)
    "F": ("rho_max", (0.45, 0.60)),      # limite de fração reutilizada da regra de frescor
    "M": ("W", (4, 8)),                  # janela da EAML
}
DEFAULT_ESC = 0.10
DEV_SEEDS = tuple(range(12001, 12011))
TEST_SEEDS = tuple(range(13001, 13021))


def configs(family):
    name, levels = FAMILY_FACTOR[family]
    out = []
    for i, (th, am, gp, ep, lv) in enumerate(itertools.product(THETA_ON, AMAX, GAP, ENDP, levels)):
        c = dict(theta_on=th, amax=am, gap=gp, endp=ep, esc=DEFAULT_ESC)
        c[name] = lv
        out.append(dict(cfg_id=f"{family}{i:03d}", family=family, cfg=c))
    return out


if __name__ == "__main__":
    for f in "SFM":
        print(f, len(configs(f)), configs(f)[0], configs(f)[-1])
