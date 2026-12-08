"""
SaaS Pitch Deck Template Generator
Creates professional pitch deck templates with multiple color schemes
"""

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
import os

# Color schemes
SCHEMES = {
    'corporate_blue': {
        'primary': RGBColor(0x1E, 0x40, 0xAF),      # Deep blue
        'secondary': RGBColor(0x3B, 0x82, 0xF6),    # Bright blue
        'accent': RGBColor(0x06, 0xB6, 0xD4),       # Cyan
        'text_dark': RGBColor(0x1F, 0x29, 0x37),    # Dark gray
        'text_light': RGBColor(0xFF, 0xFF, 0xFF),   # White
        'bg_light': RGBColor(0xF8, 0xFA, 0xFC),     # Light gray
    },
    'growth_green': {
        'primary': RGBColor(0x05, 0x96, 0x69),      # Green
        'secondary': RGBColor(0x10, 0xB9, 0x81),    # Emerald
        'accent': RGBColor(0x84, 0xCC, 0x16),       # Lime
        'text_dark': RGBColor(0x1F, 0x29, 0x37),    # Dark gray
        'text_light': RGBColor(0xFF, 0xFF, 0xFF),   # White
        'bg_light': RGBColor(0xF0, 0xFD, 0xF4),     # Light green
    },
    'innovation_purple': {
        'primary': RGBColor(0x7C, 0x3A, 0xED),      # Purple
        'secondary': RGBColor(0xA7, 0x8B, 0xFA),    # Light purple
        'accent': RGBColor(0xEC, 0x48, 0x99),       # Pink
        'text_dark': RGBColor(0x1F, 0x29, 0x37),    # Dark gray
        'text_light': RGBColor(0xFF, 0xFF, 0xFF),   # White
        'bg_light': RGBColor(0xFA, 0xF5, 0xFF),     # Light purple
    }
}

