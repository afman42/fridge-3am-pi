"""One frame: the leftovers' emergency meeting, while the milk keeps watch.

Original, deterministic RGB raster art. Python standard library only; the
renderer never reads assets, files, clocks, randomness, or the network.
"""
import binascii
import math
import os
import struct
import zlib

W = H = 1024
canvas = bytearray(W * H * 3)
INK = (24, 28, 48)
WHITE = (255, 253, 237)
CYAN = (205, 240, 248)
YELLOW = (255, 225, 113)
BLUE = (57, 129, 211)


def fill(color):
    canvas[:] = bytes(color) * (W * H)


def rect(x, y, w, h, color):
    x0, y0 = max(0, int(x)), max(0, int(y))
    x1, y1 = min(W, int(x + w)), min(H, int(y + h))
    if x1 <= x0 or y1 <= y0:
        return
    span = bytes(color) * (x1 - x0)
    for yy in range(y0, y1):
        start = (yy * W + x0) * 3
        canvas[start:start + len(span)] = span


def ellipse(cx, cy, rx, ry, color):
    if rx <= 0 or ry <= 0:
        return
    for yy in range(max(0, math.ceil(cy - ry)), min(H - 1, math.floor(cy + ry)) + 1):
        extent = rx * math.sqrt(max(0, 1 - ((yy - cy) / ry) ** 2))
        left, right = math.ceil(cx - extent), math.floor(cx + extent)
        rect(left, yy, right - left + 1, 1, color)


def circle(cx, cy, r, color):
    ellipse(cx, cy, r, r, color)


def rounded_rect(x, y, w, h, radius, color):
    r = min(radius, w / 2, h / 2)
    rect(x + r, y, w - 2 * r, h, color)
    rect(x, y + r, w, h - 2 * r, color)
    for xx in (x + r, x + w - r - 1):
        for yy in (y + r, y + h - r - 1):
            circle(xx, yy, r, color)


def line(x0, y0, x1, y1, color=INK, width=6):
    steps = max(1, math.ceil(math.hypot(x1 - x0, y1 - y0) / 1.5))
    for i in range(steps + 1):
        t = i / steps
        circle(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, width / 2, color)


def polygon(points, color):
    for yy in range(max(0, math.ceil(min(y for _, y in points))),
                    min(H, math.ceil(max(y for _, y in points)))):
        scan = yy + 0.5
        crossings = []
        for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
            if (ay <= scan < by) or (by <= scan < ay):
                crossings.append(ax + (scan - ay) * (bx - ax) / (by - ay))
        crossings.sort()
        for i in range(0, len(crossings), 2):
            left, right = math.ceil(crossings[i]), math.ceil(crossings[i + 1])
            rect(left, yy, right - left, 1, color)


def poly(points, color, width=6):
    polygon(points, color)
    for (ax, ay), (bx, by) in zip(points, points[1:] + points[:1]):
        line(ax, ay, bx, by, INK, width)


def box(x, y, w, h, color, radius=12, stroke=6):
    rounded_rect(x, y, w, h, radius, INK)
    rounded_rect(x + stroke, y + stroke, w - 2 * stroke,
                 h - 2 * stroke, max(0, radius - stroke), color)


def oval(cx, cy, rx, ry, color, stroke=6):
    ellipse(cx, cy, rx, ry, INK)
    ellipse(cx, cy, rx - stroke, ry - stroke, color)


def eye(x, y, r=14, dx=0, dy=0):
    circle(x, y, r + 3, INK)
    circle(x, y, r, WHITE)
    circle(x + dx, y + dy, max(4, r * 0.43), INK)


def eyes(x, y, gap=35, r=14, dx=0, dy=0):
    eye(x, y, r, dx, dy)
    eye(x + gap, y, r, dx, dy)


def closed_eye(x, y, width=22):
    line(x - width / 2, y - 3, x, y + 3, width=5)
    line(x, y + 3, x + width / 2, y - 3, width=5)


def smile(x, y, width=22):
    line(x - width / 2, y, x - 4, y + 7, width=5)
    line(x - 4, y + 7, x + 5, y + 7, width=5)
    line(x + 5, y + 7, x + width / 2, y, width=5)


FONT = {
    '3': ('11110', '00001', '00001', '01110', '00001', '00001', '11110'),
    '0': ('01110', '10001', '10011', '10101', '11001', '10001', '01110'),
    ':': ('00000', '00100', '00100', '00000', '00100', '00100', '00000'),
    ' ': ('00000',) * 7,
    'A': ('01110', '10001', '10001', '11111', '10001', '10001', '10001'),
    'M': ('10001', '11011', '10101', '10101', '10001', '10001', '10001'),
}


