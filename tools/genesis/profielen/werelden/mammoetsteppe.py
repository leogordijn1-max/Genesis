"""Mammoetsteppe: het eerste volledig uitgewerkte wereldprofiel. De getallen zelf staan in tools/wereld/profielen/mammoetsteppe.py; dit is de ingang met de betekenis erbij."""
NAAM = "Mammoetsteppe"; STATUS = "getest"; BRON = "wereld/profielen.mammoetsteppe"

GEOGRAFIE = dict(tijd="laatste ijstijd, ongeveer 20.000 jaar geleden", land="open grassteppe met rivierdal, uitzicht op bergen", schaal_m=dict(voorgrond=12, midden=130, terrein=14000, bergen=35000))
SEIZOEN = dict(maand="winter", sneeuw="dun, verwaaid", wind=(.93, -.36))
KUNST = dict(camera="C: laag, 50 mm, dier iets links van het midden", licht="gouden, zon 6,5 graden hoog", nevel="zicht 12,5 km")
# welke waarden je om welke reden aanpast; de controle kijkt of ze bestaan
LAGEN = dict(land=("TERREIN", "BERGEN", "ROTSEN", "DICHT"), stof=("SNEEUW", "IJS", "STEEN", "BERGSTEEN"), weer=("WIND", "NEVEL"), spoor=("STAP",), kunst=("LICHT", "CAMERA", "VOORGRAS", "VOORGROND"))
WEZENS = ("mammoet",)
BESTANDEN = dict(wereld="models/local/steppe-v001.blend"); VERSLAGEN = ("docs/fase6a",)
