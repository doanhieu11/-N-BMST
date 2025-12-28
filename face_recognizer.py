"""
FACE_RECOGNIZER.PY - MODULE NHẬN DẠNG KHUÔN MẶT
Sử dụng LBPH, Eigenfaces hoặc Fisherfaces
"""

import cv2
import numpy as np
import pickle
import os
from datetime import datetime

class FaceRecognizer:
    """Lớp nhận dạng khuôn mặt"""

    def __init__(self, method='lbph', threshold=100):
        """
        Khởi tạo face recognizer

        Args:
            method: 'lbph', 'eigen', hoặc 'fisher'
            threshold: Ngưỡng confidence để chấp nhận (càng thấp càng chặt)
        """
        self.method = method
        self.threshold = threshold
        self.users_data = {}  # {user_id: {'name': str, 'embeddings': list}}
        self.next_user_id = 0

        # Khởi tạo recognizer
        if method == 'lbph':
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
            print("✓ Khởi tạo LBPH Face Recognizer")
        elif method == 'eigen':
            self.recognizer = cv2.face.EigenFaceRecognizer_create()
            print("✓ Khởi tạo Eigen Face Recognizer")
        elif method == 'fisher':
            self.recognizer = cv2.face.FisherFaceRecognizer_create()
            print("✓ Khởi tạo Fisher Face Recognizer")

        self.is_trained = False

        # Load dữ liệu nếu có
        self.load_data()

    def register_user(self, name, face_detector, num_samples=5):
        """
        Đăng ký người dùng mới

        Args:
            name: Tên người dùng
            face_detector: Object FaceDetector
            num_samples: Số mẫu cần thu thập

        Returns:
            True nếu thành công
        """
        print(f"\nĐăng ký người dùng: {name}")
        print(f"Cần thu thập {num_samples} mẫu khuôn mặt")
        print("- Nhìn thẳng vào camera")
        print("- Nhấn SPACE để chụp")
        print("- Nhấn ESC để hủy")

        cap = cv2.VideoCapture(0)
        samples = []
        sample_count = 0

        while sample_count < num_samples:
            ret, frame = cap.read()
            if not ret:
                break

            # Phát hiện khuôn mặt
            faces = face_detector.detect_faces(frame)

            if len(faces) > 0:
                # Lấy khuôn mặt lớn nhất
                face = face_detector.get_largest_face(faces)
                x, y, w, h = face

                # Kiểm tra chất lượng
                quality_score, issues = face_detector.check_face_quality(frame, face)

                # Vẽ khung và thông tin
                color = (0, 255, 0) if quality_score > 0.6 else (0, 165, 255)
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)

                cv2.putText(frame, f"Mau {sample_count+1}/{num_samples}",
                           (x, y-30), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                cv2.putText(frame, f"Chat luong: {quality_score:.2f}",
                           (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

                if quality_score > 0.6:
                    cv2.putText(frame, "Nhan SPACE de chup",
                               (10, frame.shape[0]-10),
                               cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                else:
                    for i, issue in enumerate(issues):
                        cv2.putText(frame, issue, (10, 30 + i*25),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
            else:
                cv2.putText(frame, "Khong phat hien khuon mat", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)

            cv2.imshow('Dang ky khuon mat', frame)

            key = cv2.waitKey(1)
            if key == 27:  # ESC
                cap.release()
                cv2.destroyAllWindows()
                return False
            elif key == 32 and len(faces) > 0:  # SPACE
                quality_score, _ = face_detector.check_face_quality(frame, face)

                if quality_score > 0.6:
                    # Lưu mẫu
                    face_roi = face_detector.get_face_roi(frame, face)
                    samples.append(face_roi)
                    sample_count += 1
                    print(f"Đã thu thập mẫu {sample_count}/{num_samples}")
                else:
                    print("Chất lượng khuôn mặt chưa đủ tốt, thử lại")

        cap.release()
        cv2.destroyAllWindows()

        if len(samples) == num_samples:
            # Lưu người dùng
            user_id = self.next_user_id
            self.users_data[user_id] = {
                'name': name,
                'embeddings': samples,
                'registered_date': datetime.now().isoformat()
            }
            self.next_user_id += 1

            # Train lại model
            self._train_model()

            # Lưu dữ liệu
            self.save_data()

            print(f"Đăng ký thành công! User ID: {user_id}")
            return True

        return False

    def _train_model(self):
        """Train model với dữ liệu hiện có"""
        if len(self.users_data) == 0:
            print("Chưa có dữ liệu để train")
            return

        print("\nĐang train model...")

        # Chuẩn bị dữ liệu
        faces = []
        labels = []

        for user_id, data in self.users_data.items():
            for embedding in data['embeddings']:
                faces.append(embedding)
                labels.append(user_id)

        # Train
        self.recognizer.train(faces, np.array(labels))
        self.is_trained = True

        print(f"Đã train với {len(faces)} mẫu từ {len(self.users_data)} người dùng")

    def recognize(self, face_img):
        """
        Nhận dạng khuôn mặt (đã sửa lỗi channel cho Print/Replay/Mask Attack)

        Args:
            face_img: Ảnh khuôn mặt BGR hoặc Grayscale (đã crop)

        Returns:
            name, confidence_score, match
        """
        if not self.is_trained:
            return "Unknown", 0.0, False

        if face_img is None or face_img.size == 0:
            return "Unknown", 0.0, False

        # XỬ LÝ AN TOÀN SỐ KÊNH: BGR (3 kênh) hoặc Grayscale (1 kênh)
        if len(face_img.shape) == 3:  # BGR
            gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY)
        elif len(face_img.shape) == 2:  # Đã là grayscale
            gray = face_img
        else:
            return "Unknown", 0.0, False

        # Đảm bảo uint8 và resize cố định (bắt buộc cho LBPH mới)
        gray = np.uint8(gray)
        gray = cv2.resize(gray, (128, 128))

        # Nhận dạng an toàn
        try:
            label, confidence = self.recognizer.predict(gray)
        except cv2.error as e:
            print(f"✗ Lỗi predict LBPH: {e}")
            return "Unknown", 0.0, False

        # Với LBPH: confidence thấp = tốt
        match = confidence < self.threshold

        if match and label in self.users_data:
            name = self.users_data[label]['name']
        else:
            name = "Unknown"
            match = False

        # Chuyển confidence thành điểm 0-1 (1 = tốt nhất)
        confidence_score = max(0.0, min(1.0, 1 - (confidence / 100.0)))

        return name, confidence_score, match

    def get_embedding(self, face_img):
        """
        Trích xuất embedding của khuôn mặt
        (Sử dụng histogram và texture features)

        Args:
            face_img: Ảnh khuôn mặt

        Returns:
            Embedding vector
        """
        # Resize
        face_img = cv2.resize(face_img, (128, 128))

        # 1. Histogram features
        hist = cv2.calcHist([face_img], [0], None, [64], [0, 256])
        hist = cv2.normalize(hist, hist).flatten()

        # 2. LBP features (Local Binary Patterns)
        lbp = self._compute_lbp(face_img)
        lbp_hist = cv2.calcHist([lbp], [0], None, [64], [0, 256])
        lbp_hist = cv2.normalize(lbp_hist, lbp_hist).flatten()

        # Kết hợp features
        embedding = np.concatenate([hist, lbp_hist])

        return embedding

    def _compute_lbp(self, image):
        """Tính Local Binary Pattern"""
        h, w = image.shape
        lbp = np.zeros((h, w), dtype=np.uint8)

        for i in range(1, h-1):
            for j in range(1, w-1):
                center = image[i, j]
                code = 0

                # 8 neighbors
                code |= (image[i-1, j-1] >= center) << 7
                code |= (image[i-1, j] >= center) << 6
                code |= (image[i-1, j+1] >= center) << 5
                code |= (image[i, j+1] >= center) << 4
                code |= (image[i+1, j+1] >= center) << 3
                code |= (image[i+1, j] >= center) << 2
                code |= (image[i+1, j-1] >= center) << 1
                code |= (image[i, j-1] >= center) << 0

                lbp[i, j] = code

        return lbp

    def save_data(self, filename='face_data.pkl'):
        """Lưu dữ liệu người dùng"""
        data = {
            'users_data': self.users_data,
            'next_user_id': self.next_user_id,
            'method': self.method,
            'threshold': self.threshold
        }

        with open(filename, 'wb') as f:
            pickle.dump(data, f)

        # Lưu model
        if self.is_trained:
            model_file = f'face_model_{self.method}.yml'
            self.recognizer.save(model_file)

        print(f"Đã lưu dữ liệu vào {filename}")

    def load_data(self, filename='face_data.pkl'):
        """Load dữ liệu người dùng"""
        if not os.path.exists(filename):
            return

        try:
            with open(filename, 'rb') as f:
                data = pickle.load(f)

            self.users_data = data['users_data']
            self.next_user_id = data['next_user_id']

            # Load model nếu có
            model_file = f'face_model_{self.method}.yml'
            if os.path.exists(model_file):
                self.recognizer.read(model_file)
                self.is_trained = True
                print(f"Đã load {len(self.users_data)} người dùng")
            else:
                # Train lại nếu có dữ liệu
                if len(self.users_data) > 0:
                    self._train_model()

        except Exception as e:
            print(f"Lỗi khi load dữ liệu: {e}")

    def get_user_info(self):
        """Lấy thông tin tất cả người dùng"""
        info = []
        for user_id, data in self.users_data.items():
            info.append({
                'id': user_id,
                'name': data['name'],
                'num_samples': len(data['embeddings']),
                'registered_date': data.get('registered_date', 'N/A')
            })
        return info

    def delete_user(self, user_id):
        """Xóa người dùng"""
        if user_id in self.users_data:
            name = self.users_data[user_id]['name']
            del self.users_data[user_id]
            self._train_model()
            self.save_data()
            print(f"Đã xóa người dùng: {name}")
            return True
        return False
