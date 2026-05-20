from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os
import math


ROOT = r"C:\Users\CAMC\Documents\电脑操作"
OUT_DIR = os.path.join(ROOT, "outputs")
os.makedirs(OUT_DIR, exist_ok=True)

RENDERING = "C:/LIGUANGQING/BaiduSyncdisk/\u6548\u679c\u56fe/\u6548\u679c\u56fe.jpg"
LOGO = "C:/LIGUANGQING/BaiduSyncdisk/\u63a5\u5f85PPT/\u4e2d\u5de5logo.png"
OUT_PNG = os.path.join(OUT_DIR, "camce_tashkent_welcome_cover_16x9.png")
OUT_JPG = os.path.join(OUT_DIR, "camce_tashkent_welcome_cover_16x9.jpg")
OUT_PPTX = os.path.join(OUT_DIR, "camce_tashkent_welcome_cover_16x9.pptx")

W, H = 3840, 2160


def font(path, size):
    return ImageFont.truetype(path, size)


FONT_CN_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_CN = r"C:\Windows\Fonts\msyh.ttc"
FONT_LATIN_BOLD = r"C:\Windows\Fonts\arialbd.ttf"
FONT_LATIN = r"C:\Windows\Fonts\arial.ttf"


def fit_text(draw, text, font_path, max_w, start_size, min_size=32, line_spacing=1.08):
    words = text.split(" ")
    for size in range(start_size, min_size - 1, -2):
        f = font(font_path, size)
        lines = []
        current = ""
        for word in words:
            test = word if not current else current + " " + word
            if draw.textbbox((0, 0), test, font=f)[2] <= max_w:
                current = test
            else:
                if current:
                    lines.append(current)
                current = word
        if current:
            lines.append(current)
        line_h = int(size * line_spacing)
        if all(draw.textbbox((0, 0), line, font=f)[2] <= max_w for line in lines):
            return f, lines, line_h
    f = font(font_path, min_size)
    return f, [text], int(min_size * line_spacing)


def add_linear_gradient(base, bbox, top_rgba, bottom_rgba):
    x0, y0, x1, y1 = bbox
    gw, gh = x1 - x0, y1 - y0
    grad = Image.new("RGBA", (gw, gh), (0, 0, 0, 0))
    px = grad.load()
    for y in range(gh):
        t = y / max(1, gh - 1)
        col = tuple(int(top_rgba[i] * (1 - t) + bottom_rgba[i] * t) for i in range(4))
        for x in range(gw):
            px[x, y] = col
    base.alpha_composite(grad, (x0, y0))


def draw_architecture_shadow(layer):
    d = ImageDraw.Draw(layer, "RGBA")
    base_y = 1940
    col = (4, 70, 63, 96)
    line = (129, 207, 180, 76)
    gold = (234, 198, 97, 90)

    # Registan-inspired long arcade.
    d.rectangle((0, base_y, W, H), fill=(4, 75, 62, 58))
    for x in range(-120, W + 180, 210):
        d.rounded_rectangle((x, base_y - 125, x + 145, base_y + 95), radius=26, fill=col)
        d.pieslice((x + 17, base_y - 118, x + 128, base_y - 8), 180, 360, fill=(16, 124, 106, 48))
        d.rectangle((x + 17, base_y - 62, x + 128, base_y + 95), fill=(16, 124, 106, 48))
        d.line((x + 18, base_y - 62, x + 128, base_y - 62), fill=line, width=3)

    # Domes and minarets as a soft Uzbekistan landmark silhouette.
    centers = [2580, 2950, 3300]
    for cx in centers:
        r = 125 if cx != 2950 else 168
        d.pieslice((cx - r, base_y - 360, cx + r, base_y - 105), 180, 360, fill=(5, 86, 76, 82))
        d.rectangle((cx - r, base_y - 236, cx + r, base_y - 105), fill=(5, 86, 76, 82))
        d.arc((cx - r + 14, base_y - 348, cx + r - 14, base_y - 122), 180, 360, fill=line, width=5)
        d.ellipse((cx - 12, base_y - 378, cx + 12, base_y - 354), fill=gold)

    for x in [2360, 3540]:
        d.rounded_rectangle((x - 34, base_y - 540, x + 34, base_y - 90), radius=28, fill=(4, 75, 67, 82))
        d.polygon([(x - 48, base_y - 540), (x, base_y - 635), (x + 48, base_y - 540)], fill=(4, 75, 67, 86))
        for y in range(base_y - 470, base_y - 130, 78):
            d.line((x - 25, y, x + 25, y), fill=line, width=3)

    # Fine eco-tech lines.
    for i in range(11):
        y = 250 + i * 115
        d.line((2520 + i * 22, y, W, y + 420), fill=(98, 216, 183, 32), width=2)
    for r in [220, 340, 470]:
        d.arc((W - 650 - r, 210 - r, W - 650 + r, 210 + r), 20, 155, fill=(116, 226, 191, 44), width=4)


def rounded_rect_mask(size, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size[0], size[1]), radius=radius, fill=255)
    return mask


