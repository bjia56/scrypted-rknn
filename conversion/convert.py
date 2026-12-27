#!/usr/bin/env python3
"""Convert a Scrypted YOLOv9 ONNX model to RKNN.

Usage: python3 convert.py MODEL.onnx PLATFORM [OUTPUT_DIR]
Example: python3 convert.py scrypted_yolov9s_relu_test.onnx rk3588
"""
import os
import sys

from rknn.api import RKNN

INPUT_NAME = 'images'
INPUT_SHAPE = [1, 3, 320, 320]


def check(step, ret):
    if ret != 0:
        sys.exit('{} failed: {}'.format(step, ret))


def main():
    if len(sys.argv) not in (3, 4):
        sys.exit(__doc__)
    source = sys.argv[1]
    platform = sys.argv[2].lower()
    output_dir = sys.argv[3] if len(sys.argv) == 4 else '.'
    name = os.path.splitext(os.path.basename(source))[0]
    output = os.path.join(output_dir, '{}_{}.rknn'.format(name, platform))

    rknn = RKNN()
    # no mean/std: the caller scales the input to 0-1
    rknn.config(target_platform=platform, optimization_level=2)
    check('load_onnx', rknn.load_onnx(model=source, inputs=[INPUT_NAME], input_size_list=[INPUT_SHAPE]))
    check('build', rknn.build(do_quantization=False))
    check('export_rknn', rknn.export_rknn(output))
    rknn.release()
    print('Wrote {}'.format(output))


if __name__ == '__main__':
    main()
