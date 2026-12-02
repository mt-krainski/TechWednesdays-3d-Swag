"""Brand constants: filaments, colourways and the standard dimensions every design shares.

Change a value here and every design that uses it follows. See docs/DESIGN_PRINCIPLES.md for the reasoning.
"""

# ---- filaments ----------------------------------------------------------------------------------
FILAMENTS = {  # name -> preview colour
    "black": "#1f2024",
    "green": "#34e56b",   # Tech Wednesdays green
    "red":   "#ff4d4d",   # stands in for the logo's pink layer
    "blue":  "#4d7cff",
    "white": "#f4f5f0",
}
# Filament slots are handed out in this order, skipping filaments a file does not use.
# So black is always slot 1 and green slot 2; red/blue (or white) follow.
SLOT_ORDER = ["black", "green", "red", "blue", "white"]

# ---- colourways ---------------------------------------------------------------------------------
# A design colours its parts by ROLE. A colourway turns roles into filaments.
#   base     the body
#   logo     the W
#   haze_l   the logo's left offset layer, and details that may disappear in the two-colour version
#   haze_r   the logo's right offset layer, same rule
#   pop_a    an accent that must stay visible in every colourway
#   pop_b    a second such accent
COLORWAYS = {
    "two":  {"base": "black", "logo": "green", "haze_l": "black", "haze_r": "black", "pop_a": "green", "pop_b": "green"},
    "four": {"base": "black", "logo": "green", "haze_l": "red",   "haze_r": "blue",  "pop_a": "red",   "pop_b": "blue"},
    "luma": {"base": "green", "logo": "black", "haze_l": "white", "haze_r": "white", "pop_a": "white", "pop_b": "white"},
}
# Designs that name their filaments directly (the name tag) have one fixed look. They are built with this
# alias so the tools have a colourway to ask for; its roles are never used by such a design.
COLORWAYS["fixed"] = COLORWAYS["two"]
ROLES = ("base", "logo", "haze_l", "haze_r", "pop_a", "pop_b")

# ---- printing assumptions -----------------------------------------------------------------------
NOZZLE = 0.4          # mm
LAYER = 0.2           # mm; every height below is a multiple of it
MIN_FEATURE = 0.8     # mm; nothing coloured should be narrower than two extrusion lines
PREFERRED_FEATURE = 0.9

# ---- standard dimensions (mm) -------------------------------------------------------------------
BODY = 2.4            # flat keychains and tags
BODY_THICK = 3.0      # flat things that get handled a lot (coaster floor, cable wrap, coins with two faces)
RELIEF_LOGO = 0.8     # the W stands this far above the body
RELIEF_HAZE = 0.4     # the offset layers stand this far above the body
RELIEF_SHAPE = 0.6    # other raised shapes (a band, a circle under the logo)
INLAY = 0.6           # flush colour, three layers deep
INLAY_THIN = 0.4      # flush colour in parts thinner than 2 mm
SIDE_INLAY = 0.8      # colour set into a vertical face
NOTCH = 2.0           # the pixel corner on rectangles
EDGE_MARGIN = 1.5     # artwork stays this far from an outer edge
LOGO_MARGIN = 2.0     # clear space around the logo inside a simple shape
RING_HOLE = 5.0       # square key-ring hole; round holes are 4.5 mm
RING_WALL = 2.5       # material around a ring hole (2.0 is the floor)
SLOT_CLEARANCE = 0.2  # per side, part into slot
LID_CLEARANCE = 0.25  # per side, lid lip into box
