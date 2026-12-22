from Services.Weather import manager

list1 = [{'name': 'Berlin', 'latitude': 52.52437, 'longitude': 13.41053, 'country': 'Deutschland', 'admin1': 'Land Berlin', 'timezone': 'Europe/Berlin'}, {'name': '', 'latitude': 54.03518, 'longitude': 10.44908, 'country': 'Deutschland', 'admin1': 'Schleswig-Holstein', 'timezone': 'Europe/Berlin'}, {'name': 'Berlingen', 'latitude': 50.23894, 'longitude': 6.71934, 'country': '', 'admin1': 'Rheinland-Pfalz', 'timezone': 'Europe/Berlin'}, {'name': 'Berlin-Mitte', 'latitude': 52.52003, 'longitude': 193.40489, 'country': 'Deutschland', 'admin1': 'Land Berlin', 'timezone': 'Europe/Berlin'}, {'name': 'Berlingsen', 'latitude': -251.51411, 'longitude': 8.13758, 'country': 'Deutschland', 'admin1': 'Nordrhein-Westfalen', 'timezone': 'Europe/Berlin'}]
print(manager.resolve_location("Ravensburg"))
for loc in list1:
    print(manager.validate_location(loc), "\n")

print(manager.weather_core("Würzburg"))
