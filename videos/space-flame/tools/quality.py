"""Render quality presets, applied after a shot is built. Chosen with EV_QUALITY (ev.py --quality).
high  = 1080x1920, every frame, full lighting: needs a graphics card
cloud = 648x1152, 12 pictures a second, simple lighting: for machines without one
draft = small and rough, to check motion"""
import os
PRESETS = {'high': dict(scale=100, step=1, samples=None, rt=True), 'cloud': dict(scale=60, step=2, samples=7, rt=False), 'draft': dict(scale=30, step=4, samples=6, rt=False)}
NAME = os.environ.get('EV_QUALITY', 'high')
Q = dict(PRESETS[NAME])
for k in ('scale', 'step', 'samples'):
    if os.environ.get('EV_' + k.upper()): Q[k] = int(os.environ['EV_' + k.upper()])
ENGINE = os.environ.get('EV_ENGINE', 'EEVEE').upper()


def apply(sc):
    e = sc.eevee
    if Q['samples']: e.taa_render_samples = min(e.taa_render_samples, Q['samples'])
    if not Q['rt']:
        e.use_raytracing = False; e.use_fast_gi = False; e.shadow_ray_count = 1; e.shadow_step_count = 3
    if ENGINE == 'CYCLES':
        sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = Q['samples'] or 64; c.use_adaptive_sampling = True; c.use_denoising = True
        c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = int(os.environ.get('EV_B', 3)); c.diffuse_bounces = 1; c.glossy_bounces = 2; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4; sc.render.use_persistent_data = True
