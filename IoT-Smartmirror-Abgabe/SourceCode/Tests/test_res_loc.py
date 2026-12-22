from Services.Weather.manager import resolve_city_candidates, select_best_location

tests = [
    ["würzburg", "würde", "wurzburg"],
    ["gerbrunn", "werden", "gerbrun"],
    ["nürnberg", "nürnberg"],
    ["frankfurt", "frankfurt am main"],
    ["unbekannterortxyz"],
]

for candidates in tests:
    results = resolve_city_candidates(candidates)
    selected = select_best_location(results)

    print("\nInput:", candidates)
    print("Selected:", selected)
