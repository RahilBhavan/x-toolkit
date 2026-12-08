"""Approved cobalt Isotype variation for labeled share tiles."""
from . import isotype2

MEASURED = True


def design(spec, ctx):
    settings = dict(spec['isotype2'], cobalt=True)
    if spec.get('rotation_variant') == 'isotype_cobalt':
        settings.update(readable=True, top=settings['top'].removeprefix('Tokenized Treasuries share, '))
    result = isotype2.design(dict(spec, isotype2=settings), ctx)
    # The original blue, gold and sky roles are retained. Securitize's filled tiles
    # need a cream edge against cobalt, including its partial last tile.
    result['css'] = result['css'].replace(isotype2.ULTRA, '#243c9e')
    result['html'] = result['html'].replace(isotype2.AMBER, '#ffc540')
    result['css'] += '[data-m="Securitize"]{outline:4px solid #f7eedb;outline-offset:-4px}'
    if spec.get('rotation_variant') == 'isotype_cobalt':
        result['css'] += ('[data-m="Securitize"][data-cut]'
                          '{outline:none;box-shadow:inset 0 4px #f7eedb,inset 0 -4px #f7eedb,'
                          'inset 4px 0 #f7eedb}')
    return result
