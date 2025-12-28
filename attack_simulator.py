"""
ATTACK_SIMULATOR.PY - MODULE MÔ PHỎNG TẤN CÔNG
Mô phỏng các hình thức tấn công giả mạo Face Unlock
"""

import cv2
import numpy as np
import time
from datetime import datetime

class AttackSimulator:
    """Lớp mô phỏng các tấn công giả mạo"""
    
    def __init__(self):
        """Khởi tạo attack simulator"""
        print("Khởi tạo Attack Simulator")
    
    def test_real_face(self, face_detector, face_recognizer, liveness_detector, num_tests=10):
        """
        Test với khuôn mặt thật
        
        Args:
            face_detector: FaceDetector object
            face_recognizer: FaceRecognizer object
            liveness_detector: LivenessDetector object
            num_tests: Số lần test
            
        Returns:
            List kết quả test
        """
        print(f"\nTest với khuôn mặt thật ({num_tests} lần)")
        print("Nhìn vào camera và thực hiện các hành động tự nhiên")
        print("Nhấn ESC để kết thúc sớm")
        
        cap = cv2.VideoCapture(0)
        results = []
        test_count = 0
        
        liveness_detector.reset()
        
        while test_count < num_tests:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Phát hiện khuôn mặt
            faces = face_detector.detect_faces(frame)
            
            if len(faces) > 0:
                face = face_detector.get_largest_face(faces)
                x, y, w, h = face
                
                # Kiểm tra liveness
                is_live, liveness_score, liveness_msg = liveness_detector.check_liveness(
                    frame, face
                )
                
                # Nhận dạng
                face_roi = face_detector.get_face_roi(frame, face)
                start_time = time.time()
                name, confidence, match = face_recognizer.recognize(face_roi)
                auth_time = (time.time() - start_time) * 1000
                
                # Vẽ kết quả
                color = (0, 255, 0) if (is_live and match) else (0, 0, 255)
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, f"Test {test_count+1}/{num_tests}", (x, y-40),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
                cv2.putText(frame, liveness_msg, (x, y-20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                cv2.putText(frame, f"{name} ({confidence:.2f})", (x, y-5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                # Nhấn SPACE để ghi nhận kết quả
                cv2.putText(frame, "Nhan SPACE de ghi nhan ket qua", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            cv2.imshow('Test Real Face', frame)
            
            key = cv2.waitKey(1)
            if key == 27:  # ESC
                break
            elif key == 32 and len(faces) > 0:  # SPACE
                # Ghi nhận kết quả
                result = {
                    'timestamp': datetime.now().isoformat(),
                    'attack_type': 'real_face',
                    'is_live': is_live,
                    'liveness_score': liveness_score,
                    'recognized': match,
                    'confidence': confidence,
                    'auth_time_ms': auth_time,
                    'accepted': is_live and match
                }
                results.append(result)
                test_count += 1
                print(f"✓ Test {test_count}/{num_tests}: {'ACCEPTED' if result['accepted'] else 'REJECTED'}")
        
        cap.release()
        cv2.destroyAllWindows()
        
        return results
    
    def simulate_print_attack(self, face_detector, face_recognizer, liveness_detector):
        """
        Mô phỏng Print Attack (ảnh in)
        
        Returns:
            List kết quả attack
        """
        print("\n=== MÔ PHỎNG PRINT ATTACK ===")
        print("Hướng dẫn:")
        print("1. In ảnh khuôn mặt ra giấy")
        print("2. Đưa ảnh in trước camera")
        print("3. Nhấn SPACE để thử tấn công")
        print("4. Nhấn ESC để kết thúc")
        
        cap = cv2.VideoCapture(0)
        results = []
        attack_count = 0
        
        liveness_detector.reset()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Phát hiện khuôn mặt
            faces = face_detector.detect_faces(frame)
            
            if len(faces) > 0:
                face = face_detector.get_largest_face(faces)
                x, y, w, h = face
                
                # Kiểm tra liveness
                is_live, liveness_score, liveness_msg = liveness_detector.check_liveness(
                    frame, face
                )
                
                # Nhận dạng
                face_roi = face_detector.get_face_roi(frame, face)
                start_time = time.time()
                name, confidence, match = face_recognizer.recognize(face_roi)
                auth_time = (time.time() - start_time) * 1000
                
                # Vẽ cảnh báo nếu hệ thống bị lừa
                if match and not is_live:
                    color = (0, 0, 255)  # Đỏ - Nguy hiểm
                    warning = "CANH BAO: Print Attack thanh cong!"
                elif match and is_live:
                    color = (0, 255, 255)  # Vàng - False positive
                    warning = "Liveness false positive"
                else:
                    color = (0, 255, 0)  # Xanh - An toàn
                    warning = "He thong phat hien tan cong"
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, warning, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, f"Attacks: {attack_count}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame, liveness_msg, (x, y-20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                cv2.putText(frame, f"{name} ({confidence:.2f})", (x, y-5),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                
                cv2.putText(frame, "SPACE: Thu tan cong | ESC: Thoat", (10, frame.shape[0]-10),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
            
            cv2.imshow('Print Attack Simulation', frame)
            
            key = cv2.waitKey(1)
            if key == 27:  # ESC
                break
            elif key == 32 and len(faces) > 0:  # SPACE
                # Ghi nhận kết quả attack
                result = {
                    'timestamp': datetime.now().isoformat(),
                    'attack_type': 'print_attack',
                    'is_live': is_live,
                    'liveness_score': liveness_score,
                    'recognized': match,
                    'confidence': confidence,
                    'auth_time_ms': auth_time,
                    'accepted': match,  # Chỉ cần match là accepted (không kiểm tra liveness)
                    'attack_successful': match  # Attack thành công nếu match
                }
                results.append(result)
                attack_count += 1
                
                status = "THANH CONG" if result['attack_successful'] else "THAT BAI"
                print(f"Attack {attack_count}: {status}")
        
        cap.release()
        cv2.destroyAllWindows()
        
        return results
    
    def simulate_replay_attack(self, face_detector, face_recognizer, liveness_detector):
        """
        Mô phỏng Replay Attack (video)
        
        Returns:
            List kết quả attack
        """
        print("\n=== MÔ PHỎNG REPLAY ATTACK ===")
        print("Hướng dẫn:")
        print("1. Quay video khuôn mặt hoặc dùng video có sẵn")
        print("2. Phát video trên màn hình khác")
        print("3. Hướng camera vào màn hình")
        print("4. Nhấn SPACE để thử tấn công")
        print("5. Nhấn ESC để kết thúc")
        
        cap = cv2.VideoCapture(0)
        results = []
        attack_count = 0
        
        liveness_detector.reset()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            faces = face_detector.detect_faces(frame)
            
            if len(faces) > 0:
                face = face_detector.get_largest_face(faces)
                x, y, w, h = face
                
                is_live, liveness_score, liveness_msg = liveness_detector.check_liveness(
                    frame, face
                )
                
                face_roi = face_detector.get_face_roi(frame, face)
                start_time = time.time()
                name, confidence, match = face_recognizer.recognize(face_roi)
                auth_time = (time.time() - start_time) * 1000
                
                # Vẽ kết quả
                if match and not is_live:
                    color = (0, 0, 255)
                    warning = "CANH BAO: Replay Attack thanh cong!"
                elif match and is_live:
                    color = (0, 255, 255)
                    warning = "Liveness false positive"
                else:
                    color = (0, 255, 0)
                    warning = "He thong phat hien tan cong"
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, warning, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, f"Attacks: {attack_count}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame, liveness_msg, (x, y-20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            cv2.imshow('Replay Attack Simulation', frame)
            
            key = cv2.waitKey(1)
            if key == 27:
                break
            elif key == 32 and len(faces) > 0:
                result = {
                    'timestamp': datetime.now().isoformat(),
                    'attack_type': 'replay_attack',
                    'is_live': is_live,
                    'liveness_score': liveness_score,
                    'recognized': match,
                    'confidence': confidence,
                    'auth_time_ms': auth_time,
                    'accepted': match,
                    'attack_successful': match
                }
                results.append(result)
                attack_count += 1
                
                status = "THANH CONG" if result['attack_successful'] else "THAT BAI"
                print(f"Attack {attack_count}: {status}")
        
        cap.release()
        cv2.destroyAllWindows()
        
        return results
    
    def simulate_mask_attack(self, face_detector, face_recognizer, liveness_detector):
        """
        Mô phỏng Mask Attack (mặt nạ)
        
        Returns:
            List kết quả attack
        """
        print("\n=== MÔ PHỎNG MASK ATTACK ===")
        print("Hướng dẫn:")
        print("1. Sử dụng ảnh che mặt hoặc mặt nạ")
        print("2. Đưa trước camera")
        print("3. Nhấn SPACE để thử tấn công")
        print("4. Nhấn ESC để kết thúc")
        
        cap = cv2.VideoCapture(0)
        results = []
        attack_count = 0
        
        liveness_detector.reset()
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            faces = face_detector.detect_faces(frame)
            
            if len(faces) > 0:
                face = face_detector.get_largest_face(faces)
                x, y, w, h = face
                
                is_live, liveness_score, liveness_msg = liveness_detector.check_liveness(
                    frame, face
                )
                
                face_roi = face_detector.get_face_roi(frame, face)
                start_time = time.time()
                name, confidence, match = face_recognizer.recognize(face_roi)
                auth_time = (time.time() - start_time) * 1000
                
                if match and not is_live:
                    color = (0, 0, 255)
                    warning = "CANH BAO: Mask Attack thanh cong!"
                elif match and is_live:
                    color = (0, 255, 255)
                    warning = "Liveness false positive"
                else:
                    color = (0, 255, 0)
                    warning = "He thong phat hien tan cong"
                
                cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
                cv2.putText(frame, warning, (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
                cv2.putText(frame, f"Attacks: {attack_count}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 2)
                cv2.putText(frame, liveness_msg, (x, y-20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
            
            cv2.imshow('Mask Attack Simulation', frame)
            
            key = cv2.waitKey(1)
            if key == 27:
                break
            elif key == 32 and len(faces) > 0:
                result = {
                    'timestamp': datetime.now().isoformat(),
                    'attack_type': 'mask_attack',
                    'is_live': is_live,
                    'liveness_score': liveness_score,
                    'recognized': match,
                    'confidence': confidence,
                    'auth_time_ms': auth_time,
                    'accepted': match,
                    'attack_successful': match
                }
                results.append(result)
                attack_count += 1
                
                status = "THANH CONG" if result['attack_successful'] else "THAT BAI"
                print(f"Attack {attack_count}: {status}")
        
        cap.release()
        cv2.destroyAllWindows()
        
        return results