# Slide content structure
SLIDES = [
    {
        'type': 'title',
        'title': '[COMPANY NAME]',
        'subtitle': 'Tagline that captures your value proposition in one sentence',
        'notes': 'GUIDANCE: Replace with your company name and a compelling tagline. Keep it under 10 words. Focus on the outcome you deliver, not features.'
    },
    {
        'type': 'section',
        'title': 'The Problem',
        'notes': 'SECTION: Problem slides establish why your solution needs to exist.'
    },
    {
        'type': 'content',
        'title': 'The Problem',
        'bullets': [
            '[Target audience] wastes [X hours/dollars] every [time period] on [painful task]',
            'Current solutions are [expensive / slow / complicated / outdated]',
            'This costs businesses $[X billion] annually in lost productivity',
            '[Stat or quote that validates the pain point]'
        ],
        'notes': 'GUIDANCE: Be specific with numbers. Use customer quotes if you have them. The problem should feel urgent and expensive.'
    },
    {
        'type': 'content',
        'title': 'Why Now?',
        'bullets': [
            '[Technology shift] has made this problem solvable for the first time',
            '[Market trend] is accelerating demand for solutions',
            'Competitors are still using [outdated approach]',
            'Window of opportunity: [X months/years] before market consolidates'
        ],
        'notes': 'GUIDANCE: Explain why THIS moment is the right time. What changed recently? New technology? Regulation? Market shift?'
    },
    {
        'type': 'section',
        'title': 'Our Solution',
        'notes': 'SECTION: Solution slides show what you built and why it works.'
    },
    {
        'type': 'content',
        'title': 'Introducing [Product Name]',
        'bullets': [
            '[One sentence description of what your product does]',
            'Key differentiator: [What makes you 10x better]',
            'Built for [specific user persona]',
            'Result: [Quantified outcome customers achieve]'
        ],
        'notes': 'GUIDANCE: Lead with the outcome, not features. "We help X do Y 10x faster" is better than "AI-powered platform with machine learning."'
    },
    {
        'type': 'content',
        'title': 'How It Works',
        'bullets': [
            'Step 1: [User action] → [What happens]',
            'Step 2: [Product magic] → [User benefit]',
            'Step 3: [Outcome delivered] → [Business impact]',
            'Total time: [X minutes vs. X hours with alternatives]'
        ],
        'notes': 'GUIDANCE: Show the user journey in 3-4 simple steps. Use before/after comparisons. Include screenshots on the next slide.'
    },
    {
        'type': 'content',
        'title': 'Product Demo',
        'bullets': [
            '[Insert product screenshots here]',
            'Show the key workflow',
            'Highlight the "aha moment"',
            'Keep it simple - 2-3 screens maximum'
        ],
        'notes': 'GUIDANCE: Replace this with actual product screenshots. Show the interface that delivers your key value. Investors want to see the product is real and usable.'
    },
    {
        'type': 'section',
        'title': 'Market Opportunity',
        'notes': 'SECTION: Market slides prove the opportunity is big enough.'
    },
    {
        'type': 'content',
        'title': 'Market Size',
        'bullets': [
            'TAM: $[X]B - [Total market definition]',
            'SAM: $[X]B - [Serviceable market you can address]',
            'SOM: $[X]M - [Realistic 3-year target]',
            'Growing at [X]% annually'
        ],
        'notes': 'GUIDANCE: Be realistic. VCs see inflated TAMs constantly. Bottom-up analysis (# of customers × price) is more credible than top-down reports.'
    },
    {
        'type': 'content',
        'title': 'Target Customer',
        'bullets': [
            'Primary: [Job title] at [Company type/size]',
            'Pain point: [Specific problem they face daily]',
            'Budget: [Typical spend on this category]',
            'Decision process: [How they buy, who approves]'
        ],
        'notes': 'GUIDANCE: Be specific about WHO buys. "Marketing managers at B2B SaaS companies with 50-200 employees" is better than "businesses."'
    },
    {
        'type': 'section',
        'title': 'Traction',
        'notes': 'SECTION: Traction slides prove you can execute. This is often the most important section.'
    },
    {
        'type': 'content',
        'title': 'Traction & Milestones',
        'bullets': [
            '$[X] MRR with [X]% month-over-month growth',
            '[X] paying customers including [notable names]',
            '[X]% retention rate / [X]% monthly churn',
            'Key milestone: [Recent achievement that proves momentum]'
        ],
        'notes': 'GUIDANCE: Lead with your strongest metric. Show growth rate, not just absolute numbers. "$5K MRR growing 40% monthly" > "$5K MRR"'
    },
    {
        'type': 'content',
        'title': 'Customer Love',
        'bullets': [
            '"[Compelling customer quote about results achieved]"',
            '— [Name], [Title] at [Company]',
            '',
            'NPS Score: [X] | Customer Rating: [X]/5'
        ],
        'notes': 'GUIDANCE: Use real quotes from real customers. Specific results ("saved 10 hours/week") beat generic praise ("great product").'
    },
    {
        'type': 'section',
        'title': 'Business Model',
        'notes': 'SECTION: Business model slides show how you make money.'
    },
    {
        'type': 'content',
        'title': 'Business Model',
        'bullets': [
            'Revenue model: [SaaS subscription / Usage-based / etc.]',
            'Pricing: $[X]/month for [tier] → $[X]/month for [tier]',
            'Average contract value: $[X]/year',
            'Gross margin: [X]%'
        ],
        'notes': 'GUIDANCE: Show your pricing tiers. Explain why customers upgrade. High gross margins (70%+) are expected for SaaS.'
    },
    {
        'type': 'content',
        'title': 'Unit Economics',
        'bullets': [
            'CAC: $[X] (Customer Acquisition Cost)',
            'LTV: $[X] (Lifetime Value)',
            'LTV:CAC Ratio: [X]:1',
            'Payback period: [X] months'
        ],
        'notes': 'GUIDANCE: LTV:CAC of 3:1+ is healthy. Show you understand your economics even if early stage. Explain how these improve at scale.'
    },
    {
        'type': 'section',
        'title': 'Competition',
        'notes': 'SECTION: Competition slides show you understand the landscape and why you win.'
    },
    {
        'type': 'content',
        'title': 'Competitive Landscape',
        'bullets': [
            'Direct competitors: [Name 2-3 direct competitors]',
            'Indirect competitors: [Alternative solutions customers use]',
            'Our advantage: [Why we win]',
            'Defensibility: [What makes this hard to copy]'
        ],
        'notes': 'GUIDANCE: Never say "no competitors." Show you know the landscape. A 2x2 matrix works well here. Focus on your differentiation.'
    },
    {
        'type': 'section',
        'title': 'Team',
        'notes': 'SECTION: Team slides prove you can execute on the vision.'
    },
    {
        'type': 'content',
        'title': 'Team',
        'bullets': [
            '[Founder 1]: [Previous experience that makes them credible]',
            '[Founder 2]: [Relevant expertise or achievements]',
            'Advisors: [Notable advisors if any]',
            'Why us: [Unique insight or unfair advantage]'
        ],
        'notes': 'GUIDANCE: Highlight relevant experience. Prior exits, domain expertise, or working together before are all positives. Keep it brief.'
    },
    {
        'type': 'section',
        'title': 'Financials',
        'notes': 'SECTION: Financial slides show the path to scale.'
    },
    {
        'type': 'content',
        'title': 'Financial Projections',
        'bullets': [
            'Year 1: $[X] ARR',
            'Year 2: $[X] ARR ([X]x growth)',
            'Year 3: $[X] ARR ([X]x growth)',
            'Path to profitability: [Year X]'
        ],
        'notes': 'GUIDANCE: Be ambitious but defensible. Show the assumptions behind the numbers. VCs expect 3x+ annual growth for early stage.'
    },
    {
        'type': 'content',
        'title': 'Use of Funds',
        'bullets': [
            'Product: [X]% - [Specific development goals]',
            'Sales & Marketing: [X]% - [Growth initiatives]',
            'Team: [X]% - [Key hires planned]',
            'Operations: [X]% - [Infrastructure, tools]'
        ],
        'notes': 'GUIDANCE: Show you have a plan. Product and sales usually dominate. Be specific about what each dollar accomplishes.'
    },
    {
        'type': 'section',
        'title': 'The Ask',
        'notes': 'SECTION: The ask slide clearly states what you need.'
    },
    {
        'type': 'content',
        'title': 'The Ask',
        'bullets': [
            'Raising: $[X] [Seed / Series A]',
            'Use of funds: [18-24 months runway to achieve X milestone]',
            'Target close: [Date]',
            'Lead investor committed: [Yes/No and who]'
        ],
        'notes': 'GUIDANCE: Be specific about amount and terms. State what milestone this funding gets you to. Show urgency if you have momentum.'
    },
    {
        'type': 'title',
        'title': 'Thank You',
        'subtitle': '[your@email.com] | [yourwebsite.com]',
        'notes': 'GUIDANCE: Make it easy to contact you. Include your email and website. Some founders add a calendar link for meetings.'
    }
]