def draw_text(text, x, y, scale=2, color=YELLOW):
    for char in text:
        for row, bits in enumerate(FONT[char]):
            for col, bit in enumerate(bits):
                if bit == '1':
                    rect(x + col * scale, y + row * scale, scale, scale, color)
        x += 6 * scale


def star(x, y, r):
    polygon([(x, y - r), (x + 3, y - 3), (x + r, y), (x + 3, y + 3),
             (x, y + r), (x - 3, y + 3), (x - r, y), (x - 3, y - 3)], WHITE)


def scene():
    fill((13, 17, 38))
    # Quiet kitchen: one moon, two stars, and a literal three-o'clock clock.
    box(23, 32, 121, 158, (36, 52, 88), 17)
    box(33, 42, 101, 138, (20, 30, 62), 10, 3)
    circle(76, 88, 27, YELLOW)
    circle(88, 77, 26, (20, 30, 62))
    star(112, 130, 8)
    star(57, 151, 6)
    oval(950, 57, 49, 49, (100, 128, 157), 5)
    circle(950, 57, 39, WHITE)
    for ax, ay, bx, by in ((950, 23, 950, 29), (984, 57, 978, 57),
                          (950, 91, 950, 85), (916, 57, 922, 57)):
        line(ax, ay, bx, by, width=3)
    line(950, 57, 950, 31, width=6)
    line(950, 57, 974, 57, width=7)
    circle(950, 57, 5, INK)
    draw_text('3:00 AM', 909, 119, 2)
    rect(0, 972, 1024, 52, (19, 25, 46))
    ellipse(518, 975, 430, 32, (10, 13, 29))
    ellipse(518, 975, 373, 20, (7, 10, 23))
    # Big open refrigerator, with an angled, narrow open door on the right.
    box(150, 90, 691, 882, (184, 207, 224), 43, 8)
    line(179, 122, 179, 932, (235, 247, 251), 7)
    box(184, 123, 623, 817, CYAN, 23, 7)
    polygon([(194, 144), (235, 169), (235, 912), (194, 930)], (161, 205, 221))
    polygon([(235, 906), (795, 906), (797, 931), (194, 931)], (152, 193, 209))
    # Nested flat tints suggest a soft, warm bulb without an alpha channel.
    polygon([(457, 145), (538, 145), (792, 690), (237, 690)], (215, 242, 240))
    polygon([(466, 145), (530, 145), (712, 518), (286, 518)], (224, 246, 235))
    polygon([(479, 146), (518, 146), (608, 320), (387, 320)], (237, 250, 225))
    box(457, 133, 83, 26, YELLOW, 10, 5)
    rect(470, 140, 55, 9, WHITE)
    poly([(815, 112), (899, 158), (899, 949), (815, 970)], (132, 163, 187), 8)
    poly([(829, 147), (882, 177), (882, 922), (829, 937)], (180, 205, 215), 5)
    line(886, 196, 886, 903, (219, 234, 236), 5)
    box(901, 390, 17, 184, (85, 112, 141), 8, 4)
    # Two little preserves in the open door's racks.
    for yy, jam in ((287, (223, 96, 98)), (590, (230, 173, 63))):
        box(837, yy, 41, 83, jam, 10, 4)
        box(833, yy - 9, 49, 18, (224, 226, 207), 5, 4)
        rect(845, yy + 25, 25, 23, (255, 230, 179))
        poly([(828, yy + 63), (886, yy + 75), (886, yy + 94),
              (828, yy + 82)], (117, 151, 176), 4)
    # Shelves sit behind the characters rather than cutting across faces.
    for yy in (343, 704):
        ellipse(507, yy - 7, 272, 13, (155, 202, 216))
        box(199, yy, 599, 17, (138, 178, 199), 5, 5)
        rect(207, yy + 3, 582, 4, (245, 255, 247))
    # Top: milk is the lookout, swinging a torch across the egg witnesses.
    polygon([(347, 260), (687, 177), (666, 331)], (247, 245, 187))
    for ax, ay, bx, by in ((347, 260, 687, 177), (687, 177, 666, 331),
                          (666, 331, 347, 260)):
        line(ax, ay, bx, by, (223, 183, 75), 8)
    polygon([(347, 260), (668, 211), (655, 309)], (255, 249, 203))
    line(252, 316, 244, 334, width=7)
    line(303, 316, 314, 334, width=7)
    poly([(215, 197), (238, 163), (301, 163), (326, 196),
          (326, 319), (215, 319)], WHITE)
    poly([(301, 163), (326, 196), (326, 319), (302, 307)], (97, 170, 222), 5)
    poly([(215, 197), (239, 163), (253, 196)], (135, 202, 235), 5)
    line(239, 163, 297, 163, width=7)
    rect(221, 273, 80, 38, BLUE)
    # A pictorial milk drop takes the place of a printed label.
    polygon([(260, 280), (250, 294), (250, 300), (258, 305),
             (268, 301), (271, 294)], WHITE)
    eyes(243, 233, 35, 13, 3)
    line(226, 213, 252, 220, width=7)
    line(268, 220, 291, 212, width=7)
    line(253, 259, 273, 259, width=5)
    line(216, 259, 201, 283, width=7)
    line(201, 283, 217, 293, width=7)
    line(325, 262, 342, 267, width=8)
    poly([(336, 254), (361, 250), (367, 269), (342, 278)], (63, 76, 104), 5)
    oval(365, 259, 8, 14, YELLOW, 3)
    for ex, ey in ((427, 281), (487, 274), (547, 281)):
        oval(ex, ey, 31, 59, (255, 236, 196), 5)
        eyes(ex - 11, ey - 5, 22, 9, -2, -1)
        ellipse(ex + 1, ey + 17, 5, 7, INK)
    poly([(390, 306), (579, 306), (566, 334), (402, 334)], (171, 145, 116), 5)
    for ex in (422, 482, 542):
        poly([(ex - 19, 309), (ex, 319), (ex + 19, 309)], (206, 179, 140), 4)
    # Sleepy ketchup and a three-stroke, unlettered snore.
    box(688, 217, 79, 116, (216, 66, 70), 20, 6)
    poly([(703, 219), (709, 187), (747, 187), (754, 219)], (229, 83, 78), 5)
    box(706, 175, 45, 24, (244, 240, 208), 6, 5)
    rounded_rect(698, 257, 59, 58, 12, (255, 199, 111))
    closed_eye(712, 273, 16)
    closed_eye(740, 273, 16)
    ellipse(727, 297, 5, 7, INK)
    line(764, 191, 782, 191, WHITE, 4)
    line(782, 191, 765, 177, WHITE, 4)
    line(765, 177, 782, 177, WHITE, 4)
    # The main event. One enormous white plate is the conference table.
    ellipse(505, 684, 218, 14, (156, 204, 208))
    poly([(484, 607), (525, 607), (528, 670), (481, 670)], (190, 211, 216), 6)
    oval(505, 674, 71, 13, WHITE, 5)
    oval(505, 613, 222, 57, (163, 198, 208), 7)
    oval(505, 602, 222, 54, WHITE, 6)
    ellipse(505, 600, 196, 37, (230, 240, 227))
    ellipse(505, 598, 174, 27, (251, 249, 229))
    # Chairman: a tub of leftovers, lid worn like a rakish committee hat.
    line(298, 548, 288, 581, width=8)
    line(339, 548, 349, 580, width=8)
    poly([(248, 478), (368, 478), (353, 559), (265, 559)], (55, 161, 185), 6)
    poly([(261, 494), (356, 494), (348, 547), (270, 547)], (86, 187, 197), 3)
    oval(309, 479, 62, 20, (242, 208, 138), 5)
    for xx, yy, rr, col in ((277, 477, 10, (231, 138, 65)),
                            (307, 477, 12, (122, 172, 78)),
                            (337, 481, 9, (231, 138, 65))):
        circle(xx, yy, rr, col)
    poly([(249, 455), (351, 436), (374, 449), (263, 472)], (49, 119, 147), 5)
    line(266, 451, 348, 438, (125, 207, 211), 5)
    eyes(287, 511, 38, 14, 3, -1)
    oval(310, 542, 15, 13, INK, 2)
    ellipse(312, 548, 8, 4, (239, 121, 126))
    line(253, 511, 232, 491, width=8)
    line(232, 491, 236, 452, width=8)
    circle(236, 454, 7, (86, 187, 197))
    line(236, 451, 227, 412, (113, 133, 151), 8)
    oval(224, 405, 12, 20, (206, 222, 224), 4)
    line(366, 517, 388, 533, width=8)
    line(388, 533, 410, 528, width=8)
    # Three bold dots in an oversized bubble, readable at thumbnail size.
    poly([(335, 428), (331, 445), (365, 427)], WHITE, 5)
    box(280, 366, 173, 67, WHITE, 27, 6)
    for xx in (319, 366, 413):
        circle(xx, 399, 10, INK)
    # Cake quietly hides the evidence: fork behind its back and a big bite.
    line(541, 531, 568, 549, width=8)
    line(568, 549, 576, 523, width=8)
    line(576, 533, 588, 478, (105, 123, 145), 6)
    line(575, 480, 596, 485, (105, 123, 145), 5)
    for xx in (576, 586, 596):
        line(xx, 482, xx + 3, 467, (105, 123, 145), 4)
    line(464, 556, 457, 576, width=7)
    line(517, 553, 529, 573, width=7)
    poly([(431, 474), (503, 444), (554, 474), (543, 562), (431, 562)], (105, 57, 56), 6)
    polygon([(437, 505), (548, 505), (545, 518), (437, 518)], (255, 201, 146))
    polygon([(437, 537), (544, 537), (542, 550), (437, 550)], (255, 201, 146))
    poly([(431, 474), (503, 444), (554, 474), (478, 489)], (157, 84, 71), 5)
    circle(500, 455, 10, (234, 87, 79))
    line(502, 445, 506, 437, (69, 121, 78), 4)
    circle(551, 488, 24, INK)
    circle(554, 485, 23, (215, 242, 240))
    eyes(457, 517, 43, 18, -7, -1)
    line(440, 490, 471, 495, width=6)
    line(486, 495, 516, 487, width=6)
    line(481, 547, 496, 543, width=5)
    # Cheese is unconvinced. Crossed arms form a conspicuous X.
    line(639, 558, 629, 580, width=7)
    line(698, 558, 709, 577, width=7)
    poly([(607, 479), (689, 451), (748, 479), (738, 566), (607, 566)], (255, 196, 56), 6)
    poly([(607, 479), (689, 451), (748, 479), (660, 498)], (255, 224, 101), 5)
    for xx, yy, rr in ((632, 485, 8), (694, 471, 9), (726, 544, 9), (621, 546, 7)):
        circle(xx, yy, rr, (218, 142, 43))
    eyes(647, 514, 36, 13, -4)
    line(634, 494, 656, 499, width=6)
    line(675, 499, 696, 493, width=6)
    line(660, 539, 679, 539, width=5)
    line(608, 526, 634, 556, width=8)
    line(634, 556, 689, 549, width=8)
    line(738, 526, 706, 559, width=8)
    line(706, 559, 656, 548, width=8)
    circle(685, 549, 6, (255, 223, 121))
    circle(659, 548, 6, (255, 223, 121))
    # A tiny agenda and solitary crumb on the shared table.
    poly([(456, 584), (512, 581), (530, 610), (470, 614)], WHITE, 3)
    for yy in (591, 598, 605):
        line(474, yy, 506, yy - 2, (141, 161, 164), 3)
    circle(566, 605, 5, (146, 81, 52))
    circle(576, 611, 2, (146, 81, 52))
    # Foreground listener: the pickle pokes its head out of an open jar.
    box(247, 602, 112, 94, (95, 171, 151), 18, 6)
    rounded_rect(258, 614, 90, 71, 11, (147, 205, 171))
    for xx, yy in ((271, 651), (329, 654), (303, 675)):
        ellipse(xx, yy, 10, 21, (89, 156, 102))
    oval(303, 604, 57, 16, (203, 231, 203), 5)
    box(272, 543, 62, 96, (106, 174, 74), 28, 5)
    eyes(288, 574, 25, 10, 3, -2)
    smile(303, 600, 18)
    for xx, yy in ((283, 615), (320, 609), (298, 552)):
        circle(xx, yy, 3, (64, 129, 71))
    oval(303, 634, 54, 11, (185, 219, 185), 4)
    line(257, 651, 266, 677, (220, 243, 216), 5)
    # The carrot's vote is unmistakable, right arm up, hand above its head.
    line(733, 592, 766, 569, width=8)
    line(766, 569, 766, 520, width=8)
    circle(766, 516, 9, (249, 155, 65))
    line(763, 513, 761, 497, width=5)
    line(769, 513, 773, 500, width=5)
    poly([(680, 561), (738, 568), (701, 690)], (246, 133, 49), 6)
    poly([(701, 564), (679, 539), (694, 537), (707, 550),
          (708, 526), (721, 531), (722, 550), (738, 540), (743, 552),
          (722, 570)], (69, 157, 83), 5)
    eyes(695, 592, 25, 10, -3, -1)
    smile(704, 615, 18)
    line(688, 635, 699, 638, (190, 84, 43), 4)
    line(704, 652, 714, 652, (190, 84, 43), 4)
    line(682, 611, 658, 626, width=7)
    line(658, 626, 649, 614, width=7)
    # Bottom shelf: the night shift downstairs has already fallen asleep.
    ellipse(382, 912, 155, 13, (142, 187, 198))
    poly([(225, 793), (259, 744), (475, 744), (495, 811)], (197, 158, 115), 6)
    poly([(239, 789), (268, 756), (465, 756), (480, 801)], (238, 211, 170), 4)
    poly([(228, 810), (491, 810), (476, 904), (241, 904)], (214, 175, 128), 6)
    poly([(242, 818), (476, 818), (464, 885), (250, 885)], (255, 233, 190), 4)
    # Pizza is a single big sleeping triangular character, not a separate panel.
    poly([(263, 780), (442, 780), (367, 902)], (232, 161, 67), 6)
    poly([(277, 784), (429, 784), (366, 889)], (255, 210, 86), 4)
    line(269, 780, 440, 780, (160, 89, 54), 20)
    line(270, 776, 440, 776, (228, 154, 75), 10)
    for xx, yy, rr in ((293, 827, 12), (406, 827, 12), (365, 860, 10)):
        circle(xx, yy, rr, (197, 71, 61))
    closed_eye(332, 835, 24)
    closed_eye(375, 835, 24)
    ellipse(354, 852, 5, 6, INK)
    # A cushion and cap make yogurt's bedtime silhouette clear.
    ellipse(564, 911, 65, 11, (150, 196, 203))
    poly([(509, 796), (616, 796), (604, 905), (522, 905)], (242, 234, 235), 6)
    poly([(517, 833), (610, 833), (604, 889), (523, 889)], (175, 133, 200), 3)
    oval(563, 798, 56, 14, (231, 221, 228), 5)
    eyes_yogurt = 854
    closed_eye(546, eyes_yogurt, 19)
    closed_eye(580, eyes_yogurt, 19)
    ellipse(564, 878, 5, 7, INK)
    poly([(519, 789), (548, 735), (596, 773), (626, 776),
          (611, 794)], (131, 108, 183), 5)
    line(524, 786, 608, 791, (215, 201, 235), 9)
    circle(628, 776, 10, INK)
    circle(628, 776, 6, WHITE)
    # Three droopy preserve jars, each a full little 120-pixel sleeper.
    for xx, col in ((655, (223, 115, 97)), (701, (214, 169, 68)),
                    (747, (113, 169, 124))):
        box(xx, 796, 43, 113, col, 13, 4)
        box(xx - 2, 786, 47, 22, (100, 137, 153), 5, 4)
        rect(xx + 6, 790, 28, 4, (161, 195, 201))
        for ex in (xx + 12, xx + 30):
            eye(ex, 844, 7, 0, 3)
            rect(ex - 7, 836, 15, 8, col)
            line(ex - 7, 844, ex + 7, 844, width=3)
        ellipse(xx + 21, 874, 4, 6, INK)
        line(xx + 8, 818, xx + 8, 829, (246, 224, 183), 3)
    # Feet and sill finish the frame; all comedy lives inside one open fridge.
    box(194, 961, 64, 22, (59, 77, 103), 5, 4)
    box(746, 961, 64, 22, (59, 77, 103), 5, 4)


