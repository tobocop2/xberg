"""Per-model Core ML probe: where does each LaTeX-OCR model fail, at session build or at first run?

Uses the PyPI onnxruntime (a different build than the one xberg links; the CLI rows are the
authority). Prints one PROBE row per model.
"""
import os
import sys
import urllib.request

import numpy as np
import onnxruntime as ort

BASE = "https://github.com/RapidAI/RapidLaTeXOCR/releases/download/v0.0.0"
MODELS = ["image_resizer.onnx", "encoder.onnx", "decoder.onnx"]
TYPES = {"tensor(float)": np.float32, "tensor(int64)": np.int64, "tensor(bool)": np.bool_}


def make_inputs(sess):
    feeds = {}
    for meta in sess.get_inputs():
        shape = [d if isinstance(d, int) and d > 0 else None for d in meta.shape]
        name = meta.name
        if name == "mask":
            shape = [s or 8 for s in shape]
        dims = [s or (4 if i == 0 else 32) for i, s in enumerate(shape)]
        if meta.type == "tensor(float)" and len(dims) == 4:
            dims = [1, dims[1] if meta.shape[1] == 1 else 1, 192, 256]
        if len(dims) > 0 and meta.shape[0] in (None, "batch", "batch_size") or isinstance(meta.shape[0], str):
            dims[0] = 1
        dtype = TYPES[meta.type]
        feeds[name] = (np.random.rand(*dims) * 0.5).astype(dtype) if dtype != np.bool_ else np.ones(dims, dtype=bool)
        if dtype == np.int64:
            feeds[name] = np.ones(dims, dtype=np.int64)
    return feeds


def main(model_dir):
    print("PROBE onnxruntime", ort.__version__, "providers", ort.get_available_providers(), flush=True)
    for name in MODELS:
        path = os.path.join(model_dir, name)
        if not os.path.exists(path):
            urllib.request.urlretrieve(f"{BASE}/{name}", path)
        stage = "build"
        try:
            sess = ort.InferenceSession(path, providers=["CoreMLExecutionProvider", "CPUExecutionProvider"])
            stage = "run"
            sess.run(None, make_inputs(sess))
            print(f"PROBE model={name} build=ok run=ok", flush=True)
        except Exception as error:  # noqa: BLE001
            text = str(error).replace("\n", " ")[:300]
            print(f"PROBE model={name} failed_at={stage} error={text}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