def set_text_color(paragraph, color):
    """Set the color of all runs in a paragraph"""
    for run in paragraph.runs:
        run.font.color.rgb = color

def add_title_slide(prs, content, scheme):
    """Add a title slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank

    # Add colored rectangle at top
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(2.5)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = scheme['primary']
    shape.line.fill.background()

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.8), Inches(9), Inches(1))
    tf = title_box.text_frame
    tf.paragraphs[0].text = content['title']
    tf.paragraphs[0].font.size = Pt(44)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = scheme['text_light']
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Subtitle
    sub_box = slide.shapes.add_textbox(Inches(0.5), Inches(3.2), Inches(9), Inches(1))
    tf = sub_box.text_frame
    tf.paragraphs[0].text = content['subtitle']
    tf.paragraphs[0].font.size = Pt(20)
    tf.paragraphs[0].font.color.rgb = scheme['text_dark']
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Add notes
    if content.get('notes'):
        slide.notes_slide.notes_text_frame.text = content['notes']

def add_section_slide(prs, content, scheme):
    """Add a section divider slide"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank

    # Full background
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = scheme['primary']
    shape.line.fill.background()

    # Section title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1))
    tf = title_box.text_frame
    tf.paragraphs[0].text = content['title']
    tf.paragraphs[0].font.size = Pt(48)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = scheme['text_light']
    tf.paragraphs[0].alignment = PP_ALIGN.CENTER

    # Add notes
    if content.get('notes'):
        slide.notes_slide.notes_text_frame.text = content['notes']

def add_content_slide(prs, content, scheme):
    """Add a content slide with bullets"""
    slide = prs.slides.add_slide(prs.slide_layouts[6])  # Blank

    # Accent bar at top
    shape = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.1)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = scheme['secondary']
    shape.line.fill.background()

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.8))
    tf = title_box.text_frame
    tf.paragraphs[0].text = content['title']
    tf.paragraphs[0].font.size = Pt(32)
    tf.paragraphs[0].font.bold = True
    tf.paragraphs[0].font.color.rgb = scheme['primary']

    # Bullets
    bullet_box = slide.shapes.add_textbox(Inches(0.7), Inches(1.5), Inches(8.5), Inches(4.5))
    tf = bullet_box.text_frame
    tf.word_wrap = True

    for i, bullet in enumerate(content['bullets']):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = bullet
        p.font.size = Pt(20)
        p.font.color.rgb = scheme['text_dark']
        p.space_before = Pt(12)
        p.level = 0

    # Add notes
    if content.get('notes'):
        slide.notes_slide.notes_text_frame.text = content['notes']

def create_pitch_deck(scheme_name, output_dir):
    """Create a complete pitch deck with the given color scheme"""
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(5.625)  # 16:9

    scheme = SCHEMES[scheme_name]

    for slide_content in SLIDES:
        if slide_content['type'] == 'title':
            add_title_slide(prs, slide_content, scheme)
        elif slide_content['type'] == 'section':
            add_section_slide(prs, slide_content, scheme)
        elif slide_content['type'] == 'content':
            add_content_slide(prs, slide_content, scheme)

    # Save
    filename = f"SaaS_Pitch_Deck_{scheme_name.title().replace('_', '_')}.pptx"
    filepath = os.path.join(output_dir, filename)
    prs.save(filepath)
    print(f"Created: {filepath}")
    return filepath

if __name__ == "__main__":
    output_dir = os.path.dirname(os.path.abspath(__file__)) + "/pitch_deck_templates"
    os.makedirs(output_dir, exist_ok=True)

    print("Creating SaaS Pitch Deck Templates...")
    print("=" * 50)

    for scheme in SCHEMES.keys():
        create_pitch_deck(scheme, output_dir)

    print("=" * 50)
    print(f"All templates created in: {output_dir}")
    print(f"Total slides per template: {len(SLIDES)}")
