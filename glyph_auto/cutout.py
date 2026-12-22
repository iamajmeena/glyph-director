"""Cut the speaker out of the picture (offline), so a big word can stand behind them."""
from pathlib import Path
from .runtime import ROOT

MODEL = ROOT / 'assets/cutout/modnet.onnx'
SIDE = 512
_session = None


def _load():
    global _session
    if _session is None:
        import onnxruntime
        options = onnxruntime.SessionOptions(); options.log_severity_level = 3; options.intra_op_num_threads = 1
        _session = onnxruntime.InferenceSession(str(MODEL), options, providers=['CPUExecutionProvider'])
    return _session


def matte(image):
    """How much of every pixel belongs to the person: float32 0..1, same size as the RGB Pillow image."""
    import numpy as np
    from PIL import Image
    w, h = image.size; k = SIDE / min(w, h)
    size = tuple(max(32, round(v * k / 32) * 32) for v in (w, h))
    data = np.asarray(image.convert('RGB').resize(size, Image.Resampling.BILINEAR), np.float32) / 127.5 - 1
    session = _load()
    out = session.run(None, {session.get_inputs()[0].name: data.transpose(2, 0, 1)[None]})[0][0, 0]
    return np.asarray(Image.fromarray(out.astype(np.float32)).resize((w, h), Image.Resampling.BICUBIC)).clip(0, 1)
