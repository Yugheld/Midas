"""
Product Mockup Generator
Creates professional product mockups for Gumroad/Etsy listings
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

# Mockup dimensions for Gumroad
COVER_SIZE = (1280, 720)  # 16:9 cover image
PREVIEW_SIZE = (1200, 900)  # 4:3 preview images

# Colors
COLORS = {
    'bg_dark': (15, 15, 20),
    'bg_gradient_top': (25, 30, 45),
    'bg_gradient_bottom': (10, 10, 15),
    'gold': (212, 175, 55),
    'gold_light': (240, 216, 117),
    'blue': (30, 64, 175),
    'green': (5, 150, 105),
    'purple': (124, 58, 237),
    'white': (255, 255, 255),
    'gray': (150, 150, 160),
    'dark_gray': (40, 40, 50),
}

def create_gradient_bg(size, top_color, bottom_color):
    """Create a vertical gradient background"""
    img = Image.new('RGB', size)
    draw = ImageDraw.Draw(img)

    for y in range(size[1]):
        ratio = y / size[1]
        r = int(top_color[0] * (1 - ratio) + bottom_color[0] * ratio)
        g = int(top_color[1] * (1 - ratio) + bottom_color[1] * ratio)
        b = int(top_color[2] * (1 - ratio) + bottom_color[2] * ratio)
        draw.line([(0, y), (size[0], y)], fill=(r, g, b))

    return img

def draw_rounded_rect(draw, xy, radius, fill):
    """Draw a rounded rectangle"""
    x1, y1, x2, y2 = xy
    draw.rectangle([x1 + radius, y1, x2 - radius, y2], fill=fill)
    draw.rectangle([x1, y1 + radius, x2, y2 - radius], fill=fill)
    draw.ellipse([x1, y1, x1 + 2*radius, y1 + 2*radius], fill=fill)
    draw.ellipse([x2 - 2*radius, y1, x2, y1 + 2*radius], fill=fill)
    draw.ellipse([x1, y2 - 2*radius, x1 + 2*radius, y2], fill=fill)
    draw.ellipse([x2 - 2*radius, y2 - 2*radius, x2, y2], fill=fill)

def draw_slide_mockup(draw, x, y, width, height, accent_color, title="Slide Title"):
    """Draw a simplified slide mockup"""
    # Shadow
    shadow_offset = 8
    draw_rounded_rect(draw, (x + shadow_offset, y + shadow_offset,
                             x + width + shadow_offset, y + height + shadow_offset),
                     8, (0, 0, 0, 100))

    # Slide background
    draw_rounded_rect(draw, (x, y, x + width, y + height), 8, COLORS['white'])

    # Accent bar at top
    draw.rectangle([x, y, x + width, y + 6], fill=accent_color)

    # Title placeholder
    draw.rectangle([x + 20, y + 25, x + width//2, y + 45], fill=accent_color)

    # Content lines
    line_color = (200, 200, 210)
    for i in range(4):
        line_y = y + 70 + i * 25
        line_width = width - 60 - (i * 20)
        draw.rectangle([x + 30, line_y, x + 30 + line_width, line_y + 10], fill=line_color)

def get_font(size, bold=False):
    """Get a font, falling back to default if needed"""
    try:
        if bold:
            return ImageFont.truetype("arialbd.ttf", size)
        return ImageFont.truetype("arial.ttf", size)
    except:
        try:
            if bold:
                return ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf", size)
            return ImageFont.truetype("C:/Windows/Fonts/arial.ttf", size)
        except:
            return ImageFont.load_default()

def create_cover_mockup(output_path):
    """Create the main cover image showing all 3 templates"""
    img = create_gradient_bg(COVER_SIZE, COLORS['bg_gradient_top'], COLORS['bg_gradient_bottom'])
    draw = ImageDraw.Draw(img)

    # Title
    title_font = get_font(48, bold=True)
    subtitle_font = get_font(24)

    title = "Professional SaaS Pitch Deck Templates"
    subtitle = "3 Color Schemes | 27 Slides Each | Instant Download"

    # Draw title with gold color
    title_bbox = draw.textbbox((0, 0), title, font=title_font)
    title_width = title_bbox[2] - title_bbox[0]
    draw.text(((COVER_SIZE[0] - title_width) // 2, 40), title,
              font=title_font, fill=COLORS['gold'])

    # Draw subtitle
    sub_bbox = draw.textbbox((0, 0), subtitle, font=subtitle_font)
    sub_width = sub_bbox[2] - sub_bbox[0]
    draw.text(((COVER_SIZE[0] - sub_width) // 2, 100), subtitle,
              font=subtitle_font, fill=COLORS['gray'])

    # Draw three slide mockups representing each color scheme
    slide_width = 340
    slide_height = 190
    start_y = 180
    gap = 40

    schemes = [
        ('Corporate Blue', COLORS['blue']),
        ('Growth Green', COLORS['green']),
        ('Innovation Purple', COLORS['purple'])
    ]

    total_width = (slide_width * 3) + (gap * 2)
    start_x = (COVER_SIZE[0] - total_width) // 2

    label_font = get_font(18)

    for i, (name, color) in enumerate(schemes):
        x = start_x + i * (slide_width + gap)

        # Draw slide
        draw_slide_mockup(draw, x, start_y, slide_width, slide_height, color)

        # Draw label below
        label_bbox = draw.textbbox((0, 0), name, font=label_font)
        label_width = label_bbox[2] - label_bbox[0]
        label_x = x + (slide_width - label_width) // 2
        draw.text((label_x, start_y + slide_height + 15), name,
                  font=label_font, fill=color)

    # Bottom section - features
    feature_y = 480
    features = ["✓ PowerPoint Format", "✓ Speaker Notes", "✓ Commercial License", "✓ Bonus Guide"]
    feature_font = get_font(20)

    total_feat_width = sum(draw.textbbox((0, 0), f, font=feature_font)[2] for f in features) + 80 * 3
    feat_x = (COVER_SIZE[0] - total_feat_width) // 2

    for feat in features:
        draw.text((feat_x, feature_y), feat, font=feature_font, fill=COLORS['white'])
        feat_bbox = draw.textbbox((0, 0), feat, font=feature_font)
        feat_x += feat_bbox[2] - feat_bbox[0] + 80

    # Price badge
    badge_font = get_font(32, bold=True)
    price = "$39"
    draw.text((COVER_SIZE[0] - 120, COVER_SIZE[1] - 80), price,
              font=badge_font, fill=COLORS['gold_light'])

    img.save(output_path, quality=95)
    print(f"Created: {output_path}")

def create_slide_preview(output_path, title, accent_color, slide_content):
    """Create a preview image showing a specific slide type"""
    img = create_gradient_bg(PREVIEW_SIZE, COLORS['bg_gradient_top'], COLORS['bg_gradient_bottom'])
    draw = ImageDraw.Draw(img)

    # Header
    header_font = get_font(36, bold=True)
    draw.text((50, 30), title, font=header_font, fill=COLORS['gold'])

    # Main slide mockup (larger)
    slide_width = 900
    slide_height = 506  # 16:9 ratio
    slide_x = (PREVIEW_SIZE[0] - slide_width) // 2
    slide_y = 120

    # Shadow
    shadow_img = Image.new('RGBA', PREVIEW_SIZE, (0, 0, 0, 0))
    shadow_draw = ImageDraw.Draw(shadow_img)
    draw_rounded_rect(shadow_draw, (slide_x + 15, slide_y + 15,
                                    slide_x + slide_width + 15, slide_y + slide_height + 15),
                     12, (0, 0, 0, 80))
    shadow_img = shadow_img.filter(ImageFilter.GaussianBlur(10))
    img.paste(shadow_img, (0, 0), shadow_img)

    draw = ImageDraw.Draw(img)  # Recreate draw after paste

    # Slide background
    draw_rounded_rect(draw, (slide_x, slide_y, slide_x + slide_width, slide_y + slide_height),
                     12, COLORS['white'])

    # Accent bar
    draw.rectangle([slide_x, slide_y, slide_x + slide_width, slide_y + 8], fill=accent_color)

    # Slide content
    content_font = get_font(28, bold=True)
    body_font = get_font(18)

    # Title in slide
    draw.rectangle([slide_x + 40, slide_y + 50, slide_x + 400, slide_y + 85], fill=accent_color)

    # Placeholder content lines
    line_color = (180, 180, 190)
    bullet_color = accent_color

    for i, line in enumerate(slide_content[:5]):
        line_y = slide_y + 120 + i * 55
        # Bullet
        draw.ellipse([slide_x + 50, line_y + 5, slide_x + 65, line_y + 20], fill=bullet_color)
        # Line
        draw.rectangle([slide_x + 80, line_y, slide_x + 80 + len(line) * 8, line_y + 18], fill=line_color)

    # Bottom label
    label_font = get_font(16)
    label = "Each slide includes speaker notes with guidance"
    label_bbox = draw.textbbox((0, 0), label, font=label_font)
    label_width = label_bbox[2] - label_bbox[0]
    draw.text(((PREVIEW_SIZE[0] - label_width) // 2, PREVIEW_SIZE[1] - 50), label,
              font=label_font, fill=COLORS['gray'])

    img.save(output_path, quality=95)
    print(f"Created: {output_path}")

def create_bonus_mockup(output_path):
    """Create mockup for the bonus PDF guide"""
    img = create_gradient_bg(PREVIEW_SIZE, COLORS['bg_gradient_top'], COLORS['bg_gradient_bottom'])
    draw = ImageDraw.Draw(img)

    # Header
    header_font = get_font(36, bold=True)
    draw.text((50, 30), "BONUS INCLUDED", font=header_font, fill=COLORS['gold'])

    # PDF mockup (document style)
    doc_width = 500
    doc_height = 650
    doc_x = (PREVIEW_SIZE[0] - doc_width) // 2
    doc_y = 100

    # Shadow
    draw_rounded_rect(draw, (doc_x + 10, doc_y + 10, doc_x + doc_width + 10, doc_y + doc_height + 10),
                     8, (0, 0, 0, 60))

    # Document
    draw_rounded_rect(draw, (doc_x, doc_y, doc_x + doc_width, doc_y + doc_height), 8, COLORS['white'])

    # Red accent (PDF style)
    draw.rectangle([doc_x, doc_y, doc_x + doc_width, doc_y + 80], fill=(220, 50, 50))

    # Title on document
    title_font = get_font(24, bold=True)
    title = "10 FATAL"
    title2 = "PITCH DECK MISTAKES"
    draw.text((doc_x + 30, doc_y + 15), title, font=title_font, fill=COLORS['white'])
    draw.text((doc_x + 30, doc_y + 45), title2, font=title_font, fill=COLORS['white'])

    # Content lines
    line_color = (200, 200, 210)
    mistakes = [
        "1. Leading with features, not problems",
        "2. Inflated TAM numbers",
        "3. No clear differentiation",
        "4. Weak traction slides",
        "5. Hiding bad news",
        "6. Too many slides",
        "7. Vague use of funds",
        "8. No clear ask",
        "9. Underselling the team",
        "10. No urgency"
    ]

    list_font = get_font(16)
    for i, mistake in enumerate(mistakes):
        y = doc_y + 110 + i * 50
        draw.text((doc_x + 30, y), mistake, font=list_font, fill=COLORS['dark_gray'])
        # Underline
        draw.rectangle([doc_x + 30, y + 25, doc_x + doc_width - 30, y + 26], fill=line_color)

    # Value badge
    value_font = get_font(20, bold=True)
    draw.text((doc_x + doc_width - 120, doc_y + doc_height - 50), "$19 Value",
              font=value_font, fill=COLORS['gold'])

    # Bottom text
    bottom_font = get_font(18)
    bottom_text = "Included FREE with your purchase"
    bottom_bbox = draw.textbbox((0, 0), bottom_text, font=bottom_font)
    draw.text(((PREVIEW_SIZE[0] - (bottom_bbox[2] - bottom_bbox[0])) // 2, PREVIEW_SIZE[1] - 50),
              bottom_text, font=bottom_font, fill=COLORS['white'])

    img.save(output_path, quality=95)
    print(f"Created: {output_path}")

def main():
    output_dir = os.path.dirname(os.path.abspath(__file__)) + "/pitch_deck_templates/mockups"
    os.makedirs(output_dir, exist_ok=True)

    print("Creating Product Mockups...")
    print("=" * 50)

    # Cover image
    create_cover_mockup(os.path.join(output_dir, "cover_mockup.jpg"))

    # Slide previews
    create_slide_preview(
        os.path.join(output_dir, "preview_problem_slide.jpg"),
        "Problem Slide Example",
        COLORS['blue'],
        ["Target audience wastes X hours every week",
         "Current solutions are expensive and slow",
         "This costs businesses $X billion annually",
         "Quote from customer validating pain point"]
    )

    create_slide_preview(
        os.path.join(output_dir, "preview_traction_slide.jpg"),
        "Traction Slide Example",
        COLORS['green'],
        ["$X MRR with X% month-over-month growth",
         "X paying customers including notable names",
         "X% retention rate / X% monthly churn",
         "Key milestone showing momentum"]
    )

    create_slide_preview(
        os.path.join(output_dir, "preview_team_slide.jpg"),
        "Team Slide Example",
        COLORS['purple'],
        ["Founder 1: Previous relevant experience",
         "Founder 2: Domain expertise",
         "Advisors: Notable industry advisors",
         "Why this team will win"]
    )

    # Bonus mockup
    create_bonus_mockup(os.path.join(output_dir, "bonus_guide_mockup.jpg"))

    print("=" * 50)
    print(f"All mockups created in: {output_dir}")

if __name__ == "__main__":
    main()
