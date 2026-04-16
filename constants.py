# constants.py — Dijkstra Quest
# All visual constants and game settings

SCREEN_W  = 1100
SCREEN_H  = 720
FPS       = 60

# Game area (where the graph is drawn)
AREA_X, AREA_Y = 20, 20
AREA_W, AREA_H = 1060, 555

# HUD panel at bottom
HUD_Y  = 585
HUD_H  = 115

# ── Colors ──────────────────────────────────────────────
C_BG       = (10,  14,  28)   # window background
C_AREA_BG  = (16,  21,  38)   # graph area background
C_PANEL    = (20,  26,  46)   # HUD panel
C_BORDER   = (45,  60,  95)   # panel borders

# Node fills
C_NODE      = (45,  65, 105)  # default node
C_NODE_RING = (70,  95, 150)  # default ring
C_HOVER     = (80, 125, 195)  # hovered adjacent
C_REACHABLE = (55,  90, 140)  # reachable (not hovered)
C_PLAYER    = (35, 195, 100)  # player node
C_MONSTER   = (210,  55,  55) # monster node
C_EXIT      = (35, 155, 225)  # exit node
C_STAR_NODE = (190, 160,  25) # star node (uncollected)
C_STAR_DONE = ( 60,  55,  15) # star node (collected)

# Edge colors
C_EDGE      = (30,  45,  78)  # default edge
C_OPTIMAL   = (35, 155,  75)  # optimal path hint (green dashed)
C_MONST_E   = (155, 35,  35)  # monster chase path (red dashed)

# Star polygon
C_STAR      = (255, 210,  40)
C_STAR_OUT  = (190, 140,   8)
C_STAR_GREY = ( 65,  55,  10)

# Text
C_TEXT      = (195, 215, 255)
C_TEXT2     = (120, 140, 185)
C_GOOD      = ( 70, 220, 120)
C_BAD       = (220,  75,  75)
C_GOLD      = (255, 200,  50)
C_WHITE     = (255, 255, 255)

# ── Geometry ─────────────────────────────────────────────
R_NODE  = 22   # node circle radius
R_STAR  = 11   # star polygon radius
CLICK_R = 28   # click detection radius
