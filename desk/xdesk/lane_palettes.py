"""Named lane palette variants with their reviewed color roles."""
import re

HEX_COLOR = re.compile(r'#[0-9a-fA-F]{6}\b')

# Each palette belongs to a single design variant. The key order is the
# source field, ink, and mark colors used by that renderer.
PALETTES = {
    'munich_concentration': {
        'grape-jade': {
            '#594383': '#493773', '#f5f2ea': '#f7f1e6', '#43bd76': '#4cbf87', '#d8cce8': '#cbbfe8',
        },
    },
    'munich_bridge': {
        'saffron-indigo': {'#efa43c': '#e6ad43', '#16275c': '#252b59', '#715031': '#684421'},
    },

    'dubois_delta': {
        'wheat-royal': {'#e2cfb9': '#e7d6ac', '#221712': '#251b14', '#354693': '#233ca2', '#74523c': '#684226'},
    },
    'isotype_cobalt': {
        'ultramarine-tangerine': {'#243c9e': '#233394', '#f7eedb': '#faf0db', '#17140f': '#0a090d', '#79beea': '#79beea', '#ffc540': '#ff9655'},
    },
}


def apply_palette(rendered, variant, palette):
    """Recolor known tokens in both stylesheet and inline mark styles."""
    options = PALETTES.get(variant, {})
    if palette not in options:
        raise ValueError(f'palette {palette!r} is not available for {variant}')
    colors = options[palette]
    result = dict(rendered)
    for key in ('css', 'html'):
        result[key] = HEX_COLOR.sub(lambda match: colors.get(match[0].lower(), match[0]), rendered[key])
    return result
