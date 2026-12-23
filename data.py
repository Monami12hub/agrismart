"""Shared data used by all parts.
crops: {crop_id: {name, season, area, expected, actual, price}}
actual is None until the crop is harvested.
"""
crops = {}
LIMIT = 1_000_000_000      # largest number accepted anywhere
expenses = []
SEASONS = ("Kharif", "Rabi", "Zaid")
CATEGORIES = ("Seeds", "Fertilizer", "Pesticides", "Labour")