def png_bytes():
    def chunk(kind, data):
        return (struct.pack('>I', len(data)) + kind + data
                + struct.pack('>I', binascii.crc32(kind + data) & 0xffffffff))
    stride = W * 3
    scanlines = bytearray((stride + 1) * H)
    for y in range(H):
        # bytearray starts at zero: every row's first byte is filter 0.
        start = y * (stride + 1)
        scanlines[start + 1:start + 1 + stride] = canvas[y * stride:(y + 1) * stride]
    return (b'\x89PNG\r\n\x1a\n'
            + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', zlib.compress(scanlines, 9))
            + chunk(b'IEND', b''))


def main():
    scene()
    data = png_bytes()
    output_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    os.makedirs(output_dir, exist_ok=True)
    image_path = os.path.join(output_dir, 'entry.png')
    with open(image_path, 'wb') as handle:
        handle.write(data)
    os.chmod(image_path, 0o644)
    caption_path = os.path.join(output_dir, 'entry.txt')
    with open(caption_path, 'w', encoding='utf-8') as handle:
        handle.write('3 a.m.: the leftovers call an emergency meeting; the cake hides the evidence while the milk keeps watch.\n')
    os.chmod(caption_path, 0o644)
    print(len(data))


if __name__ == '__main__':
    main()
