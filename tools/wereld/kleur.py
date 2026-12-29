"""Kleurafwerking zoals in een fotobewerker: AgX, belichting, witbalans en hooguit een lichte contrastcurve. Geen gloed, lensvlekken, kleurranden of verscherping."""


def instellen(sc, p):
    """p: belichting (stops), wit (kelvin), look (AgX-variant), curve ((in, uit), ...) op het eindbeeld."""
    V = sc.view_settings; V.view_transform = "AgX"; V.look = p.get("look", "AgX - Medium High Contrast"); V.exposure = p["belichting"]; V.use_white_balance = True; V.white_balance_temperature = p.get("wit", 7600.); V.use_curve_mapping = bool(p.get("curve"))
    if p.get("curve"):
        c = V.curve_mapping; k = c.curves[3]
        while len(k.points) > 2: k.points.remove(k.points[1])
        for x, y in p["curve"]: k.points.new(x, y)
        c.update()
