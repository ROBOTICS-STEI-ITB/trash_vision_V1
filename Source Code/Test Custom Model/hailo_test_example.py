#!/usr/bin/env python3

"""Example module for Hailo Detection with Autofocus."""

import argparse
import numpy as np
import cv2

from picamera2 import MappedArray, Picamera2, Preview
from picamera2.devices import Hailo
from libcamera import controls


def extract_detections(hailo_output, w, h, class_names, threshold, crop_ratio):
    """Extract detections from the HailoRT-postprocess output."""
    results = []
    for class_id, detections in enumerate(hailo_output):
        for detection in detections:
            score = detection[4]
            if score >= threshold:
                y0, x0, y1, x1 = detection[:4]

                x0_crop = (crop_ratio * (x0 - 0.5) + 0.5)
                x1_crop = (crop_ratio * (x1 - 0.5) + 0.5)

                bbox = (
                    int(x0_crop * w),
                    int(y0 * h),
                    int(x1_crop * w),
                    int(y1 * h)
                )

                results.append([class_names[class_id], bbox, score])
    return results


def draw_objects(request):
    global detections

    current_detections = detections

    with MappedArray(request, "main") as m:
        x_start = (video_w - video_h) // 2

        if current_detections:
            for class_name, bbox, score in current_detections:
                x0, y0, x1, y1 = bbox

                label = f"{class_name} {int(score * 100)}%"

                cv2.rectangle(
                    m.array,
                    (x0, y0),
                    (x1, y1),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    m.array,
                    label,
                    (x0 + 5, y0 + 15),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.5,
                    (0, 255, 0),
                    1,
                    cv2.LINE_AA
                )


def crop_to_square(image):
    """Crop image to square."""
    h, w, _ = image.shape

    if h != w:
        if w > h:
            offset = (w - h) // 2
            image = image[:, offset:offset + h]
        else:
            offset = (h - w) // 2
            image = image[offset:offset + w, :]

    return np.ascontiguousarray(image)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Hailo Detection Example with Autofocus")

    parser.add_argument(
        "-m", "--model",
        default="/usr/share/hailo-models/yolov8s_h8l.hef",
        help="Path to HEF model"
    )

    parser.add_argument(
        "-l", "--labels",
        default="coco.txt",
        help="Path to labels file"
    )

    parser.add_argument(
        "-s", "--score_thresh",
        type=float,
        default=0.5,
        help="Confidence threshold (0-1)"
    )

    args = parser.parse_args()

    with Hailo(args.model) as hailo:
        model_h, model_w, _ = hailo.get_input_shape()

        video_w, video_h = 1280, 960

        with open(args.labels, "r", encoding="utf-8") as f:
            class_names = f.read().splitlines()

        detections = None

        with Picamera2() as picam2:

            main = {
                "size": (video_w, video_h),
                "format": "XRGB8888"
            }

            lores_w = int(round(model_w * (video_w / video_h)))

            lores = {
                "size": (lores_w, model_h),
                "format": "BGR888"
            }

            crop_ratio = model_w / lores_w

            cam_controls = {
                "FrameRate": 30,
                "AfMode": controls.AfModeEnum.Continuous
            }

            config = picam2.create_preview_configuration(
                main,
                lores=lores,
                controls=cam_controls
            )

            picam2.configure(config)

            picam2.start_preview(
                Preview.QT,
                x=0,
                y=0,
                width=video_w,
                height=video_h
            )

            picam2.start()

            # 🔥 trigger autofocus awal
            picam2.set_controls({
                "AfTrigger": controls.AfTriggerEnum.Start
            })

            picam2.pre_callback = draw_objects

            while True:
                frame = picam2.capture_array("lores")

                cropped_frame = crop_to_square(frame)

                results = hailo.run(cropped_frame)

                detections = extract_detections(
                    results,
                    video_w,
                    video_h,
                    class_names,
                    args.score_thresh,
                    crop_ratio
                )
