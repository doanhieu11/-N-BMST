"""
LIVENESS_DETECTOR.PY - MODULE PHÁT HIỆN LIVENESS
Phát hiện khuôn mặt thật hay giả mạo
"""

import cv2
import numpy as np
import time
from collections import deque

class LivenessDetector:
    """Lớp phát hiện liveness (khuôn mặt thật/giả)"""
    
    def __init__(self):
        """Khởi tạo liveness detector"""
        # Eye cascade để phát hiện mắt
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
        # Lưu trữ lịch sử phát hiện
        self.blink_history = deque(maxlen=20)  # 20 frames
        self.motion_history = deque(maxlen=30)  # 30 frames
        self.texture_history = deque(maxlen=15)  # 15 frames
        
        # Trạng thái
        self.last_blink_time = time.time()
        self.blink_count = 0
        self.eye_aspect_ratio_history = deque(maxlen=10)
        
        # Ngưỡng
        self.EAR_THRESHOLD = 0.25  # Eye Aspect Ratio threshold
        self.BLINK_CONSEC_FRAMES = 2
        self.MOTION_THRESHOLD = 15  # pixels
        self.TEXTURE_VARIANCE_THRESHOLD = 100
        
        print("✓ Khởi tạo Liveness Detector")
    
    def check_liveness(self, frame, face_roi):
        """
        Kiểm tra liveness tổng hợp
        
        Args:
            frame: Frame gốc
            face_roi: Tuple (x, y, w, h) của khuôn mặt
            
        Returns:
            is_live: True nếu là người thật
            score: Điểm liveness (0-1)
            message: Thông báo
        """
        x, y, w, h = face_roi
        face_img = frame[y:y+h, x:x+w]
        
        # 1. Phát hiện nháy mắt
        blink_score, blink_msg = self._detect_blink(frame, face_roi)
        
        # 2. Phát hiện chuyển động
        motion_score, motion_msg = self._detect_motion(face_roi)
        
        # 3. Phát hiện texture (in ảnh)
        texture_score, texture_msg = self._detect_texture(face_img)
        
        # 4. Phát hiện moiré pattern (màn hình)
        moire_score, moire_msg = self._detect_moire(face_img)
        
        # Tính điểm tổng hợp
        weights = {
            'blink': 0.35,
            'motion': 0.25,
            'texture': 0.25,
            'moire': 0.15
        }
        
        total_score = (
            blink_score * weights['blink'] +
            motion_score * weights['motion'] +
            texture_score * weights['texture'] +
            moire_score * weights['moire']
        )
        
        # Ngưỡng để xác định là người thật
        is_live = total_score > 0.6
        
        # Tạo message
        if is_live:
            message = "LIVE: Khuon mat that"
        else:
            messages = []
            if blink_score < 0.3:
                messages.append("Khong nhay mat")
            if motion_score < 0.3:
                messages.append("Khong chuyen dong")
            if texture_score < 0.3:
                messages.append("Texture bat thuong")
            if moire_score < 0.3:
                messages.append("Phat hien moire")
            
            message = "FAKE: " + ", ".join(messages[:2])
        
        return is_live, total_score, message
    
    def _detect_blink(self, frame, face_roi):
        """
        Phát hiện nháy mắt
        
        Returns:
            score: Điểm (0-1)
            message: Thông báo
        """
        x, y, w, h = face_roi
        face_gray = cv2.cvtColor(frame[y:y+h, x:x+w], cv2.COLOR_BGR2GRAY)
        
        # Phát hiện mắt
        eyes = self.eye_cascade.detectMultiScale(
            face_gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(20, 20)
        )
        
        num_eyes = len(eyes)
        self.blink_history.append(num_eyes)
        
        # Tính EAR (Eye Aspect Ratio) - đơn giản hóa
        if num_eyes >= 2:
            ear = 1.0  # Mắt mở
        elif num_eyes == 1:
            ear = 0.5  # Một mắt
        else:
            ear = 0.0  # Không phát hiện mắt (có thể đang nháy)
        
        self.eye_aspect_ratio_history.append(ear)
        
        # Phát hiện nháy mắt: EAR giảm đột ngột rồi tăng lại
        if len(self.eye_aspect_ratio_history) >= 5:
            recent_ears = list(self.eye_aspect_ratio_history)[-5:]
            
            # Kiểm tra pattern: cao -> thấp -> cao
            if (recent_ears[0] > self.EAR_THRESHOLD and
                recent_ears[2] < self.EAR_THRESHOLD and
                recent_ears[4] > self.EAR_THRESHOLD):
                
                current_time = time.time()
                if current_time - self.last_blink_time > 0.5:
                    self.blink_count += 1
                    self.last_blink_time = current_time
        
        # Tính điểm dựa trên số lần nháy mắt
        if self.blink_count >= 3:
            score = 1.0
            message = f"Phat hien {self.blink_count} lan nhay mat"
        elif self.blink_count >= 1:
            score = 0.6
            message = f"Phat hien {self.blink_count} lan nhay mat"
        else:
            # Kiểm tra biến thiên
            if len(self.blink_history) >= 10:
                variance = np.var(list(self.blink_history))
                if variance > 0.5:
                    score = 0.4
                    message = "Co chuyen dong mat"
                else:
                    score = 0.0
                    message = "Khong phat hien nhay mat"
            else:
                score = 0.2
                message = "Dang thu thap du lieu"
        
        return score, message
    
    def _detect_motion(self, face_roi):
        """
        Phát hiện chuyển động khuôn mặt
        
        Returns:
            score: Điểm (0-1)
            message: Thông báo
        """
        self.motion_history.append(face_roi)
        
        if len(self.motion_history) < 2:
            return 0.0, "Dang thu thap du lieu"
        
        # Tính khoảng cách di chuyển
        movements = []
        for i in range(1, len(self.motion_history)):
            prev_roi = self.motion_history[i-1]
            curr_roi = self.motion_history[i]
            
            # Tính khoảng cách center
            prev_center = (prev_roi[0] + prev_roi[2]//2, prev_roi[1] + prev_roi[3]//2)
            curr_center = (curr_roi[0] + curr_roi[2]//2, curr_roi[1] + curr_roi[3]//2)
            
            distance = np.sqrt(
                (curr_center[0] - prev_center[0])**2 +
                (curr_center[1] - prev_center[1])**2
            )
            movements.append(distance)
        
        # Tính điểm dựa trên chuyển động
        avg_movement = np.mean(movements)
        max_movement = np.max(movements)
        
        if max_movement > self.MOTION_THRESHOLD:
            score = 1.0
            message = f"Phat hien chuyen dong {max_movement:.1f}px"
        elif avg_movement > self.MOTION_THRESHOLD / 2:
            score = 0.6
            message = f"Co chuyen dong nho {avg_movement:.1f}px"
        else:
            score = 0.2
            message = "Khuon mat tinh"
        
        return score, message
    
    def _detect_texture(self, face_img):
        """
        Phát hiện texture bất thường (ảnh in)
        
        Returns:
            score: Điểm (0-1)
            message: Thông báo
        """
        gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        
        # Tính Laplacian variance (độ sắc nét)
        laplacian = cv2.Laplacian(gray, cv2.CV_64F)
        variance = laplacian.var()
        
        self.texture_history.append(variance)
        
        # Tính gradient magnitude
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(sobelx**2 + sobely**2)
        avg_gradient = np.mean(gradient_magnitude)
        
        # Ảnh in thường có texture đều đặn, variance thấp
        if variance > self.TEXTURE_VARIANCE_THRESHOLD and avg_gradient > 20:
            score = 1.0
            message = f"Texture binh thuong (var={variance:.0f})"
        elif variance > self.TEXTURE_VARIANCE_THRESHOLD / 2:
            score = 0.5
            message = f"Texture trung binh (var={variance:.0f})"
        else:
            score = 0.0
            message = f"Texture bat thuong (var={variance:.0f})"
        
        return score, message
    
    def _detect_moire(self, face_img):
        """
        Phát hiện moiré pattern (màn hình)
        
        Returns:
            score: Điểm (0-1)
            message: Thông báo
        """
        gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        
        # Sử dụng FFT để phát hiện pattern lặp lại
        f = np.fft.fft2(gray)
        fshift = np.fft.fftshift(f)
        magnitude_spectrum = np.abs(fshift)
        
        # Loại bỏ DC component
        h, w = magnitude_spectrum.shape
        magnitude_spectrum[h//2-5:h//2+5, w//2-5:w//2+5] = 0
        
        # Tìm peaks trong frequency domain
        threshold = np.percentile(magnitude_spectrum, 99)
        peaks = magnitude_spectrum > threshold
        num_peaks = np.sum(peaks)
        
        # Màn hình có pattern lặp lại -> nhiều peaks
        if num_peaks < 10:
            score = 1.0
            message = "Khong co moire pattern"
        elif num_peaks < 30:
            score = 0.5
            message = "Co the co moire pattern"
        else:
            score = 0.0
            message = "Phat hien moire pattern"
        
        return score, message
    
    def reset(self):
        """Reset trạng thái"""
        self.blink_history.clear()
        self.motion_history.clear()
        self.texture_history.clear()
        self.eye_aspect_ratio_history.clear()
        self.blink_count = 0
        self.last_blink_time = time.time()
    
    def get_stats(self):
        """Lấy thống kê liveness"""
        return {
            'blink_count': self.blink_count,
            'avg_motion': np.mean([np.linalg.norm([r[0], r[1]]) 
                                   for r in self.motion_history]) if self.motion_history else 0,
            'avg_texture': np.mean(list(self.texture_history)) if self.texture_history else 0
        }