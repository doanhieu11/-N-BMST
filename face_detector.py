"""
FACE_DETECTOR.PY - MODULE PHÁT HIỆN KHUÔN MẶT
Sử dụng Haar Cascade và DNN để phát hiện khuôn mặt
"""

import cv2
import numpy as np

class FaceDetector:
    """Lớp phát hiện khuôn mặt"""
    
    def __init__(self, method='haar'):
        """
        Khởi tạo face detector
        
        Args:
            method: 'haar' hoặc 'dnn'
        """
        self.method = method
        
        if method == 'haar':
            # Sử dụng Haar Cascade (nhanh nhưng độ chính xác thấp hơn)
            self.face_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
            )
            self.eye_cascade = cv2.CascadeClassifier(
                cv2.data.haarcascades + 'haarcascade_eye.xml'
            )
            print("Khởi tạo Haar Cascade Detector")
            
        elif method == 'dnn':
            # Sử dụng DNN
            try:
                model_file = "opencv_face_detector_uint8.pb"
                config_file = "opencv_face_detector.pbtxt"
                self.net = cv2.dnn.readNetFromTensorflow(model_file, config_file)
                print("Khởi tạo DNN Face Detector")
            except:
                print("Không tìm thấy model DNN, chuyển sang Haar Cascade")
                self.method = 'haar'
                self.face_cascade = cv2.CascadeClassifier(
                    cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
                )
    
    def detect_faces(self, frame):
        """
        Phát hiện khuôn mặt trong frame
        
        Args:
            frame: Ảnh đầu vào (BGR)
            
        Returns:
            List các tuple (x, y, w, h) của khuôn mặt
        """
        if self.method == 'haar':
            return self._detect_haar(frame)
        else:
            return self._detect_dnn(frame)
    
    def _detect_haar(self, frame):
        """Phát hiện khuôn mặt bằng Haar Cascade"""
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Áp dụng histogram equalization để cải thiện
        gray = cv2.equalizeHist(gray)
        
        # Phát hiện khuôn mặt
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30),
            flags=cv2.CASCADE_SCALE_IMAGE
        )
        
        return faces
    
    def _detect_dnn(self, frame):
        """Phát hiện khuôn mặt bằng DNN"""
        h, w = frame.shape[:2]
        
        # Chuẩn bị input cho DNN
        blob = cv2.dnn.blobFromImage(
            cv2.resize(frame, (300, 300)),
            1.0,
            (300, 300),
            (104.0, 177.0, 123.0)
        )
        
        self.net.setInput(blob)
        detections = self.net.forward()
        
        faces = []
        for i in range(detections.shape[2]):
            confidence = detections[0, 0, i, 2]
            
            if confidence > 0.5:
                box = detections[0, 0, i, 3:7] * np.array([w, h, w, h])
                (x, y, x2, y2) = box.astype("int")
                
                # Chuyển sang format (x, y, w, h)
                faces.append((x, y, x2-x, y2-y))
        
        return np.array(faces)
    
    def detect_eyes(self, frame, face_roi):
        """
        Phát hiện mắt trong vùng khuôn mặt
        
        Args:
            frame: Frame gốc
            face_roi: Tuple (x, y, w, h) của khuôn mặt
            
        Returns:
            List các tuple (x, y, w, h) của mắt
        """
        if self.method != 'haar':
            return []
        
        x, y, w, h = face_roi
        roi_gray = cv2.cvtColor(frame[y:y+h, x:x+w], cv2.COLOR_BGR2GRAY)
        
        eyes = self.eye_cascade.detectMultiScale(
            roi_gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(20, 20)
        )
        
        # Chuyển tọa độ về frame gốc
        eyes_global = []
        for (ex, ey, ew, eh) in eyes:
            eyes_global.append((x + ex, y + ey, ew, eh))
        
        return eyes_global
    
    def get_face_roi(self, frame, face):
        """
        Lấy vùng khuôn mặt đã cắt và tiền xử lý
        
        Args:
            frame: Frame gốc
            face: Tuple (x, y, w, h)
            
        Returns:
            Ảnh khuôn mặt đã xử lý
        """
        x, y, w, h = face
        
        # Mở rộng vùng ROI một chút
        padding = int(0.1 * w)
        x_new = max(0, x - padding)
        y_new = max(0, y - padding)
        w_new = min(frame.shape[1] - x_new, w + 2*padding)
        h_new = min(frame.shape[0] - y_new, h + 2*padding)
        
        # Cắt khuôn mặt
        face_roi = frame[y_new:y_new+h_new, x_new:x_new+w_new]
        
        # Tiền xử lý
        face_roi = cv2.resize(face_roi, (128, 128))
        face_roi = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        
        # Chuẩn hóa
        face_roi = cv2.equalizeHist(face_roi)
        
        return face_roi
    
    def get_largest_face(self, faces):
        """
        Lấy khuôn mặt lớn nhất (gần camera nhất)
        
        Args:
            faces: List các khuôn mặt
            
        Returns:
            Khuôn mặt lớn nhất hoặc None
        """
        if len(faces) == 0:
            return None
        
        # Tìm khuôn mặt có diện tích lớn nhất
        max_area = 0
        largest_face = None
        
        for face in faces:
            x, y, w, h = face
            area = w * h
            if area > max_area:
                max_area = area
                largest_face = face
        
        return largest_face
    
    def draw_faces(self, frame, faces, color=(0, 255, 0), thickness=2):
        """
        Vẽ khung khuôn mặt lên frame
        
        Args:
            frame: Frame để vẽ
            faces: List khuôn mặt
            color: Màu khung (B, G, R)
            thickness: Độ dày khung
            
        Returns:
            Frame đã vẽ
        """
        frame_copy = frame.copy()
        
        for (x, y, w, h) in faces:
            cv2.rectangle(frame_copy, (x, y), (x+w, y+h), color, thickness)
            
            # Vẽ các điểm góc
            cv2.circle(frame_copy, (x, y), 5, color, -1)
            cv2.circle(frame_copy, (x+w, y), 5, color, -1)
            cv2.circle(frame_copy, (x, y+h), 5, color, -1)
            cv2.circle(frame_copy, (x+w, y+h), 5, color, -1)
        
        return frame_copy
    
    def check_face_quality(self, frame, face):
        """
        Kiểm tra chất lượng khuôn mặt
        
        Args:
            frame: Frame gốc
            face: Tuple (x, y, w, h)
            
        Returns:
            score: Điểm chất lượng (0-1)
            issues: List các vấn đề
        """
        x, y, w, h = face
        face_roi = frame[y:y+h, x:x+w]
        
        score = 1.0
        issues = []
        
        # 1. Kiểm tra kích thước
        if w < 80 or h < 80:
            score -= 0.3
            issues.append("Khuôn mặt quá nhỏ")
        
        # 2. Kiểm tra độ mờ (Laplacian variance)
        gray = cv2.cvtColor(face_roi, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        if laplacian_var < 100:
            score -= 0.3
            issues.append("Ảnh bị mờ")
        
        # 3. Kiểm tra độ sáng
        brightness = np.mean(gray)
        if brightness < 50:
            score -= 0.2
            issues.append("Quá tối")
        elif brightness > 200:
            score -= 0.2
            issues.append("Quá sáng")
        
        # 4. Kiểm tra tỷ lệ khung hình
        aspect_ratio = w / float(h)
        if aspect_ratio < 0.7 or aspect_ratio > 1.3:
            score -= 0.2
            issues.append("Tỷ lệ khuôn mặt không chuẩn")
        
        score = max(0.0, score)
        
        return score, issues