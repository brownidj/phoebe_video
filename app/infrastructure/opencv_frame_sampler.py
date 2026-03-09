from pathlib import Path

import cv2
import numpy as np

from app.config.debug_settings import DebugLogger
from app.domain.errors import OcrProcessingError
from app.domain.sampled_card_image import SampledCardImage


class OpenCvFrameSampler:
    def __init__(self, debug_logger: DebugLogger) -> None:
        self._debug_logger = debug_logger

    def sample(self, video_path: str, interval_seconds: float) -> list[SampledCardImage]:
        capture = cv2.VideoCapture(video_path)
        if not capture.isOpened():
            raise OcrProcessingError(f"Cannot open video file: {video_path}")

        try:
            fps = capture.get(cv2.CAP_PROP_FPS)
            if not fps or fps <= 0:
                raise OcrProcessingError("Unable to read FPS from video.")

            frames_per_window = max(1, int(fps * interval_seconds))
            sampled: list[SampledCardImage] = []
            debug_output_dir: Path | None = None
            if self._debug_logger.is_enabled():
                debug_output_dir = Path("ocr/composites")
                debug_output_dir.mkdir(parents=True, exist_ok=True)

            best_frame: np.ndarray | None = None
            best_frame_index = 0
            best_score = -1.0
            current_window = 0
            frame_index = 0
            composite_index = 0

            while True:
                ok, frame = capture.read()
                if not ok:
                    break

                window_index = frame_index // frames_per_window
                if window_index != current_window:
                    if self._append_best_window_frame(
                        sampled,
                        best_frame,
                        best_frame_index,
                        fps,
                        composite_index,
                        debug_output_dir,
                    ):
                        composite_index += 1
                    current_window = window_index
                    best_frame = None
                    best_score = -1.0

                score = self._sharpness_score(frame)
                if score > best_score:
                    best_score = score
                    best_frame = frame
                    best_frame_index = frame_index

                frame_index += 1

            if self._append_best_window_frame(
                sampled,
                best_frame,
                best_frame_index,
                fps,
                composite_index,
                debug_output_dir,
            ):
                composite_index += 1
            self._debug_logger.log(f"Sampled {len(sampled)} composite frame(s) from {video_path}")
            return sampled
        except cv2.error as error:
            raise OcrProcessingError(f"OpenCV processing failed: {error}") from error
        finally:
            capture.release()

    def _append_best_window_frame(
        self,
        sampled: list[SampledCardImage],
        best_frame: np.ndarray | None,
        best_frame_index: int,
        fps: float,
        composite_index: int,
        debug_output_dir: Path | None,
    ) -> bool:
        if best_frame is None:
            return False

        card_regions = self._detect_card_regions(best_frame)
        cleaned_cards = [self._clean_card_image(card) for _, card in card_regions]
        if not cleaned_cards:
            fallback_cards = self._fallback_focus_cards(best_frame)
            cleaned_cards = [self._clean_card_image(card) for card in fallback_cards]
            slot_indices = list(range(len(cleaned_cards)))
        else:
            slot_indices = [slot_index for slot_index, _ in card_regions]

        composite = self._compose_cards(cleaned_cards)
        if debug_output_dir is not None:
            debug_file = debug_output_dir / f"composite_{composite_index:04d}.png"
            cv2.imwrite(str(debug_file), composite)

        timestamp_seconds = best_frame_index / fps
        for index, card in enumerate(cleaned_cards):
            ok_encoded, encoded = cv2.imencode(".png", card)
            if not ok_encoded:
                continue
            slot_index = slot_indices[index] if index < len(slot_indices) else index
            sampled.append(
                SampledCardImage(
                    composite_index=composite_index,
                    timestamp_seconds=timestamp_seconds,
                    slot_index=slot_index,
                    image_bytes=encoded.tobytes(),
                )
            )
        return True

    def _sharpness_score(self, frame: np.ndarray) -> float:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        return float(laplacian.var())

    def _detect_card_regions(self, frame: np.ndarray) -> list[tuple[int, np.ndarray]]:
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        white_mask = cv2.inRange(hsv, (0, 0, 145), (180, 65, 255))
        kernel = np.ones((7, 7), np.uint8)
        merged = cv2.morphologyEx(white_mask, cv2.MORPH_CLOSE, kernel, iterations=2)
        merged = cv2.morphologyEx(merged, cv2.MORPH_OPEN, kernel, iterations=1)

        contours, _ = cv2.findContours(merged, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        frame_area = frame.shape[0] * frame.shape[1]
        frame_height, frame_width = frame.shape[:2]
        candidates: list[tuple[int, int, int, int]] = []

        for contour in contours:
            area = cv2.contourArea(contour)
            if area < frame_area * 0.05:
                continue

            x, y, w, h = cv2.boundingRect(contour)
            if w <= 0 or h <= 0:
                continue

            aspect_ratio = h / w
            if aspect_ratio < 0.85 or aspect_ratio > 2.4:
                continue

            fill_ratio = area / (w * h)
            if fill_ratio < 0.5:
                continue

            center_y = y + (h / 2)
            if center_y < frame_height * 0.15 or center_y > frame_height * 0.9:
                continue

            x1, y1, x2, y2 = self._pad_box(x, y, w, h, frame_width, frame_height)
            region = gray[y1:y2, x1:x2]
            if region.size == 0:
                continue
            if float(np.mean(region)) < 145.0:
                continue

            candidates.append((x, y, w, h))

        candidates = self._deduplicate_boxes(candidates)
        candidates.sort(key=lambda box: box[2] * box[3], reverse=True)
        selected = candidates[:3]

        crops: list[tuple[int, np.ndarray]] = []
        for x, y, w, h in selected:
            padded = self._pad_box(x, y, w, h, frame.shape[1], frame.shape[0])
            x1, y1, x2, y2 = padded
            crop = frame[y1:y2, x1:x2]
            if crop.size > 0:
                crops.append((x1, crop))

        crops.sort(key=lambda item: item[0])
        return [(slot, crop) for slot, (_, crop) in enumerate(crops)]

    def _fallback_focus_cards(self, frame: np.ndarray) -> list[np.ndarray]:
        height, width = frame.shape[:2]
        x1 = int(width * 0.12)
        x2 = int(width * 0.88)
        y1 = int(height * 0.10)
        y2 = int(height * 0.82)
        focus = frame[y1:y2, x1:x2]
        focus_height, focus_width = focus.shape[:2]
        mid = focus_width // 2
        left = focus[:, :mid]
        right = focus[:, mid:]

        cards: list[np.ndarray] = []
        if left.size > 0:
            cards.append(left)
        if right.size > 0:
            cards.append(right)
        if not cards and focus.size > 0:
            cards.append(focus)
        return cards

    def _deduplicate_boxes(self, boxes: list[tuple[int, int, int, int]]) -> list[tuple[int, int, int, int]]:
        deduped: list[tuple[int, int, int, int]] = []
        for box in boxes:
            if any(self._iou(box, existing) > 0.5 for existing in deduped):
                continue
            deduped.append(box)
        return deduped

    def _iou(self, a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> float:
        ax, ay, aw, ah = a
        bx, by, bw, bh = b
        ax2, ay2 = ax + aw, ay + ah
        bx2, by2 = bx + bw, by + bh

        inter_x1 = max(ax, bx)
        inter_y1 = max(ay, by)
        inter_x2 = min(ax2, bx2)
        inter_y2 = min(ay2, by2)

        inter_w = max(0, inter_x2 - inter_x1)
        inter_h = max(0, inter_y2 - inter_y1)
        inter_area = inter_w * inter_h

        union_area = aw * ah + bw * bh - inter_area
        if union_area <= 0:
            return 0.0
        return inter_area / union_area

    def _pad_box(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        max_width: int,
        max_height: int,
    ) -> tuple[int, int, int, int]:
        pad_x = int(w * 0.08)
        pad_y = int(h * 0.08)
        x1 = max(0, x - pad_x)
        y1 = max(0, y - pad_y)
        x2 = min(max_width, x + w + pad_x)
        y2 = min(max_height, y + h + pad_y)
        return x1, y1, x2, y2

    def _clean_card_image(self, image: np.ndarray) -> np.ndarray:
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        denoised = cv2.fastNlMeansDenoising(gray, h=18)

        clahe = cv2.createCLAHE(clipLimit=2.2, tileGridSize=(8, 8))
        contrast = clahe.apply(denoised)

        thresholded = cv2.adaptiveThreshold(
            contrast,
            255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31,
            5,
        )
        kernel = np.ones((2, 2), np.uint8)
        cleaned = cv2.morphologyEx(thresholded, cv2.MORPH_OPEN, kernel)
        return cleaned

    def _compose_cards(self, cards: list[np.ndarray]) -> np.ndarray:
        target_height = 480
        resized_cards: list[np.ndarray] = []

        for card in cards:
            card_height, card_width = card.shape[:2]
            if card_height == 0 or card_width == 0:
                continue

            scale = target_height / card_height
            resized_width = max(1, int(card_width * scale))
            resized = cv2.resize(card, (resized_width, target_height), interpolation=cv2.INTER_CUBIC)
            resized_cards.append(resized)

        if not resized_cards:
            return np.full((target_height, target_height, 3), 255, dtype=np.uint8)

        separator = np.full((target_height, 16), 255, dtype=np.uint8)
        parts: list[np.ndarray] = []
        for index, card in enumerate(resized_cards):
            parts.append(card)
            if index < len(resized_cards) - 1:
                parts.append(separator)

        composite_gray = cv2.hconcat(parts)
        return cv2.cvtColor(composite_gray, cv2.COLOR_GRAY2BGR)
