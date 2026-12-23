"""Every location in one place. Nothing else in the engine may contain an absolute path.
ROOT = the video project (folder above tools/). Shared assets stay in the skill folder (EV_SKILL, set by ev.py)."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))).replace('\\', '/')
SKILL = (os.environ.get('EV_SKILL') or os.path.dirname(ROOT)).replace('\\', '/')
ASSETS = SKILL + '/assets'
MH = ASSETS + '/makehuman'
REF_DIR = ROOT + '/ref'
QUALITY = os.environ.get('EV_QUALITY', 'high')

_W = 'C:/Windows/Fonts/'
_O, _LB = '/usr/share/fonts/truetype/open-sans/', '/usr/share/fonts/truetype/liberation/'
FONTS = {
    'black': [_W + 'seguibl.ttf', _O + 'OpenSans-ExtraBold.ttf', _LB + 'LiberationSans-Bold.ttf'],
    'semi': [_W + 'seguisb.ttf', _O + 'OpenSans-Semibold.ttf', _LB + 'LiberationSans-Bold.ttf'],
    'impact': [_W + 'impact.ttf', _LB + 'LiberationSansNarrow-Bold.ttf', _O + 'OpenSans-CondBold.ttf', _O + 'OpenSans-ExtraBold.ttf', _LB + 'LiberationSans-Bold.ttf'],
    'type': [_W + 'courbd.ttf', _LB + 'LiberationMono-Bold.ttf'],
    'serif': [_W + 'georgiab.ttf', _LB + 'LiberationSerif-Bold.ttf'],
    'times': [_W + 'timesbd.ttf', _LB + 'LiberationSerif-Bold.ttf'],
    'reg': [_W + 'times.ttf', _LB + 'LiberationSerif-Regular.ttf'],
    'script': [_W + 'georgiaz.ttf', _LB + 'LiberationSerif-BoldItalic.ttf'],
    'old': [_W + 'OLDENGL.TTF', _LB + 'LiberationSerif-Bold.ttf'],
    'rock': [_W + 'ROCKEB.TTF', _LB + 'LiberationSerif-Bold.ttf'],
    'play': [_W + 'PLAYBILL.TTF', _LB + 'LiberationSerif-Bold.ttf'],
}


def font_path(name):
    """a font dropped into <project>/fonts/<name>.ttf wins, then the first installed candidate"""
    own = f'{ROOT}/fonts/{name}.ttf'
    for p in [own] + FONTS[name]:
        if os.path.exists(p): return p
    raise FileNotFoundError(f'no font for "{name}"; run setup.sh or put one at {own}')
