"""The factories, and what each one rolls. The first unit is the one a factory starts with; its number in the list is its number in a roll."""
FACTORIES = {
    "armlab": ("armck", ["armpw", "armflea", "armrock", "armham", "armjeth", "armwar"]),
    "armvp": ("armcv", ["armfav", "armflash", "armstump", "armsam", "armmlv"]),
    "armap": ("armca", ["armfig", "armpeep", "armthund", "armatlas"]),
    "armsy": ("armcs", ["armpt", "armroy", "armsub", "armtship"]),
    "corlab": ("corck", ["corak", "corstorm", "corthud", "corcrash"]),
    "corvp": ("corcv", ["corfav", "corgator", "corraid", "cormist", "corlevlr", "cormlv"]),
    "corap": ("corca", ["corveng", "corfink", "corshad", "corvalk"]),
    "corsy": ("corcs", ["corpt", "corroy", "corsub", "cortship"]),
    # Level 2: rolls and slots cost more
    "armalab": ("armack", ["armzeus", "armfast", "armfido", "armmav", "armsnipe", "armamph", "armvader", "armaser", "armmark", "armspy", "armfark", "armdecom"]),
    "armavp": ("armacv", ["armcroc", "armbull", "armlatnk", "armmart", "armmerl", "armspid", "armyork", "armmanni", "armscab", "armjam", "armseer"]),
    "armaap": ("armaca", ["armbrawl", "armpnix", "armlance", "armhawk", "armawac"]),
    "armasy": ("armacsub", ["armsubk", "armcrus", "armmship", "armbats", "armaas", "armcarry", "armscram", "armsjam"]),
    "coralab": ("corack", ["corpyro", "corcan", "corfast", "corsumo", "corhrk", "cormort", "coramph", "corroach", "corspec", "corvoyr", "corspy", "cornecro", "cordecom"]),
    "coravp": ("coracv", ["corseal", "correap", "corgol", "cormart", "corvroc", "corsent", "cormabm", "coreter", "corvrad"]),
    "coraap": ("coraca", ["corape", "corhurc", "cortitan", "corvamp", "corawac"]),
    "corasy": ("coracsub", ["corshark", "corcrus", "cormship", "corbats", "corarch", "corssub", "corcarry", "corsjam"]),
}
LEVEL_2 = {"armalab", "armavp", "armaap", "armasy", "coralab", "coravp", "coraap", "corasy"}
NO_BOOST = {"armaap", "coraap"}  # what these make is never faster, as a quick Level 2 plane gets past any defence; a Scrap one can be slower
NOT_BUILDERS = {"armcarry", "corcarry"}  # builders by their definitions, which only repair the aircraft that land on them
BUILDER = 15  # a rolled construction unit's number, in every factory

# The modifiers, by the number a roll has for them (slots.c and mod/panel.lua have the same).
MODS = {"dmg": 1, "arm": 2, "rate": 3, "spd": 4, "rep": 5, "bld": 6}


def pool(armed, builder):
    """What a unit can roll: one with no weapon has no damage or fire rate, and one that builds has build speed."""
    return (["dmg", "arm", "rate", "spd", "rep"] if armed else ["bld", "arm", "spd", "rep"] if builder else ["arm", "spd", "rep"])


HOW_MANY = [2, 0, 1, 2, 3, 3]
SCRAP, STANDARD, REFINED, ADVANCED, PROTOTYPE, LEGENDARY = range(6)


def looks(mods):
    """Every (rarity, modifiers) a unit with this pool can have, in the order its pictures are in. Scrap never repairs itself.
    The last two are for the radar planes, which have only two modifiers without speed (NO_BOOST)."""
    from itertools import combinations
    return [(t, c) for t in range(6) for c in combinations([m for m in mods if t != SCRAP or m != "rep"], HOW_MANY[t])] + ([(t, ("arm", "rep")) for t in (PROTOTYPE, LEGENDARY)] if mods == ["arm", "spd", "rep"] else [])


def about(unit):
    """(armed, builds) of a unit, from its definition."""
    import sys
    from pathlib import Path
    here = Path(__file__).resolve().parent
    sys.path[:0] = [str(here / "art"), str(here.parent / "nanoslop/art")]
    import look
    i = look.tdf(look.rd(f"units/{unit}.fbi"))["unitinfo"]
    return any(i.get(f"weapon{k}") for k in (1, 2, 3)), i.get("builder") == "1" and unit not in NOT_BUILDERS


def header():
    """The factories for slots.c."""
    rows = []
    for name, (builder, units) in FACTORIES.items():
        kinds = [about(u) for u in units]
        bits = lambda k: sum(1 << i for i, q in enumerate(kinds) if q[k])
        rows.append('  {"%s", "%s", {%s}, %d, %d, %d, %d, %d},' % (name.upper(), builder.upper(), ", ".join(f'"{u.upper()}"' for u in units), bits(0), bits(1), len(units), name in LEVEL_2, name in NO_BOOST))
    return """// Made from factories.py: don't change it here.
typedef struct {
  char name[10], builder[10], unit[15][10];
  unsigned short armed, builds;  // a bit for each that has a weapon, and that builds
  unsigned char count, level;  // how many it rolls, and 1 for a Level 2 factory
  unsigned char no_boost;  // 1 when what it makes is never faster
} Fac;
enum { FAC_COUNT = %d };
static const Fac FACS[FAC_COUNT] = {
%s
};
""" % (len(rows), "\n".join(rows))


def lua():
    """The factories and the order of the pictures, for panel.lua."""
    rows = ['  {name = "%s", builder = "%s", units = {%s}, level = %d},' % (n.upper(), b.upper(), ", ".join(f'"{u.upper()}"' for u in us), 1 + (n in LEVEL_2)) for n, (b, us) in FACTORIES.items()]
    pools = {}
    for b, us in FACTORIES.values():
        for u in [b] + us:
            pools[u] = pool(*about(u))
    kinds = sorted({tuple(p) for p in pools.values()})
    at = lambda p: ", ".join("[%d] = %d" % (t << 6 | sum(1 << (MODS[m] - 1) for m in c), i) for i, (t, c) in enumerate(looks(p)))
    return "-- Made from factories.py: don't change it here.\nlocal FACTORIES = {\n%s\n}\nlocal LOOKS = {\n%s\n}\nlocal LOOKS_OF = {%s}\n\n" % (
        "\n".join(rows), "\n".join("  {%s}," % at(list(k)) for k in kinds), ", ".join(f"{u.upper()} = {kinds.index(tuple(p)) + 1}" for u, p in pools.items()))


if __name__ == "__main__":
    import sys
    print({"header": header, "lua": lua}[sys.argv[1]](), end="")
