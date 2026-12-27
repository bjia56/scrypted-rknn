# Converting Scrypted YOLOv9 models to RKNN

How the `models/scrypted_yolov9*_relu_test_rk3588.rknn` files were made, and how to convert the same models for another chip.

## Source

The ONNX models come from [scrypted/plugin-models](https://huggingface.co/scrypted/plugin-models) (MIT license), revision `f31402b7d1dfdee370d92989b8c6d170b80a92f7`.

| ONNX model | SHA-256 |
|---|---|
| `scrypted_yolov9t_relu_test.onnx` | `d20aa0e6923a3af7f5e84e3a6d28fb00e8ecd592e3225f986f93bd34b634e2f8` |
| `scrypted_yolov9s_relu_test.onnx` | `115ddb83333762a0f2599421335678696454a5c3571ade5df9bac8e9cb5fb4cf` |
| `scrypted_yolov9m_relu_test.onnx` | `8bb054f099295909ec518e2a6598d63db24d3f90edc8105a0f016903f2a205a2` |
| `scrypted_yolov9c_relu_test.onnx` | `2f4e2031e8efb4cbc871594338b2e875d78ab4af3ee0258d253273b1aac84742` |

## Convert

Conversion runs on the CPU, so a Rockchip board is not needed. Use Linux (x86_64 or arm64) with Python 3.10.

```sh
python3 -m venv venv
. venv/bin/activate
pip install rknn-toolkit2==2.3.0 "setuptools<80"
```

On arm64, pip builds `onnxoptimizer` from source. Install a C++ compiler, `make` and `cmake` 3.x first.

```sh
model=scrypted_yolov9s_relu_test
curl -LO https://huggingface.co/scrypted/plugin-models/resolve/f31402b7d1dfdee370d92989b8c6d170b80a92f7/onnx/$model/$model.onnx
python3 convert.py $model.onnx rk3588
```

This writes `scrypted_yolov9s_relu_test_rk3588.rknn`. For another chip, replace `rk3588` with `rk3562`, `rk3566`, `rk3568` or `rk3576`.

Settings: no quantization, no mean or std, `optimization_level=2`. These are the settings used by [RomanVPX/onnx-to-rknn](https://github.com/RomanVPX/onnx-to-rknn).

## Input and output

| | Shape | Format |
|---|---|---|
| Input | `(1, 320, 320, 3)` | RGB, `float32`, 0 to 1 |
| Output | `(1, 7, 2100)` | For each candidate: center x, center y, width and height in pixels, then the person, vehicle and animal scores |

- **Pass NHWC input.** The ONNX model is NCHW, but `RKNNLite.inference` expects NHWC by default. It accepts NCHW data without an error and returns boxes repeated in a 3x3 grid. To pass NCHW, set `data_format=['nchw']`.
- **The output has overlapping boxes.** Non-maximum suppression is not part of the model.

## Check a conversion

Do not compare checksums. The toolkit writes different bytes on every run, even with the same input. Run both files on the same images and compare the outputs instead.

The RK3588 models were checked on RK3588 hardware with runtime 2.0.0b0. Against the ONNX models on eight variations of one photo, they found the same number of objects, with boxes within half a pixel and scores within 0.05. Runtime 2.0.0b0 warns that the model version is 2.3.0, but the models load and run.

Conversions for other chips have not been tested on hardware.

## Offer a model in the plugin

The plugin only shows models listed for the CPU in `scrypted_models`, in `plugins/rknn/src/rknn/plugin.py` of [koush/scrypted](https://github.com/koush/scrypted). Once a conversion has been tested on that chip, add the file to `models/`, then add its name to the list.
