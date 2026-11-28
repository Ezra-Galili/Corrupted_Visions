from core import masks


def run_chain(chain, signal):
    for pedal in chain:
        signal = pedal.process(signal)
    return signal


def glitch_image(img, chain, mode, shapes=None, inclusive=False):
    state, signal = mode.enter(img)
    if shapes:
        if not hasattr(mode, "mask_samples"):
            return None, False, "masks aren't supported in this mode yet"
        m = mode.mask_samples(state, masks.rasterize(shapes, img.width, img.height))
        if inclusive:
            heard = signal * m
            signal = signal + (run_chain(chain, heard) - heard)
        else:
            wet = run_chain(chain, signal)
            signal = signal * (1 - m) + wet * m
    else:
        signal = run_chain(chain, signal)
    return mode.leave(state, signal)


def preview(img, chain, mode, shapes=None, inclusive=False, max_width=400):
    small = img.copy()
    small.thumbnail((max_width, max_width))
    factor = small.width / img.width
    scaled_chain = [pedal.scaled(factor) for pedal in chain]
    return glitch_image(small, scaled_chain, mode, shapes, inclusive)