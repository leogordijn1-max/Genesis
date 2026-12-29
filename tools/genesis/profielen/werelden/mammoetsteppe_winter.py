"""Mammoetsteppe met fotografische winter. Erft alles van mammoetsteppe en verandert alleen bergen, weer, licht en voorgrond."""
from .mammoetsteppe import *

NAAM = "Mammoetsteppe, winter"; BRON = "wereld/profielen.mammoetsteppe_winter"
SEIZOEN = {**SEIZOEN, "sneeuw": "vers op de vacht, verwaaid op de grond", "weer": "adem, stuifsneeuw, ijskristallen"}
KUNST = {**KUNST, "licht": "gezicht_zon: zon 30 graden opzij met een wolkenbank als vulling", "stand": "voorlopig goedgekeurd na fase 6B"}
LAGEN = {**LAGEN, "land": ("TERREIN", "GEBERGTE", "ROTSEN", "DICHT", "DETAIL"), "weer": ("WIND", "NEVEL", "WEER", "WOLKEN")}
BESTANDEN = dict(wereld="models/local/steppe-v002.blend"); VERSLAGEN = ("docs/fase6a", "docs/fase6b")