def main():
    src = Image.open(RENDERING).convert("RGB")

    # Full-bleed softened background from the same rendering.
    cover_scale = max(W / src.width, H / src.height)
    bg_size = (math.ceil(src.width * cover_scale), math.ceil(src.height * cover_scale))
    bg = src.resize(bg_size, Image.Resampling.LANCZOS)
    bg = bg.crop(((bg.width - W) // 2, (bg.height - H) // 2, (bg.width + W) // 2, (bg.height + H) // 2))
    bg = bg.filter(ImageFilter.GaussianBlur(22)).convert("RGBA")
    add_linear_gradient(bg, (0, 0, W, H), (8, 94, 76, 105), (10, 62, 51, 150))

    # The original rendering is placed complete and proportional, without crop or retouching.
    fit_scale = min(W / src.width, H / src.height)
    fg_size = (round(src.width * fit_scale), round(src.height * fit_scale))
    fg = src.resize(fg_size, Image.Resampling.LANCZOS).convert("RGBA")
    fx, fy = (W - fg.width) // 2, (H - fg.height) // 2
    bg.alpha_composite(fg, (fx, fy))

    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_architecture_shadow(overlay)
    d = ImageDraw.Draw(overlay, "RGBA")

    # Readability panel, transparent enough to retain the effect rendering underneath.
    panel = (170, 230, 1760, 1170)
    add_linear_gradient(overlay, panel, (1, 80, 65, 190), (4, 135, 100, 122))
    d.rounded_rectangle(panel, radius=28, outline=(135, 233, 191, 78), width=3)
    d.line((panel[0] + 56, panel[1] + 86, panel[2] - 70, panel[1] + 86), fill=(174, 239, 201, 95), width=3)
    d.line((panel[0] + 56, panel[3] - 92, panel[2] - 70, panel[3] - 92), fill=(234, 198, 97, 82), width=3)

    # Logo in a clean header plate.
    logo = Image.open(LOGO).convert("RGBA")
    logo_scale = 1.82
    logo = logo.resize((int(logo.width * logo_scale), int(logo.height * logo_scale)), Image.Resampling.LANCZOS)
    plate = Image.new("RGBA", (logo.width + 82, logo.height + 58), (255, 255, 255, 0))
    pmask = rounded_rect_mask(plate.size, 24)
    plate_bg = Image.new("RGBA", plate.size, (255, 255, 255, 230))
    plate.alpha_composite(plate_bg)
    plate.putalpha(pmask.point(lambda v: min(v, 230)))
    plate.alpha_composite(logo, (41, 29))
    overlay.alpha_composite(plate, (210, 85))

    # Text.
    title_lines = ["Hurmatli rahbarlar,", "xush kelibsiz!"]
    uz_sub = "Tekshiruv va yo'l-yo'riq ko'rsatish uchun tashrifingizdan mamnunmiz"
    cn = "\u6b22\u8fce\u5404\u4f4d\u9886\u5bfc\u83b1\u4e34\u68c0\u67e5\u6307\u5bfc\u5de5\u4f5c"
    project = "CAMCE GREEN ENERGY · TASHKENT"

    max_text_w = panel[2] - panel[0] - 150
    title_font = font(FONT_LATIN_BOLD, 128)
    title_lh = 142
    x, y = panel[0] + 72, panel[1] + 180
    for line_text in title_lines:
        d.text((x + 4, y + 5), line_text, font=title_font, fill=(0, 35, 31, 120))
        d.text((x, y), line_text, font=title_font, fill=(245, 255, 248, 255))
        y += title_lh

    sub_font, sub_lines, sub_lh = fit_text(d, uz_sub, FONT_LATIN, max_text_w, 58, 42)
    y += 28
    for line_text in sub_lines:
        d.text((x + 2, y + 3), line_text, font=sub_font, fill=(0, 35, 31, 90))
        d.text((x, y), line_text, font=sub_font, fill=(225, 255, 235, 235))
        y += sub_lh

    cn_font = font(FONT_CN_BOLD, 62)
    d.text((x + 3, y + 48), cn, font=cn_font, fill=(0, 35, 31, 115))
    d.text((x, y + 43), cn, font=cn_font, fill=(219, 255, 228, 248))

    small_font = font(FONT_LATIN, 42)
    d.text((x, panel[3] - 62), project, font=small_font, fill=(210, 246, 224, 220))

    # Decorative eco nodes.
    for i, (cx, cy) in enumerate([(1800, 276), (1695, 372), (1815, 480), (1640, 620)]):
        d.ellipse((cx - 8, cy - 8, cx + 8, cy + 8), fill=(184, 242, 192, 170))
        if i:
            px, py = [(1800, 276), (1695, 372), (1815, 480), (1640, 620)][i - 1]
            d.line((px, py, cx, cy), fill=(184, 242, 192, 78), width=3)

    result = Image.alpha_composite(bg, overlay)

    # Subtle vignette for projection contrast.
    vignette = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vignette)
    for i in range(90):
        alpha = int(100 * (i / 89) ** 2)
        vd.rectangle((i, i, W - i, H - i), outline=alpha, width=1)
    dark = Image.new("RGBA", (W, H), (0, 36, 28, 0))
    dark.putalpha(vignette)
    result = Image.alpha_composite(result, dark)

    rgb = result.convert("RGB")
    rgb.save(OUT_PNG, "PNG")
    rgb.save(OUT_JPG, "JPEG", quality=96, subsampling=0)

    try:
        from pptx import Presentation
        from pptx.util import Inches
        prs = Presentation()
        prs.slide_width = Inches(13.333333)
        prs.slide_height = Inches(7.5)
        slide = prs.slides.add_slide(prs.slide_layouts[6])
        slide.shapes.add_picture(OUT_PNG, 0, 0, width=prs.slide_width, height=prs.slide_height)
        prs.save(OUT_PPTX)
    except Exception as exc:
        print("pptx skipped:", exc)

    print(OUT_PNG)
    print(OUT_JPG)
    if os.path.exists(OUT_PPTX):
        print(OUT_PPTX)


if __name__ == "__main__":
    main()
